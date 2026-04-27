import traceback  # Para capturar y formatear trazas de errores
import json      # Para manejar archivos JSON (carga y escritura)
import os        # Para operaciones con el sistema de archivos (rutas, directorios)
import tempfile  # Para crear archivos temporales de manera segura
import chardet   # Para detectar el encoding de archivos
import logging   # Para registrar logs de eventos y errores

from pathlib                    import Path         # Para manejar rutas de archivos de forma moderna
from dotenv                     import load_dotenv  # Para cargar variables de entorno desde .env
from tenacity                   import retry, wait_exponential, stop_after_attempt  # Para reintentos automáticos en funciones
from typing                     import Dict, Any  # Para anotaciones de tipos en funciones

import google.generativeai as genai  # Biblioteca principal para interactuar con Google Generative AI


try:
    # Configuración básica de logging: nivel INFO, formato con timestamp, nivel y mensaje
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

    # Obtiene la ruta absoluta del script actual
    script_path = os.path.abspath(__file__)

    # Directorio del script
    script_dir = os.path.dirname(script_path)

    # Raíz del proyecto (un nivel arriba del script)
    PROJECT_ROOT = os.path.dirname(script_dir)

    # Directorio base para repositorios
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")

    # Ruta base para prompts de análisis
    PROMPTS_ANALISIS_PATH   = os.path.join(PROJECT_ROOT, "prompts")
    # Ruta específica para prompts de análisis de extensiones
    PROMPTS_PATH            = os.path.join(PROMPTS_ANALISIS_PATH, "extension-analysis")

    # Carga las variables de entorno desde .env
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
    # Nombre del archivo JSON de reporte
    NOMBRE_REPORTE_JSON = "allFilesReport.json"

except NameError:
    # Manejo de excepción si hay error en la definición de variables (fallback a directorio actual)
    PROJECT_ROOT = os.getcwd()
    # Fallback para directorio de repositorios
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")
    # Fallback para ruta de prompts de análisis
    PROMPTS_ANALISIS_PATH   = os.path.join(PROJECT_ROOT, "prompts")
    # Fallback para ruta específica de prompts
    PROMPTS_PATH            = os.path.join(PROMPTS_ANALISIS_PATH, "extension-analysis")


def tool_analyze_by_file(repository_name: str) -> Dict[str, Any]:
    """
    Lee el archivo JSON de un repositorio e itera sobre sus elementos.
    Procesa cada archivo no analizado: carga prompt, sube archivo, genera contenido con AI,
    guarda resultados y actualiza el JSON de reporte.

    Args:
        repository_name (str): Nombre del repositorio a analizar.

    Returns:
        Dict[str, Any]: {status: bool, message: str, name: str}
    """
    logging.info(f"Iniciando análisis del repositorio: {repository_name}")

    # Log de inicio de procesamiento para el repositorio
    logging.debug(f"--- Iniciando procesamiento para: {repository_name} ---")

    # Validación básica del nombre del repositorio
    if not repository_name or not isinstance(repository_name, str):
        logging.error("repository_name inválido")
        return {"status": False, "message": "repository_name inválido", "name": repository_name}

    # Ruta al repositorio específico
    repo_path       = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
    # Ruta al archivo JSON de reporte en el repositorio
    json_file_path  = os.path.join(repo_path, NOMBRE_REPORTE_JSON)


    # Verifica si existe el archivo JSON
    if not os.path.exists(json_file_path):
        logging.error(f"Error: No se encontró el archivo de reporte en: {json_file_path}")
        return {"status": False, "message": f"Error: No se encontró el archivo de reporte en: {json_file_path}", "name": repository_name}

    try:

        # Abre y carga el JSON con la lista de archivos
        with open(json_file_path, "r", encoding="utf-8") as f:
            lista_de_archivos = json.load(f)

        # Log con el número de archivos encontrados
        logging.debug(f"Archivo JSON cargado. {len(lista_de_archivos)} archivos encontrados.")
        logging.debug("--- Iniciando iteración ---")


        # Itera sobre cada archivo en la lista
        for archivo in lista_de_archivos:

            # Si ya está procesado, omite

            status          = archivo['status']


            # Extrae detalles del archivo del JSON
            file_name       = archivo['name']
            analytics_name  = archivo['name_analytics']
            extension       = archivo['extension']
            path            = archivo['path']

            if status:
                logging.debug(f"Archivo ya procesado, omitiendo: {file_name}")
                continue

            # Ruta al prompt específico para la extensión del archivo
            prompt_file_path = os.path.join(PROMPTS_PATH, f"README_{extension}.md")

            # Verifica si existe el archivo de prompt
            if not os.path.exists(prompt_file_path):
                logging.error(f"Prompt no encontrado para extensión {extension}: {prompt_file_path}")
                continue



            # Lee el prompt y lo prepende con el path del archivo
            with open(prompt_file_path, 'r', encoding='utf-8') as f_prompt:
                prompt = f_prompt.read()
                prompt = f"Archivo: {path}/{file_name}\n{prompt}"

            # Ruta al directorio del archivo (usando repo_path ya definido)
            file_base_path      = os.path.join(repo_path, path)
            # Ruta completa al archivo
            full_file_path      = os.path.join(file_base_path, file_name)

            # Log del nombre del archivo actual
            logging.debug(file_name)


            # Sube el archivo normalizado a la API
            uploaded_file = upload_normalized(full_file_path, "text/plain")


            # Genera contenido con reintentos usando el prompt y el archivo subido
            resp = generate_content_with_retry(prompt, uploaded_file)


            # Ruta para guardar el análisis
            file_base_path_save = os.path.join(repo_path, path)
            file_save           = os.path.join(file_base_path_save, analytics_name)

            # Ruta para guardar el código del archivo en MD
            file_code_md_path   = os.path.join(file_base_path, f"CODE_{file_name}.md")
            # Lee el contenido del archivo original
            file_code_md        = leer_contenido_archivo(full_file_path)

            # Maneja archivos binarios: omite y marca como procesado
            if file_code_md == "Contenido Binario":
                logging.warning(f"Archivo binario omitido: {file_name}")
                archivo['status'] = True  # Marca como procesado
                continue

            # Escribe el contenido en formato MD con código fenced
            with open(file_code_md_path, 'w', encoding='utf-8') as f:
                f.write(f"{path}/{file_name}\n```{extension}\n{file_code_md}\n```")


            # Guarda la respuesta generada por la AI
            with open(file_save, 'w', encoding='utf-8') as f:
                f.write(resp.text)

            try:
                # Borra el archivo subido de la API para limpiar
                genai.delete_file(uploaded_file.name)
                logging.debug(f"Archivo subido borrado: {uploaded_file.name}")
            except Exception as e:
                logging.warning(f"Error al borrar upload: {e}")

            # Marca el archivo como procesado en el JSON
            archivo['status']   = True

            try:
                # Actualiza el JSON con el nuevo estado
                with open(json_file_path, 'w', encoding='utf-8') as f:
                    json.dump(lista_de_archivos, f, indent=2, ensure_ascii=False)

                logging.info("JSON actualizado exitosamente al final del procesamiento.")

            except IOError as e:
                logging.error(f"Error al escribir JSON: {e}")
                return {"status": False, "message": f"Error al escribir JSON: {e}", "name": repository_name}

    # Manejo de errores específicos
    except json.JSONDecodeError as e:
        logging.error(f"Error al parsear JSON: {e}\n{traceback.format_exc()}")
        return {"status": False, "message": f"Error al parsear JSON: {e}", "name": repository_name}
    except FileNotFoundError as e:
        logging.error(f"Archivo no encontrado: {e}\n{traceback.format_exc()}")
        return {"status": False, "message": f"Archivo no encontrado: {e}", "name": repository_name}
    except Exception as e:
        logging.error(f"Error inesperado: {e}\n{traceback.format_exc()}")
        return {"status": False, "message": f"Error inesperado: {e}", "name": repository_name}

    # Retorno exitoso si todo procesado
    return {"status": True, "message": "El análisis de los archivos se ha realizado", "name": repository_name}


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




def leer_contenido_archivo(path: str) -> str:
    """Lee y normaliza contenido de archivo; maneja binarios con mensaje especial.

    Intenta decodificar con encodings comunes; retorna "Contenido Binario" si es binario.

    Args:
        path (str): Ruta al archivo a leer.

    Returns:
        str: Contenido del archivo o "Contenido Binario" si no se puede decodificar.

    Raises:
        IOError: Si ocurre un error al leer el archivo.
    """
    try:

        # Lee en binario
        with open(path, 'rb') as f:
            raw = f.read()


        # Detecta encoding
        detected = chardet.detect(raw)
        for enc in [detected['encoding'], 'utf-8', 'windows-1252', 'iso-8859-1', 'latin1']:
            try:
                content = raw.decode(enc)
                return content
            except UnicodeDecodeError:
                continue


        # Si no se puede decodificar como texto, asume binario
        return "Contenido Binario"

    except Exception as e:

        raise IOError(f"Error al leer el archivo {path}: {str(e)}")


# Decorador para reintentos: espera exponencial, min 4s, max 10s, 3 intentos
@retry(wait=wait_exponential(multiplier=1, min=4, max=10), stop=stop_after_attempt(3))
def generate_content_with_retry(prompt, uploaded_file):
    """Genera contenido usando el modelo con reintentos automáticos.

    Args:
        prompt: Prompt para el modelo.
        uploaded_file: Archivo subido a la API.

    Returns:
        Respuesta del modelo generativo.
    """
    # Genera contenido usando el modelo, con prompt y archivo subido
    return model.generate_content(
                [prompt, uploaded_file],
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3  # Temperatura baja para respuestas más consistentes
                )
            )
