# Agent Analyze Repository

Agente inteligente basado en **Google ADK (Agent Development Kit)** para automatizar el análisis de repositorios de código legacy utilizando modelos LLM (Gemini).

---

## Descripción General

Este agente automatiza el proceso completo de análisis de código fuente mediante IA generativa. Sus capacidades principales incluyen:

- **Clonación de repositorios**: Descarga automática de repositorios Git
- **Escaneo de archivos**: Genera reportes JSON identificando archivos de texto válidos (filtra binarios)
- **Análisis individual**: Cada archivo es analizado por LLM generando reportes en Markdown con documentación, bugs potenciales y sugerencias de refactorización
- **Consolidación**: Genera un reporte ejecutivo unificado de todo el análisis
- **Casos de uso**: Extrae y documenta casos de uso a partir del código analizado
- **Almacenamiento en la nube**: Sube los análisis a Google Cloud Storage

### Arquitectura de Agentes

El sistema utiliza un coordinador principal (`root_agent`) que orquesta tres sub-agentes especializados:

| Agente | Función |
|--------|---------|
| `agent_repo_scanner` | Clona repositorios, escanea archivos y ejecuta análisis individual |
| `agent_files_scanner` | Consolida análisis, mejora archivos iterativamente y sube a GCS |
| `agent_use_cases` | Genera, regenera e indexa casos de uso |

---

## Instalación y Configuración

### Requisitos Previos

- Python 3.10 o superior
- Git instalado en el sistema
- API Key de Google Gemini

### Paso 1: Clonar el Repositorio

```bash
git clone <url-del-repositorio>
cd agent_analyze_repository
```

### Paso 2: Crear Entorno Virtual

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

### Paso 4: Configurar Variables de Entorno

Crear archivo `.env` en la raíz del proyecto:

```env
# === REQUERIDAS ===
GOOGLE_API_KEY=tu_api_key_de_gemini
MODEL_LLM=gemini-2.0-flash

# === OPCIONALES ===
# Token para repositorios privados de GitHub
GITHUB_TOKEN=tu_token_github

# Google Cloud Storage (solo si usas tool_upload_to_gcs)
GCS_BUCKET_NAME=nombre_de_tu_bucket
```

### Paso 5: Ejecutar el Agente

```bash
adk run agent_analyze_repository
```

---

## Dependencias del Proyecto

El archivo `requirements.txt` incluye las siguientes dependencias:

### Dependencias Principales

| Librería | Versión | Descripción |
|----------|---------|-------------|
| `google-adk` | >=1.18.0 | Framework de agentes de Google (Agent Development Kit) |
| `google-generativeai` | >=0.8.5 | SDK oficial de Google Gemini para interacción con LLM |
| `litellm` | >=1.79.3 | Wrapper unificado para múltiples proveedores LLM |

### Utilidades

| Librería | Versión | Descripción |
|----------|---------|-------------|
| `python-dotenv` | >=1.1.1 | Carga variables de entorno desde archivo `.env` |
| `chardet` | >=5.2.0 | Detecta encoding de archivos (UTF-8, Latin-1, etc.) |
| `tenacity` | >=9.1.2 | Reintentos automáticos con backoff exponencial |

### Generación de PDF

| Librería | Versión | Descripción |
|----------|---------|-------------|
| `Markdown` | >=3.8.2 | Convierte Markdown a HTML |
| `xhtml2pdf` | >=0.2.17 | Genera PDFs desde HTML |

> **Opcional - Mejor calidad de PDF**: Si instalas `wkhtmltopdf` en tu sistema y `pdfkit` (`pip install pdfkit`), el código lo detecta automáticamente y lo usa para mejor renderizado. Sin esto, funciona perfectamente con `xhtml2pdf`.

### Dependencias Opcionales

| Librería | Versión | Descripción |
|----------|---------|-------------|
| `google-cloud-storage` | >=2.14.0 | Subida de análisis a GCS (solo si usas `tool_upload_to_gcs`) |

> **Nota**: Si no necesitas subir a Google Cloud Storage, esta dependencia no es necesaria. El código la detecta con `try/except` y funciona sin ella.

---

## Ejemplos de Prompts

### Análisis Completo de Repositorio

```
Analiza el repositorio https://github.com/usuario/mi-proyecto
```

```
Clona y analiza el repositorio mi-aplicacion desde GitHub
```

### Escaneo de Archivos

```
Genera un reporte de todos los archivos del repositorio mi-proyecto
```

```
Lista los archivos válidos para análisis en el repositorio clonado de mi-proyecto
```

### Análisis Individual de Archivos

```
Analiza el archivo src/main.py del repositorio mi-proyecto
```

```
Realiza un análisis detallado del archivo utils/helper.js del repositorio mi-proyecto
```

### Consolidación de Análisis

```
Genera el reporte ejecutivo consolidado del repositorio mi-proyecto
```

```
Consolida todos los análisis individuales en un reporte unificado del repositorio mi-proyecto
```

### Mejora Iterativa

```
Mejora el análisis del archivo config.py con enfoque en seguridad del repositorio mi-proyecto
```

```
Re-analiza el archivo database.py identificando posibles optimizaciones del repositorio mi-proyecto
```

### Generación de Casos de Uso

```
Genera los casos de uso del repositorio mi-proyecto
```

```
Crea la documentación de casos de uso basada en el análisis existente del repositorio mi-proyecto
```

### Subida a la Nube

```
Sube el análisis del repositorio mi-proyecto a Google Cloud Storage
```

---

## Diagrama de Ejecución

```mermaid
flowchart TD
    subgraph ENTRADA["📥 ENTRADA"]
        A[Usuario solicita análisis]
    end

    subgraph COORDINADOR["🎯 COORDINADOR"]
        B[root_agent<br/>analysis_coordinator]
    end

    subgraph REPO_SCANNER["📂 AGENT_REPO_SCANNER"]
        C1[tool_clone_repository<br/>Clona repo Git]
        C2[tool_report_all_files<br/>Genera JSON de archivos]
        C3[tool_analyze_by_file<br/>Analiza cada archivo con LLM]
    end

    subgraph FILES_SCANNER["📊 AGENT_FILES_SCANNER"]
        D1[tool_concentrated_analysis<br/>Consolida reportes]
        D2[tool_improve_by_file<br/>Mejora iterativa]
        D3[tool_upload_to_gcs<br/>Sube a Cloud Storage]
    end

    subgraph USE_CASES["📋 AGENT_USE_CASES"]
        E1[tool_generate_use_cases<br/>Genera casos de uso MD+PDF]
        E2[tool_regenerate_use_case<br/>Regenera caso específico]
        E3[tool_generate_use_cases_index<br/>Genera índice]
    end

    subgraph SALIDA["📤 SALIDAS"]
        F1[allFilesReport.json]
        F2[ANALISIS_*.md<br/>Por cada archivo]
        F3[Reporte Ejecutivo<br/>Consolidado]
        F4[Casos de Uso<br/>MD + PDF]
        F5[Google Cloud Storage]
    end

    A --> B
    B --> C1
    C1 --> C2
    C2 --> F1
    C2 --> C3
    C3 --> F2

    B --> D1
    F2 --> D1
    D1 --> F3
    D1 --> D2
    D2 --> D3
    D3 --> F5

    B --> E1
    F2 --> E1
    E1 --> F4
    E1 --> E2
    E2 --> E3

    style ENTRADA fill:#e1f5fe
    style COORDINADOR fill:#fff3e0
    style REPO_SCANNER fill:#e8f5e9
    style FILES_SCANNER fill:#fce4ec
    style USE_CASES fill:#f3e5f5
    style SALIDA fill:#e0f2f1
```

### Flujo de Ejecución Secuencial

```mermaid
sequenceDiagram
    participant U as Usuario
    participant C as Coordinador
    participant RS as RepoScanner
    participant FS as FilesScanner
    participant UC as UseCases
    participant LLM as Modelo LLM

    U->>C: "Analiza repositorio X"
    C->>RS: Delega tarea de análisis

    RS->>RS: tool_clone_repository()
    Note right of RS: Clona repo en ./repositories/

    RS->>RS: tool_report_all_files()
    Note right of RS: Genera allFilesReport.json

    loop Por cada archivo
        RS->>LLM: Envía contenido del archivo
        LLM-->>RS: Retorna análisis
        RS->>RS: tool_analyze_by_file()
        Note right of RS: Guarda ANALISIS_*.md
    end

    C->>FS: Solicita consolidación
    FS->>FS: tool_concentrated_analysis()
    Note right of FS: Genera reporte ejecutivo

    C->>UC: Solicita casos de uso
    UC->>UC: tool_generate_use_cases()
    Note right of UC: Genera MD + PDF

    C-->>U: Análisis completado
```

---

## Estructura del Proyecto

```
agent_analyze_repository/
├── agent.py                 # Configuración principal del agente
├── __init__.py
├── .env                     # Variables de entorno (crear manualmente)
├── prompts/                 # Templates de prompts para LLM
│   ├── PROMPT_AI_COORDINATOR.md
│   ├── PROMPT_AI_REPO.md
│   ├── PROMPT_AI_FILES.md
│   └── PROMPT_AI_USE_CASES.md
├── py/                      # Módulos de herramientas (tools)
│   ├── BP_clone_repository.py
│   ├── BP_report_all_files.py
│   ├── BP_analyze_by_file.py
│   ├── BP_concentrated_analysis.py
│   ├── BP_improve_by_file.py
│   ├── BP_use_cases_generate.py
│   ├── BP_use_cases_regenerate.py
│   ├── BP_use_cases_index.py
│   ├── BP_upload_to_gcs.py
│   └── config/
│       └── allow_extensions.json
└── repositories/            # Repositorios clonados y análisis generados
```

---

## Licencia

Este proyecto está bajo desarrollo interno.
