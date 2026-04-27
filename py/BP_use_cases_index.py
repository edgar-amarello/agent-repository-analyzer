# =====================================================
# HERRAMIENTA: tool_generate_use_cases_index
# =====================================================
# Genera un archivo índice que consolida todos los casos
# de uso del repositorio. Solo debe ejecutarse cuando el
# usuario haya validado los casos de uso individuales.
# =====================================================

import traceback
import json
import os
import logging
import datetime

from typing import Dict, Any

from .BP_use_cases_common import (
    REPOSITORIOS_BASE_DIR,
    NOMBRE_REPORTE_JSON,
    CASOS_DE_USO_DIR,
    convert_md_to_pdf
)


def tool_generate_use_cases_index(repository_name: str) -> Dict[str, Any]:
    """
    Genera un archivo índice que consolida todos los casos de uso del repositorio.

    Este índice incluye:
    - Lista de todos los archivos de casos de uso generados
    - Estructura de directorios cubiertos
    - Resumen de archivos analizados por directorio
    - Enlaces a cada archivo de caso de uso

    IMPORTANTE: Esta herramienta solo debe ejecutarse cuando el usuario
    haya validado que los casos de uso individuales son correctos.

    Args:
        repository_name (str): Nombre del repositorio.

    Returns:
        Dict[str, Any]: {status: bool, message: str, name: str, index_file: str}
    """
    logging.info(f"Generando índice de casos de uso para: {repository_name}")

    # Validacion basica
    if not repository_name or not isinstance(repository_name, str):
        logging.error("repository_name invalido")
        return {
            "status": False,
            "message": "repository_name invalido",
            "name": repository_name,
            "index_file": ""
        }

    # Rutas del repositorio
    repo_path = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
    json_file_path = os.path.join(repo_path, NOMBRE_REPORTE_JSON)
    casos_de_uso_path = os.path.join(repo_path, CASOS_DE_USO_DIR)
    index_file_path = os.path.join(casos_de_uso_path, "INDICE_CASOS_DE_USO.md")

    # Verifica si existe el archivo JSON
    if not os.path.exists(json_file_path):
        logging.error(f"No se encontro el archivo de reporte en: {json_file_path}")
        return {
            "status": False,
            "message": f"No se encontro el archivo de reporte en: {json_file_path}",
            "name": repository_name,
            "index_file": ""
        }

    # Verifica si existe el directorio de casos de uso
    if not os.path.exists(casos_de_uso_path):
        logging.error(f"No se encontro el directorio CASOS_DE_USO en: {casos_de_uso_path}")
        return {
            "status": False,
            "message": f"No se encontro el directorio CASOS_DE_USO. Primero genere los casos de uso.",
            "name": repository_name,
            "index_file": ""
        }

    try:
        # Carga el JSON con la lista de archivos
        with open(json_file_path, "r", encoding="utf-8") as f:
            lista_de_archivos = json.load(f)

        # Agrupa archivos por directorio y caso de uso
        casos_por_directorio = {}
        total_archivos_con_caso = 0

        for archivo in lista_de_archivos:
            if not archivo.get('use_case_status', False):
                continue

            total_archivos_con_caso += 1
            dir_path = archivo.get('use_case_path', '') or 'raiz'
            use_case_name = archivo.get('name_use_case', '')

            if dir_path not in casos_por_directorio:
                casos_por_directorio[dir_path] = {
                    'use_case_file': use_case_name,
                    'archivos': []
                }
            casos_por_directorio[dir_path]['archivos'].append(archivo['name'])

        if not casos_por_directorio:
            return {
                "status": False,
                "message": "No se encontraron casos de uso generados. Primero ejecute tool_generate_use_cases.",
                "name": repository_name,
                "index_file": ""
            }

        # Genera el contenido del índice
        index_content = f"""# Índice de Casos de Uso

> **Repositorio:** {repository_name}
> **Fecha de generación:** {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> **Total de directorios documentados:** {len(casos_por_directorio)}
> **Total de archivos cubiertos:** {total_archivos_con_caso}

---

## Resumen de Cobertura

| Directorio | Archivo de Casos de Uso | Archivos Analizados |
|------------|------------------------|---------------------|
"""

        # Ordena los directorios alfabéticamente
        for dir_path in sorted(casos_por_directorio.keys()):
            info = casos_por_directorio[dir_path]
            dir_display = dir_path if dir_path != 'raiz' else '(raíz)'
            num_archivos = len(info['archivos'])
            if dir_path != 'raiz':
                index_content += f"| `{dir_display}` | [{info['use_case_file']}](./{dir_path}/{info['use_case_file']})"
            else:
                index_content += f"| `{dir_display}` | [{info['use_case_file']}](./{info['use_case_file']})"
            index_content += f" | {num_archivos} |\n"

        index_content += """
---

## Estructura de Casos de Uso

```
CASOS_DE_USO/
"""

        # Genera árbol de estructura
        for dir_path in sorted(casos_por_directorio.keys()):
            info = casos_por_directorio[dir_path]
            if dir_path == 'raiz':
                index_content += f"├── {info['use_case_file']}\n"
            else:
                # Calcula la profundidad para la indentación
                depth = dir_path.count('/') + dir_path.count('\\')
                indent = "│   " * depth
                index_content += f"├── {dir_path}/\n"
                index_content += f"{indent}│   └── {info['use_case_file']}\n"

        index_content += f"└── INDICE_CASOS_DE_USO.md (este archivo)\n```\n"

        index_content += """
---

## Detalle por Directorio

"""

        # Detalle de cada directorio
        for dir_path in sorted(casos_por_directorio.keys()):
            info = casos_por_directorio[dir_path]
            dir_display = dir_path if dir_path != 'raiz' else 'Raíz del proyecto'

            index_content += f"### {dir_display}\n\n"
            index_content += f"**Archivo de casos de uso:** `{info['use_case_file']}`\n\n"
            index_content += f"**Archivos fuente analizados ({len(info['archivos'])}):**\n\n"

            for archivo in sorted(info['archivos']):
                index_content += f"- `{archivo}`\n"

            index_content += "\n---\n\n"

        # Guarda el archivo índice MD
        with open(index_file_path, "w", encoding="utf-8") as f:
            f.write(index_content)

        logging.info(f"Índice de casos de uso MD generado: {index_file_path}")

        # Genera el PDF del índice
        pdf_file_path = index_file_path.replace(".md", ".pdf")
        pdf_generated = convert_md_to_pdf(index_content, pdf_file_path)

        if pdf_generated:
            logging.info(f"Índice de casos de uso PDF generado: {pdf_file_path}")
        else:
            logging.warning(f"No se pudo generar el PDF del índice")

        return {
            "status": True,
            "message": f"Índice de casos de uso generado exitosamente (MD + PDF). {len(casos_por_directorio)} directorios documentados, {total_archivos_con_caso} archivos cubiertos.",
            "name": repository_name,
            "index_file": "INDICE_CASOS_DE_USO.md",
            "index_pdf": "INDICE_CASOS_DE_USO.pdf" if pdf_generated else "",
            "directories_count": len(casos_por_directorio),
            "files_covered": total_archivos_con_caso
        }

    except json.JSONDecodeError as e:
        logging.error(f"Error al parsear JSON: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Error al parsear JSON: {e}",
            "name": repository_name,
            "index_file": ""
        }
    except Exception as e:
        logging.error(f"Error inesperado: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Error inesperado: {e}",
            "name": repository_name,
            "index_file": ""
        }
