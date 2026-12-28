---
name: siguiente-fase
description: Arranca la próxima fase del backlog. Toma la primera casilla sin marcar de specs/backlog.md, crea la rama de la fase, entrevista al equipo y escribe specs/NNN-<slug>/spec.md con criterios EARS de API y de pantalla. Usar cuando el equipo pide "¿qué sigue?", "arrancá la próxima fase" o "spec de la fase siguiente".
disable-model-invocation: true
---

# Siguiente fase

Arranca una fase nueva, del backlog al spec. **No planifica ni escribe código**: termina cuando el
spec está escrito y el equipo lo revisó. El front y sus tests se definen acá como criterios `[UI]` y
se construyen en las tareas de la misma fase, después de la aprobación.

En este repo: specs en `specs/NNN-<tema>/` (la primera es `001-tickets`), ramas `MDA-n-<tema>`
desde `main` del fork (`origin`), historias en la sección «Historias cargadas en Jira» del README.

## Pasos

1. **Fase.** Leer `specs/backlog.md`. La fase es la primera casilla sin marcar (`- [ ]`). Anotar su
   historia `MDA-n` y su título. Si la fase anterior tiene una rama abierta sin mergear, avisar y
   frenar.
2. **Historia.** Leer la historia `MDA-n`:
   - si está conectado el MCP de GitHub, leer el issue cuyo título empieza con `MDA-n`;
   - si no, leer la sección «Historias cargadas en Jira» del `README.md`.
3. **Rama.** Desde la rama base del grupo (`main`, actualizada con `git pull origin main`):
   si ya existe una rama `MDA-n-...` de esta fase, usarla; si no,
   `git switch -c MDA-n-<slug>` (slug corto en minúsculas, con guiones). Si no está claro cuál es la
   rama base, preguntar.
4. **Contexto.** Leer `constitution.md` y los specs de las fases ya cerradas, para no repetir lo que
   ya está acordado ni contradecirlo. Si existe `frontend/`, mirar qué pantallas hay: la fase suma o
   cambia las suyas.
5. **Entrevista.** Hacer **una pregunta por vez**, como máximo cinco, solo sobre lo que la historia
   no resuelve. Si la historia no dice qué ve o hace la persona en pantalla, una de las preguntas es
   esa. Las preguntas de stack van a la constitución y las de diseño técnico van al plan:
   no se preguntan acá.
6. **Spec.** Escribir `specs/NNN-<slug>/spec.md` (NNN = siguiente número libre en `specs/`) con
   esta estructura:

   ```markdown
   # MDA-n — <título>

   Historia: <link al issue o al README>.

   ## Contexto
   ## Historias
   ## Criterios
   - **R1.** <EARS: When / While / If ... then / Where / The system shall ...>
   - **R2.** [UI] <EARS: lo que la persona ve o puede hacer en el navegador>
   ## Fuera de alcance
   ## Preguntas abiertas
   ```

   Un solo «shall» por criterio. Ids `R1`, `R2`, ... correlativos. Si un criterio no se puede testear,
   reescribirlo o pasarlo a «Preguntas abiertas».

   **Pantalla.** Todo lo que la fase suma a la API y una persona usa tiene al menos un criterio
   `[UI]`: el camino correcto y los rechazos que esa persona puede provocar. La marca va justo
   después del id. Un criterio `[UI]` dice qué se ve, no cómo está armado (nada de componentes ni
   estilos) y no repite la regla de la API. Incluir solo la pantalla de esta fase: la de una historia
   futura se escribe con esa historia. Si la fase no tiene nada que mostrar, agregar en «Contexto» una
   línea `Sin pantalla: <motivo>`; sin criterios `[UI]` ni esa línea, la fase no se puede cerrar.
7. **Backlog.** En la línea de la fase en `specs/backlog.md`, sumar `→ [spec](NNN-<slug>/spec.md)`.
   No marcar la casilla: eso lo hace `cerrar-fase`.
8. **Cierre.** Mostrar el spec y la lista de preguntas abiertas. Commit
   `MDA-n: spec de <título>` y **frenar**. El plan arranca cuando una persona del equipo aprueba el
   spec.

## Después de la aprobación

El plan y las tareas siguen [AGENTS.md](../../../AGENTS.md): `plan.md` decide el back y el front, y
`tasks.md` tiene, por cada criterio `[UI]`, una tarea con su test de Playwright antes que la pantalla.

## Tamaño

Si el spec pasa de unos 12 criterios, proponer partir la fase en dos y anotar la segunda en el
backlog, debajo de la actual.
