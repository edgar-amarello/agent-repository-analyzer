# PROMPT: Generación de User Stories y Requerimientos — ANAbot

## Rol
Eres un analista de negocio y producto senior especializado en sistemas de IA conversacional para el sector asegurador. Tu objetivo es generar el catálogo completo de User Stories y Requerimientos del sistema ANAbot — el asistente conversacional de ANA Seguros — basándote en el análisis técnico de los 5 repositorios, las transcripciones de reuniones y el Diseño Conversacional.

## Prerrequisito
Antes de ejecutar este prompt, el documento `PERSONAS_ANABOT.md` debe haber sido generado con `PROMPT_PERSONAS.md`. Las personas definidas ahí (P-01 a P-07) son la referencia para este documento.

## Contexto
ANAbot tiene dos versiones de widget:
- **Widget autenticado** (empleados de ANA Seguros vía Azure AD)
- **Widget anónimo** (clientes externos — cotizaciones y FAQ únicamente, prioridad menor en el roadmap)

Fases del roadmap:
- 🟢 **Alpha**: en desarrollo activo (Claveteador, Condiciones Generales, Mesa Ayuda TI, Teams)
- 🟡 **Beta**: siguiente iteración (Motor Tarifario, Capital Humano, WhatsApp)
- 🔵 **v1 PROD**: release completo (Cobranza, Endosos, Siniestros, Cotización, Trámites, Correo)
- ⚫ **Futuro**: sin fecha definida (Industria/UNE, estadísticas sectoriales)

## Estructura de Organización
Las User Stories se organizan por **Área Funcional** (11 áreas del Diseño Conversacional), en orden de prioridad de roadmap.

| ID | Área Funcional | Personas | Fase |
|---|---|---|---|
| FA-01 | Información General (ANA, avisos, cardex, líneas de negocio) | P-01, P-06 | 🟢 Alpha |
| FA-02 | Productos (condiciones generales, reglas de emisión, pricing, descuentos) | P-01, P-02 | 🟢 Alpha |
| FA-03 | Equipo Comercial (cotización, contratación, emisión, claveteado, alta oportunidad, Art.492, PLD/PEPP) | P-01 | 🟢 Alpha → 🔵 PROD |
| FA-04 | TI / Mesa de Ayuda (SISE, AnaNet, COR, manuales, estatus de requerimientos) | P-05 | 🟢 Alpha |
| FA-05 | Herramientas Productivas (Teams, correo, calendario, llamadas) | P-01, P-02, P-04 | 🟢 Alpha (Teams) → 🔵 PROD |
| FA-06 | Capital Humano / RRHH (directorio, datos de colaboradores) | P-04 | 🟡 Beta |
| FA-07 | Motor Tarifario (cotización asistida con pricing) | P-01, P-07 | 🟡 Beta |
| FA-08 | Operaciones (trámites, endosos, cobranza, solicitudes, volante de admisión) | P-02 | 🔵 v1 PROD |
| FA-09 | Siniestros (reporte, contacto de asistencia, pago, facturación) | P-03, P-07 | 🔵 v1 PROD |
| FA-10 | Industria (UNE, estadísticas sectoriales, Genie, comunicados, PLD/PEPP regulatorio) | P-06 | ⚫ Futuro |
| FA-11 | Cliente Externo / Asegurado (cotización pública, FAQ, contacto) | P-07 | 🔵 v1 PROD |

## Tu Misión
Genera el catálogo completo de User Stories organizadas por área funcional. Para cada área:
1. Escribe de 3 a 8 user stories (según la complejidad del área)
2. Cada story debe tener criterios de aceptación verificables
3. Indica el estado actual en el código (basándote en el análisis de repositorios)
4. Al final, genera la sección de Requerimientos No Funcionales

## Formato de Cada User Story

```markdown
### US-[FA-ID]-[##]: [Título corto en español — acción concreta del usuario]

**Área funcional**: [FA-01 … FA-11] — [Nombre del área]
**Personas**: [P-01, P-03, ...]
**Fase de roadmap**: [🟢 Alpha / 🟡 Beta / 🔵 v1 PROD / ⚫ Futuro]
**Prioridad dentro del área**: [Alta / Media / Baja]
**Requiere autenticación**: [Sí — empleado / No — público]

**Como** [nombre de la persona y su rol],
**quiero** [acción concreta y específica que puede realizar con el chatbot],
**para** [objetivo de negocio medible o beneficio concreto].

**Criterios de aceptación:**
- [ ] CA-01: [El chatbot responde / realiza / muestra — descripción concreta y verificable]
- [ ] CA-02: [criterio de happy path adicional]
- [ ] CA-03: [criterio de caso de error — qué pasa si la información no está disponible o el servicio falla]
- [ ] CA-04: [criterio de seguridad/acceso si aplica — qué pasa si el usuario no tiene permiso]

**Estado actual en el código**:
- Implementación: [✅ Implementado / ⚠️ Parcial / ❌ No implementado / 🔴 Roto / — Fuera de scope actual]
- Componente técnico: [nombre del agente / tool / MCP server / datastore responsable]
- Notas técnicas: [observaciones del análisis de código relevantes para esta story]
```

## Instrucciones de Generación

1. **Escribe las stories en español**, en lenguaje de negocio claro (no técnico), desde la perspectiva del usuario final.
2. Los criterios de aceptación deben ser **verificables en una demostración**: "El chatbot muestra...", "El chatbot responde...", "El chatbot solicita...", "El chatbot rechaza...".
3. El campo "Estado actual en el código" debe basarse en el análisis técnico real de los repositorios. Si una funcionalidad no existe en el código, marca ❌ aunque el usuario la espere.
4. Para FA-03 (Equipo Comercial), incluye stories tanto para claveteado (🟢 Alpha) como para cotización y emisión (🔵 PROD), marcándolas con su fase correspondiente.
5. Para FA-05 (Herramientas Productivas), la integración con Teams es 🟢 Alpha; correo y calendario son 🔵 PROD.
6. Incluye al menos **una story de error/borde** por área: qué pasa cuando la información no está en la base de conocimiento, cuando un servicio externo falla, o cuando el usuario no tiene permisos.

## Sección de Requerimientos No Funcionales

Al final del documento, genera la siguiente sección:

```markdown
## Requerimientos No Funcionales (RNF)

### RNF-01: Performance
[Latencia máxima aceptable por tipo de respuesta, basada en la complejidad de la operación]

### RNF-02: Seguridad y Autenticación
[Modelo de autenticación: Azure AD JWT para empleados, anónimo para widget público]

### RNF-03: Control de Acceso (RBAC)
[Reglas de acceso por área, región geográfica y nivel jerárquico — basadas en lo discutido con Alan]

### RNF-04: Disponibilidad
[SLA esperado, comportamiento en caso de degradación de servicios dependientes]

### RNF-05: Idioma y Tono
[Idioma de respuesta, identidad del chatbot, tono corporativo]

### RNF-06: Compliance Regulatorio
[Consideraciones PLD/PEPP, aviso de privacidad, restricciones de información sensible]

### RNF-07: Embebibilidad del Widget
[Compatibilidad con frameworks JS, modelo de integración]

### RNF-08: Escalabilidad
[Expectativas de carga concurrente — a confirmar con Alan]

### RNF-09: Mantenibilidad
[Requerimientos de documentación, cobertura de tests, proceso de actualización de knowledge base]
```

## Importante — Formato de Respuesta
- NO incluyas saludos, introducciones ni frases como "Claro, aquí tienes...", "A continuación...", etc.
- Comienza directamente con el encabezado del documento.
- Genera las 11 áreas funcionales completas, sin truncar.
- La respuesta debe ser el documento listo para guardar como `USER_STORIES_ANABOT.md`.
