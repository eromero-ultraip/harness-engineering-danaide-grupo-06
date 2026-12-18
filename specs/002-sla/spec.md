# MDA-4 — SLA por prioridad: vencimientos de primera respuesta y de resolución

Historia: [MDA-4](../../README.md#historias-cargadas-en-jira).

Los acuerdos de proyecto están en [constitution.md](../../constitution.md). Este spec no elige stack.

## Contexto

Cada prioridad tiene un plazo de primera respuesta y un plazo de resolución. Al crear un ticket, el sistema anota el momento del alta y calcula los dos vencimientos sumando los plazos de su prioridad. Con eso, la fase de SLA vencido ([MDA-6](../../README.md#historias-cargadas-en-jira)) puede saber cuándo venció cada uno.

Esta fase solo calcula y muestra los vencimientos. Todavía no se puede responder ni cerrar un ticket, así que nada detiene el reloj: eso queda para [MDA-8](../../README.md#historias-cargadas-en-jira).

Plazos, en horas corridas (24x7, sin descontar noches, fines de semana ni feriados):

| Prioridad | Primera respuesta | Resolución |
| --- | --- | --- |
| `urgente` | 1 h | 4 h |
| `alta` | 4 h | 24 h |
| `media` | 8 h | 72 h |
| `baja` | 24 h | 120 h |

El ticket suma tres campos: `creado`, `vence_primera_respuesta` y `vence_resolucion`. Se escriben en ISO 8601, en UTC, al segundo y con sufijo `Z`, por ejemplo `2026-12-18T14:05:09Z`. `creado` es el momento del alta truncado al segundo, y los vencimientos se calculan desde ese valor truncado.

Crear, consultar y listar siguen con las reglas de autenticación y rol de [MDA-1](../001-tickets/spec.md). Esta fase no agrega códigos de rechazo.

**Cambio sobre MDA-1.** El R29 de MDA-1 fija que el ticket tiene exactamente ocho campos. El R7 de este spec reemplaza esa parte del R29: ahora el ticket tiene once campos. El resto del R29 queda igual: el listado sin envoltura y la forma de la sesión. Hay que avisar al equipo, porque cambia una fase ya aprobada.

## Historias

- [MDA-4](../../README.md#historias-cargadas-en-jira) — SLA por prioridad: vencimientos de primera respuesta y de resolución. Partida en el backlog: detener el reloj pasa a MDA-8.

## Criterios

- **R1.** Cuando un agente autenticado crea un ticket, el sistema debe guardar en `creado` el momento del alta en UTC, truncado al segundo.
- **R2.** Cuando un agente autenticado crea un ticket, el sistema debe fijar `vence_primera_respuesta` en `creado` más el plazo de primera respuesta que la tabla de plazos le da a su prioridad.
- **R3.** Cuando un agente autenticado crea un ticket, el sistema debe fijar `vence_resolucion` en `creado` más el plazo de resolución que la tabla de plazos le da a su prioridad.
- **R4.** El sistema debe sumar los plazos en horas corridas, sin descontar noches, fines de semana ni feriados. Un ticket `urgente` creado un sábado a las 23:30:00Z vence en primera respuesta el domingo a las 00:30:00Z.
- **R5.** Cuando un agente autenticado consulta o lista tickets, el sistema debe devolver `creado`, `vence_primera_respuesta` y `vence_resolucion` con los mismos valores que fijó el alta, aunque haya pasado el tiempo.
- **R6.** El sistema debe escribir `creado`, `vence_primera_respuesta` y `vence_resolucion` con el formato `AAAA-MM-DDTHH:MM:SSZ`, en UTC, sin fracciones de segundo.
- **R7.** El ticket que devuelven el alta, la consulta y el listado debe tener exactamente `id`, `titulo`, `cliente`, `descripcion`, `prioridad`, `categoria`, `estado`, `nivel`, `creado`, `vence_primera_respuesta` y `vence_resolucion`.
- **R8.** Si el alta trae `creado`, `vence_primera_respuesta` o `vence_resolucion`, entonces el sistema debe rechazar la creación con `campo_no_permitido`.
- **R9.** Cuando pasa un vencimiento, el sistema debe conservar sin cambios el `estado` y el `nivel` del ticket.

## Fuera de alcance

- Marcar un ticket con SLA vencido y escalarlo ([MDA-6](../../README.md#historias-cargadas-en-jira)).
- Detener el reloj con la primera respuesta o el cierre ([MDA-8](../../README.md#historias-cargadas-en-jira)).
- Cambiar la prioridad de un ticket y recalcular sus vencimientos.
- Horario hábil, feriados y zonas horarias distintas de UTC.
- Configurar los plazos desde la API. Son fijos.
- Filtrar u ordenar el listado por vencimiento.
- Reportes de cumplimiento ([MDA-7](../../README.md#historias-cargadas-en-jira)).

## Preguntas abiertas

- **Aviso por el R29 de MDA-1.** ¿El equipo está de acuerdo con que MDA-4 reemplace la forma del ticket del R29 de MDA-1? ¿Se anota el cambio en `001-tickets/spec.md` o alcanza con dejarlo escrito acá? El test del R29 de MDA-1 se va a tener que actualizar.
- **Tickets anteriores al cambio.** Una base que ya tenga tickets de MDA-1 no tiene `creado`. Los datos son sintéticos: ¿alcanza con recrear la base, o esos tickets tienen que conservarse con algún valor?
