# Plan — MDA-9 Front end de lo que ya hace la API

Spec: [spec.md](spec.md). Acuerdos: [constitution.md](../../constitution.md). Este plan no modifica el spec.

## Enfoque

Una app Next.js en `frontend/`. Las páginas son Server Components que leen de la API; las escrituras son Server Actions. El navegador nunca llama a FastAPI. La API no cambia.

| Ruta | Pantalla |
| --- | --- |
| `/ingreso` | Ingreso |
| `/tickets` | Listado con filtros en la URL |
| `/tickets/nuevo` | Alta |
| `/tickets/[id]` | Detalle, historial y escalar |

## Decisiones por defecto

| Id | Decisión | Por qué | Alternativa descartada | Criterios |
| --- | --- | --- | --- | --- |
| D1 | `lib/api.ts` es el único lugar que llama a la API, solo en el servidor, con `API_URL`. | Sin CORS y sin token en el navegador. | `fetch` desde el cliente. | R5 |
| D2 | El token va en la cookie `sesion`: `httpOnly`, `sameSite=lax`, sin vencimiento propio. `COOKIE_SEGURA=1` le suma `secure`. | La vigencia la decide la API con un 401. En local se usa HTTP. | Leer el vencimiento del JWT. | R4, R5, R6 |
| D3 | El acceso se comprueba con `GET /tickets/0`: la API mira token y rol antes que el identificador, así que responde 401, 403 o 422 sin leer la base. | La regla de rol queda en la API. | Decodificar el JWT en el front. | R1, R3, R4 |
| D4 | Un 401 en cualquier página o acción redirige a `/ingreso`. | Un solo comportamiento. | Mensaje en cada pantalla. | R4 |
| D5 | Los filtros son un formulario GET. Un campo vacío no se manda a la API. | La búsqueda queda en la URL y la API rechaza filtros vacíos. | Estado en el cliente. | R8 |
| D6 | Los formularios no validan en el navegador. Un `select` sin elegir no se manda. | Las reglas están en la API, que informa el primer error. | `required` y reglas duplicadas. | R2, R10 |
| D7 | `lib/mensajes.ts` traduce cada código a un texto, con uno genérico para lo desconocido. | Un solo lugar para los textos. | Mostrar el código. | R2, R3, R8, R10, R15 |
| D8 | Escalar revalida el detalle, tanto si se acepta como si se rechaza. | La pantalla queda igual a la API. | Sumar el nivel en el cliente. | R13, R15 |
| D9 | Imagen `node:24-slim` en etapas, con salida `standalone`. Servicio `web` en el puerto 3000. `api` y `web` tienen healthcheck. | `docker compose up --wait` espera a que todo responda. | Correr `next dev` en el contenedor. | — |
| D10 | Playwright corre contra Compose. Cada test crea sus tickets por la API con un texto único y no borra nada. | Se pueden correr en paralelo. | Vaciar la base entre tests. | todos |

## Riesgos

- pytest borra los tickets: no se corre a la vez que Playwright.
- El listado no pagina: con muchos tickets de prueba se vuelve pesado. Se limpia con `docker compose down -v`.
