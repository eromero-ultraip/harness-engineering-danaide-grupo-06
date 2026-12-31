# AGENTS.md

## Qué es

Mesa de Ayuda: API de tickets de soporte con SLA y escalamiento, con su front web. Los acuerdos del proyecto
(misión, stack, calidad, seguridad, forma de trabajo) están en [constitution.md](constitution.md):
leela antes de proponer cambios.

## Dónde está cada cosa

| Ruta | Qué es | Cuándo leerlo |
| --- | --- | --- |
| `specs/backlog.md` | Orden de las fases (`MDA-n`) | Al arrancar o cerrar una fase |
| `specs/NNN-<tema>/spec.md` | Criterios `R<n>` de la fase | Antes de tocar código de la fase |
| `specs/NNN-<tema>/plan.md`, `tasks.md` | Decisiones y tareas `T<n>` con su test | Antes de cada tarea |
| `app/` | La API (FastAPI + SQLAlchemy) | Al implementar una tarea |
| `tests/` | pytest; fixture `cliente` en `conftest.py` | Al escribir el test de una tarea de API |
| `frontend/` | El front (Next.js App Router, TypeScript) | Al implementar una tarea `[UI]` |
| `frontend/e2e/` | Tests de pantalla con Playwright (`*.spec.ts`) | Al escribir el test de una tarea `[UI]` |
| `.claude/skills/` | Skills `siguiente-fase` y `cerrar-fase` | Al empezar o cerrar una fase |
| `.claude/agents/` | Subagente `revisor` | Antes de abrir un PR |
| `.claude/hooks/`, `.claude/settings.json` | Hook `spec_primero`: frena editar código fuera de una rama `MDA-n` o sin su spec | Si un `Write`/`Edit` aparece bloqueado |
| `.github/workflows/gates.yml`, `.github/gates/` | Controles que corren en cada PR: tests, trazabilidad, eval del spec y secretos | Si un control da rojo en el PR |
| `docs/` | Checklist de harness seguro y material de la cursada (MCP de GitHub) | Si cambia un control del harness |

## Cómo se corre

- Base para los tests locales: `docker compose up -d db` (Postgres en `localhost:5432`).
- Tests (Windows, con el venv): `.venv/Scripts/python -m pytest -q`
- Tests en el contenedor: `docker compose exec api pytest`
- Tests de componentes: `npm --prefix frontend test` (Vitest).
- Tests de pantalla: `docker compose up -d --build --wait` y `npm --prefix frontend run e2e` (Playwright).
  No correrlos a la vez que pytest: usan la misma base y pytest borra los tickets.
- App completa: `docker compose up --build` (front en http://localhost:3000, Swagger en http://localhost:8000/docs).
- Lint: no hay lint configurado.

## Cómo trabajamos

- Una rama por fase desde `main`: `MDA-n-<tema>` (ej. `MDA-1-tickets`).
- Por tarea: test primero, verlo fallar, código, verde. Un commit por tarea:
  `MDA-n T<k>: <qué hace, en presente>`.
- Cada fase entrega back y front. Un criterio de pantalla lleva la marca `[UI]` en el spec:
  `- **R7.** [UI] Cuando el agente...`. Si la fase no tiene pantalla, el spec lleva una línea
  `Sin pantalla: <motivo>`.
- El plan y las tareas cubren las dos partes: cada criterio `[UI]` tiene una tarea con su test de
  Playwright, que se escribe y se ve fallar antes que la pantalla.
- Test de API: `test_r<n>_<qué verifica>` en `tests/`. Test de pantalla: `test('r<n>: <qué verifica>')`
  en `frontend/e2e/`. El `<n>` es el del criterio que cubre.
- Los tests de una fase van en archivos propios que nombran la fase en sus primeras cinco líneas
  (`# MDA-6` o `// MDA-6`; vale la primera que aparece): los `R<n>` se repiten entre fases y el cierre solo cuenta esos archivos.
- Antes del PR: correr el subagente `revisor` y después `/cerrar-fase`.
- El PR va al `main` **del fork** (`eromero-ultraip/harness-engineering-danaide-grupo-06`),
  no al repo de la cursada. Lo revisa y mergea otra persona del grupo; el agente no mergea.

## Qué no se toca

- `constitution.md`: solo con acuerdo del equipo.
- La casilla de `specs/backlog.md`: la marca `verificar_cierre.py`, nunca a mano.
- El spec de una fase ya aprobada sin avisar al equipo.
- `.env`, secretos y credenciales: nunca al repo. Los hooks `contexto` y `comandos` frenan abrirlos, el push a `main` y los borrados forzados.
