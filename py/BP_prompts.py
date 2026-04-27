# =====================================================
# SCRIPT: prompt_repo_scanner
# =====================================================
# FUNCIÓN: Carga el PROMPT maestro para el agente ADK.
# FLUJO:
# 1. Detecta paths automágicos (PROJECT_ROOT/prompts/PROMPT_AI.md).
# 2. Lee archivo MD completo → string (instrucciones AI).
# 3. Retorna contenido o None (error loggeado).
#
# USO: root_agent.instruction = prompt_repo_scanner() → "Eres experto legacy...".
# ERROR: Logs stderr + None (agente maneja graceful).
# =====================================================

import os       # Paths absolutos, exists, join
import logging  # logging simple (debug/info)

from typing import Optional  # Para type hints
from dotenv import load_dotenv  # Carga .env (opcional aquí, pero consistente)

# =====================================================
# CONFIGURACIÓN GLOBAL DE RUTAS (automática)
# =====================================================
try:
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    # --- Detecta paths desde __file__ (scripts .py) ---
    script_path     = os.path.abspath(__file__)  # Ruta absoluta script (ej: /proyecto/py/tu_script.py)
    script_dir      = os.path.dirname(script_path)  # Dir script (ej: /proyecto/py)
    PROJECT_ROOT    = os.path.dirname(script_dir)  # Root proyecto (ej: /proyecto)
    INPUT_DIR       = os.path.join(PROJECT_ROOT, "prompts")  # Dir prompts (./prompts/PROMPT_AI.md)
    dotenv_path     = os.path.join(PROJECT_ROOT, '.env')  # .env local

    load_dotenv(dotenv_path=dotenv_path)  # Carga .env (API keys, etc. – consistente)

except NameError:
    # --- Fallback Jupyter/REPL (__file__ no definido) ---
    PROJECT_ROOT = os.getcwd()  # Usa CWD actual
    INPUT_DIR = os.path.join(PROJECT_ROOT, "prompts")  # Dir prompts


def prompt_agent(prompt_file: str) -> Optional[str]:
    """Lee todo el contenido de un archivo de prompt y lo devuelve como string.

    Args:
        prompt_file (str): Nombre del archivo de prompt a leer.

    Returns:
        Optional[str]: Contenido del archivo o None si hay error.
    """
    # Validación del parámetro
    if not prompt_file or not isinstance(prompt_file, str):
        logging.error("prompt_file inválido")
        return None

    # 1. **CONSTRUYE RUTA PROMPT** (fija: ./prompts/PROMPT_AI.md)
    ruta_archivo = os.path.join(INPUT_DIR, prompt_file)  # Path completo

    logging.debug(f"--- Intentando leer el archivo completo: {ruta_archivo} ---")

    try:
        # 2. **LEE ARCHIVO COMPLETO** (UTF-8 seguro)
        with open(ruta_archivo, "r", encoding="utf-8") as archivo:  # with: auto-cierre
            contenido = archivo.read()  # → String TODO el MD (instrucciones agente)
            return contenido  # → "Eres agente legacy scanner...\n1. Clona...\n2. Report...\n3. Analiza..."

    except FileNotFoundError:
        # 3. **ERROR ESPECÍFICO**: Archivo no existe
        logging.error(f"Error: El archivo '{ruta_archivo}' no fue encontrado.")
        return None  # Agente maneja: "Prompt faltante → usa default"

    except Exception as e:
        # 4. **CATCH-ALL**: Encoding, permisos, etc.
        logging.error(f"Error inesperado al leer el archivo: {e}")
        return None  # Graceful fail

# =====================================================
# ¡USO: instruction = prompt_repo_scanner() → Agente listo!
# =====================================================
