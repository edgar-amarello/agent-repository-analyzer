# User Story: [US-FA##-##] — [Título]

**Sistema**: ANAbot — Asistente Conversacional ANA Seguros
**Fecha de creación**: [YYYY-MM-DD]
**Versión**: 1.0

---

## Identificación

| Campo | Valor |
|---|---|
| **ID** | US-[FA-ID]-[##] |
| **Área Funcional** | [FA-01 … FA-11] — [Nombre del área] |
| **Personas** | [P-01, P-03, ...] |
| **Fase de Roadmap** | [🟢 Alpha / 🟡 Beta / 🔵 v1 PROD / ⚫ Futuro] |
| **Prioridad** | [Alta / Media / Baja] |
| **Requiere Autenticación** | [Sí — empleado / No — público] |

---

## Historia de Usuario

**Como** [nombre de la persona y su rol],
**quiero** [acción concreta y específica que puede realizar con el chatbot],
**para** [objetivo de negocio medible o beneficio concreto].

---

## Criterios de Aceptación

- [ ] **CA-01**: [El chatbot responde / realiza / muestra — descripción concreta y verificable]
- [ ] **CA-02**: [criterio de happy path adicional]
- [ ] **CA-03**: [criterio de caso de error — qué pasa si la información no está disponible o el servicio falla]
- [ ] **CA-04**: [criterio de seguridad/acceso si aplica — qué pasa si el usuario no tiene permiso]

---

## Estado Actual en el Código

| Campo | Valor |
|---|---|
| **Implementación** | [✅ Implementado / ⚠️ Parcial / ❌ No implementado / 🔴 Roto / — Fuera de scope] |
| **Agente responsable** | [nombre del LlmAgent] |
| **Herramienta (Tool)** | [nombre de FunctionTool / AgentTool / MCPToolset] |
| **MCP Server** | [mcp-jira / mcp-claveteo / mcp-salesforce / N/A] |
| **Datastore** | [Firestore / Vertex AI RAG / Cloud SQL / Redis / N/A] |

### Notas Técnicas
[Observaciones del análisis de código relevantes para esta story: bugs encontrados, gaps de implementación, deuda técnica relacionada]

---

## Flujo de Conversación Esperado

```
Usuario: [mensaje del usuario — ejemplo realista en español]

ANAbot: [respuesta esperada del chatbot]

Usuario: [posible follow-up]

ANAbot: [respuesta de seguimiento]
```

---

## Escenario de Error

```
Usuario: [mensaje del usuario que trigger un error o edge case]

ANAbot: [respuesta apropiada ante el error — sin romper la experiencia]
```

---

## Dependencias

- **Prerequisitos técnicos**: [qué debe estar configurado/desplegado para que esta story funcione]
- **Datos necesarios**: [qué información debe existir en el knowledge base, Firestore, o servicios externos]
- **Stories relacionadas**: [IDs de otras stories que deben completarse antes o después]

---

## Notas de Aceptación

> [Notas adicionales para el equipo de QA o el cliente sobre cómo validar esta story durante una demostración]

---

*Documento generado por el sistema Agent-Analyzer para el proyecto ANAbot — ANA Seguros*
