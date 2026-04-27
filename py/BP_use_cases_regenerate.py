# =====================================================
# HERRAMIENTA: tool_regenerate_use_case
# =====================================================
# Regenera el caso de uso de un directorio específico,
# sobreescribiendo el existente. Útil cuando el caso de uso
# generado no es satisfactorio.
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


def tool_regenerate_use_case(repository_name: str, directory_path: str) -> Dict[str, Any]:
    """
    Regenera el caso de uso de un directorio específico, sobreescribiendo el existente.

    Útil cuando el caso de uso generado no es satisfactorio y se desea
    regenerarlo con una nueva invocación al LLM.

    Args:
        repository_name (str): Nombre del repositorio.
        directory_path (str): Ruta del directorio dentro del repositorio.
                              Usar cadena vacía "" o "raiz" para el directorio raíz.

    Returns:
        Dict[str, Any]: {status: bool, message: str, name: str, directory: str}
    """
    logging.info(f"Regenerando caso de uso para directorio: {directory_path or 'raiz'} en {repository_name}")

    # Validacion basica
    if not repository_name or not isinstance(repository_name, str):
        logging.error("repository_name invalido")
        return {
            "status": False,
            "message": "repository_name invalido",
            "name": repository_name,
            "directory": directory_path
        }

    # Normaliza el path del directorio
    if directory_path in [None, "raiz", "root", "."]:
        directory_path = ""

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
            "directory": directory_path
        }

    # Verifica si existe el template
    if not os.path.exists(template_path):
        logging.error(f"No se encontro el template de caso de uso en: {template_path}")
        return {
            "status": False,
            "message": f"No se encontro el template de caso de uso en: {template_path}",
            "name": repository_name,
            "directory": directory_path
        }

    try:
        # Lee el template de caso de uso
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()

        # Carga el JSON con la lista de archivos
        with open(json_file_path, "r", encoding="utf-8") as f:
            lista_de_archivos = json.load(f)

        # Filtra archivos del directorio especificado
        archivos_del_directorio = []
        for archivo in lista_de_archivos:
            if not archivo.get('status', False):
                continue
            archivo_path = archivo.get('path', '') or ''
            if archivo_path == directory_path:
                archivos_del_directorio.append(archivo)

        if not archivos_del_directorio:
            return {
                "status": False,
                "message": f"No se encontraron archivos analizados en el directorio: {directory_path or 'raiz'}",
                "name": repository_name,
                "directory": directory_path
            }

        # Determina la ruta del archivo de caso de uso
        if directory_path:
            dir_name_safe = directory_path.replace("/", "_").replace("\\", "_")
            use_case_filename = f"CASOS_DE_USO_{dir_name_safe}.md"
            use_case_subdir = os.path.join(casos_de_uso_path, directory_path)
        else:
            use_case_filename = "CASOS_DE_USO_RAIZ.md"
            use_case_subdir = casos_de_uso_path

        # Crea el subdirectorio si no existe
        if not os.path.exists(use_case_subdir):
            os.makedirs(use_case_subdir)

        use_case_path = os.path.join(use_case_subdir, use_case_filename)

        # Recolecta todos los analisis del directorio
        analisis_consolidados = []
        archivos_incluidos = []

        for archivo in archivos_del_directorio:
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
            return {
                "status": False,
                "message": f"No se encontraron archivos de analisis para el directorio: {directory_path or 'raiz'}",
                "name": repository_name,
                "directory": directory_path
            }

        # Genera el caso de uso consolidado con LLM (regeneracion)
        logging.info(f"Regenerando caso de uso con {len(analisis_consolidados)} archivos...")
        use_case_content = generate_use_case_consolidated(
            dir_path=directory_path,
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

            logging.info(f"Caso de uso MD regenerado: {use_case_path}")

            # Genera el PDF usando el contenido original (convert_md_to_pdf hace su propio procesamiento)
            pdf_path = use_case_path.replace(".md", ".pdf")
            if convert_md_to_pdf(use_case_content, pdf_path, images_dir, base_filename):
                logging.info(f"Caso de uso PDF regenerado: {pdf_path}")
            else:
                logging.warning(f"No se pudo generar PDF para: {use_case_filename}")

            # Actualiza el registro en el JSON para todos los archivos del directorio
            for archivo in archivos_incluidos:
                archivo['use_case_status'] = True
                archivo['name_use_case'] = use_case_filename
                archivo['use_case_path'] = directory_path if directory_path else ''

            # Guarda el JSON inmediatamente para persistir el progreso
            with open(json_file_path, "w", encoding="utf-8") as f:
                json.dump(lista_de_archivos, f, ensure_ascii=False, indent=2)

            return {
                "status": True,
                "message": f"Caso de uso regenerado exitosamente para el directorio: {directory_path or 'raiz'}. Archivos procesados: {len(analisis_consolidados)}",
                "name": repository_name,
                "directory": directory_path,
                "files_processed": len(analisis_consolidados),
                "use_case_file": use_case_filename
            }
        else:
            return {
                "status": False,
                "message": f"Error al regenerar caso de uso para directorio: {directory_path or 'raiz'}",
                "name": repository_name,
                "directory": directory_path
            }

    except json.JSONDecodeError as e:
        logging.error(f"Error al parsear JSON: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Error al parsear JSON: {e}",
            "name": repository_name,
            "directory": directory_path
        }
    except Exception as e:
        logging.error(f"Error inesperado: {e}\n{traceback.format_exc()}")
        return {
            "status": False,
            "message": f"Error inesperado: {e}",
            "name": repository_name,
            "directory": directory_path
        }
