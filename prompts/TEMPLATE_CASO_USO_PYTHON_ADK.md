# Casos de Uso — [Nombre del Agente / Módulo ADK]

> **Sistema:** ANAbot — Asistente Conversacional ANA Seguros
> **Módulo:** [Nombre del Agente o Componente]
> **Archivo:** `DOCUMENTACION_CASOS_USO/XX_NOMBRE_MODULO.md`
> **Versión:** 1.0
> **Última actualización:** YYYY-MM

---

## Índice de Casos de Uso

- [CU-XXX: Nombre del Caso de Uso 1](#cu-xxx-nombre-del-caso-de-uso-1)
- [CU-XXX: Nombre del Caso de Uso 2](#cu-xxx-nombre-del-caso-de-uso-2)

---

## Resumen Ejecutivo

| CU | Nombre | Área Funcional | Persona | Fase | Prioridad |
|----|--------|----------------|---------|------|-----------|
| CU-XXX | Nombre del Caso de Uso 1 | FA-0X — Área | P-0X | 🟢 Alpha | Alta |
| CU-XXX | Nombre del Caso de Uso 2 | FA-0X — Área | P-0X | 🔵 PROD | Media |

---

## CU-XXX: Nombre del Caso de Uso

### Información General

| Campo | Valor |
|-------|-------|
| **ID** | CU-XXX |
| **Nombre** | Nombre descriptivo del caso de uso |
| **Área Funcional** | FA-0X — [Nombre del área del Diseño Conversacional] |
| **Actor Principal** | [Persona: Ejecutivo Comercial / Personal Operativo / Área Siniestros / RRHH / Mesa Ayuda TI / Directivo / Cliente Externo] |
| **Objetivo** | Descripción clara del objetivo que el usuario logra con este caso de uso |
| **Prioridad** | Alta / Media / Baja |
| **Estado** | ✅ Implementado / ⚠️ Parcial / ❌ No implementado / 🔴 Roto |
| **Fase de Roadmap** | 🟢 Alpha / 🟡 Beta / 🔵 v1 PROD / ⚫ Futuro |
| **Requiere Autenticación** | Sí — empleado (Azure AD JWT) / No — público |

### Precondiciones

1. [Condición 1 que debe cumplirse antes de iniciar — ej: usuario autenticado en widget]
2. [Condición 2 — ej: información disponible en knowledge base / Firestore / servicio externo]
3. [Condición 3 — ej: servicio MCP disponible y autenticado]

### Flujo Principal de Conversación (Happy Path)

| Paso | Actor | Acción |
|------|-------|--------|
| 1 | Usuario | [Escribe mensaje en el widget — ejemplo realista en español] |
| 2 | ANAbot (Orquestador) | [Identifica el intent y delega al agente o herramienta correspondiente] |
| 3 | [Agente/Tool] | [Ejecuta la herramienta: describe qué consulta o acción realiza] |
| 4 | [Servicio externo o Datastore] | [Devuelve la información o ejecuta la operación] |
| 5 | ANAbot | [Formula la respuesta en lenguaje natural y la muestra al usuario] |
| 6 | Usuario | [Recibe la respuesta y puede hacer una pregunta de seguimiento] |

### Arquitectura ADK Involucrada

| Componente | Tipo | Descripción |
|---|---|---|
| [Nombre del Agente] | LlmAgent | [Propósito del agente en este caso de uso] |
| [Nombre de la Tool] | FunctionTool / AgentTool / MCPToolset | [Qué hace esta herramienta en este caso] |
| [MCP Server] | mcp-jira / mcp-claveteo / mcp-salesforce | [Si aplica: qué operación MCP se invoca] |
| [Datastore] | Firestore / Vertex AI RAG / Redis / Cloud SQL | [Qué datos se consultan o persisten] |
| [Callback] | before_model / before_tool / before_agent | [Si aplica: qué callback se activa y para qué] |

### Flujo Técnico (Secuencia ADK)

```
Widget (Preact) → anabot-api (FastAPI + JWT)
  → ADK Runner → Router Agent (LlmAgent)
    → [Agente especializado / Tool]
      → [Servicio externo: URL / MCP Server]
        → Respuesta → Estado de sesión (Firestore/Redis)
          → Respuesta al usuario (streaming)
```

### Flujos Alternativos y Excepciones

| ID | Condición | Respuesta del Sistema |
|----|-----------|----------------------|
| FA-1 | [Usuario no tiene permisos para esta información] | [ANAbot indica que no tiene acceso a esa información y sugiere contactar al área correspondiente] |
| FA-2 | [El servicio externo no está disponible] | [ANAbot indica el problema y ofrece alternativa o escalamiento] |
| FA-3 | [La información solicitada no está en la base de conocimiento] | [ANAbot responde honestamente que no tiene esa información y sugiere dónde obtenerla] |
| FA-4 | [Input del usuario es ambiguo o incompleto] | [ANAbot hace una pregunta de aclaración antes de proceder] |

### Postcondiciones

1. [Estado del sistema después de completar el caso de uso — ej: conversación guardada en Firestore]
2. [Efecto en el usuario — ej: usuario obtuvo la información o completó la tarea]
3. [Efectos en sistemas externos — ej: ticket creado en Jira, cotización registrada]

### Ejemplo de Conversación

```
Usuario: [mensaje realista del usuario en español]

ANAbot: [respuesta del chatbot — natural, concisa, corporativa]

Usuario: [posible pregunta de seguimiento]

ANAbot: [respuesta de seguimiento]
```

### Estado de Implementación Actual

| Componente | Estado | Observaciones |
|---|---|---|
| Intent detection (Router Agent) | [✅ / ⚠️ / ❌ / 🔴] | [Nota técnica del análisis de código] |
| [Tool específica] | [✅ / ⚠️ / ❌ / 🔴] | [Nota técnica] |
| [Integración MCP / servicio] | [✅ / ⚠️ / ❌ / 🔴] | [Nota técnica] |
| [Knowledge base / datos] | [✅ / ⚠️ / ❌ / 🔴] | [Nota técnica] |

### Notas Técnicas y Deuda

> [Observaciones del análisis de código: bugs encontrados relacionados, deuda técnica, discrepancias entre lo diseñado y lo implementado]

---

*Documento generado por el sistema Agent-Analyzer para el proyecto ANAbot — ANA Seguros*
