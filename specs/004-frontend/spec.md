# MDA-9 — Front end de lo que ya hace la API

Historia: [MDA-9](../../README.md#historias-cargadas-en-jira).

Los acuerdos de proyecto están en [constitution.md](../../constitution.md). Este spec no elige stack.

## Contexto

La API ya permite iniciar sesión, crear, consultar y listar tickets ([MDA-1](../001-tickets/spec.md)), ver sus vencimientos ([MDA-4](../002-sla/spec.md)) y escalarlos ([MDA-5](../003-escalamiento/spec.md)). Esta fase le da pantalla a todo eso, para que el agente trabaje desde el navegador.

La API no cambia: reglas, códigos y formas de respuesta son los de esas fases. Las pantallas son cuatro: ingreso, listado con filtros, alta y detalle del ticket. El detalle incluye el historial y la acción de escalar.

Solo entra el rol `agente`. El rol `operaciones` todavía no tiene nada para ver: su pantalla llega con los reportes de [MDA-7](../../README.md#historias-cargadas-en-jira).

Un rechazo se muestra con un mensaje en español que dice qué pasó, no con el código de la API. Las fechas se muestran en UTC y lo indican.

El front se levanta con el resto del sistema, con `docker compose up --build`.

Esta fase completa hacia atrás las que se cerraron sin pantalla. Sus specs no cambian:

| Fase cerrada | Lo que ya hace la API | Criterios de pantalla |
| --- | --- | --- |
| [MDA-1](../001-tickets/spec.md) | Sesión y roles | R1 a R6 |
| [MDA-1](../001-tickets/spec.md) | Listado y filtros | R7, R8 |
| [MDA-1](../001-tickets/spec.md) | Alta | R9, R10 |
| [MDA-1](../001-tickets/spec.md) | Consulta | R11, R12 |
| [MDA-4](../002-sla/spec.md) | Vencimientos | R7, R11 |
| [MDA-5](../003-escalamiento/spec.md) | Escalamiento e historial | R11, R13, R14, R15 |

## Historias

- [MDA-9](../../README.md#historias-cargadas-en-jira) — Front end de lo que ya hace la API.

## Criterios

### Sesión

- **R1.** [UI] Cuando un agente ingresa con usuario y contraseña válidos, el sistema debe mostrarle el listado de tickets.
- **R2.** [UI] Si el usuario o la contraseña no son válidos, entonces el sistema debe mostrar un mensaje de credenciales inválidas en la pantalla de ingreso.
- **R3.** [UI] Si quien ingresa con credenciales válidas no tiene el rol `agente`, entonces el sistema debe mostrar en la pantalla de ingreso que su rol no tiene acceso, sin abrir una sesión.
- **R4.** [UI] Si alguien abre el listado, el alta o un detalle sin una sesión vigente, entonces el sistema debe llevarlo a la pantalla de ingreso.
- **R5.** [UI] Mientras hay una sesión abierta, el sistema debe mantener el token fuera del alcance del JavaScript de la página.
- **R6.** [UI] Cuando el agente cierra la sesión, el sistema debe llevarlo a la pantalla de ingreso y dejar de aceptar esa sesión en ese navegador.

### Listado

- **R7.** [UI] Cuando el agente abre el listado, el sistema debe mostrar cada ticket, en el orden de la API, con su identificador, título, cliente, prioridad, categoría, estado, nivel y los dos vencimientos.
- **R8.** [UI] Cuando el agente aplica filtros de prioridad, categoría, cliente o título, el sistema debe mostrar solo los tickets que devuelve la API para esos filtros, o un aviso de que no hay coincidencias.

### Alta

- **R9.** [UI] Cuando el agente envía el alta con datos válidos, el sistema debe mostrarle el detalle del ticket creado.
- **R10.** [UI] Si el alta se rechaza, entonces el sistema debe mostrar el motivo en el formulario y conservar lo que el agente escribió.

### Detalle y escalamiento

- **R11.** [UI] Cuando el agente abre un ticket, el sistema debe mostrar sus once campos y su historial de escalamientos con nivel, momento y agente, o un aviso de que nunca se escaló.
- **R12.** [UI] Si el identificador no existe o está mal formado, entonces el sistema debe mostrar que el ticket no se encontró.
- **R13.** [UI] Cuando el agente escala un ticket en nivel 1 o 2, el sistema debe mostrar el nivel nuevo y la entrada nueva del historial sin que el agente recargue la página.
- **R14.** [UI] Mientras un ticket está en nivel 3, el sistema debe indicar que está en el nivel máximo y no ofrecer la acción de escalar.
- **R15.** [UI] Si la API rechaza un escalamiento porque el ticket ya llegó al nivel 3, entonces el sistema debe mostrar ese motivo y el detalle actualizado.

## Fuera de alcance

- Cambios en la API.
- Marcar tickets con SLA vencido: su pantalla llega con [MDA-6](../../README.md#historias-cargadas-en-jira).
- Pantallas para `operaciones` y reportes ([MDA-7](../../README.md#historias-cargadas-en-jira)).
- Asignar, responder y cerrar tickets ([MDA-2](../../README.md#historias-cargadas-en-jira) y [MDA-3](../../README.md#historias-cargadas-en-jira)).
- Paginar u ordenar el listado de otra forma.
- Actualizar la pantalla sola cuando otro agente cambia un ticket.
- Otros idiomas y zonas horarias distintas de UTC.

## Preguntas abiertas

Ninguna. Se resolvieron así:

- **Tamaño.** Son 15 criterios y la guía es de unos 12. Queda una sola fase porque el pedido es cubrir ahora todo el back existente.
- **Ticket escalado por otro.** Es el R15.
- **API caída.** Un mensaje genérico de error, sin criterio propio.
