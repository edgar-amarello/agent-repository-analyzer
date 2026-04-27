# =====================================================
# HERRAMIENTA: tool_upload_to_gcs
# =====================================================
# Sube los archivos de análisis de un repositorio a Google Cloud Storage.
# Incluye: ANALISIS_*, CODE_*, DOCUMENTACION_COMPLETA/, CASOS_DE_USO/
# Excluye: archivos de código fuente originales del repositorio.
# Autenticación: usa las credenciales locales del usuario (gcloud auth).
# =====================================================

import os
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List

from dotenv import load_dotenv

try:
    from google.cloud import storage
    GCS_AVAILABLE = True
except ImportError:
    GCS_AVAILABLE = False
    logging.warning("google-cloud-storage no disponible. Instale: pip install google-cloud-storage")

# Configuracion basica de logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

try:
    script_path = os.path.abspath(__file__)
    script_dir = os.path.dirname(script_path)
    PROJECT_ROOT = os.path.dirname(script_dir)
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")

    load_dotenv()

    # Bucket de GCS desde .env o valor por defecto
    GCS_BUCKET_NAME = os.getenv("GCS_BUCKET_NAME", "")

except NameError:
    PROJECT_ROOT = os.getcwd()
    REPOSITORIOS_BASE_DIR = os.path.join(PROJECT_ROOT, "repositories")
    GCS_BUCKET_NAME = ""

# Extensiones de código fuente a EXCLUIR (no subir código original)
CODE_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.c', '.cpp', '.h', '.hpp',
    '.cs', '.go', '.rs', '.rb', '.php', '.swift', '.kt', '.scala', '.m', '.mm',
    '.vue', '.svelte', '.qml', '.sql', '.sh', '.bash', '.ps1', '.bat', '.cmd'
}

# Archivos/patrones a INCLUIR
INCLUDE_PATTERNS = [
    'ANALISIS_',      # Archivos de análisis
    'CODE_',          # Archivos CODE_*.md
    'DOCUMENTACION_', # Documentación consolidada
    'CASOS_DE_USO',   # Directorio de casos de uso
    'INDICE_',        # Índices
    'allFilesReport.json',  # Reporte de archivos
    'categorias.json'       # Categorías
]

# Directorios a INCLUIR completos
INCLUDE_DIRS = [
    'DOCUMENTACION_COMPLETA',
    'CASOS_DE_USO'
]


def should_include_file(file_path: str, file_name: str) -> bool:
    """
    Determina si un archivo debe ser incluido en la subida a GCS.

    Args:
        file_path: Ruta completa del archivo.
        file_name: Nombre del archivo.

    Returns:
        bool: True si debe incluirse, False si debe excluirse.
    """
    # Verificar si está en un directorio que debe incluirse completo
    for include_dir in INCLUDE_DIRS:
        if include_dir in file_path:
            # Dentro de CASOS_DE_USO o DOCUMENTACION_COMPLETA, incluir todo
            return True

    # Verificar si el nombre coincide con patrones a incluir
    for pattern in INCLUDE_PATTERNS:
        if file_name.startswith(pattern) or pattern in file_name:
            return True

    # Verificar extensión - excluir código fuente
    _, ext = os.path.splitext(file_name)
    if ext.lower() in CODE_EXTENSIONS:
        return False

    # Por defecto, excluir archivos que no coincidan
    return False


def get_files_to_upload(repo_path: str) -> List[Dict[str, str]]:
    """
    Obtiene la lista de archivos a subir desde un repositorio.

    Args:
        repo_path: Ruta al repositorio.

    Returns:
        List[Dict]: Lista de diccionarios con 'local_path' y 'relative_path'.
    """
    files_to_upload = []

    for root, dirs, files in os.walk(repo_path):
        # Excluir directorios ocultos y de control de versiones
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['node_modules', '__pycache__', 'venv']]

        for file_name in files:
            # Excluir archivos ocultos
            if file_name.startswith('.'):
                continue

            full_path = os.path.join(root, file_name)

            if should_include_file(full_path, file_name):
                relative_path = os.path.relpath(full_path, repo_path)
                files_to_upload.append({
                    'local_path': full_path,
                    'relative_path': relative_path.replace('\\', '/')  # Normalizar para GCS
                })

    return files_to_upload


def tool_upload_to_gcs(repository_name: str, bucket_name: str = None) -> Dict[str, Any]:
    """
    Sube los archivos de análisis de un repositorio a Google Cloud Storage.

    Sube los siguientes tipos de archivos:
    - ANALISIS_*.md: Análisis individuales por archivo
    - CODE_*.md: Código fuente en formato markdown
    - DOCUMENTACION_COMPLETA/: Documentación consolidada por directorio
    - CASOS_DE_USO/: Casos de uso generados (MD + PDF + imágenes)
    - allFilesReport.json: Reporte de archivos del repositorio

    NO sube:
    - Código fuente original del repositorio (.py, .js, .cpp, etc.)

    La autenticación usa las credenciales locales del usuario (gcloud auth login).

    Args:
        repository_name (str): Nombre del repositorio a subir.
        bucket_name (str, optional): Nombre del bucket de GCS.
                                     Si no se proporciona, usa GCS_BUCKET_NAME del .env.

    Returns:
        Dict[str, Any]: {
            status: bool,
            message: str,
            name: str,
            bucket: str,
            folder: str,
            files_uploaded: int,
            console_url: str
        }
    """
    logging.info(f"Iniciando subida a GCS para repositorio: {repository_name}")

    # Validaciones
    if not GCS_AVAILABLE:
        return {
            "status": False,
            "message": "google-cloud-storage no está instalado. Ejecute: pip install google-cloud-storage",
            "name": repository_name,
            "bucket": "",
            "folder": "",
            "files_uploaded": 0,
            "console_url": ""
        }

    if not repository_name or not isinstance(repository_name, str):
        return {
            "status": False,
            "message": "repository_name inválido",
            "name": repository_name,
            "bucket": "",
            "folder": "",
            "files_uploaded": 0,
            "console_url": ""
        }

    # Determinar bucket a usar
    target_bucket = bucket_name or GCS_BUCKET_NAME
    if not target_bucket:
        return {
            "status": False,
            "message": "No se especificó bucket. Proporcione bucket_name o configure GCS_BUCKET_NAME en .env",
            "name": repository_name,
            "bucket": "",
            "folder": "",
            "files_uploaded": 0,
            "console_url": ""
        }

    # Verificar que existe el repositorio
    repo_path = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
    if not os.path.isdir(repo_path):
        return {
            "status": False,
            "message": f"Repositorio no encontrado: {repo_path}",
            "name": repository_name,
            "bucket": target_bucket,
            "folder": "",
            "files_uploaded": 0,
            "console_url": ""
        }

    try:
        # Obtener archivos a subir
        files_to_upload = get_files_to_upload(repo_path)

        if not files_to_upload:
            return {
                "status": False,
                "message": "No se encontraron archivos de análisis para subir. Asegúrese de haber ejecutado el análisis primero.",
                "name": repository_name,
                "bucket": target_bucket,
                "folder": "",
                "files_uploaded": 0,
                "console_url": ""
            }

        logging.info(f"Archivos a subir: {len(files_to_upload)}")

        # Crear cliente de GCS (usa credenciales locales automáticamente)
        storage_client = storage.Client()
        bucket = storage_client.bucket(target_bucket)

        # Generar prefijo con formato YYMMDD_HHMM_nombre_repositorio
        date_prefix = datetime.now().strftime('%y%m%d_%H%M%S')
        destination_prefix = f"{date_prefix}_{repository_name}"

        # Subir archivos
        files_uploaded = 0
        for file_info in files_to_upload:
            local_path = file_info['local_path']
            relative_path = file_info['relative_path']

            destination_blob_name = f"{destination_prefix}/{relative_path}"
            blob = bucket.blob(destination_blob_name)

            try:
                blob.upload_from_filename(local_path)
                files_uploaded += 1
                logging.debug(f"Subido: {relative_path}")
            except Exception as e:
                logging.warning(f"Error subiendo {relative_path}: {e}")

        # Construir URL de la consola de GCS
        console_url = f"https://console.cloud.google.com/storage/browser/{target_bucket}/{destination_prefix}"

        logging.info(f"Subida completada: {files_uploaded} archivos")
        logging.info(f"URL: {console_url}")

        return {
            "status": True,
            "message": f"Subida completada exitosamente. {files_uploaded} archivos subidos a GCS.",
            "name": repository_name,
            "bucket": target_bucket,
            "folder": destination_prefix,
            "files_uploaded": files_uploaded,
            "console_url": console_url
        }

    except Exception as e:
        logging.error(f"Error en subida a GCS: {e}")
        return {
            "status": False,
            "message": f"Error al subir a GCS: {str(e)}. Verifique que está autenticado con 'gcloud auth login'.",
            "name": repository_name,
            "bucket": target_bucket,
            "folder": "",
            "files_uploaded": 0,
            "console_url": ""
        }
