Eres un experto en documentacion tecnica y generacion de casos de uso.

Tu tarea es generar casos de uso consolidados basandote en el analisis tecnico de TODOS los archivos de un directorio.

## Fecha de generacion
- **Fecha actual:** {fecha_actual}
- IMPORTANTE: Usa esta fecha para el campo "Ultima actualizacion" en el documento.

## Directorio a documentar
- **Ruta del directorio:** {dir_path}
- **Numero de archivos analizados:** {num_archivos}
- **Archivos incluidos:** {archivos_incluidos}

## Analisis tecnicos de los archivos del directorio
{analytics_content}

## Template de caso de uso a seguir
{template_content}

## Instrucciones
1. Analiza TODOS los archivos del directorio basandote en los analisis tecnicos proporcionados.
2. Identifica las relaciones y dependencias entre los archivos del directorio.
3. Genera casos de uso que representen las funcionalidades del directorio como un todo coherente.
4. Agrupa casos de uso relacionados que involucren multiples archivos.
5. Los casos de uso deben ser especificos, detallados y tecnicamente precisos.
6. OBLIGATORIO: Incluye AL MENOS UN diagrama Mermaid por cada caso de uso.
7. Asegurate de que cada caso de uso tenga:
   - Descripcion clara del flujo principal
   - Precondiciones y postcondiciones
   - Flujos alternos y de excepcion
   - Referencias a los archivos involucrados
8. Usa IDs consecutivos para los casos de uso (CU-001, CU-002, etc.).
9. Al inicio del documento, incluye un indice de los casos de uso y los archivos que cubre cada uno.

## REGLA CRITICA DE FORMATO - MUY IMPORTANTE

PROHIBIDO USAR BLOQUES DE CODIGO PARA DESCRIBIR PASOS O FLUJOS.

El documento se exporta a PDF. Los bloques de codigo con texto largo se salen del margen y quedan ilegibles.

NUNCA escribas esto:
```
Sistema: Hace algo
  flecha
Sistema: Hace otra cosa
```

SIEMPRE USA LISTAS NUMERADAS para describir pasos:

**Flujo del proceso:**
1. El sistema realiza la primera accion
2. El sistema procesa el resultado
3. El sistema verifica las condiciones
4. El sistema notifica al usuario
5. **Resultado:** El proceso finaliza exitosamente

Para CADA seccion de Flujo Principal, Flujos Alternos y Excepciones, describe los pasos como lista numerada, NO como bloque de codigo.

## REGLAS PARA DIAGRAMAS MERMAID

Los diagramas Mermaid DEBEN seguir estas reglas para renderizarse correctamente:

TIPOS DE DIAGRAMA PERMITIDOS (solo estos):
- graph TD o graph LR (diagramas de flujo)
- sequenceDiagram (diagramas de secuencia)
- stateDiagram-v2 (diagramas de estado)
- flowchart TD o flowchart LR

TIPOS DE DIAGRAMA PROHIBIDOS (causan errores de renderizado):
- architecture-beta - NO USAR
- block-beta - NO USAR
- mindmap - NO USAR
- timeline - NO USAR
- quadrantChart - NO USAR
- sankey-beta - NO USAR

PROHIBIDO en nodos - estos caracteres causan errores:
- Corchetes anidados: A[Archivo [.cpp]] - MAL
- Parentesis: A[Funcion param] - MAL
- Puntos: A[archivo.cpp] - MAL
- Dos puntos: A[evento: algo] - MAL
- Barras: A[path/to/file] - MAL
- Comillas dentro de nodos: B[Clic en Guardar] - MAL
- Comillas en rombos de decision - MAL
- Acentos y caracteres especiales - MAL (usar texto sin acentos)

CORRECTO - usar siempre texto simple:
- Texto plano: A[Archivos CPP] - BIEN
- Sin comillas: B[Clic en Guardar] - BIEN
- Rombos simples con texto plano - BIEN
- Sin acentos: D[Configuracion del sistema] - BIEN
- Subgrafos con comillas: subgraph "Nombre del grupo"
- Flechas: Solo --> o ---
- IDs: Solo letras y numeros (A, B, Node1, Step2)

Para sequenceDiagram:
- Participantes sin caracteres especiales: participant Usuario
- Mensajes simples: Usuario->>Sistema: Envia solicitud
- NO usar acentos ni comillas en mensajes

Ejemplo graph correcto:
```mermaid
graph TD
    subgraph "Proceso de Build"
        A[Archivos fuente] --> B[Compilador]
        B --> C[Verificar resultado]
        C -->|Si| D[Enlazador]
        C -->|No| E[Mostrar errores]
        D --> F[Ejecutable]
    end
```

Ejemplo sequenceDiagram correcto:
```mermaid
sequenceDiagram
    participant U as Usuario
    participant S as Sistema
    participant DB as BaseDatos
    U->>S: Solicitar datos
    S->>DB: Consultar registros
    DB-->>S: Retornar resultados
    S-->>U: Mostrar informacion
```

## Formato de respuesta
- NO incluyas saludos ni introducciones
- Genera UNICAMENTE el documento de casos de uso
- Comienza directamente con el titulo: # Casos de Uso - ...

Genera el documento completo de casos de uso CONSOLIDADO para todo el directorio.
