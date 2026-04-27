
# =====================================================
# CONFIGURACIÓN PRINCIPAL DEL AGENTE DE ANÁLISIS DE REPOSITORIOS
# =====================================================
# Este script configura un agente inteligente basado en Google ADK (Agent Development Kit)
# para automatizar el análisis de repositorios de código legacy:
# 1. Clona repositorios Git.
# 2. Genera reportes JSON de archivos válidos (solo texto, filtra binarios).
# 3. Analiza cada archivo con LLM (Gemini/Claude) → genera reports MD.
# 4. Consolida todos los análisis individuales en un reporte ejecutivo unificado.#
#
# Flujo: Usuario dice "Analiza repo X" → Agente ejecuta tools secuencialmente.
# Nota: La herramienta tool_improve_by_file se utiliza específicamente para reanálisis de archivos individuales,
# permitiendo mejoras iterativas basadas en feedback o cambios, enfocándose en refactorización, bugs o optimizaciones.
# =====================================================
import os # Para acceder a variables de entorno (API keys, modelos)

# Importaciones del Google ADK (Agent Development Kit)
# Estas permiten crear agentes LLM con herramientas integradas.
from google.adk.agents          import LlmAgent
from google.adk.models.lite_llm import LiteLlm

# Importaciones locales: Módulos personalizados
from .py.BP_prompts            import prompt_agent

from .py.BP_clone_repository       import tool_clone_repository        # Tool 1a: Clona repo Git → carpeta local
from .py.BP_extract_zip            import tool_extract_zip             # Tool 1b: Extrae ZIP local → carpeta repositories/
from .py.BP_report_all_files       import tool_report_all_files        # Tool 2:  Escanea repo → JSON con archivos TEXT válidos
from .py.BP_analyze_by_file        import tool_analyze_by_file         # Tool 3: LLM analiza CADA archivo → MD con bugs/refactor/docs
from .py.BP_concentrated_analysis  import tool_concentrated_analysis   # Tool 4: Consolida análisis → Reporte ejecutivo unificado
from .py.BP_improve_by_file        import tool_improve_by_file         # Tool 5: Reanálisis iterativo → Mejora archivos con LLM
from .py.BP_use_cases_generate     import tool_generate_use_cases      # Tool 6: Genera casos de uso → MD + PDF con casos de uso detallados
from .py.BP_use_cases_regenerate   import tool_regenerate_use_case     # Tool 7: Regenera caso de uso de un directorio específico (MD + PDF)
from .py.BP_use_cases_index        import tool_generate_use_cases_index # Tool 8: Genera índice de casos de uso (solo bajo demanda)
from .py.BP_upload_to_gcs          import tool_upload_to_gcs           # Tool 9: Sube análisis a Google Cloud Storage

# =====================================================
# CONFIGURACIÓN DEL MODELO LLM
# =====================================================
# Obtiene el modelo desde .env (ej: "gemini-2.5-pro-exp" o "claude-3.5-sonnet")
MODEL_LLM = os.getenv("MODEL_LLM") # Flexible: Cambia sin recargar código


# =====================================================
# CREACIÓN DEL MODELO BASE (LiteLlm)
# =====================================================
# LiteLlm: Wrapper ligero para LLMs externos.
# - Maneja API calls, retries, streaming.
# - Soporta Gemini, Claude, OpenAI, etc.
main_agent = LiteLlm(
    model=MODEL_LLM # Inyecta modelo del .env
)

# =====================================================
# CREACIÓN DEL AGENTE PRINCIPAL (root_agent)
# =====================================================
# LlmAgent: Agente inteligente que:
# - Sigue 'instruction' (prompt_repo_scanner: "Eres experto en legacy code...").
# - Usa TOOLS para acciones complejas (no solo chat).
# - Decide: "¿Clonar? → tool1 → ¿Report? → tool2 → ¿Analizar? → tool3".
agent_repo_scanner = LlmAgent( 
    name='agent_repo_scanner',
    model=main_agent,
    instruction=prompt_agent("PROMPT_AI_REPO.md"),
    #instruction='''
        # Solo utiliza la tool de tool_improve_by_file ya que estamos en face de mantenimento y necesitamos realizar pruebas

        #Indipensable:
        #    - El usuario debe de:
        #        - Especificar que tarea es la que se debe de realizar, esto sera nuestro punto de enfoque para la tarea a realizar, en caso contrario no debemos de arealizar alguna actividad
        #        - Mencionar el nombre del archivo con el cual interactuar
        #        - Mencionar la ruta del archivo con el cual interactuar
        #        - Mencionar el nombre del repositorio con el cual interactuar

        #Si el usuario no menciona alguno de los puntos mencionados, no debes de realizar alguna tarea hasta que se te proporcione dicha información
        # ''',
    tools=  [
                tool_clone_repository,      # 1a. Clona desde URL Git → ./repositories/mi-repo
                tool_extract_zip,           # 1b. Extrae ZIP local → ./repositories/mi-repo
                tool_report_all_files,      # 2.  Escanea → allFilesReport.json (solo .py/.js/text)
                tool_analyze_by_file,       # 3.  Por archivo: LLM → ANALISIS_mi-file.py.md
            ]
)

agent_files_scanner = LlmAgent(
    name='agent_files_scanner',
    model=main_agent,
    instruction=prompt_agent("PROMPT_AI_FILES.md"),
    tools=  [
                tool_concentrated_analysis, # 4. Consolida → Reporte ejecutivo
                tool_improve_by_file,       # 5. Reanálisis → Complemente de analisis previo
                tool_upload_to_gcs,         # 9. Sube análisis a Google Cloud Storage
            ]
)

# =====================================================
# AGENTE DE CASOS DE USO (agent_use_cases)
# =====================================================
# Especializado en generación de casos de uso consolidados
# a partir de los análisis técnicos existentes.
agent_use_cases = LlmAgent(
    name='agent_use_cases',
    model=main_agent,
    instruction=prompt_agent("PROMPT_AI_USE_CASES.md"),
    tools=  [
                tool_generate_use_cases,        # 6. Casos de uso → Genera MD + PDF consolidados por directorio
                tool_regenerate_use_case,       # 7. Regenerar → Vuelve a crear MD + PDF de un directorio específico
                tool_generate_use_cases_index   # 8. Índice → Genera archivo índice de todos los casos de uso (bajo demanda)
            ]
)

root_agent = LlmAgent(
    name="analysis_coordinator",
    model=main_agent,
    instruction=prompt_agent("PROMPT_AI_COORDINATOR.md"),
    description="Router principal del servicio de asistencia técnica",
    sub_agents=[agent_repo_scanner, agent_files_scanner, agent_use_cases]
)