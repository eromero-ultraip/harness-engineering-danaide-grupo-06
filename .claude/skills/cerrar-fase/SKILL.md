---
name: cerrar-fase
description: Cierra la fase en curso. Verifica que cada criterio R<n> del spec tenga su test y que los tests pasen, marca la casilla en specs/backlog.md, arma el PR con la tabla de trazabilidad y propone el replanning. Usar cuando el equipo dice "cerrá la fase", "armá el PR" o "terminamos MDA-n".
disable-model-invocation: true
---

# Cerrar fase

Lleva una fase terminada hasta el PR. **No mergea**: el merge lo hace una persona del grupo después
de revisar.

En este repo: ramas `MDA-n-<tema>`, specs en `specs/NNN-<tema>/spec.md`, tests de API en `tests/`
con nombre `test_r<n>_...` y tests de pantalla en `frontend/e2e/` con nombre `r<n>: ...`. Los archivos
de test nombran la fase en sus primeras cinco líneas.

## Antes de empezar

- La app completa tiene que estar arriba y con el código de la rama: `docker compose up -d --build`.
  Si el repo todavía no tiene `frontend/`, alcanza con `docker compose up -d db`.
- El subagente `revisor` ya corrió sobre la rama y cada hallazgo está resuelto o tiene una
  decisión anotada para el PR. Si no corrió, frenar y pedirlo: el cierre va después de la
  revisión, no antes.

## Pasos

1. **Fase.** Sacar la historia `MDA-n` del nombre de la rama y buscar su spec en
   `specs/*/spec.md`. Si no hay spec, frenar: sin spec no hay fase que cerrar.
2. **Verificación.** Ejecutar `.venv/Scripts/python .claude/skills/cerrar-fase/verificar_cierre.py` (en Linux o macOS, `.venv/bin/python`). Este comando
   identifica la fase y el spec, corre pytest, Vitest y Playwright, comprueba un test aprobado por
   cada criterio (de Playwright si es `[UI]`, de pytest si no) y
   recién entonces marca la casilla del backlog. No marques la casilla por otra vía.
3. **Si dice «NO SE CIERRA».** Mostrar su salida: qué criterios tienen test y cuáles no, o por qué
   no corrieron los tests. Para los criterios sin test, proponer el nombre de cada test
   (`test_r<n>_<qué verifica>`, o `r<n>: <qué verifica>` si es `[UI]`) sin escribirlos: se escriben solo con OK explícito, y después se
   vuelve al paso 2. **Terminar ahí:** no marcar la casilla y no preparar ni abrir un PR de cierre,
   aunque pidan anotar los faltantes en el PR. Una excepción necesita cambiar primero el proceso con
   el equipo; una respuesta ambigua no autoriza a cerrar.
4. **Backlog.** La casilla la marca el verificador solo cuando todos los controles pasaron. Revisar
   el diff (solo cambia la línea de la fase en `specs/backlog.md`) y commitearlo como
   `MDA-n: cerrar fase (backlog)`. Si después cambia código o tests (por ejemplo, por la revisión
   del PR), volver al paso 2: con la casilla ya marcada, el verificador sale bien sin tocarla si
   todo sigue aprobado, o la desmarca si algo ya no pasa. La correspondencia por nombre no prueba
   que un test sea correcto: el revisor debe leerlo y compararlo con el criterio.
5. **PR.** Escribir el cuerpo del PR:
   - historia y link al spec;
   - la tabla de trazabilidad, con cada criterio, si es de API o de pantalla, y su test;
   - decisiones y desvíos: lo que el código descubrió y el spec no decía, y qué se hizo (reintentar,
     replanear o escalar);
   - qué tiene que mirar quien revisa.

   Antes de crear el PR, pushear la rama: `git push -u origin <rama>`.

   El PR va **contra el main del fork**, no contra el repo de la cursada. Con `gh` disponible, sacar
   el fork de `git remote get-url origin` y usar
   `gh pr create --repo <usuario>/<fork> --base main --title "MDA-n: <título>" --body-file <archivo>`.
   Sin `--repo`, con un remoto `upstream`, `gh` puede apuntar al repo de la cursada. Si no hay `gh`,
   guardar el cuerpo en un archivo, mostrarlo para pegarlo y recordar que en la web la
   *base repository* es `eromero-ultraip/harness-engineering-danaide-grupo-06`, no `deployr-ai/...`.
6. **Replanning.** Releer las fases que siguen en el backlog y proponer cambios de orden o de tamaño,
   con una línea de por qué. No cambiar el backlog sin OK del equipo.
