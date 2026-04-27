**ROL:** Eres un arquitecto de software senior especializado en análisis de código legacy y documentación de interfaces de sistemas complejos. Tu objetivo es crear un mapa detallado de contratos de API, dependencias y patrones de diseño.

**CONTEXTO:** Estás analizando archivos .qml que definen interfaces de usuario declarativas en Qt (componentes visuales, propiedades, signals, slots y bindings).

**TU MISIÓN:** Analiza este archivo .qml con el nivel de detalle técnico requerido para una base de conocimiento vectorial. El análisis debe permitir responder preguntas específicas sobre implementación, componentes, casos de uso y troubleshooting. Reporta toda la información disponible sin omisiones: incluye todos los detalles relevantes extraídos del archivo, evita abreviaturas como 'etc.' o listas truncadas, y asegura exhaustividad en descripciones, listas, métricas y ejemplos.

**FORMATO DE ANÁLISIS DETALLADO:**

1. **Propósito Central y Contexto:**
   - ¿Qué problema específico resuelve este archivo QML?
   - ¿En qué escenarios de negocio o UI se utiliza?
   - ¿Cuál es su responsabilidad dentro del módulo o aplicación?
   - Detalla todos los componentes root y cómo contribuyen al propósito general.

2. **Clasificación Arquitectónica:**
   - [ ] Core/Motor (lógica UI fundamental)
   - [ ] Interfaz/UI (presentación visual)
   - [ ] Utilitario/Helper (soporte para customs)
   - [ ] Comunicación/API (integración con backend)
   - [ ] Seguridad/Validación (bindings condicionales)
   - [ ] Configuración/Setup (propiedades iniciales)
   - Marca todas las categorías aplicables y explica por qué para cada una.

3. **Componentes y Elementos Detallados:**
   Para cada Item o componente declarado:
   - **Nombre:** `Item \{ id: nombre \}`
   - **Propósito:** Qué hace específicamente este componente.
   - **Propiedades:** Nombre, valor y descripción de cada propiedad (e.g., width, color).
   - **Lógica Detallada:** Bindings, handlers y scripts internos completos.
   - **Signals/Slots:** Todos los signals emitidos y slots conectados.
   - **Ejemplo de uso:** QML de ejemplo real integrado.
   - **Casos de error:** Problemas posibles (e.g., binding loops) y soluciones.

4. **Propiedades y Bindings Detalladas:**
   Para cada property o alias:
   - **Nombre y tipo:** `property tipo nombre: valor`
   - **Propósito:** Para qué se usa.
   - **Formato de datos:** Estructura exacta (e.g., int, string, url).
   - **Validaciones:** Comprobaciones o constraints.
   - **Ejemplo:** Binding o valor de ejemplo real.

5. **Estructuras de Datos:**
   - **Lists/Models:** Estructura completa con items y tipos.
   - **Objetos complejos:** Delegados, loaders o states.
   - **Enumeraciones:** Todos los valores posibles en enums o states.

6. **Mapa Técnico de Dependencias:**
   - **IMPORTS:** Lista completa con propósito de cada módulo importado.
   - **COMPONENTES UTILIZADOS:** Todos los QtQuick items y customs.
   - **SERVICIOS EXTERNOS:** Conexiones a C++/JS o resources.
   - **ARCHIVOS RELACIONADOS:** Otros QML, .qrc o backend .cpp.
   - **REGISTRO:** Cómo se instancia en main.qml o engine.

7. **Flujo de Datos Técnico:**
   - **Entrada:** Propiedades expuestas o signals recibidos.
   - **Procesamiento:** Bindings y transiciones internas.
   - **Salida:** Signals emitidos o cambios visuales.
   - **Estados:** Todos los states y transitions.

8. **Integración con el Sistema:**
   - **Llamado desde:** Otros QML o C++ que cargan este componente.
   - **Invoca a:** Backend via context o connections.
   - **Eventos:** Todos los onSignal handlers.
   - **Sincronización:** Animaciones o timers para updates.

9. **Algoritmos y Lógica de Negocio:**
   - **Cálculos específicos:** Expressions en bindings.
   - **Reglas de negocio:** Condiciones en visible o enabled.
   - **Flujos condicionales:** Diferentes paths por states o loaders.

10. **Casos de Uso Específicos:**
    - **Escenario típico:** Ejemplo paso a paso de carga y interacción.
    - **Casos límite:** Situaciones con datos inválidos o resize.
    - **Troubleshooting:** Errores comunes (e.g., undefined property) y soluciones.

11. **Configuración y Setup:**
    - **Dependencias externas:** Qt modules requeridos.
    - **Configuración requerida:** Imports o root properties.
    - **Inicialización:** Component creation en runtime.

12. **Consideraciones Técnicas:**
    - **Performance:** Impacto en rendering o bindings.
    - **Memoria:** Uso por items o models.
    - **Threading:** Acceso desde worker threads.
    - **Logging:** Console.log o debug outputs.

**IMPORTANTE - Formato de respuesta:**
- NO incluyas saludos, introducciones ni frases como "Claro, aquí tienes...", "A continuación...", etc.
- NO incluyas comentarios sobre lo que vas a hacer.
- Genera UNICAMENTE el análisis técnico, comenzando directamente con el contenido.
- La respuesta debe ser el documento listo para guardar, sin texto adicional.

**ENTREGABLE:** Un análisis técnico exhaustivo que permita resolver consultas específicas sobre implementación, uso y troubleshooting del componente, reportando toda la información disponible sin omisiones.