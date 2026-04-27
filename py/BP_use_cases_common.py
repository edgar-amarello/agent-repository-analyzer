# =====================================================
# CONFIGURACIÓN COMÚN PARA HERRAMIENTAS DE CASOS DE USO
# =====================================================
# Este módulo contiene la configuración compartida y funciones
# auxiliares utilizadas por las herramientas de casos de uso.
# =====================================================

import os
import re
import logging
import json
import subprocess
import tempfile
from datetime import datetime

from dotenv import load_dotenv
from tenacity import retry, wait_exponential, stop_after_attempt
from typing import Dict, Any, List, Tuple

import google.generativeai as genai

# Intenta importar las librerías necesarias para PDF
PDF_LIBRARY = None
WKHTMLTOPDF_PATH = None
try:
    import markdown
    # Intentar pdfkit primero (mejor calidad con wkhtmltopdf)
    try:
        import pdfkit
        # Buscar wkhtmltopdf en rutas comunes de Windows
        possible_paths = [
            r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe",
            r"C:\Program Files (x86)\wkhtmltopdf\bin\wkhtmltopdf.exe",
            os.path.join(os.environ.get('LOCALAPPDATA', ''), 'wkhtmltopdf', 'bin', 'wkhtmltopdf.exe'),
        ]
        for path in possible_paths:
            if os.path.exists(path):
                WKHTMLTOPDF_PATH = path
                break

        if WKHTMLTOPDF_PATH:
            PDF_LIBRARY = "pdfkit"
            PDF_LIBRARIES_AVAILABLE = True
        else:
            # pdfkit instalado pero wkhtmltopdf no encontrado
            raise ImportError("wkhtmltopdf no encontrado")
    except ImportError:
        # Fallback a xhtml2pdf
        try:
            from xhtml2pdf import pisa
            PDF_LIBRARY = "xhtml2pdf"
            PDF_LIBRARIES_AVAILABLE = True
            logging.warning("pdfkit/wkhtmltopdf no disponible, usando xhtml2pdf.")
        except ImportError:
            PDF_LIBRARIES_AVAILABLE = False
            logging.warning("Librerías para PDF no disponibles.")
except ImportError:
    PDF_LIBRARIES_AVAILABLE = False
    logging.warning("Librerías para PDF no disponibles. Instale: pip install markdown pdfkit")


# Configuracion basica de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    # Obtiene la ruta absoluta del script actual
    script_path = os.path.abspath(__file__)
    script_dir = os.path.dirname(script_path)
    PROJECT_ROOT = os.path.dirname(script_dir)

    # Directorio base para repositorios
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")

    # Ruta base para prompts
    PROMPTS_PATH = os.path.join(PROJECT_ROOT, "prompts")

    # Carga las variables de entorno desde .env
    load_dotenv()

    # Obtiene la clave API de Google y modelo desde variables de entorno
    API_KEY = os.getenv("GOOGLE_API_KEY")
    MODEL_LLM = os.getenv("MODEL_LLM")

    # Validacion de variables de entorno criticas
    if not API_KEY:
        logging.warning("GOOGLE_API_KEY no configurado en .env")
    if not MODEL_LLM:
        logging.warning("MODEL_LLM no configurado en .env")

    # Configura la API con la clave
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel(MODEL_LLM)

except NameError:
    PROJECT_ROOT = os.getcwd()
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")
    PROMPTS_PATH = os.path.join(PROJECT_ROOT, "prompts")
    model = None

# Constantes compartidas
NOMBRE_REPORTE_JSON = "allFilesReport.json"
CASOS_DE_USO_DIR = "CASOS_DE_USO"
MERMAID_IMAGES_DIR = "images"  # Subdirectorio para imágenes mermaid dentro de CASOS_DE_USO
TEMPLATE_CASO_USO = "TEMPLATE_CASO_USO.md"
PROMPT_USE_CASE = "PROMPT_USE_CASE.md"


@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(3))
def generate_use_case_consolidated(dir_path: str, analisis_list: list, template_content: str) -> str:
    """
    Genera un caso de uso consolidado para todos los archivos de un directorio.

    Args:
        dir_path (str): Ruta del directorio dentro del repositorio.
        analisis_list (list): Lista de diccionarios con {file_name, file_path, analytics_content}.
        template_content (str): Template de caso de uso a seguir.

    Returns:
        str: Contenido del caso de uso consolidado o None si falla.
    """
    # Carga el prompt desde el archivo externo
    prompt_path = os.path.join(PROMPTS_PATH, PROMPT_USE_CASE)
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    # Construye el contenido consolidado de todos los analisis
    analisis_consolidado = ""
    for i, analisis in enumerate(analisis_list, 1):
        analisis_consolidado += f"\n\n{'='*80}\n"
        analisis_consolidado += f"## ARCHIVO {i}: {analisis['file_name']}\n"
        analisis_consolidado += f"**Ruta:** {analisis['file_path'] if analisis['file_path'] else 'raiz del proyecto'}\n"
        analisis_consolidado += f"{'='*80}\n\n"
        analisis_consolidado += analisis['analytics_content']

    # Lista de archivos incluidos
    archivos_incluidos = ", ".join([a['file_name'] for a in analisis_list])

    # Fecha actual para el documento
    fecha_actual = datetime.now().strftime("%Y-%m-%d")

    # Reemplaza las variables en el prompt
    prompt = prompt_template.format(
        dir_path=dir_path if dir_path else "raiz del proyecto",
        num_archivos=len(analisis_list),
        archivos_incluidos=archivos_incluidos,
        analytics_content=analisis_consolidado,
        template_content=template_content,
        fecha_actual=fecha_actual
    )

    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=0.3
            )
        )
        return response.text
    except Exception as e:
        logging.error(f"Error al generar caso de uso consolidado: {e}")
        return None


# =====================================================
# FUNCIONES PARA GENERACIÓN DE PDF
# =====================================================

# CSS para estilizar el PDF (compatible con WeasyPrint y xhtml2pdf)
PDF_STYLES = """
@page {
    size: A4 landscape;
    margin: 1.5cm 1cm 1.5cm 1cm;
}

body {
    font-family: Helvetica, Arial, sans-serif;
    font-size: 10pt;
    line-height: 1.5;
    color: #333333;
}

h1 {
    color: #2c3e50;
    border-bottom: 2px solid #3498db;
    padding-bottom: 10px;
    margin-top: 25px;
    font-size: 20pt;
    page-break-after: avoid;
}

h2 {
    color: #34495e;
    border-bottom: 1px solid #bdc3c7;
    padding-bottom: 8px;
    margin-top: 20px;
    font-size: 14pt;
    page-break-after: avoid;
}

h3 {
    color: #7f8c8d;
    margin-top: 15px;
    font-size: 12pt;
    page-break-after: avoid;
}

h4, h5, h6 {
    color: #95a5a6;
    margin-top: 12px;
    font-size: 10pt;
    page-break-after: avoid;
}

code {
    background-color: #f4f4f4;
    padding: 2px 4px;
    font-family: "Courier New", Courier, monospace;
    font-size: 8pt;
    word-break: break-all;
}

pre {
    background-color: #f5f5f5;
    border: 1px solid #dddddd;
    padding: 10px;
    font-family: "Courier New", Courier, monospace;
    font-size: 7pt;
    line-height: 1.4;
    white-space: pre-wrap;
    word-wrap: break-word;
    word-break: break-all;
    overflow-x: auto;
    page-break-inside: avoid;
}

pre code {
    background-color: transparent;
    padding: 0;
    white-space: pre-wrap;
    word-break: break-all;
}

blockquote {
    border-left: 3px solid #3498db;
    margin: 15px 0;
    padding: 10px 15px;
    background-color: #ecf0f1;
    font-style: italic;
}

/* TABLAS - Estilos optimizados para WeasyPrint */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 15px 0;
    font-size: 8pt;
    table-layout: fixed;
    page-break-inside: auto;
}

tr {
    page-break-inside: avoid;
    page-break-after: auto;
}

th, td {
    border: 1px solid #bdc3c7;
    padding: 6px 5px;
    text-align: left;
    vertical-align: top;
    word-wrap: break-word;
    overflow-wrap: break-word;
    word-break: break-word;
    hyphens: auto;
}

th {
    background-color: #3498db;
    color: white;
    font-weight: bold;
    font-size: 8pt;
}

td {
    font-size: 7pt;
    line-height: 1.2;
}

/* Codigo dentro de tablas - forzar corte */
td code, th code {
    font-size: 6pt;
    word-break: break-all;
    white-space: pre-wrap;
    display: inline;
    background-color: #f0f0f0;
    padding: 1px 2px;
}

/* Pre dentro de tablas */
td pre, th pre {
    font-size: 6pt;
    white-space: pre-wrap;
    word-wrap: break-word;
    word-break: break-all;
    margin: 2px 0;
    padding: 3px;
    max-width: 100%;
    overflow: hidden;
}

/* Primera columna para IDs */
th:first-child, td:first-child {
    width: 15%;
}

/* Segunda columna contenido principal */
th:nth-child(2), td:nth-child(2) {
    width: 40%;
}

/* Tercera y cuarta columnas */
th:nth-child(3), td:nth-child(3) {
    width: 25%;
}

th:nth-child(4), td:nth-child(4) {
    width: 20%;
}

ul, ol {
    margin: 10px 0;
    padding-left: 25px;
}

li {
    margin: 4px 0;
}

img {
    max-width: 100%;
    height: auto;
}

.mermaid-diagram {
    text-align: center;
    margin: 15px 0;
}

.mermaid-diagram img {
    max-width: 90%;
    border: 1px solid #dddddd;
    padding: 8px;
}

hr {
    border: none;
    border-top: 1px solid #ecf0f1;
    margin: 20px 0;
}

a {
    color: #3498db;
    text-decoration: none;
}

p {
    margin: 8px 0;
    text-align: justify;
}
"""


def get_mmdc_command() -> str:
    """
    Obtiene el comando correcto para mermaid-cli según el SO.
    En Windows busca mmdc.cmd en las rutas conocidas de npm.
    """
    import platform

    if platform.system() == "Windows":
        # Rutas comunes de npm global en Windows
        npm_paths = [
            os.path.join(os.environ.get('APPDATA', ''), 'npm', 'mmdc.cmd'),
            os.path.join(os.environ.get('USERPROFILE', ''), 'AppData', 'Roaming', 'npm', 'mmdc.cmd'),
        ]
        for path in npm_paths:
            if os.path.exists(path):
                return path
        # Intenta con shell=True como fallback
        return "mmdc"
    else:
        return "mmdc"


def check_mermaid_cli() -> bool:
    """Verifica si mermaid-cli (mmdc) está disponible."""
    try:
        mmdc_cmd = get_mmdc_command()
        result = subprocess.run(
            [mmdc_cmd, "--version"],
            capture_output=True,
            text=True,
            timeout=10,
            shell=(mmdc_cmd == "mmdc")  # Usa shell solo si no encontró la ruta completa
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


def sanitize_mermaid_code(mermaid_code: str) -> str:
    """
    Sanitiza el código Mermaid para corregir errores comunes de sintaxis.

    Args:
        mermaid_code: Código Mermaid original.

    Returns:
        str: Código Mermaid sanitizado, o None si el diagrama no es soportado.
    """
    # Detectar tipos de diagrama no soportados
    unsupported_types = [
        'architecture-beta', 'block-beta', 'mindmap',
        'timeline', 'quadrantChart', 'sankey-beta',
        'packet-beta', 'kanban', 'xychart-beta'
    ]
    first_line = mermaid_code.strip().split('\n')[0].lower()
    for unsupported in unsupported_types:
        if unsupported in first_line:
            logging.warning(f"Tipo de diagrama no soportado: {unsupported}")
            # Convertir a un graph TD simple con mensaje
            return f'graph TD\n    A[Diagrama tipo {unsupported} no soportado]'

    # Corregir flechas malformadas
    # --_> -> -->
    mermaid_code = re.sub(r'--_>', '-->', mermaid_code)
    # -_-> -> -->
    mermaid_code = re.sub(r'-_->', '-->', mermaid_code)
    # -- > -> -->
    mermaid_code = re.sub(r'--\s+>', '-->', mermaid_code)
    # - -> -> -->
    mermaid_code = re.sub(r'-\s+->', '-->', mermaid_code)

    # Reemplazar acentos y caracteres especiales
    replacements = {
        'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
        'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
        'ñ': 'n', 'Ñ': 'N', 'ü': 'u', 'Ü': 'U',
        '¿': '', '¡': '',
    }

    for old, new in replacements.items():
        mermaid_code = mermaid_code.replace(old, new)

    # Limpiar contenido dentro de nodos [...], rombos {...} y redondeados (...)
    def clean_node_content(content):
        """Limpia el contenido de un nodo removiendo caracteres problematicos."""
        # Eliminar comillas
        content = content.replace('"', '').replace("'", '')
        # Detectar y limpiar codigo C++ (ej: "QByteArray::fromBase64")
        # Reemplazar :: con espacio
        content = re.sub(r'::', ' ', content)
        # Detectar y limpiar codigo CSS/codigo real (ej: "display: inline-block")
        # Si contiene patrones de CSS, simplificar el nodo
        if re.search(r':\s*[a-z-]+;?\s*\}?', content) or '{{' in content or '}}' in content:
            # Extraer solo texto descriptivo, eliminar codigo
            content = re.sub(r'\{\{[^}]*\}\}', '', content)  # Eliminar {{...}}
            content = re.sub(r'\{[^}]*\}', '', content)  # Eliminar {...}
            content = re.sub(r':[^;}\]]*[;}]?', '', content)  # Eliminar propiedades CSS
            content = re.sub(r'\.[a-z_-]+', '', content)  # Eliminar selectores CSS (.clase)
        # Eliminar parentesis y su contenido si estan al final (ej: "algo (variable)")
        content = re.sub(r'\s*\([^)]*\)\s*$', '', content)
        # Eliminar parentesis internos pero mantener el texto
        content = re.sub(r'\(([^)]*)\)', r' \1', content)
        # Eliminar underscores como nombres de variables
        content = re.sub(r'_([a-z]+)', r' \1', content)
        # Limpiar espacios multiples
        content = re.sub(r'\s+', ' ', content).strip()
        # Si quedo vacio, poner texto generico
        if not content or len(content) < 2:
            content = "Elemento"
        return content

    def clean_edge_label(content):
        """Limpia el contenido de etiquetas de flechas |...|"""
        # Eliminar comillas
        content = content.replace('"', '').replace("'", '')
        # Eliminar parentesis y su contenido (ej: "Exito (HTTP 200)" -> "Exito")
        content = re.sub(r'\s*\([^)]*\)', '', content)
        # Eliminar barras y lo que sigue (ej: "401/403" -> "401")
        content = re.sub(r'/\d+', '', content)
        # Limpiar espacios multiples
        content = re.sub(r'\s+', ' ', content).strip()
        return content

    def remove_quotes_in_brackets(match):
        content = match.group(1)
        content = clean_node_content(content)
        return f'[{content}]'

    def remove_quotes_in_braces(match):
        content = match.group(1)
        content = clean_node_content(content)
        return '{{' + content + '}}'

    def remove_quotes_in_parens(match):
        content = match.group(1)
        content = clean_node_content(content)
        return f'({content})'

    def clean_edge_labels(match):
        """Limpia etiquetas de flechas |...|"""
        content = match.group(1)
        content = clean_edge_label(content)
        return f'|{content}|'

    # Primero: Limpiar etiquetas de flechas |...| (ej: |Exito (HTTP 200)| -> |Exito|)
    mermaid_code = re.sub(r'\|([^|]+)\|', clean_edge_labels, mermaid_code)

    # Aplicar sanitizacion a nodos rectangulares [...]
    mermaid_code = re.sub(r'\[([^\]]+)\]', remove_quotes_in_brackets, mermaid_code)

    # Aplicar sanitizacion a nodos rombo {...} - NO aplicar a subgraph
    # Solo aplicar a nodos de decision (una sola linea sin subgraph)
    lines = mermaid_code.split('\n')
    cleaned_lines = []
    for line in lines:
        if 'subgraph' not in line.lower() and '{' in line and '}' in line:
            # Es un nodo de decision, limpiar
            line = re.sub(r'\{([^}]+)\}', remove_quotes_in_braces, line)
        cleaned_lines.append(line)
    mermaid_code = '\n'.join(cleaned_lines)

    # Reemplazar corchetes anidados [...[...]...] -> eliminar corchetes internos
    def flatten_nested_brackets(match):
        content = match.group(1)
        # Eliminar corchetes internos
        content = content.replace('[', '').replace(']', '')
        return f'[{content}]'

    # Aplicar multiples veces para corchetes muy anidados
    for _ in range(3):
        mermaid_code = re.sub(r'\[([^\]]*\[[^\]]*\][^\]]*)\]', flatten_nested_brackets, mermaid_code)

    # Eliminar puntos en extensiones de archivo dentro de nodos
    # Patron: [algo.ext] -> [algo ext]
    mermaid_code = re.sub(r'\[([^\]]*?)\.([a-zA-Z]{1,5})\]', r'[\1 \2]', mermaid_code)

    # Eliminar punto y coma al final de lineas (a veces se cuela)
    mermaid_code = re.sub(r';\s*$', '', mermaid_code, flags=re.MULTILINE)

    # Para sequenceDiagram: eliminar deactivate sin activate previo
    if 'sequenceDiagram' in mermaid_code:
        lines = mermaid_code.split('\n')
        active_participants = set()
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            # Detectar activate
            activate_match = re.match(r'activate\s+(\w+)', stripped)
            if activate_match:
                active_participants.add(activate_match.group(1))
                cleaned_lines.append(line)
                continue
            # Detectar deactivate
            deactivate_match = re.match(r'deactivate\s+(\w+)', stripped)
            if deactivate_match:
                participant = deactivate_match.group(1)
                if participant in active_participants:
                    active_participants.discard(participant)
                    cleaned_lines.append(line)
                # Si no está activo, omitir la línea (evita el error)
                continue
            cleaned_lines.append(line)
        mermaid_code = '\n'.join(cleaned_lines)

    # Detectar y corregir ciclos de subgraph (cuando el ID del subgraph se usa como nodo)
    # Buscar IDs de subgraphs
    subgraph_ids = re.findall(r'subgraph\s+([A-Za-z][A-Za-z0-9_]*)', mermaid_code)
    for sg_id in subgraph_ids:
        # Renombrar usos del ID como nodo dentro del subgraph
        # Patron: lineas que usan el ID como nodo (no como subgraph)
        # Ej: "S --> A" donde S es un subgraph, cambiar a "S_node --> A"
        pattern = rf'\b{sg_id}\b(\s*-->|\s*---|\s*-\.->|\s*==>)'
        mermaid_code = re.sub(pattern, f'{sg_id}_node\\1', mermaid_code)
        pattern = rf'(-->|---|-.->|==>)\s*\b{sg_id}\b'
        mermaid_code = re.sub(pattern, f'\\1 {sg_id}_node', mermaid_code)

    # Para stateDiagram-v2: corregir ciclos y sintaxis invalida
    if 'stateDiagram' in mermaid_code:
        lines = mermaid_code.split('\n')
        cleaned_lines = []
        state_stack = []  # Stack de estados anidados actuales
        defined_states = set()  # Estados definidos con "state X {"

        # Primera pasada: recolectar todos los estados definidos
        for line in lines:
            stripped = line.strip()
            state_def_match = re.match(r'state\s+(\w+)\s*\{', stripped)
            if state_def_match:
                defined_states.add(state_def_match.group(1))

        for line in lines:
            stripped = line.strip()

            # Detectar inicio de estado compuesto: "state NombreEstado {"
            state_def_match = re.match(r'state\s+(\w+)\s*\{', stripped)
            if state_def_match:
                state_name = state_def_match.group(1)
                state_stack.append(state_name)
                cleaned_lines.append(line)
                continue

            # Detectar cierre de estado compuesto
            if stripped == '}' and state_stack:
                state_stack.pop()
                cleaned_lines.append(line)
                continue

            # Corregir transiciones con ":" que no son descripciones validas
            # Patron: "EstadoA --> EstadoB: descripcion con : problematico"
            # Mermaid solo permite un ":" despues de la flecha para la etiqueta
            if '-->' in stripped and ':' in stripped:
                # Buscar patron: Estado --> Estado: texto : mas texto
                # Reemplazar ":" adicionales por "-"
                parts = stripped.split('-->')
                if len(parts) == 2:
                    left = parts[0]
                    right = parts[1]
                    # Si hay ":" en la parte derecha, solo mantener el primero
                    if ':' in right:
                        colon_parts = right.split(':')
                        # Mantener solo la primera parte despues del primer ":"
                        # y limpiar el resto
                        target_state = colon_parts[0].strip()
                        label = colon_parts[1].strip() if len(colon_parts) > 1 else ''
                        # Limpiar la etiqueta de ":" adicionales
                        label = label.replace(':', ' -')
                        # Limpiar caracteres problematicos de la etiqueta
                        label = re.sub(r'[^\w\s-]', '', label)
                        label = label[:40]  # Limitar longitud
                        if label:
                            line = f"    {left.strip()} --> {target_state}: {label}"
                        else:
                            line = f"    {left.strip()} --> {target_state}"

            # Si estamos dentro de un estado compuesto, renombrar referencias al estado padre
            if state_stack:
                current_state = state_stack[-1]
                # Patron: el estado se referencia a si mismo en una transicion
                # Ej: "Seleccionado --> OtroEstado" dentro de "state Seleccionado {"
                if re.search(rf'\b{current_state}\b\s*(-->|--)', stripped):
                    # Renombrar la referencia para evitar el ciclo
                    line = re.sub(rf'\b{current_state}\b(\s*)(-->|--)', rf'{current_state}_interno\1\2', line)
                if re.search(rf'(-->|--)\s*\b{current_state}\b', stripped):
                    line = re.sub(rf'(-->|--)\s*\b{current_state}\b', rf'\1 {current_state}_interno', line)

            # Tambien verificar ciclos con estados definidos globalmente
            for defined_state in defined_states:
                # Si la linea esta dentro de ese estado y lo referencia
                if defined_state in state_stack:
                    if re.search(rf'\b{defined_state}\b', stripped) and '--' in stripped:
                        line = re.sub(rf'\b{defined_state}\b', f'{defined_state}_ref', line)

            # Corregir sintaxis malformada en transiciones de estado
            # Patron: "state value, selected -- D -- Recibe styl..." -> convertir a transicion valida
            # Detectar lineas con multiples "--" que no son transiciones validas
            if '--' in stripped and 'state' not in stripped.lower():
                # Contar ocurrencias de --
                dashes_count = stripped.count('--')
                if dashes_count > 1:
                    # Linea malformada con multiples --, simplificar
                    # Extraer los estados validos (palabras alfanumericas)
                    parts = re.split(r'\s*--\s*', stripped)
                    valid_parts = [p.strip() for p in parts if p.strip() and re.match(r'^[A-Za-z][A-Za-z0-9_]*$', p.strip().split()[0] if p.strip() else '')]
                    if len(valid_parts) >= 2:
                        # Crear transicion simple entre primer y ultimo estado valido
                        line = f"    {valid_parts[0].split()[0]} --> {valid_parts[-1].split()[0]}"
                    else:
                        # Si no hay estados validos, comentar la linea
                        line = f"    %% Linea malformada removida: {stripped[:50]}"

            cleaned_lines.append(line)

        mermaid_code = '\n'.join(cleaned_lines)

    # Limpiar espacios multiples
    mermaid_code = re.sub(r'  +', ' ', mermaid_code)

    return mermaid_code


def render_mermaid_to_png(mermaid_code: str, output_path: str) -> bool:
    """
    Renderiza código Mermaid a PNG usando mermaid-cli.

    Args:
        mermaid_code: Código Mermaid a renderizar.
        output_path: Ruta donde guardar el PNG.

    Returns:
        bool: True si se renderizó correctamente, False en caso contrario.
    """
    try:
        # Sanitizar el código antes de renderizar
        mermaid_code = sanitize_mermaid_code(mermaid_code)

        mmdc_cmd = get_mmdc_command()

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.mmd',
            delete=False,
            encoding='utf-8'
        ) as temp_file:
            temp_file.write(mermaid_code)
            temp_input = temp_file.name

        result = subprocess.run(
            [mmdc_cmd, "-i", temp_input, "-o", output_path, "-b", "white", "-s", "2"],
            capture_output=True,
            text=True,
            timeout=60,
            shell=(mmdc_cmd == "mmdc")
        )

        # Limpia archivo temporal
        try:
            os.unlink(temp_input)
        except Exception:
            pass

        if result.returncode == 0 and os.path.exists(output_path):
            logging.info(f"Diagrama Mermaid renderizado: {output_path}")
            return True
        else:
            logging.warning(f"Error renderizando Mermaid: {result.stderr}")
            return False

    except Exception as e:
        logging.error(f"Error en render_mermaid_to_png: {e}")
        return False


def get_previous_heading(content: str, block_position: int) -> str:
    """
    Obtiene el encabezado anterior al bloque para generar nombre descriptivo.

    Args:
        content: Contenido completo del markdown.
        block_position: Posición del bloque mermaid en el contenido.

    Returns:
        str: Nombre descriptivo basado en el heading anterior.
    """
    lines_before = content[:block_position].split('\n')

    # Buscar el último encabezado (###, ####, etc.)
    for line in reversed(lines_before):
        if line.strip().startswith('#'):
            # Limpiar el encabezado
            heading = line.strip().lstrip('#').strip()
            # Remover caracteres especiales y markdown
            heading = re.sub(r'\*\*', '', heading)  # Negritas
            heading = re.sub(r'[^\w\s-]', '', heading)  # Caracteres especiales
            heading = re.sub(r'[-\s]+', '_', heading)  # Espacios a guiones bajos
            heading = heading.strip('_')
            # Limitar longitud
            if len(heading) > 40:
                heading = heading[:40]
            return heading.lower()

    return "diagrama"


def extract_and_render_mermaid_to_images(
    md_content: str,
    images_dir: str,
    base_filename: str
) -> Tuple[str, List[str]]:
    """
    Extrae bloques Mermaid del markdown, los renderiza a PNG permanentes,
    y actualiza el MD con referencias a las imágenes.

    Args:
        md_content: Contenido markdown con bloques mermaid.
        images_dir: Directorio donde guardar las imágenes PNG (CASOS_DE_USO/images).
        base_filename: Nombre base para los archivos de imagen (ej: "CASOS_DE_USO_configuracion").

    Returns:
        Tuple[str, List[str]]: (markdown modificado con referencias a imágenes, lista de rutas PNG)
    """
    # Crea el directorio de imágenes si no existe
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
        logging.info(f"Directorio de imágenes creado: {images_dir}")

    mermaid_pattern = r'```mermaid\s*([\s\S]*?)```'
    png_paths = []
    diagram_counter = [0]

    # Encontrar todas las coincidencias con sus posiciones
    matches = list(re.finditer(mermaid_pattern, md_content))

    if not matches:
        return md_content, png_paths

    # Procesar en orden inverso para no afectar posiciones
    modified_content = md_content

    for match in reversed(matches):
        mermaid_code = match.group(1).strip()
        block_start = match.start()
        diagram_counter[0] += 1

        # Obtener nombre descriptivo basado en el heading anterior
        heading_name = get_previous_heading(md_content, block_start)

        # Nombre único para cada diagrama con descripción
        png_filename = f"{base_filename}_{diagram_counter[0]:02d}_{heading_name}.png"
        png_path = os.path.join(images_dir, png_filename)

        # Ruta relativa para el markdown (desde el subdirectorio hacia images)
        # Usar ../ para subir al directorio CASOS_DE_USO
        relative_path = f"../{MERMAID_IMAGES_DIR}/{png_filename}"

        # Caption descriptivo
        caption = heading_name.replace('_', ' ').title()

        if render_mermaid_to_png(mermaid_code, png_path):
            png_paths.append(png_path)
            # Reemplazo con imagen y caption
            replacement = f'\n![{caption}]({relative_path})\n\n*Diagrama: {caption}*\n'
        else:
            # Si falla, mantiene el código como bloque de código normal
            replacement = f'\n```\n{mermaid_code}\n```\n\n*(Diagrama no renderizado - mermaid-cli no disponible)*\n'

        # Reemplazar el bloque
        modified_content = modified_content[:match.start()] + replacement + modified_content[match.end():]

    # Invertir la lista para que esté en orden correcto
    png_paths.reverse()

    return modified_content, png_paths


def extract_and_render_mermaid_for_pdf(
    md_content: str,
    images_dir: str,
    base_filename: str
) -> Tuple[str, List[str]]:
    """
    Extrae bloques Mermaid del markdown y los renderiza a PNG para inclusión en PDF.
    Usa rutas absolutas para que xhtml2pdf pueda encontrar las imágenes.
    Genera nombres descriptivos basados en el contexto.

    Args:
        md_content: Contenido markdown con bloques mermaid.
        images_dir: Directorio donde están/estarán las imágenes PNG.
        base_filename: Nombre base para los archivos de imagen.

    Returns:
        Tuple[str, List[str]]: (markdown modificado con rutas absolutas, lista de rutas PNG)
    """
    # Crea el directorio si no existe
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)

    mermaid_pattern = r'```mermaid\s*([\s\S]*?)```'
    png_paths = []
    diagram_counter = [0]

    # Encontrar todas las coincidencias con sus posiciones
    matches = list(re.finditer(mermaid_pattern, md_content))

    if not matches:
        return md_content, png_paths

    # Procesar en orden inverso para no afectar posiciones
    modified_content = md_content

    for match in reversed(matches):
        mermaid_code = match.group(1).strip()
        block_start = match.start()
        diagram_counter[0] += 1

        # Obtener nombre descriptivo basado en el heading anterior
        heading_name = get_previous_heading(md_content, block_start)

        # Nombre único con descripción
        png_filename = f"{base_filename}_{diagram_counter[0]:02d}_{heading_name}.png"
        png_path = os.path.join(images_dir, png_filename)

        # Caption descriptivo
        caption = heading_name.replace('_', ' ').title()

        # Si la imagen ya existe (generada previamente), úsala
        if os.path.exists(png_path):
            png_paths.append(png_path)
            replacement = f'\n<div class="mermaid-diagram"><img src="{png_path}" alt="{caption}"></div>\n<p class="diagram-caption"><em>Diagrama: {caption}</em></p>\n'
        elif render_mermaid_to_png(mermaid_code, png_path):
            # Si no existe, intenta renderizarla
            png_paths.append(png_path)
            replacement = f'\n<div class="mermaid-diagram"><img src="{png_path}" alt="{caption}"></div>\n<p class="diagram-caption"><em>Diagrama: {caption}</em></p>\n'
        else:
            replacement = f'\n<pre>{mermaid_code}</pre>\n<p><em>(Diagrama no renderizado)</em></p>\n'

        # Reemplazar el bloque
        modified_content = modified_content[:match.start()] + replacement + modified_content[match.end():]

    # Invertir la lista para que esté en orden correcto
    png_paths.reverse()

    return modified_content, png_paths


def sanitize_html_for_pdf(html_content: str, max_code_length: int = 80) -> str:
    """
    Sanitiza el HTML para evitar desbordamiento en tablas PDF.

    Trunca código largo dentro de celdas de tabla y agrega saltos de línea.

    Args:
        html_content: Contenido HTML a sanitizar.
        max_code_length: Longitud máxima de código antes de truncar/partir.

    Returns:
        str: HTML sanitizado.
    """
    # Patron para encontrar contenido dentro de celdas <td>...</td>
    def truncate_cell_content(match):
        cell_content = match.group(1)

        # Si la celda contiene <code>, procesar el código
        def truncate_code(code_match):
            code_text = code_match.group(1)
            # Si el código es muy largo, truncarlo
            if len(code_text) > max_code_length:
                # Insertar saltos cada max_code_length caracteres
                truncated = ''
                for i in range(0, len(code_text), max_code_length):
                    truncated += code_text[i:i+max_code_length]
                    if i + max_code_length < len(code_text):
                        truncated += '<br/>'
                return f'<code>{truncated}</code>'
            return code_match.group(0)

        # Procesar tags <code>
        cell_content = re.sub(r'<code>([^<]*)</code>', truncate_code, cell_content)

        # Si no hay code tags pero el texto es muy largo, partirlo
        if '<code>' not in cell_content and len(cell_content) > max_code_length * 2:
            # Buscar palabras largas y partirlas
            def break_long_words(text):
                words = text.split()
                result = []
                for word in words:
                    if len(word) > max_code_length:
                        # Partir palabra larga
                        broken = ''
                        for i in range(0, len(word), max_code_length):
                            broken += word[i:i+max_code_length]
                            if i + max_code_length < len(word):
                                broken += ' '
                        result.append(broken)
                    else:
                        result.append(word)
                return ' '.join(result)

            # Solo aplicar a texto plano (no HTML)
            if '<' not in cell_content:
                cell_content = break_long_words(cell_content)

        return f'<td>{cell_content}</td>'

    # Aplicar a todas las celdas
    html_content = re.sub(r'<td>([^<]*(?:<(?!/?td)[^<]*)*)</td>', truncate_cell_content, html_content, flags=re.IGNORECASE)

    return html_content


def convert_md_to_pdf(
    md_content: str,
    pdf_path: str,
    images_dir: str = None,
    base_filename: str = None
) -> bool:
    """
    Convierte contenido Markdown a PDF, renderizando diagramas Mermaid a PNG.

    Args:
        md_content: Contenido Markdown a convertir.
        pdf_path: Ruta donde guardar el PDF.
        images_dir: Directorio donde guardar/buscar imágenes mermaid (CASOS_DE_USO/images).
        base_filename: Nombre base para los archivos de imagen.

    Returns:
        bool: True si la conversión fue exitosa.
    """
    if not PDF_LIBRARIES_AVAILABLE:
        logging.warning("Librerías PDF no disponibles, no se generará PDF")
        return False

    try:
        has_mermaid = '```mermaid' in md_content
        mermaid_available = check_mermaid_cli() if has_mermaid else False

        # Procesa diagramas mermaid si están presentes y hay directorio de imágenes
        if has_mermaid and images_dir and base_filename:
            if mermaid_available:
                md_content, _ = extract_and_render_mermaid_for_pdf(
                    md_content, images_dir, base_filename
                )
                logging.info(f"Diagramas Mermaid procesados para PDF")
            else:
                logging.warning("mermaid-cli no disponible. Los diagramas se mostrarán como código.")
                # Reemplaza bloques mermaid por código formateado
                mermaid_pattern = r'```mermaid\s*([\s\S]*?)```'
                md_content = re.sub(
                    mermaid_pattern,
                    r'\n<pre>\1</pre>\n<p><em>(Diagrama Mermaid - instale mermaid-cli para renderizar)</em></p>\n',
                    md_content
                )

        # Convierte markdown a HTML
        html_content = markdown.markdown(
            md_content,
            extensions=['tables', 'fenced_code', 'toc', 'nl2br']
        )

        # Sanitiza el HTML para evitar desbordamiento en tablas
        html_content = sanitize_html_for_pdf(html_content, max_code_length=60)

        full_html = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <title>Casos de Uso</title>
            <style>
            {PDF_STYLES}
            </style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """

        # Genera el PDF usando la librería disponible
        if PDF_LIBRARY == "pdfkit":
            # Usar pdfkit con wkhtmltopdf (mejor calidad)
            import pdfkit
            config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
            options = {
                'page-size': 'A4',
                'orientation': 'Landscape',
                'margin-top': '15mm',
                'margin-right': '10mm',
                'margin-bottom': '15mm',
                'margin-left': '10mm',
                'encoding': 'UTF-8',
                'no-outline': None,
                'enable-local-file-access': None
            }
            pdfkit.from_string(full_html, pdf_path, configuration=config, options=options)
            logging.info(f"PDF generado con pdfkit: {pdf_path}")
        else:
            # Fallback a xhtml2pdf
            from xhtml2pdf import pisa
            with open(pdf_path, "w+b") as pdf_file:
                pisa_status = pisa.CreatePDF(full_html, dest=pdf_file, encoding='utf-8')

            if pisa_status.err:
                logging.error(f"Error en xhtml2pdf: {pisa_status.err}")
                return False

            logging.info(f"PDF generado con xhtml2pdf: {pdf_path}")

        return True

    except Exception as e:
        logging.error(f"Error convirtiendo MD a PDF: {e}")
        return False
