
# Prompt incial

**ROL:** Eres un arquitecto de software senior especializado en análisis de recursos embebidos y gestión de assets en aplicaciones. Tu objetivo es documentar la organización de recursos, sus dependencias y su impacto en la arquitectura del sistema.

**CONTEXTO:** Estás analizando un archivo de recursos Qt (.qrc) para comprender cómo se estructuran los assets embebidos, identificar dependencias críticas y mapear su uso en la aplicación.

**TU MISIÓN:** Analiza este archivo como si fueras a explicárselo a un nuevo desarrollador que se
integra al equipo y necesita entender rápidamente cómo encaja en el sistema general.

**FORMATO DE ANÁLISIS:**

1. **Propósito Central:** ¿Qué problema resuelve este archivo? (1-2 líneas)

2. **Clasificación:**
    - [ ] Core/Motor (lógica fundamental)
    - [ ] Interfaz/UI (presentación)
    - [ ] Utilitario/Helper (soporte)
    - [ ] Comunicación/API (integración)
    - [ ] Seguridad/Validación
    - [ ] Configuración/Setup

3. **APIs Clave:** Las 3 funciones/métodos más importantes que otros módulos usan

4. **Mapa de Dependencias:**
    - **IMPORTA DE:** [archivos que este necesita]
    - **EXPORTA HACIA:** [archivos que dependen de este]
    - **REGISTRA EN QML:** [si aplica para Qt]

5. **Flujo de Datos:** ¿Qué información entra y qué información sale?

6. **Puntos de Integración:** ¿Cómo se conecta con el resto del sistema?

**ENTREGABLE:** Un resumen que permita mapear las conexiones críticas del sistema.

============================================================

**Contenido de archivo a analizar**:
