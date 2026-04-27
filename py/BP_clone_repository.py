# =====================================================
# SCRIPT: tool_clone_repository
# =====================================================
# FUNCIÓN: Clona repositorios GitHub privados/públicos usando GITHUB_TOKEN.
# FLUJO:
# 1. Valida token y URL (https://).
# 2. Inyecta token en URL (auth segura).
# 3. Verifica si ya clonado → skip.
# 4. git clone → ./repositorios/mi-repo.
# 5. Retorna dict {status, mensaje/repositorio}.
#
# USO: Agente ADK llama → "Clona https://github.com/legacy-repo".
# ERROR: Logs claros, no crashes.
# =====================================================

import os           # Manejo paths, dirs, .env, exists/makedirs
import subprocess   # Ejecuta 'git clone' (subprocess.run)
import logging      # logging simple (debug/info)

from urllib.parse   import urlparse, urlunparse # Parsea URL → inyecta token[](https://token@github.com)
from dotenv         import load_dotenv          # Carga .env → GITHUB_TOKEN

# =====================================================
# CONFIGURACIÓN GLOBAL DE RUTAS Y TOKEN
# =====================================================

try:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    # --- Configuración de rutas (automática desde __file__) ---
    script_path     = os.path.abspath(__file__)  # Ruta absoluta script (ej: /proyecto/py/clonar.py)
    script_dir      = os.path.dirname(script_path)  # Dir script (ej: /proyecto/py)
    PROJECT_ROOT    = os.path.dirname(script_dir)  # Root proyecto (ej: /proyecto)
    OUTPUT_DIR      = os.path.join(PROJECT_ROOT, "repositories")  # Destino clones (./repositorios/mi-repo)
    dotenv_path     = os.path.join(PROJECT_ROOT, '.env')  # .env local

    # --- Carga de .env (automática al importar) ---
    # Se cargan las variables de entorno en cuanto se importa el script
    load_dotenv(dotenv_path=dotenv_path)        # → GITHUB_TOKEN desde .env
    GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")    # Token GitHub (privados OK, rate-limits altos)

except NameError:
    # --- Fallback para Jupyter/REPL (__file__ no definido) ---
    PROJECT_ROOT = os.getcwd()  # Usa CWD actual
    OUTPUT_DIR = os.path.join(PROJECT_ROOT, "repositories")  # Corregido: usa OUTPUT_DIR consistente

# =====================================================
# FUNCIÓN PRINCIPAL: tool_clone_repository
# =====================================================
def tool_clone_repository(repo_url: str) -> dict:
    """
    Clona un repositorio de Git usando un token de autenticación.

    Args:
        repo_url (str): La URL (https) del repositorio a clonar.

    Returns:
        dict: {status: bool, message: str (opcional), repository: str}
    """

    # 1. **VALIDAR TOKEN** (early exit si no hay)
    if not GITHUB_TOKEN:
        return {"status": False, "message": "GITHUB_TOKEN no configurado en .env", "repository": repo_url}

    # 2. **VALIDAR URL** (solo https://, no vacío)
    if not repo_url or not repo_url.startswith("https://"):
        return {"status": False, "message": "Error: La URL proporcionada no es válida.", "repository": repo_url}

    logging.debug(f"Procesando URL: {repo_url}")

    # 3. **INYECTAR TOKEN EN URL** (auth privada/privada)
    try:
        parsed_url = urlparse(repo_url)  # Parsea: scheme= https, netloc= github.com, path= /user/repo.git

        # Construye netloc con token: token@github.com
        netloc_con_token = f"{GITHUB_TOKEN}@{parsed_url.netloc}"

        # Reconstruye URL completa: https://token@github.com/user/repo.git
        auth_url = urlunparse(
            (parsed_url.scheme, netloc_con_token, parsed_url.path,
            parsed_url.params, parsed_url.query, parsed_url.fragment)
        )

        # 4. **CALCULAR DESTINO** (nombre repo sin .git)
        repo_name = parsed_url.path.split('/')[-1].replace(".git", "")  # mi-repo
        dest_path = os.path.join(OUTPUT_DIR, repo_name)                 # ./repositorios/mi-repo

        # Crea dir base si no existe
        os.makedirs(OUTPUT_DIR, exist_ok=True)  # ./repositorios/

        # 5. **SKIP SI YA CLONADO** (evita re-clone)
        if os.path.exists(dest_path):
            return {"status": False, "message": "El repositorio ya ha sido clonado.", "repository": repo_url}

        # Log seguro: NO exponer token ni auth_url
        logging.debug(f"Clonando '{repo_name}' en '{dest_path}'...")

        # 6. **EJECUTAR GIT CLONE** (subprocess seguro)
        comando = ["git", "clone", auth_url, dest_path]  # git clone https://token@... mi-repo
        logging.debug(f"Ejecutando: git clone [URL_OCULTA] {dest_path}")  # Log seguro sin token
        resultado = subprocess.run(     # Ejecuta + captura output
            comando, capture_output=True, text=True, check=False    # check=False → no raise
        )

        # 7. **VERIFICAR ÉXITO**
        if resultado.returncode == 0:
            logging.info(f"Repositorio '{repo_name}' clonado exitosamente")
            return {"status": True, "repository": repo_url}
        else:
            logging.error(f"Error clonando '{repo_name}': código {resultado.returncode}")
            return {"status": False, "message": f"Ha ocurrido un error inesperado: {resultado.stderr}", "repository": repo_url}

    except Exception as e:
        logging.error(f"Excepción al clonar repositorio: {e}")
        return {"status": False, "message": f"Ha ocurrido un error inesperado: {e}", "repository": repo_url}

# =====================================================
# ¡USO: tool_clone_repository("https://github.com/user/repo") → Repo clonado!
# =====================================================
