import os
import json
import time
import tempfile
import chardet
import logging

from dotenv import load_dotenv
from pathlib import Path
from typing import List, Tuple

import google.generativeai as genai

# =====================================================
# CONFIGURACIÓN INICIAL
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

try:
    script_path = os.path.abspath(__file__)
    script_dir = os.path.dirname(script_path)
    PROJECT_ROOT = os.path.dirname(script_dir)
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")
    PROMPTS_PATH = os.path.join(PROJECT_ROOT, "prompts")
    dotenv_path = os.path.join(PROJECT_ROOT, '.env')

    load_dotenv(dotenv_path=dotenv_path)

    API_KEY = os.getenv("GOOGLE_API_KEY")
    MODEL_LLM = os.getenv("MODEL_LLM")

    # Validación de variables de entorno críticas
    if not API_KEY:
        logger.warning("GOOGLE_API_KEY no configurado en .env")
    if not MODEL_LLM:
        logger.warning("MODEL_LLM no configurado en .env")

    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel(MODEL_LLM)

    PROMPT_CONCENTRADO = "README_CONCENTRADO.md"
    REPORTE_JSON = "allFilesReport.json"
    CATEGORIAS_JSON = "categorias.json"

except NameError:
    PROJECT_ROOT = os.getcwd()
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")
    PROMPTS_PATH = os.path.join(PROJECT_ROOT, "prompts")
    PROMPT_CONCENTRADO = "README_CONCENTRADO.md"
    REPORTE_JSON = "allFilesReport.json"
    CATEGORIAS_JSON = "categorias.json"


# =====================================================
# FUNCIONES AUXILIARES
# =====================================================

def upload_normalized(path: str, mime_type: str = "text/plain"):
    """Normaliza encoding y sube archivo a Gemini.

    Args:
        path (str): Ruta al archivo a subir.
        mime_type (str): Tipo MIME del archivo. Por defecto "text/plain".

    Returns:
        Objeto de archivo subido de la API de Gemini.
    """

    with open(path, 'rb') as f:
        raw = f.read()
    detected = chardet.detect(raw)

    for enc in [detected['encoding'], 'utf-8', 'windows-1252', 'iso-8859-1', 'latin1']:
        if enc is None:
            continue
        try:
            content = raw.decode(enc)
            break
        except (UnicodeDecodeError, LookupError):
            continue
    else:
        content = raw.decode('utf-8', errors='replace')

    with tempfile.NamedTemporaryFile(
        mode='w',
        suffix=Path(path).suffix,
        delete=False,
        encoding='utf-8'
    ) as temp:
        temp.write(content)
        temp_path = temp.name

    uploaded = genai.upload_file(path=temp_path, mime_type=mime_type)
    os.unlink(temp_path)
    return uploaded


def upload_and_wait(path: str, mime_type: str = "text/plain", timeout: int = 120):
    """Sube archivo y espera hasta que esté ACTIVE.

    Esto es crítico para que Gemini pueda leer el contenido.

    Args:
        path (str): Ruta al archivo a subir.
        mime_type (str): Tipo MIME del archivo.
        timeout (int): Tiempo máximo de espera en segundos.

    Returns:
        Objeto de archivo en estado ACTIVE.

    Raises:
        FileNotFoundError: Si el archivo no existe.
        TimeoutError: Si se excede el tiempo de espera.
        Exception: Si el archivo falla al procesarse o tiene estado inesperado.
    """

    if not os.path.exists(path):
        raise FileNotFoundError(f"Archivo no encontrado: {path}")

    file = upload_normalized(path, mime_type)
    logger.info(f"Subido: {file.name} | Estado: {file.state.name}")

    start_time = time.time()
    while file.state.name == "PROCESSING":
        elapsed = time.time() - start_time
        if elapsed > timeout:
            raise TimeoutError(f"Timeout ({timeout}s) esperando: {path}")

        time.sleep(3)
        file = genai.get_file(file.name)
        logger.debug(f"{elapsed:.0f}s - Estado: {file.state.name}")

    if file.state.name == "FAILED":
        raise Exception(f"Archivo falló al procesarse: {path}")

    if file.state.name != "ACTIVE":
        raise Exception(f"Estado inesperado: {file.state.name}")

    logger.info(f"ACTIVE: {file.name}")
    return file


def verify_files_active(uploaded_files: List) -> Tuple[List, bool]:
    """Verifica que todos los archivos estén en estado ACTIVE.

    Args:
        uploaded_files (List): Lista de archivos subidos a verificar.

    Returns:
        Tuple[List, bool]: (lista de archivos verificados, todos_activos)
    """
    verified = []
    all_active = True

    for uf in uploaded_files:
        try:
            current = genai.get_file(uf.name)
            if current.state.name == "ACTIVE":
                verified.append(current)
            else:
                logger.warning(f"{current.name}: {current.state.name}")
                all_active = False
        except Exception as e:
            logger.error(f"Error verificando {uf.name}: {e}")
            all_active = False

    return verified, all_active


def detect_hallucination(response_text: str) -> bool:
    """Detecta si el modelo alucinó (no recibió archivos).

    Args:
        response_text (str): Texto de respuesta del modelo.

    Returns:
        bool: True si se detecta alucinación, False en caso contrario.
    """

    señales = [
        "esperaré",
        "listo para recibir",
        "asumo que",
        "no se recibieron",
        "error_sin_archivos",
        "archivos de entrada",
        "cuando los proporciones",
        "adjuntos a este mensaje"
    ]

    texto_lower = response_text.lower()
    return any(señal in texto_lower for señal in señales)


def cleanup_uploaded_files(uploaded_files: List) -> None:
    """Limpia archivos subidos para evitar alcanzar quota.

    Args:
        uploaded_files (List): Lista de archivos subidos a eliminar.
    """

    for uf in uploaded_files:
        try:
            genai.delete_file(uf.name)
            logger.debug(f"Eliminado: {uf.name}")
        except Exception as e:
            logger.debug(f"No se pudo eliminar {uf.name}: {e}")


# =====================================================
# FUNCIÓN PRINCIPAL: ANÁLISIS CONCENTRADO POR DIRECTORIO
# =====================================================

def tool_concentrated_analysis(repository_name: str) -> dict:
    """Genera reportes consolidados por directorio.

    Agrupa todos los archivos ANALISIS_*.md de cada directorio y genera
    un reporte consolidado por directorio. La estructura de directorios
    se replica en DOCUMENTACION_COMPLETA.

    Args:
        repository_name (str): Nombre del repositorio a procesar.

    Returns:
        dict: {status: bool, message: str, name: str, directories_processed: int}
    """

    logger.info(f"{'='*60}")
    logger.info(f"Iniciando análisis concentrado por directorio: {repository_name}")
    logger.info(f"{'='*60}")

    # =====================================================
    # PASO 1: Cargar configuración y validar archivos
    # =====================================================
    try:
        path_repositorio = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
        path_reportes_json = os.path.join(path_repositorio, REPORTE_JSON)

        with open(path_reportes_json, 'r', encoding='utf-8') as f:
            lista_de_archivos_json = json.load(f)

        logger.info("Configuración cargada")
        logger.info(f"  - Archivos en reporte: {len(lista_de_archivos_json)}")

    except FileNotFoundError as e:
        return {
            "status": False,
            "message": f"Archivo no encontrado: {e}",
            "name": repository_name,
            "directories_processed": 0
        }
    except json.JSONDecodeError as e:
        return {
            "status": False,
            "message": f"Error al parsear JSON: {e}",
            "name": repository_name,
            "directories_processed": 0
        }
    except Exception as e:
        return {
            "status": False,
            "message": f"Error inesperado: {e}",
            "name": repository_name,
            "directories_processed": 0
        }

    # =====================================================
    # PASO 2: Crear directorio de salida
    # =====================================================
    path_documentacion_completa = os.path.join(path_repositorio, "DOCUMENTACION_COMPLETA")
    directorio = Path(path_documentacion_completa)
    directorio.mkdir(exist_ok=True)
    logger.info(f"Directorio salida: {path_documentacion_completa}")

    # =====================================================
    # PASO 3: Cargar prompt
    # =====================================================
    prompt_path = os.path.join(PROMPTS_PATH, PROMPT_CONCENTRADO)
    try:
        with open(prompt_path, 'r', encoding='utf-8') as f:
            prompt = f.read()
        logger.info(f"Prompt cargado: {len(prompt)} caracteres")
    except Exception as e:
        return {
            "status": False,
            "message": f"Error cargando prompt: {e}",
            "name": repository_name,
            "directories_processed": 0
        }

    # =====================================================
    # PASO 4: Agrupar archivos por directorio
    # =====================================================
    archivos_por_directorio = {}

    for archivo in lista_de_archivos_json:
        # Solo procesar archivos con status=True (ya analizados)
        if not archivo.get('status', False):
            continue

        # Usa cadena vacía para archivos en la raíz
        path = archivo.get('path', '') or ''
        if path not in archivos_por_directorio:
            archivos_por_directorio[path] = []
        archivos_por_directorio[path].append(archivo)

    logger.info(f"Archivos agrupados en {len(archivos_por_directorio)} directorios")

    if not archivos_por_directorio:
        return {
            "status": False,
            "message": "No se encontraron archivos analizados para procesar",
            "name": repository_name,
            "directories_processed": 0
        }

    # =====================================================
    # PASO 5: Procesar cada directorio
    # =====================================================
    directorios_procesados = 0
    directorios_fallidos = 0

    for dir_path, archivos in archivos_por_directorio.items():
        dir_display = dir_path if dir_path else "(raíz)"
        logger.info(f"\n{'─'*50}")
        logger.info(f"DIRECTORIO: {dir_display}")
        logger.info(f"  Archivos: {len(archivos)}")

        uploaded_files = []
        archivos_subidos = 0

        # -------------------------------------------------
        # 5.1: Buscar y subir archivos de análisis del directorio
        # -------------------------------------------------
        for archivo in archivos:
            name_analytics = archivo.get('name_analytics', '')
            file_path = archivo.get('path', '') or ''

            if not name_analytics:
                continue

            # Ruta al archivo de análisis MD
            if file_path:
                analytics_path = os.path.join(path_repositorio, file_path, name_analytics)
            else:
                analytics_path = os.path.join(path_repositorio, name_analytics)

            logger.info(f"  - {name_analytics}")

            try:
                # Usar upload_and_wait (espera ACTIVE)
                archivo_subido = upload_and_wait(analytics_path, "text/plain")
                uploaded_files.append(archivo_subido)
                archivos_subidos += 1
            except FileNotFoundError:
                logger.warning(f"    No existe: {analytics_path}")
            except TimeoutError as e:
                logger.error(f"    Timeout: {e}")
            except Exception as e:
                logger.error(f"    Error: {e}")

        # -------------------------------------------------
        # 5.2: Verificar si hay archivos para procesar
        # -------------------------------------------------
        logger.info(f"\n  Archivos subidos: {archivos_subidos} de {len(archivos)}")

        if not uploaded_files:
            logger.warning(f"Sin archivos para directorio '{dir_display}', saltando...")
            continue

        # -------------------------------------------------
        # 5.3: Verificar que TODOS estén ACTIVE
        # -------------------------------------------------
        logger.info("  Verificando estados...")
        verified_files, all_active = verify_files_active(uploaded_files)

        if not all_active:
            logger.warning("  Algunos archivos no están ACTIVE")
            cleanup_uploaded_files(uploaded_files)
            directorios_fallidos += 1
            continue

        if not verified_files:
            logger.warning("  No hay archivos verificados")
            cleanup_uploaded_files(uploaded_files)
            directorios_fallidos += 1
            continue

        # -------------------------------------------------
        # 5.4: Enviar al modelo (ARCHIVOS PRIMERO)
        # -------------------------------------------------
        logger.info("\n  Enviando a Gemini...")
        logger.info(f"    Archivos: {len(verified_files)}")

        try:
            respuesta_ia = model.generate_content(
                [*verified_files, prompt],  # Archivos primero, prompt al final
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1  # Más determinístico
                )
            )
        except Exception as e:
            logger.error(f"  Error en generate_content: {e}")
            cleanup_uploaded_files(uploaded_files)
            directorios_fallidos += 1
            continue

        # -------------------------------------------------
        # 5.5: Verificar respuesta
        # -------------------------------------------------
        if not respuesta_ia.text:
            logger.warning("  Respuesta vacía")
            if hasattr(respuesta_ia, 'prompt_feedback'):
                logger.warning(f"    Feedback: {respuesta_ia.prompt_feedback}")
            cleanup_uploaded_files(uploaded_files)
            directorios_fallidos += 1
            continue

        logger.info(f"  Respuesta: {len(respuesta_ia.text)} caracteres")

        # Detectar alucinación
        if detect_hallucination(respuesta_ia.text):
            logger.error("  ALUCINACIÓN DETECTADA")
            logger.error(f"  Primeros 300 chars: {respuesta_ia.text[:300]}")
            cleanup_uploaded_files(uploaded_files)
            directorios_fallidos += 1
            continue

        # -------------------------------------------------
        # 5.6: Crear subdirectorio y guardar reporte
        # -------------------------------------------------
        if dir_path:
            # Crear subdirectorio en DOCUMENTACION_COMPLETA
            subdir_path = os.path.join(path_documentacion_completa, dir_path)
            Path(subdir_path).mkdir(parents=True, exist_ok=True)

            # Nombre del archivo basado en el directorio
            dir_name_safe = dir_path.replace("/", "_").replace("\\", "_")
            filename = f"DOCUMENTACION_{dir_name_safe}.md"
            path_reporte = os.path.join(subdir_path, filename)
        else:
            # Raíz del repositorio
            filename = "DOCUMENTACION_RAIZ.md"
            path_reporte = os.path.join(path_documentacion_completa, filename)

        try:
            with open(path_reporte, 'w', encoding='utf-8') as f:
                f.write(respuesta_ia.text)
            logger.info(f"  Guardado: {path_reporte}")
            directorios_procesados += 1
        except Exception as e:
            logger.error(f"  Error guardando: {e}")
            directorios_fallidos += 1

        # -------------------------------------------------
        # 5.7: Limpiar archivos (anti-quota)
        # -------------------------------------------------
        cleanup_uploaded_files(uploaded_files)

    # =====================================================
    # PASO 6: Resumen final
    # =====================================================
    logger.info(f"\n{'='*60}")
    logger.info("RESUMEN FINAL")
    logger.info(f"  - Directorios procesados: {directorios_procesados}")
    logger.info(f"  - Directorios fallidos: {directorios_fallidos}")
    logger.info(f"{'='*60}")

    if directorios_procesados == 0:
        return {
            "status": False,
            "message": f"No se procesó ningún directorio. Fallidos: {directorios_fallidos}",
            "name": repository_name,
            "directories_processed": 0
        }

    return {
        "status": True,
        "message": f"Análisis concentrado completado. Directorios procesados: {directorios_procesados}, Fallidos: {directorios_fallidos}",
        "name": repository_name,
        "directories_processed": directorios_procesados
    }
