# =====================================================
# SCRIPT: tool_extract_zip
# =====================================================
# FUNCIÓN: Extrae un archivo ZIP local al directorio ./repositories/
#          para que el resto del pipeline de análisis pueda procesarlo
#          como si hubiera sido clonado desde Git.
#
# CASO DE USO: Repositorios privados de GitLab entregados como ZIP
#              (sin URL pública ni token de acceso disponible).
#
# FLUJO:
#  1. Valida que el archivo ZIP existe y es legible.
#  2. Determina el nombre del repositorio (parámetro o nombre del ZIP).
#  3. Verifica si ya fue extraído (skip si existe).
#  4. Extrae al directorio ./repositories/<repository_name>/
#  5. Si el ZIP tiene un subdirectorio raíz único, lo "aplana"
#     para que la estructura quede en ./repositories/<repository_name>/
#     directamente (compatible con tool_report_all_files).
#  6. Retorna dict {status, repository, message}.
#
# USO: Agente ADK llama → "Extrae /ruta/anabot-agents.zip como anabot-agents"
# ERROR: Logs claros, no crashes.
# =====================================================

import os
import shutil
import zipfile
import logging

try:
    script_path  = os.path.abspath(__file__)
    script_dir   = os.path.dirname(script_path)
    PROJECT_ROOT = os.path.dirname(script_dir)
    OUTPUT_DIR   = os.path.join(PROJECT_ROOT, "repositories")
except NameError:
    PROJECT_ROOT = os.getcwd()
    OUTPUT_DIR   = os.path.join(PROJECT_ROOT, "repositories")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')


def _find_zip_in_repositories(filename: str) -> str | None:
    """
    Busca un archivo ZIP por nombre de forma recursiva dentro del
    directorio repositories/ (incluyendo subcarpetas como ana-seguros-anabot/).
    Retorna la ruta absoluta si lo encuentra, o None si no existe.
    """
    if not filename.endswith(".zip"):
        filename = filename + ".zip"
    for root, _dirs, files in os.walk(OUTPUT_DIR):
        if filename in files:
            return os.path.join(root, filename)
    return None


def tool_extract_zip(zip_path: str, repository_name: str = "") -> dict:
    """
    Extrae un archivo ZIP local al directorio ./repositories/<repository_name>/
    para que el pipeline de análisis pueda procesarlo.

    Args:
        zip_path (str): Ruta al archivo .zip. Se intenta buscar en PROJECT_ROOT
                        o en repositories/ si no se encuentra.
        repository_name (str): Nombre que tendrá el repositorio extraído.
                               Si se omite, se usa el nombre del archivo ZIP sin extensión.

    Returns:
        dict: {status: bool, repository: str, message: str}
    """

    # 1. VALIDAR ARCHIVO ZIP
    if not zip_path:
        return {"status": False, "repository": "", "message": "zip_path no puede estar vacío."}

    zip_path = os.path.expanduser(zip_path)
    target_zip = None

    if os.path.isabs(zip_path) and os.path.exists(zip_path):
        # a) Ruta absoluta directa
        target_zip = zip_path
    elif os.path.exists(os.path.join(PROJECT_ROOT, zip_path)):
        # b) Ruta relativa desde PROJECT_ROOT
        target_zip = os.path.join(PROJECT_ROOT, zip_path)
    else:
        # c) Solo nombre de archivo → búsqueda recursiva en repositories/
        found = _find_zip_in_repositories(os.path.basename(zip_path))
        if found:
            target_zip = found
            logging.info(f"ZIP encontrado por búsqueda recursiva: {target_zip}")

    if not target_zip or not zipfile.is_zipfile(target_zip):
        return {
            "status": False,
            "repository": zip_path,
            "message": (
                f"No se encontró '{os.path.basename(zip_path)}' en ninguna ruta conocida. "
                f"Verifica el nombre del archivo e inténtalo de nuevo."
            )
        }

    # 2. DETERMINAR NOMBRE DEL REPOSITORIO
    if not repository_name:
        repository_name = os.path.splitext(os.path.basename(target_zip))[0]

    dest_path = os.path.join(OUTPUT_DIR, repository_name)

    # 3. SKIP SI YA EXTRAÍDO
    if os.path.exists(dest_path):
        logging.info(f"Repositorio '{repository_name}' ya existe en '{dest_path}'. Saltando extracción.")
        return {
            "status": True,
            "repository": repository_name,
            "message": f"El repositorio ya estaba extraído en: {dest_path}"
        }

    # 4. CREAR DIRECTORIO DE SALIDA
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 5. EXTRAER ZIP A DIRECTORIO TEMPORAL
    temp_dir = dest_path + "__tmp__"
    try:
        with zipfile.ZipFile(target_zip, 'r') as zf:
            zf.extractall(temp_dir)
            logging.info(f"ZIP extraído a temporal: {temp_dir}")
    except Exception as e:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)
        return {"status": False, "repository": repository_name, "message": f"Error al extraer el ZIP: {e}"}

    # 6. APLANAR SI HAY UN ÚNICO SUBDIRECTORIO RAÍZ
    try:
        children = os.listdir(temp_dir)
        if len(children) == 1 and os.path.isdir(os.path.join(temp_dir, children[0])):
            inner = os.path.join(temp_dir, children[0])
            shutil.move(inner, dest_path)
            shutil.rmtree(temp_dir, ignore_errors=True)
            logging.info(f"Directorio raíz único aplanado: '{children[0]}' → '{dest_path}'")
        else:
            shutil.move(temp_dir, dest_path)
            logging.info(f"ZIP extraído directamente a: {dest_path}")
    except Exception as e:
        shutil.rmtree(temp_dir, ignore_errors=True)
        return {"status": False, "repository": repository_name, "message": f"Error al mover archivos extraídos: {e}"}

    total_files = sum(len(files) for _, _, files in os.walk(dest_path))
    logging.info(f"Repositorio '{repository_name}' listo: {total_files} archivos en '{dest_path}'")

    return {
        "status": True,
        "repository": repository_name,
        "message": f"ZIP extraído exitosamente. {total_files} archivos disponibles en: {dest_path}"
    }


# =====================================================
# USO: tool_extract_zip("/ruta/anabot-agents.zip", "anabot-agents") → Repo listo!
# =====================================================
