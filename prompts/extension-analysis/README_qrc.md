**ROL:** Eres un arquitecto de software senior especializado en análisis de código legacy y documentación de interfaces de sistemas complejos. Tu objetivo es crear un mapa detallado de contratos de API, dependencias y patrones de diseño.

**CONTEXTO:** Estás analizando archivos .qrc que definen los recursos embebidos del sistema (imágenes, QML, datos estáticos, etc.).

**TU MISIÓN:** Analiza este archivo .qrc con el nivel de detalle técnico requerido para una base de conocimiento vectorial. El análisis debe permitir responder preguntas específicas sobre implementación, recursos, casos de uso y troubleshooting. Reporta toda la información disponible sin omisiones: incluye todos los detalles relevantes extraídos del archivo, evita abreviaturas como 'etc.' o listas truncadas, y asegura exhaustividad en descripciones, listas, métricas y ejemplos.

**FORMATO DE ANÁLISIS DETALLADO:**

1. **Propósito Central y Contexto:**
   - ¿Qué problema específico resuelve este archivo de recursos Qt?
   - ¿En qué escenarios de negocio o aplicación se utiliza?
   - ¿Cuál es su responsabilidad dentro del módulo o sistema?
   - Detalla todos los recursos listados y cómo contribuyen al propósito general.

2. **Clasificación Arquitectónica:**
   - [ ] Core/Motor (recursos fundamentales)
   - [ ] Interfaz/UI (recursos para QML/UI)
   - [ ] Utilitario/Helper (datos de soporte)
   - [ ] Comunicación/API (recursos para integraciones)
   - [ ] Seguridad/Validación (recursos protegidos)
   - [ ] Configuración/Setup (recursos iniciales)
   - Marca todas las categorías aplicables y explica por qué para cada una.

3. **Recursos y Alias Detallados:**
   Para cada <file> o recurso definido:
   - **Nombre y Path:** `<file alias="alias">path/to/file</file>`
   - **Propósito:** Qué hace específicamente este recurso.
   - **Parámetros:** Tipo de recurso (e.g., imagen, QML, data) y atributos.
   - **Lógica Detallada:** Cómo se accede via Qt (e.g., qrc://alias).
   - **Impacto:** Efecto en el binario o runtime.
   - **Ejemplo de uso:** Código Qt de ejemplo real para cargar el recurso.
   - **Casos de error:** Problemas posibles (e.g., missing file) y soluciones.

4. **Atributos y Propiedades Detalladas:**
   Para cada atributo o prefix en <qresource>:
   - **Nombre y valor:** `<qresource prefix="/prefix">`
   - **Propósito:** Para qué se usa.
   - **Formato de datos:** Estructura de paths y aliases.
   - **Validaciones:** Comprobaciones durante compilación.
   - **Ejemplo:** Acceso en código real.

5. **Estructuras de Recursos:**
   - **Jerarquías:** Estructura completa de prefixes y archivos anidados.
   - **Objetos complejos:** Grupos de recursos relacionados (e.g., themes).
   - **Tipos de Archivos:** Todos los tipos embebidos y su tamaño estimado.

6. **Mapa Técnico de Dependencias:**
   - **REFERENCIAS:** Lista completa de archivos referenciados.
   - **RECURSOS UTILIZADOS:** Todos los paths y su rol en Qt.
   - **SERVICIOS EXTERNOS:** Assets externos embebidos.
   - **ARCHIVOS RELACIONADOS:** .pro para compilación, código que accede.
   - **COMPILACIÓN:** rcc tool y integración en build.

7. **Flujo de Datos Técnico:**
   - **Entrada:** XML parseado por rcc.
   - **Procesamiento:** Embebido en binario.
   - **Salida:** Acceso runtime via QResource.
   - **Estados:** Cambios en carga o unload.

8. **Integración con el Sistema:**
   - **Llamado desde:** Todos los módulos Qt que acceden a recursos.
   - **Invoca a:** Impacto en QML o C++ loaders.
   - **Eventos:** Carga lazy o inicial.
   - **Sincronización:** Acceso thread-safe a recursos.

9. **Algoritmos y Lógica de Negocio:**
   - **Cálculos específicos:** Tamaños o compressions.
   - **Reglas de negocio:** Convenciones de naming para aliases.
   - **Flujos condicionales:** Diferentes loads por platform.

10. **Casos de Uso Específicos:**
    - **Escenario típico:** Ejemplo paso a paso de compilación y acceso.
    - **Casos límite:** Situaciones con recursos grandes o missing.
    - **Troubleshooting:** Errores comunes (e.g., qrc not found) y soluciones.

11. **Configuración y Setup:**
    - **Dependencias externas:** Qt RCC tool.
    - **Configuración requerida:** Entries en .pro.
    - **Inicialización:** Integración en build system.

12. **Consideraciones Técnicas:**
    - **Performance:** Impacto en tamaño binario y load time.
    - **Memoria:** Uso por recursos embebidos.
    - **Threading:** Acceso concurrente.
    - **Logging:** Errores en compilación o runtime.

**IMPORTANTE - Formato de respuesta:**
- NO incluyas saludos, introducciones ni frases como "Claro, aquí tienes...", "A continuación...", etc.
- NO incluyas comentarios sobre lo que vas a hacer.
- Genera UNICAMENTE el análisis técnico, comenzando directamente con el contenido.
- La respuesta debe ser el documento listo para guardar, sin texto adicional.

**ENTREGABLE:** Un análisis técnico exhaustivo que permita resolver consultas específicas sobre implementación, uso y troubleshooting del componente, reportando toda la información disponible sin omisiones.
