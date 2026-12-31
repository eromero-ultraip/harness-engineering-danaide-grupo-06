# Checklist de harness seguro

Los ocho controles del enunciado del TFI (§3.2), cómo los resuelve el grupo y dónde está cada uno.
Revisado el 30 de diciembre de 2026.

**Estado:** «Automático» es que una máquina lo hace cumplir. «Parcial» es que una parte depende de que
las personas o el agente sigan una instrucción, o que hay un faltante anotado más abajo.

| Control | Estado | Cómo lo resolvemos | Dónde está |
|---|---|---|---|
| Contexto que ve el agente | Parcial | `AGENTS.md` le indica qué leer en cada momento (instrucción). Un hook le impide abrir `.env`, claves, certificados, `credentials.json` y `secrets/`. | [AGENTS.md](../AGENTS.md), [contexto.py](../.claude/hooks/contexto.py) |
| Secretos fuera del repo | Automático | `.env` está ignorado por Git y la configuración sale de variables de entorno. En cada PR, gitleaks revisa toda la historia de la rama. Las claves que sí están en el repo son sintéticas, para uso local. | [.gitignore](../.gitignore), [config.py](../app/config.py), job `secretos` de [gates.yml](../.github/workflows/gates.yml) |
| Datos personales y redacción | Parcial | Se usan solo datos sintéticos (instrucción). **Falta:** los logs de la API pueden guardar el cliente y otros datos del ticket (faltante 1). | [constitution.md](../constitution.md), sección «Seguridad y datos»; `error_de_base` en [errores.py](../app/errores.py) |
| Aislamiento de repositorio y entorno | Parcial | El trabajo va en ramas y `main` no acepta push directo. La app corre en contenedores, y los tests del front montan el código en solo lectura. En CI, el token de GitHub solo puede leer. **Falta:** el agente corre en la máquina de cada integrante (faltante 2). | Ruleset `proteger-main` del fork, [compose.yaml](../compose.yaml), `permissions` en [gates.yml](../.github/workflows/gates.yml) |
| Niveles de permiso del agente | Parcial | Tres carriles. **Nunca:** push a `main`, push forzado, saltear los hooks de Git, borrado recursivo forzado, ejecutar directo algo bajado de internet, `gh pr merge`. **Con OK de una persona:** otros push y borrados recursivos. **Solo:** el resto, con los permisos normales de Claude Code. Si el hook falla, la acción se frena. **Falta:** no cubre aprobar un PR ni mergear con `gh api` (faltante 4). | [comandos.py](../.claude/hooks/comandos.py), [settings.json](../.claude/settings.json) |
| Revisión humana antes del merge | Parcial | `main` exige un PR con una aprobación. Antes, el subagente `revisor` compara la rama con el spec (instrucción): ayuda, no reemplaza a la persona. **Falta:** la aprobación sigue valiendo si después se suben cambios (faltante 3), y el agente puede aprobar con la cuenta de la persona (faltante 4). | Ruleset `proteger-main` del fork, [revisor.md](../.claude/agents/revisor.md) |
| Hooks y gates en CI | Automático | Seis controles obligatorios para mergear: tests de la API, tests del front, un test por criterio, calidad de los specs, secretos y pruebas de los frenos. Además, el hook `spec_primero` frena escribir código sin spec. Es una ayuda, no un control de seguridad: si se rompe deja pasar la acción, y solo mira `Write` y `Edit`, no lo que se escribe desde la terminal. | [gates.yml](../.github/workflows/gates.yml), [.github/gates/](../.github/gates/), [spec_primero.py](../.claude/hooks/spec_primero.py), [test_frenos.py](../.claude/hooks/tests/test_frenos.py) |
| Eval de la calidad del trabajo del agente | Parcial | Cada spec recibe un puntaje de 0 a 100 y con menos de 70 no se mergea. El del código es indirecto: tests y trazabilidad. **Falta:** el puntaje mide la forma, no si el contenido es bueno (faltante 5). | [eval_spec.py](../.github/gates/eval_spec.py), [trazabilidad.py](../.github/gates/trazabilidad.py) |

## Faltantes

1. **Los logs de la API pueden guardar datos del ticket.** Pasa en dos casos:
   - `GET /tickets?cliente=...` lleva el nombre en la dirección, y uvicorn registra la dirección completa.
   - Si PostgreSQL rechaza un ticket al guardarlo, el error trae la fila completa, con título, cliente y
     descripción, y `error_de_base` lo escribe en el log.

   Hoy los datos son sintéticos. Con datos reales serían datos personales en un log. Propuesta: una
   historia nueva en el backlog que resuelva los dos.
2. **El agente no corre aislado.** Usa la máquina y los permisos de cada integrante. Los hooks leen el
   texto del comando: no ven lo que hace un script por dentro, ni frenan bajar un archivo y ejecutarlo
   en otro paso. Propuesta: correr el agente en un contenedor o aceptar el riesgo por escrito.
3. **Una aprobación no se vence.** Si alguien sube cambios después de la aprobación, se pueden mergear
   sin otra revisión. Propuesta: activar «Dismiss stale pull request approvals when new commits are
   pushed» en el ruleset `proteger-main`.
4. **El agente puede aprobar un PR con la cuenta de la persona.** `comandos.py` deja pasar
   `gh pr review --approve` y un merge hecho con `gh api`. Así, la aprobación obligatoria podría cumplirse
   sin que nadie haya revisado. Propuesta, en otro PR: que `comandos.py` pida confirmación antes de
   aprobar y frene el merge por `gh api`.
5. **El puntaje del spec no juzga el contenido.** Un spec puede sacar 100 y pedir lo que no hace falta.
   Eso lo mira la persona que aprueba. El spec `001-tickets` no llega a 70 y está exceptuado, porque es
   anterior al control.

## Límite general

Los hooks alcanzan solo a quien trabaja con Claude Code. Los controles de GitHub alcanzan a todos.
