# =====================================================
# SCRIPT: tool_report_all_files
# =====================================================
# FUNCIÓN: Escanea repositorio clonado → JSON con archivos TEXT válidos (solo código/config).
# FLUJO:
# 1. Valida repo existe (./repositorios/mi-repo).
# 2. Walk recursivo: Filtra dirs basura (.git/node_modules).
# 3. Filtra extensions (.py/.js/Dockerfile).
# 4. **Valida TEXT** (skip binarios – nota: is_text_file no definida aquí).
# 5. Genera JSON: [{"id":1, "name":"file.py", "path":"src", "extension":"py", "name_analytics":"ANALISIS_file.py.md", "status":false, "use_case_status":false, "name_use_case":"", "use_case_path":""}]
# 6. Guarda en repo/allFilesReport.json.
#
# USO: Agente ADK llama → JSON listo para análisis.
# OUTPUT: Dict {status, mensaje, name}.
# =====================================================

import os       # Paths, walk dirs, isdir/exists
import json     # json.dump → reporte JSON bonito
import logging  # logging simple (debug/info)

from typing import Set, List, Dict, Any  # Type hints (List[Dict] = pro)

# =====================================================
# CONFIGURACIÓN GLOBAL (constantes fijas)
# =====================================================
# El nombre de tu archivo de salida
OUTPUT_FILENAME = "allFilesReport.json"  # JSON generado EN repo

try:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    # --- Detecta paths automágicos desde __file__ ---
    # Ruta al script actual (ej: /proyecto/py/report_tool.py)
    script_path = os.path.abspath(__file__)
    # Directorio del script (ej: /proyecto/py)
    script_dir = os.path.dirname(script_path)
    # Raíz del proyecto (ej: /proyecto)
    PROJECT_ROOT = os.path.dirname(script_dir)
    # Ruta base donde se clonan los repositorios
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")

    # 1. **LISTA DE EXTENSIONES PERMITIDAS** (ALLOW-LIST)
    # Añade o quita extensiones según tus necesidades.
    # Cubre código/config/web/scripts (con/sin punto: dockerfile OK).
    try:
        with open(os.path.join(script_dir, "config/allow_extensions.json"), 'r') as f:
            config = json.load(f)
            ALLOW_EXTENSIONS = set(config['ALLOW_EXTENSIONS'])
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logging.error(f"Error cargando allow_extensions.json: {e}")
        ALLOW_EXTENSIONS = set()

    # 2. **LISTA DE DIRECTORIOS A IGNORAR**
    # Esto acelera mucho el escaneo al no entrar en carpetas "basura".
    # topdown=True → modifica dirs[:] en vivo (¡rápido!).
    try:
        with open(os.path.join(script_dir, "config/exclude_dirs.json"), 'r') as f:
            config = json.load(f)
            EXCLUDE_DIRS = set(config['EXCLUDE_DIRS'])
    except (FileNotFoundError, json.JSONDecodeError) as e:
        logging.error(f"Error cargando exclude_dirs.json: {e}")
        EXCLUDE_DIRS = set()

except NameError:
    # --- Fallback REPL/Jupyter (__file__ no definido) ---
    # Manejo para entornos donde __file__ no está definido (ej. REPL)
    logging.warning("Advertencia: No se pudo determinar la ruta del script. Usando CWD.")
    PROJECT_ROOT = os.getcwd()  # CWD actual
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")
    ALLOW_EXTENSIONS = set()  # Valor por defecto vacío
    EXCLUDE_DIRS = set()  # Valor por defecto vacío

# --- Fin de Configuración ---

# =====================================================
# FUNCIÓN PRINCIPAL: tool_report_all_files
# =====================================================
def tool_report_all_files(repository_name: str) -> Dict[str, Any]:
    """Analiza un repositorio específico y genera un reporte JSON de sus archivos.

    Escanea la carpeta del repositorio dentro de 'repositories' y genera
    un archivo JSON con información de los archivos de programación encontrados.

    Args:
        repository_name (str): El nombre de la carpeta del repositorio
            (ej: "mi-proyecto-clonado").

    Returns:
        Dict[str, Any]: {status: bool, message: str, name: str}
    """
    logging.info(f"Iniciando reporte de archivos para: {repository_name}")

    # Validación del parámetro
    if not repository_name or not isinstance(repository_name, str):
        logging.error("repository_name inválido")
        return {"status": False, "message": "repository_name inválido", "name": repository_name}

    # 1. **CONSTRUIR RUTA REPO** + **VALIDAR EXISTE**
    directorio_a_analizar = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)  # ./repositorios/mi-repo

    # Validar que la ruta existe (early exit)
    if not os.path.isdir(directorio_a_analizar):
        msg = f"Directorio no encontrado. Se esperaba en: '{directorio_a_analizar}'"
        return {"status": False, "message": msg, "name": repository_name}

    # 2. **RUTA SALIDA JSON** (DENTRO repo – fácil agente)
    output_path = os.path.join(directorio_a_analizar, OUTPUT_FILENAME)  # mi-repo/allFilesReport.json

    logging.debug(f"Analizando: {directorio_a_analizar}")

    archivos_encontrados: List[Dict[str, Any]] = []  # Lista final JSON
    file_id_counter = 0  # ID secuencial (1,2,3...)

    try:
        # 3. **WALK RECURSIVO** (os.walk: root, dirs, files)
        for root, dirs, files in os.walk(directorio_a_analizar, topdown=True):  # topdown: modifica dirs vivo

            # **OPTIMIZACIÓN**: Excluir directorios (90% speedup)
            dirs[:] = [d for d in dirs if d.lower() not in EXCLUDE_DIRS]  # Modifica IN SITU

            # **AUTO-EXCLUSIÓN**: Skip JSON output en root
            if root == directorio_a_analizar:
                files = [f for f in files if f != OUTPUT_FILENAME]  # No self-scan

            # 4. **PROCESAR ARCHIVOS** (por filename)
            for filename in files:
                _, ext = os.path.splitext(filename)  # ext = ".cpp"
                ext_lower = ext.lower()  # ".cpp" → ok set
                filename_lower = filename.lower()  # "Dockerfile" → "dockerfile"

                # **FILTRO EXT**: Con/sin punto (dockerfile OK)
                if ext_lower in ALLOW_EXTENSIONS or filename_lower in ALLOW_EXTENSIONS:
                    file_id_counter += 1  # ID++

                    # **EXT LIMPIA**: ".cpp" → "cpp" | sin ext → "dockerfile"
                    cleaned_ext = ext_lower.lstrip('.')  # Quita "."
                    final_identifier = cleaned_ext if cleaned_ext else filename_lower

                    # 5. **PATH RELATIVO** (src/utils → "src/utils")
                    relative_dir = os.path.relpath(root, directorio_a_analizar)  # Relativo
                    path_field = "" if relative_dir == "." else f"{relative_dir.replace(os.sep, '/')}"

                    # **Nota: is_text_file NO llamada aquí** (falta validación binario?)

                    # **GENERA DICT JSON**
                    data = {
                        "id": file_id_counter,
                        "name": filename,  # "wsUpdates.cpp"
                        "path": path_field,  # "wsUpdates"
                        "extension": final_identifier,  # "cpp"
                        "name_analytics": f"ANALISIS_{filename}.md",  # Output MD
                        "status": False,  # Indica si el archivo fue analizado
                        "use_case_status": False,  # Indica si se genero caso de uso
                        "name_use_case": "",  # Nombre del archivo de caso de uso
                        "use_case_path": ""  # Ruta del caso de uso en CASOS_DE_USO
                    }
                    
                    
                    archivos_encontrados.append(data)  # → Lista

        # 6. **ESCRIBE JSON** (sobrescribe OK)
        with open(output_path, "w", encoding="utf-8") as outfile:  # UTF-8 seguro
            json.dump(archivos_encontrados, outfile, indent=2)  # Pretty-print

        msg = f"Reporte generado en '{output_path}' con {file_id_counter} archivos."
        logging.info(f"Éxito: {msg}")

        return {"status": True, "message": "El archivo JSON con el reporte de archivos fue creado con éxito", "name": repository_name}

    except Exception as e:
        logging.error(f"Error generando reporte: {e}")
        return {"status": False, "message": f"No se puede crear el reporte: {e}", "name": repository_name}

# =====================================================
# ¡USO: tool_report_all_files("mi-repo") → JSON listo para AI!
# =====================================================
