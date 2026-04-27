import logging      # Para registrar logs de eventos y errores
import traceback    # Para capturar y formatear trazas de errores
import os           # Para operaciones con el sistema de archivos (rutas, directorios)
import json         # Para manejar archivos JSON (carga y escritura)
import tempfile     # Para crear archivos temporales de manera segura
import chardet      # Para detectar el encoding de archivos

from typing                     import Dict, Any  # Para anotaciones de tipos en funciones
from pathlib                    import Path  # Para manejar rutas de archivos de forma moderna
from dotenv                     import load_dotenv  # Para cargar variables de entorno desde .env

import google.generativeai as genai  # Biblioteca principal para interactuar con Google Generative AI

try:
    # Configuración básica de logging: nivel INFO, formato con timestamp, nivel y mensaje
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # Obtiene la ruta absoluta del script actual
    script_path     = os.path.abspath(__file__)

    # Directorio del script
    script_dir      = os.path.dirname(script_path)

    # Raíz del proyecto (un nivel arriba del script)
    PROJECT_ROOT    = os.path.dirname(script_dir)

    # Directorio base para repositorios
    REPOSITORIOS_BASE_DIR   = os.path.join(PROJECT_ROOT, "repositories")

    # Carga las variables de entorno desde .env (asumiendo que está en la raíz o en el path)
    load_dotenv()

    # Obtiene la clave API de Google desde variables de entorno
    API_KEY = os.getenv("GOOGLE_API_KEY")
    # Obtiene el nombre del modelo LLM desde variables de entorno
    MODEL_LLM = os.getenv("MODEL_LLM")

    # Validación de variables de entorno críticas
    if not API_KEY:
        logging.warning("GOOGLE_API_KEY no configurado en .env")
    if not MODEL_LLM:
        logging.warning("MODEL_LLM no configurado en .env")

    # Configura la API con la clave
    genai.configure(api_key=API_KEY)
    # Crea una instancia del modelo generativo
    model = genai.GenerativeModel(MODEL_LLM)

except NameError:
    # Manejo de excepción si hay error en la definición de variables (fallback a directorio actual)
    PROJECT_ROOT            = os.getcwd()
    # Fallback para directorio de repositorios
    REPOSITORIOS_BASE_DIR   = os.path.join(PROJECT_ROOT, "repositories")

# Nombre del archivo JSON de reporte
REPORTE_JSON        = "allFilesReport.json"



def tool_improve_by_file(repository_name: str, path_file: str, name_file: str, focus: str) -> Dict[str, Any]:
    """Reanaliza un archivo con foco específico.

    Args:
        repository_name: Nombre del repo.
        path_file: Ruta relativa.
        name_file: Nombre del archivo.
        focus: Tarea de enfoque.

    Returns:
        Dict[str, Any]: {status: bool, message: str, name: str}
    """
    logging.info(f"Iniciando re-análisis: {repository_name}/{path_file}/{name_file} con foco: {focus}")

    # Normaliza la ruta quitando el '/' inicial si existe
    path_file = path_file[1:] if path_file.startswith('/') else path_file

    # Busca si el archivo existe en el JSON del repositorio
    if buscar_archivo(repository_name, path_file, name_file):

        # Lista para almacenar archivos subidos y borrarlos después
        uploaded_files = []

        # Ruta base al repositorio
        repo_path = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
        # Ruta para guardar/leer archivos en el path relativo
        file_base_path_save = os.path.join(repo_path, path_file)


        # Ruta al archivo de análisis (MD)
        file_analisis = os.path.join(file_base_path_save, f"ANALISIS_{name_file}.md")
        # Ruta al archivo de código original
        file_code = os.path.join(file_base_path_save, name_file)

        # Validación de existencia de archivos antes de subir
        if not os.path.exists(file_analisis):
            logging.error(f"Archivo de análisis no encontrado: {file_analisis}")
            return {"status": False, "message": f"Archivo de análisis no encontrado: {file_analisis}", "name": repository_name}
        if not os.path.exists(file_code):
            logging.error(f"Archivo de código no encontrado: {file_code}")
            return {"status": False, "message": f"Archivo de código no encontrado: {file_code}", "name": repository_name}

        # Sube el archivo de análisis normalizado
        uploaded_file_analisis = upload_normalized(file_analisis, "text/plain")
        # Sube el archivo de código normalizado
        uploaded_file_code = upload_normalized(file_code, "text/plain")

        # Agrega a la lista de subidos
        uploaded_files.append(uploaded_file_analisis)
        uploaded_files.append(uploaded_file_code)

        # Prompt para la generación de contenido con foco en el análisis complementario
        prompt = f"""
            **ROL:** Eres un arquitecto de software senior especializado en análisis de código legacy y documentación de interfaces de sistemas complejos. Tu objetivo es crear un mapa detallado de contratos de API, dependencias y patrones de diseño.

            **TAREA:** Complementa {focus} de la información de analisis

            Contenido del archivo de analisis:
            ANALISIS_{name_file}.md

            ---

            **IMPORTANTE:**
                - No alteres los puntos que no sea necesario modificar de la información de análisis

            ---

            **El código que se debe de analizar es {path_file}{name_file} con base en la tarea solicitada**
        """
        try:
            try:
                # Genera contenido usando el modelo con el prompt y archivos subidos
                resp = model.generate_content(
                        [prompt, *uploaded_files],
                        generation_config=genai.types.GenerationConfig(
                            temperature=0.3  # Temperatura baja para respuestas más consistentes
                        )
                    )
                logging.info(f"Análisis generado para {name_file}")
            except Exception as e:
                logging.error(f"Error en generación AI: {e}\n{traceback.format_exc()}")
                return {"status": False, "message": f"Error en generación: {e}", "name": repository_name}


            # Sobrescribe el archivo de análisis con la respuesta generada
            with open(file_analisis, 'w', encoding='utf-8') as f:
                f.write(resp.text)

        finally:
            # Limpieza: borra los archivos subidos de la API
            for uploaded in uploaded_files:
                try:
                    genai.delete_file(uploaded.name)
                    logging.debug(f"Upload borrado: {uploaded.name}")
                except Exception as e:
                    logging.warning(f"Error borrando upload: {e}")
    else:
        # Retorno si el archivo no se encuentra
        return {"status": False, "message": f"No se encuentra el archivo {path_file}{name_file} en el repositorio {repository_name}", "name": repository_name}

    # Retorno exitoso
    return {"status": True, "message": f"Se ha realizado el reanalisis del archivo {path_file}{name_file}", "name": repository_name}



def buscar_archivo(repository_name: str, path_buscar: str, name_buscar: str) -> bool:
    """Busca un archivo en el JSON por path y name.

    Args:
        repository_name: Nombre del repositorio.
        path_buscar: Path a buscar.
        name_buscar: Name a buscar.

    Returns:
        bool: True si existe, False si no.
    """
    try:
        # Ruta al repositorio
        path_repositorio = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
        # Ruta al JSON de reportes
        path_reportes_json = os.path.join(path_repositorio, REPORTE_JSON)

        # Verifica si existe el JSON
        if not Path(path_reportes_json).exists():
            logging.error(f"JSON no encontrado: {path_reportes_json}")
            return False

        # Carga el JSON
        with open(path_reportes_json, 'r', encoding='utf-8') as file:
            datos = json.load(file)

        # Busca coincidencia en path y name
        for item in datos:
            if item.get('path') == path_buscar and item.get('name') == name_buscar:
                return True

        return False

    except FileNotFoundError:
        logging.error(f"Error: No se encontró el archivo {path_reportes_json}")
        return False
    except json.JSONDecodeError:
        logging.error(f"Error: El archivo {path_reportes_json} no es un JSON válido")
        return False


def upload_normalized(path: str, mime_type: str = "text/plain"):
    """Normaliza encoding y sube archivo en UTF-8 limpio (compatible con JS legacy).

    Lee el archivo en binario, detecta encoding, decodifica y sube una versión temporal en UTF-8.

    Args:
        path (str): Ruta al archivo a subir.
        mime_type (str): Tipo MIME del archivo. Por defecto "text/plain".

    Returns:
        Objeto de archivo subido de la API de Google Generative AI.
    """

    # Lee el contenido binario del archivo
    with open(path, 'rb') as f:
        raw = f.read()
    # Detecta el encoding probable
    detected = chardet.detect(raw)


    # Intenta decodificar con encodings comunes
    for enc in [detected['encoding'], 'utf-8', 'windows-1252', 'iso-8859-1', 'latin1']:
        try:
            content = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        # Fallback: decodifica con replacements si falla todo
        content = raw.decode('utf-8', errors='replace')


    # Crea un archivo temporal con el contenido en UTF-8
    with tempfile.NamedTemporaryFile(mode='w', suffix=Path(path).suffix, delete=False, encoding='utf-8') as temp:

        temp.write(content)
        temp_path = temp.name


    # Sube el archivo temporal a la API
    uploaded = genai.upload_file(path=temp_path, mime_type=mime_type)
    # Borra el temporal local
    os.unlink(temp_path)
    return uploaded
