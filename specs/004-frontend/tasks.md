# Tareas — MDA-9 Front end de lo que ya hace la API

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Cada tarea: test, verlo fallar, código, verde. Las rutas son relativas a `frontend/`.

| Tarea | Criterios | Depende de |
| --- | --- | --- |
| [x] T1 Base del front y servicio en Docker | — | — |
| [x] T2 Ingreso | R1, R2, R3, R5 | T1 |
| [x] T3 Sin sesión y salida | R4, R6 | T2 |
| [x] T4 Listado | R7 | T3 |
| [x] T5 Filtros | R8 | T4 |
| [x] T6 Alta | R9, R10 | T3 |
| [x] T7 Detalle | R11, R12 | T3 |
| [x] T8 Escalar | R13, R14, R15 | T7 |
| [x] T9 Tests del front en Docker | — | T1, T8 |
| [x] T10 Un error de la base de datos no corta la conexión | — | T6 |

## [x] T1 — Base del front y servicio en Docker

- Criterios: —.
- **Test.** `lib/fechas.test.ts` y `lib/mensajes.test.ts` (Vitest): formato en UTC, y un texto para cada código que declara la API.
- **Código.** Proyecto Next, `lib/`, `Dockerfile`, servicio `web` y healthchecks.

## [x] T2 — Ingreso

- Criterios: R1, R2, R3, R5.
- **Test.** `e2e/sesion.spec.ts`: ingreso correcto, credenciales inválidas, rol `operaciones` y token fuera del alcance de la página.
- **Código.** `/ingreso`, acción `ingresar`, `lib/sesion.ts`.

## [x] T3 — Sin sesión y salida

- Criterios: R4, R6.
- **Test.** `e2e/sesion.spec.ts`: sin cookie, con token inválido y con token vencido en cada ruta; salir y volver a entrar por la URL.
- **Código.** Comprobación de acceso en las páginas y acción `salir`.

## [x] T4 — Listado

- Criterios: R7.
- **Test.** `e2e/listado.spec.ts`: datos y vencimientos de cada ticket, en orden.
- **Código.** `/tickets`.

## [x] T5 — Filtros

- Criterios: R8.
- **Test.** `e2e/listado.spec.ts`: cada filtro, todos juntos, sin coincidencias y filtro en blanco.
- **Código.** Formulario de filtros.

## [x] T6 — Alta

- Criterios: R9, R10.
- **Test.** `e2e/alta.spec.ts`: alta correcta, y rechazo que conserva los cinco campos.
- **Código.** `/tickets/nuevo` y acción `crear`.

## [x] T7 — Detalle

- Criterios: R11, R12.
- **Test.** `e2e/detalle.spec.ts`: once campos, historial vacío y con entradas, identificador inexistente y mal formado.
- **Código.** `/tickets/[id]`.

## [x] T8 — Escalar

- Criterios: R13, R14, R15.
- **Test.** `e2e/escalamiento.spec.ts`: sube sin recargar, tope en nivel 3 y ticket escalado por otro.
- **Código.** Acción `escalar`.

## [x] T9 — Tests del front en Docker

- Criterios: —.
- **Test.** `docker compose run --rm vitest` y `docker compose run --rm e2e` corren todos los tests del front sin Node en la máquina. `docker compose up` no arranca esos servicios.
- **Código.** Servicios `vitest` y `e2e`, con el perfil `tests`, en `compose.yaml` de la raíz.

## [x] T10 — Un error de la base de datos no corta la conexión

- Criterios: —. Es un arreglo en la API que destapó T9; los códigos y las respuestas no cambian.
- **Test.** `tests/test_error_base.py`: ante un error de la base de datos, la API responde el mismo 500 sin que la excepción llegue al servidor. Antes, el servidor cortaba la conexión y fallaba el pedido siguiente del front.
- **Código.** `error_de_base` en `app/errores.py`, registrado en `app/main.py`.
