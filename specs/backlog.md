# Backlog

Fases en orden de implementación. Una por historia. Se revisa entre fase y fase. La casilla la tilda verificar_cierre.py en la rama de la fase, antes del PR; llega a main con el merge.

- [x] ~~**[MDA-1](../README.md#historias-cargadas-en-jira)** Crear y consultar tickets. Spec: [001-tickets/spec.md](001-tickets/spec.md). Plan: [001-tickets/plan.md](001-tickets/plan.md). Tareas: [001-tickets/tasks.md](001-tickets/tasks.md).~~
- [x] **[MDA-4](../README.md#historias-cargadas-en-jira)** SLA por prioridad: calcular al crear los vencimientos de primera respuesta y de resolución. → [spec](002-sla/spec.md)
  - Partida: detener el reloj al responder o al cerrar quedó en una historia aparte, en las diferidas.
- [x] **[MDA-5](../README.md#historias-cargadas-en-jira)** Escalar de nivel (1, 2 y 3). → [spec](003-escalamiento/spec.md)
- [x] **[MDA-9](../README.md#historias-cargadas-en-jira)** Front end de lo que ya hace la API: sesión, alta, consulta, listado, vencimientos y escalamiento. → [spec](004-frontend/spec.md)
  - Va antes de la fase de SLA vencido, para que esa ya nazca con su pantalla.
- [ ] **[MDA-6](../README.md#historias-cargadas-en-jira)** SLA vencido: marcar el ticket y escalarlo. Spec todavía no escrito.
  - Necesita las dos fases anteriores y la primera.
- [ ] **[MDA-7](../README.md#historias-cargadas-en-jira)** Reportes para operaciones: abiertos por nivel y cumplimiento de SLA. Spec todavía no escrito.
  - Mide el cumplimiento sobre los vencidos que marca la fase de SLA vencido. Hasta que se pueda responder y cerrar, no cuenta respuestas ni cierres.
  - Trae la primera pantalla de operaciones. Si el spec queda grande, partirla en abiertos por nivel y cumplimiento de SLA.

## Diferidas

- [ ] **[MDA-2](../README.md#historias-cargadas-en-jira)** Asignar y responder tickets. Diferida: no hace falta para marcar y escalar por SLA.
- [ ] **[MDA-3](../README.md#historias-cargadas-en-jira)** Cerrar tickets. Diferida: no hace falta para marcar y escalar por SLA.
- [ ] **[MDA-8](../README.md#historias-cargadas-en-jira)** SLA: la primera respuesta y el cierre detienen el reloj. Diferida: necesita responder y cerrar.
