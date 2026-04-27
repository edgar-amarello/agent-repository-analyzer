# =====================================================
# HERRAMIENTA: tool_generate_use_cases
# =====================================================
# Genera casos de uso consolidados por directorio para un repositorio.
# Agrupa todos los archivos ANALISIS_*.md de cada directorio y genera
# un solo archivo de casos de uso por directorio.
# =====================================================

import traceback
import json
import os
import logging

from typing import Dict, Any

from .BP_use_cases_common import (
    REPOSITORIOS_BASE_DIR,
    PROMPTS_PATH,
    NOMBRE_REPORTE_JSON,
    CASOS_DE_USO_DIR,
    MERMAID_IMAGES_DIR,
    TEMPLATE_CASO_USO,
    generate_use_case_consolidated,
    convert_md_to_pdf,
    extract_and_render_mermaid_to_images,
    check_mermaid_cli
)


def tool_generate_use_cases(repository_name: str) -> Dict[str, Any]:
    """
    Genera casos de uso consolidados por directorio para un repositorio.

    Agrupa todos los archivos ANALISIS_*.md de cada directorio y genera
    un solo archivo de casos de uso por directorio. La estructura de
    directorios se replica en CASOS_DE_USO.

    Args:
        repository_name (str): Nombre del repositorio a procesar.

    Returns:
        Dict[str, Any]: {status: bool, message: str, name: str, use_cases_generated: int}
    """
    logging.info(f"Iniciando generacion de casos de uso para: {repository_name}")

    # Validacion basica del nombre del repositorio
    if not repository_name or not isinstance(repository_name, str):
        logging.error("repository_name invalido")
        return {
            "status": False,
            "message": "repository_name invalido",
            "name": repository_name,
            "use_cases_generated": 0
        }

    # Rutas del repositorio
    repo_path = os.path.join(REPOSITORIOS_BASE_DIR, repository_name)
    json_file_path = os.path.join(repo_path, NOMBRE_REPORTE_JSON)
    casos_de_uso_path = os.path.join(repo_path, CASOS_DE_USO_DIR)
    template_path = os.path.join(PROMPTS_PATH, TEMPLATE_CASO_USO)

    # Verifica si existe el archivo JSON
    if not os.path.exists(json_file_path):
        logging.error(f"No se encontro el archivo de reporte en: {json_file_path}")
        return {
            "status": False,
            "message": f"No se encontro el archivo de reporte en: {json_file_path}",
            "name": repository_name,
            "use_cases_generated": 0
        }

    # Verifica si existe el template
    if not os.path.exists(template_path):
        logging.error(f"No se encontro el template de caso de uso en: {template_path}")
        return {
            "status": False,
            "message": f"No se encontro el template de caso de uso en: {template_path}",
            "name": repository_name,
            "use_cases_generated": 0
        }

    # Crea el directorio de casos de uso si no existe
    if not os.path.exists(casos_de_uso_path):
        os.makedirs(casos_de_uso_path)
        logging.info(f"Directorio CASOS_DE_USO creado en: {casos_de_uso_path}")

    try:
        # Lee el template de caso de uso
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()

        # Carga el JSON con la lista de archivos
        with open(json_file_path, "r", encoding="utf-8") as f:
            lista_de_archivos = json.load(f)

        logging.info(f"JSON cargado. {len(lista_de_archivos)} archivos encontrados.")

        # Agrupa archivos analizados por directorio
        archivos_por_directorio = {}
        for archivo in lista_de_archivos:
            # Solo procesa archivos con status=True (ya analizados)
            if not archivo.get('status', False):
                logging.debug(f"Archivo no analizado, omitiendo: {archivo['name']}")
                continue

            # Usa cadena vacia para archivos en la raiz
            path = archivo.get('path', '') or ''
            if path not in archivos_por_directorio:
                archivos_por_directorio[path] = []
            archivos_por_directorio[path].append(archivo)

        logging.info(f"Archivos agrupados en {len(archivos_por_directorio)} directorios.")

        use_cases_generated = 0

        # Procesa cada directorio
        for dir_path, archivos in archivos_por_directorio.items():
            # Verifica si ya se genero caso de uso para este directorio
            all_have_use_case = all(archivo.get('use_case_status', False) for archivo in archivos)

            # Nombre del archivo de caso de uso consolidado
            if dir_path:
                # Nombre basado en el directorio
                dir_name_safe = dir_path.replace("/", "_").replace("\\", "_")
                use_case_filename = f"CASOS_DE_USO_{dir_name_safe}.md"
                # Crea subdirectorio en CASOS_DE_USO que replica la estructura
                use_case_subdir = os.path.join(casos_de_uso_path, dir_path)
            else:
                use_case_filename = "CASOS_DE_USO_RAIZ.md"
                use_case_subdir = casos_de_uso_path

            # Crea el subdirectorio si no existe
            if not os.path.exists(use_case_subdir):
                os.makedirs(use_case_subdir)
                logging.info(f"Subdirectorio creado: {use_case_subdir}")

            use_case_path = os.path.join(use_case_subdir, use_case_filename)

            # Si ya se generaron todos los casos de uso y el archivo existe, omite
            if all_have_use_case and os.path.exists(use_case_path):
                logging.debug(f"Caso de uso consolidado ya existe, omitiendo: {use_case_filename}")
                continue

            # Recolecta todos los analisis del directorio
            analisis_consolidados = []
            archivos_incluidos = []

            for archivo in archivos:
                file_name = archivo['name']
                analytics_name = archivo['name_analytics']
                file_path = archivo.get('path', '') or ''

                # Ruta al archivo de analisis MD
                if file_path:
                    analytics_path = os.path.join(repo_path, file_path, analytics_name)
                else:
                    analytics_path = os.path.join(repo_path, analytics_name)

                # Verifica si existe el archivo de analisis
                if not os.path.exists(analytics_path):
                    logging.warning(f"Archivo de analisis no encontrado: {analytics_path}")
                    continue

                # Lee el contenido del analisis
                with open(analytics_path, "r", encoding="utf-8") as f:
                    analytics_content = f.read()

                analisis_consolidados.append({
                    'file_name': file_name,
                    'file_path': file_path,
                    'analytics_content': analytics_content
                })
                archivos_incluidos.append(archivo)

            if not analisis_consolidados:
                logging.warning(f"No se encontraron analisis para el directorio: {dir_path or 'raiz'}")
                continue

            # Genera el caso de uso consolidado con LLM
            use_case_content = generate_use_case_consolidated(
                dir_path=dir_path,
                analisis_list=analisis_consolidados,
                template_content=template_content
            )

            if use_case_content:
                # Directorio para imágenes mermaid
                images_dir = os.path.join(casos_de_uso_path, MERMAID_IMAGES_DIR)
                # Nombre base para las imágenes (sin extensión)
                base_filename = use_case_filename.replace(".md", "")

                # Primero: Extraer y renderizar diagramas mermaid a PNG
                # y actualizar el contenido MD con referencias a las imágenes
                md_content_with_images = use_case_content
                if check_mermaid_cli() and '```mermaid' in use_case_content:
                    md_content_with_images, png_paths = extract_and_render_mermaid_to_images(
                        use_case_content, images_dir, base_filename
                    )
                    if png_paths:
                        logging.info(f"Generadas {len(png_paths)} imágenes de diagramas Mermaid")

                # Guarda el caso de uso MD (con referencias a imágenes si se generaron)
                with open(use_case_path, "w", encoding="utf-8") as f:
                    f.write(md_content_with_images)

                logging.info(f"Caso de uso MD generado: {use_case_path}")

                # Genera el PDF usando el contenido original (convert_md_to_pdf hace su propio procesamiento)
                pdf_path = use_case_path.replace(".md", ".pdf")
                if convert_md_to_pdf(use_case_content, pdf_path, images_dir, base_filename):
                    logging.info(f"Caso de uso PDF generado: {pdf_path}")
                else:
                    logging.warning(f"No se pudo generar PDF para: {use_case_filename}")

                # Actualiza el registro en el JSON para todos los archivos del directorio
                for archivo in archivos_incluidos:
                    archivo['use_case_status'] = True
                    archivo['name_use_case'] = use_case_filename
                    archivo['use_case_path'] = dir_path if dir_path else ''

                # Guarda el JSON inmediatamente para persistir el progreso
                with open(json_file_path, "w", encoding="utf-8") as f:
                    json.dump(lista_de_archivos, f, ensure_ascii=False, indent=2)

                use_cases_generated += 1
            else:
                logging.warning(f"No se pudo generar caso de uso para directorio: {dir_path or 'raiz'}")

        return {
            "status": True,
            "message": f"Generacion de casos de uso completada. {use_cases_generated} casos consolidados generados.",
            "name": repository_name,
            "use_cases_generated": use_cases_generated
        }

    except json.JSONDecodeError as e:
        logging.error(f"Error al parsear JSON: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Error al parsear JSON: {e}",
            "name": repository_name,
            "use_cases_generated": 0
        }
    except FileNotFoundError as e:
        logging.error(f"Archivo no encontrado: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Archivo no encontrado: {e}",
            "name": repository_name,
            "use_cases_generated": 0
        }
    except Exception as e:
        logging.error(f"Error inesperado: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Error inesperado: {e}",
            "name": repository_name,
            "use_cases_generated": 0
        }
