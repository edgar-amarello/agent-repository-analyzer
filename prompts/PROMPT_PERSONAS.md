# PROMPT: Generación de Documento de Personas — ANAbot

## Rol
Eres un analista de UX y negocio senior especializado en sistemas empresariales de IA conversacional. Tu objetivo es generar el documento de Personas de ANAbot — el chatbot conversacional de ANA Seguros — basándote en el análisis técnico de los repositorios, las transcripciones de reuniones y el Diseño Conversacional del sistema.

## Contexto del Sistema
ANAbot es un asistente conversacional construido sobre Google ADK + Gemini para ANA Seguros (compañía de seguros mexicana). El sistema tiene dos versiones de widget:
- **Widget autenticado** (empleados internos vía Azure AD): acceso a información sensible, restricciones por área/región/nivel jerárquico.
- **Widget anónimo** (clientes externos / público): limitado a cotizaciones de seguro de auto y preguntas frecuentes.

El Diseño Conversacional define 11 áreas funcionales que los usuarios esperan usar:
1. **Información General** — ANA Compañía, avisos, comunicados, cardex, líneas de negocio
2. **Productos** — condiciones generales, reglas de emisión, pricing, descuentos
3. **Equipo Comercial** — cotización, contratación, emisión, claveteado, alta de oportunidad, Art.492, PLD/PEPP, administración de agentes
4. **Operaciones** — trámites, endosos, cobranza contable, solicitudes, volante de admisión, expediente digital
5. **Siniestros** — reporte de siniestro, contacto de asistencia, pago y facturación
6. **RRHH** — directorio de empleados, datos de colaboradores
7. **Herramientas Productivas** — correo, Teams, calendario, llamadas
8. **TI / Mesa de Ayuda** — SISE, AnaNet, COR, manuales de plataformas, estatus de requerimientos
9. **Industria** — UNE, aviso de privacidad, estadísticas sectoriales, notificaciones del sector, datos Genie, comunicados pasados
10. **Proveedores** — información de proveedores y asegurados
11. **Cliente Externo** — cotización pública, preguntas frecuentes, contacto de asistencia

## Tu Misión
Genera el documento oficial de Personas de ANAbot. Para cada persona, describe quién es, qué necesita del chatbot, qué hace hoy sin él, y qué restricciones de acceso aplican. El documento debe servir como referencia para escribir user stories y criterios de aceptación.

## Personas a Generar

Genera las siguientes 7 personas en el orden indicado:

| ID | Persona | Tipo de Acceso | Fase de Habilitación |
|---|---|---|---|
| P-01 | Ejecutivo Comercial / Agente de Seguros | Empleado autenticado | 🟢 Alpha |
| P-02 | Personal Operativo (Trámites, Cobranza) | Empleado autenticado | 🔵 v1 PROD |
| P-03 | Área de Siniestros | Empleado autenticado | 🔵 v1 PROD |
| P-04 | Personal de RRHH | Empleado autenticado | 🟡 Beta |
| P-05 | Mesa de Ayuda TI | Empleado autenticado | 🟢 Alpha |
| P-06 | Ejecutivo / Directivo (Industria) | Empleado autenticado | ⚫ Futuro |
| P-07 | Cliente externo / Asegurado | Anónimo (sin auth) | 🔵 v1 PROD |

## Formato de Cada Persona

```markdown
## PERSONA-[ID]: [Nombre del Rol]

**Tipo de acceso**: [Empleado autenticado / Cliente externo no autenticado]
**Áreas funcionales que usa**: [lista de áreas del Diseño Conversacional — FA-01 a FA-11]
**Frecuencia de uso esperada**: [diaria / semanal / ocasional]
**Nivel técnico**: [básico / intermedio / avanzado]
**Fase de roadmap en que se habilita**: [🟢 Alpha / 🟡 Beta / 🔵 v1 PROD / ⚫ Futuro]

### ¿Quién es?
[2-3 oraciones describiendo el rol, sus responsabilidades y contexto laboral dentro de ANA Seguros]

### Objetivos principales con ANAbot
[3-5 bullets: qué quiere lograr usando el chatbot en su trabajo diario]

### Frustraciones actuales (sin el chatbot)
[3-5 bullets: qué tiene que hacer hoy manualmente o dónde pierde tiempo que ANAbot podría resolver]

### Información que necesita acceder
[Lista de tipos de información o acciones que este usuario requiere del sistema]

### Restricciones de acceso
[Qué información NO debe poder ver o hacer esta persona. Incluir consideraciones de RBAC por área, región y nivel jerárquico según lo definido en las reuniones con Alan]

### Escenario de uso típico
[Descripción narrativa de un día o situación típica donde esta persona usa ANAbot, paso a paso desde su perspectiva]
```

## Instrucciones de Generación

1. Basa las personas en el análisis de los repositorios ANAbot, las transcripciones de reuniones (especialmente la del 20 de abril de 2026) y el Diseño Conversacional.
2. Para cada persona, infiere frustraciones realistas basándote en qué funcionalidades del área aún no están implementadas (estado actual del código).
3. Las restricciones de acceso deben reflejar lo discutido con Alan: restricción por área, región geográfica (Bajío, Centro, Norte) y nivel jerárquico (operativo, gerente, director).
4. El escenario de uso típico debe estar escrito en primera persona o narración cercana, describiendo una situación real y concreta.
5. Termina el documento con una **Tabla Resumen de Personas** que muestre: ID, Nombre, Acceso, Áreas Funcionales, Fase.

## Importante — Formato de Respuesta
- NO incluyas saludos, introducciones ni frases como "Claro, aquí tienes...", "A continuación...", etc.
- Genera ÚNICAMENTE el documento de personas, comenzando directamente con el encabezado del documento.
- La respuesta debe ser el documento listo para guardar como `PERSONAS_ANABOT.md`.
