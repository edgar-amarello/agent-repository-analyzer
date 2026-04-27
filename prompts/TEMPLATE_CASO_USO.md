# Casos de Uso - [Nombre del Módulo]

> **Módulo:** [Nombre del Módulo]
> **Archivo:** `DOCUMENTACION_CASOS_USO/XX_NOMBRE_MODULO.md`
> **Versión:** 1.0
> **Última actualización:** YYYY-MM

---

## Índice de Casos de Uso

- [CU-XXX: Nombre del Caso de Uso 1](#cu-xxx-nombre-del-caso-de-uso-1)
- [CU-XXX: Nombre del Caso de Uso 2](#cu-xxx-nombre-del-caso-de-uso-2)

---

## Resumen Ejecutivo

<!-- Opcional: Tabla resumen cuando hay múltiples casos de uso -->

| CU | Nombre | Prioridad | Complejidad |
|----|--------|-----------|-------------|
| CU-XXX | Nombre del Caso de Uso 1 | Alta/Media/Baja | Alta/Media/Baja |
| CU-XXX | Nombre del Caso de Uso 2 | Alta/Media/Baja | Alta/Media/Baja |

---

## CU-XXX: Nombre del Caso de Uso

### Información General

| Campo | Valor |
|-------|-------|
| **ID** | CU-XXX |
| **Nombre** | Nombre descriptivo del caso de uso |
| **Actor Principal** | Intermediario de Seguros / Sistema / Desarrollador |
| **Objetivo** | Descripción clara del objetivo que se busca lograr |
| **Prioridad** | Alta (Crítico) / Media / Baja |
| **Estado** | Implementado / En desarrollo / Pendiente |
| **Complejidad** | Alta / Media / Baja |

---

### Descripción

<!-- Descripción general del caso de uso, su propósito y contexto -->

Descripción detallada de lo que hace este caso de uso, por qué es importante y cómo se relaciona con otros componentes del sistema.

**Pipeline/Flujo resumido:**
Entrada - Proceso 1 - Proceso 2 - ... - Salida

---

### Diagramas

<!-- Incluir diagramas relevantes: arquitectura, secuencia, estados -->

#### Diagrama de Arquitectura

![Diagrama de Arquitectura](DIAGRAMAS/XX_modulo_01_diagrama_arquitectura.png)

*Diagrama 1: Descripción del diagrama de arquitectura*

**Descripción de componentes:**
- **Componente 1:** Descripción de su función
- **Componente 2:** Descripción de su función
- **Componente N:** Descripción de su función

---

#### Diagrama de Secuencia

![Diagrama de Secuencia](DIAGRAMAS/XX_modulo_02_diagrama_secuencia.png)

*Diagrama 2: Descripción del diagrama de secuencia*

**Lectura del diagrama:**
- **Flechas sólidas (→):** Invocaciones síncronas (espera respuesta)
- **Flechas punteadas (⇢):** Retornos de funciones
- **Cajas de nota:** Describen las fases del proceso
- **Loop:** Iteración sobre elementos
- **Alt:** Flujo condicional (éxito vs error)

---

#### Diagrama de Estados

![Diagrama de Estados](DIAGRAMAS/XX_modulo_03_diagrama_estados.png)

*Diagrama 3: Descripción del diagrama de estados*

**Estados clave:**
- **Estado1:** Descripción del estado
- **Estado2:** Descripción del estado
- **EstadoN:** Descripción del estado

---

### Precondiciones

1. Condición previa 1 que debe cumplirse
2. Condición previa 2 que debe cumplirse
3. Condición previa N que debe cumplirse

---

### Datos de Entrada

| Campo | Tipo | Validación | Ejemplo |
|-------|------|------------|---------|
| Campo 1 | String/Number/Boolean | Reglas de validación | `valor_ejemplo` |
| Campo 2 | String/Number/Boolean | Reglas de validación | `valor_ejemplo` |
| Campo N | String/Number/Boolean | Reglas de validación | `valor_ejemplo` |

---

### Flujo Principal (Happy Path)

#### Paso 1: Descripción breve del paso

**Flujo del paso:**
1. El usuario realiza una accion (descripcion de lo que hace)
2. El sistema responde con una accion especifica
3. El sistema procede con la siguiente accion

**Actor:** Usuario/Sistema (Capa QML/JavaScript/C++)
**Referencia:** `ruta/archivo.ext:lineas`

**Descripción detallada:**
Explicación narrativa de lo que sucede en este paso, por qué es importante y cómo se conecta con el siguiente paso.

---

#### Paso 2: Descripción breve del paso

<!-- Repetir estructura para cada paso -->

**¿Qué hace este paso?**
Descripción de la funcionalidad.

**Flujo narrativo:**
1. Primera acción del flujo
2. Segunda acción del flujo
3. Resultado esperado

**Referencia:** `ruta/archivo.ext:líneas`

---

#### Sub-pasos (cuando aplique)

##### **X.1 Nombre del sub-paso**

**¿Qué hace?**
Descripción detallada.

**¿Por qué es importante?**
Justificación técnica o de negocio.

**Proceso:**
Descripción del proceso paso a paso.

**Referencia:** `ruta/archivo.ext:líneas`

---

### Postcondiciones

1. ✅ Condición que se cumple al finalizar exitosamente
2. ✅ Condición que se cumple al finalizar exitosamente
3. ✅ Condición N que se cumple al finalizar exitosamente

---

### Flujos Alternos

#### **Flujo Alterno 1: Nombre descriptivo**

**Trigger:** Descripción de la condición que activa este flujo

**Flujo:**
1. El sistema detecta la condicion alternativa
2. El sistema ejecuta la accion de respuesta
3. **Resultado:** Descripcion del resultado final

---

#### **Flujo Alterno 2: Nombre descriptivo**

**Trigger:** Descripción de la condición que activa este flujo

<!-- Repetir estructura según sea necesario -->

---

### Flujos de Excepción

#### **Excepción 1: Nombre de la excepción**

**Impacto:** Descripción del impacto en el sistema/usuario

**Flujo de manejo:**
1. El sistema detecta el error o excepcion
2. El sistema ejecuta el manejo del error
3. **Solucion:** Descripcion de la accion requerida o resolucion

---

### Reglas de Negocio

| ID | Regla | Implementación |
|---|---|---|
| RN-XXX | Descripción de la regla de negocio | `archivo.ext:línea` |
| RN-XXX | Descripción de la regla de negocio | `archivo.ext:línea` |

---

### Consideraciones Técnicas

#### **Aspecto Técnico 1**

Descripción detallada del aspecto técnico, incluyendo:
- Arquitectura utilizada
- Librerías o frameworks
- Patrones de diseño
- Advertencias de seguridad (si aplica)

```código
// Ejemplo de código relevante (si aplica)
```

**Recomendación:** Sugerencias de mejora si las hay.

---

#### **Aspecto Técnico 2**

<!-- Repetir según sea necesario -->

---

### Datos de Prueba

#### **Conjunto 1: Nombre del escenario de prueba**

| Campo | Valor |
|-------|-------|
| Campo 1 | `valor_prueba` |
| Campo 2 | `valor_prueba` |
| **Resultado Esperado** | Descripción del resultado esperado |

#### **Conjunto 2: Nombre del escenario de prueba**

| Campo | Valor |
|-------|-------|
| Campo 1 | `valor_prueba` |
| Campo 2 | `valor_prueba` |
| **Resultado Esperado** | Descripción del resultado esperado |

---

### Métricas y Performance

| Métrica | Valor Esperado | Observaciones |
|---------|----------------|---------------|
| Tiempo de respuesta | < X ms | Condiciones de medición |
| Límites del sistema | Valor máximo | Restricciones |
| Recursos utilizados | Cantidad | Notas adicionales |

---

### Referencias Técnicas

#### **Archivos Involucrados**

| Archivo | Ubicación | Propósito |
|---------|-----------|-----------|
| `archivo1.ext` | `Carpeta/` | Descripción del propósito |
| `archivo2.ext` | `Carpeta/` | Descripción del propósito |

#### **APIs Expuestas**

```cpp
// Ejemplo de APIs disponibles
Q_INVOKABLE tipoRetorno nombreFuncion(tipo param1, tipo param2);
// Retorna: descripción del retorno
```

#### **Propiedades**

```cpp
// Ejemplo de propiedades (Q_PROPERTY para Qt/QML)
Q_PROPERTY(tipo nombre READ getter WRITE setter NOTIFY signal)
```

---

**[← Volver al Índice](./00_INDICE_CASOS_USO.md)** | **[→ Siguiente: Nombre Módulo](./XX_MODULO_SIGUIENTE.md)**
