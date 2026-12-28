# MDA-5 — Escalar de nivel (1, 2 y 3)

Historia: [MDA-5](../../README.md#historias-cargadas-en-jira).

Los acuerdos de proyecto están en [constitution.md](../../constitution.md). Este spec no elige stack.

## Contexto

Un ticket nace en nivel 1. Cuando el agente no puede resolverlo en su nivel, lo escala: sube de a un nivel, de 1 a 2 y de 2 a 3. No se puede saltar un nivel, bajar ni pasar de 3. Al escalar no se indica un nivel de destino ni ningún otro dato. Cada llamada aceptada sube un nivel, aunque sea un envío repetido.

Cada escalamiento queda en el historial del ticket con el nivel alcanzado, el momento y el agente. El historial se consulta con una operación propia; el ticket sigue con los once campos del R7 de [MDA-4](../002-sla/spec.md).

Escalar y consultar el historial siguen las reglas de autenticación, rol e identificador de [MDA-1](../001-tickets/spec.md), con los mismos códigos.

Después de un escalamiento, `nivel` puede valer `2` o `3`. El `nivel` igual a `1` del R29 de MDA-1 sigue valiendo para el alta.

## Historias

- [MDA-5](../../README.md#historias-cargadas-en-jira) — Escalar de nivel (1, 2 y 3).

## Criterios

- **R1.** Cuando un agente autenticado escala un ticket en nivel 1 o 2, el sistema debe subir su `nivel` en exactamente uno.
- **R2.** Cuando un escalamiento se acepta, el sistema debe devolver con HTTP 200 el ticket con sus once campos y el `nivel` nuevo.
- **R3.** Cuando un escalamiento se acepta, el sistema debe conservar sin cambios todos los campos del ticket distintos de `nivel`, incluidos `estado` y los vencimientos.
- **R4.** Cuando un escalamiento se acepta, el sistema debe agregar al historial del ticket una entrada con el nivel alcanzado, el momento en UTC truncado al segundo y el usuario del token.
- **R5.** Si se escala un ticket en nivel 3, entonces el sistema debe rechazar el pedido con HTTP 409 y `{"detail": "nivel_maximo"}`.
- **R6.** Si un escalamiento se rechaza, entonces el sistema debe conservar sin cambios el ticket y su historial.
- **R7.** Cuando un agente autenticado consulta el historial de un ticket que existe, el sistema debe devolver con HTTP 200 un arreglo, sin envoltura, con las entradas de ese ticket ordenadas por `nivel` ascendente, vacío si nunca se escaló.
- **R8.** El sistema debe devolver cada entrada del historial con exactamente `nivel` (entero), `momento` (`AAAA-MM-DDTHH:MM:SSZ`) y `agente` (texto).
- **R9.** Si la llamada no incluye un token Bearer válido, entonces el sistema debe rechazar escalar y consultar el historial con HTTP 401 y `token_invalido`, antes de buscar el ticket.
- **R10.** Si el token Bearer válido no tiene el rol `agente`, entonces el sistema debe rechazar escalar y consultar el historial con HTTP 403 y `rol_no_autorizado`, antes de buscar el ticket.
- **R11.** Si al escalar o consultar el historial el identificador no es un entero mayor o igual a 1, entonces el sistema debe rechazar el pedido con HTTP 422 y `identificador_invalido`.
- **R12.** Si al escalar o consultar el historial el identificador es un entero mayor o igual a 1 que no existe, entonces el sistema debe rechazar el pedido con HTTP 404 y `identificador_inexistente`.
- **R13.** Si el pedido de escalar trae un cuerpo, aunque sea `{}`, entonces el sistema debe rechazarlo con HTTP 422 y `campo_no_permitido`, después de comprobar token, rol, identificador y existencia, y antes de mirar el nivel.

## Fuera de alcance

- Bajar de nivel o elegir el nivel de destino.
- Motivo o comentario del escalamiento.
- Escalar por SLA vencido ([MDA-6](../../README.md#historias-cargadas-en-jira)).
- Asignar el ticket a un agente de cada nivel ([MDA-2](../../README.md#historias-cargadas-en-jira)). No hay agentes por nivel.
- Rechazar el escalamiento de un ticket cerrado: todavía no se puede cerrar ([MDA-3](../../README.md#historias-cargadas-en-jira)).
- Recalcular los vencimientos al escalar.
- Filtrar el listado por nivel y reportes ([MDA-7](../../README.md#historias-cargadas-en-jira)).

## Preguntas abiertas

- **Para MDA-6.** Un escalamiento automático no tiene usuario del token. ¿Qué va en `agente`? Se decide en esa fase.
