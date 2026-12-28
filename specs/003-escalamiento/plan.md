# Plan — MDA-5 Escalar de nivel

Spec: [spec.md](spec.md). Acuerdos: [constitution.md](../../constitution.md). Este plan no modifica el spec.

## Enfoque

`POST /tickets/{id}/escalamientos` sube un nivel y `GET /tickets/{id}/escalamientos` devuelve el historial. El nivel sigue en `tickets.nivel`; cada escalamiento aceptado agrega una fila a una tabla nueva, `escalamientos`, en la misma transacción.

## Decisiones por defecto

| Id | Decisión | Por qué | Alternativa descartada | Criterios |
| --- | --- | --- | --- | --- |
| D1 | Las dos operaciones usan la ruta `/tickets/{id}/escalamientos`. El `POST` responde 200. | El historial es una colección del ticket. El spec pide 200 y el ticket. | `POST /tickets/{id}/escalar`. | R2, R7 |
| D2 | Tabla `escalamientos`: `ticket_id`, `nivel`, `momento` (`timestamptz`) y `agente`. Clave primaria `(ticket_id, nivel)`. | Un ticket pasa una sola vez por cada nivel, y la base lo asegura. | Columna JSON en `tickets`. | R4, R7 |
| D3 | El `POST` lee el ticket con `SELECT ... FOR UPDATE`. | Dos pedidos a la vez se ordenan: cada uno sube un nivel, o el segundo recibe `nivel_maximo`. | Leer sin bloqueo y dejar que falle la clave primaria. | R1, R4, R5 |
| D4 | `momento` sale de `sla.ahora()` y se escribe con `sla.texto()`. `agente` es el `sub` del token. | Mismo reloj y mismo formato que MDA-4. | Fecha puesta por la base. | R4, R8 |
| D5 | El cuerpo se lee crudo (`request.body()`); si no está vacío, `campo_no_permitido`. | Rechaza también `{}` o un texto que no es JSON, y respeta el orden de R13. | Declarar un modelo: FastAPI lo validaría antes de buscar el ticket. | R13 |
| D6 | Token, rol e identificador reusan `exigir_agente` e `identificador_valido`. | Mismos códigos y mismo orden que MDA-1. | Reglas propias. | R9, R10, R11, R12 |
| D7 | La clave foránea usa `ON DELETE CASCADE`. | El fixture `cliente` borra los tickets; el historial se va con ellos. | Cambiar `conftest.py`. | — |
| D8 | `identificador_valido` (MDA-1) acepta solo dígitos ASCII, y un entero que no entra en la columna responde `identificador_inexistente`. | Sin esto, las rutas nuevas y `GET /tickets/{id}` responden 500. | Dejar esos casos fuera del spec. | R11, R12 |

Orden de rechazo al escalar: token, rol, identificador, existencia, cuerpo, nivel.

## Riesgos

- La tabla es nueva y `create_all` la crea sola: no hace falta recrear la base.
- D8 cambia código de MDA-1: `GET /tickets/{id}` también deja de responder 500 en esos casos. Se avisa en el PR.
