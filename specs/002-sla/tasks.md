# Tareas — MDA-4 SLA por prioridad

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Cada tarea: test, verlo fallar, código, verde.

| Tarea | Criterios | Depende de |
| --- | --- | --- |
| [x] T1 Forma del ticket con las tres fechas | R1, R6, R7 | — |
| [x] T2 Vencimiento de primera respuesta por prioridad | R2 | T1 |
| [x] T3 Vencimiento de resolución por prioridad | R3 | T1 |
| [x] T4 Horas corridas | R4 | T2, T3 |
| [x] T5 Consulta y listado devuelven lo guardado | R5 | T1 |
| [x] T6 Fechas en el alta rechazadas | R8 | T1 |
| [x] T7 Estado y nivel no cambian al vencer | R9 | T1 |

## [x] T1 — Forma del ticket con las tres fechas

- Criterios: R1, R6, R7. Decisiones: D1, D2, D4, D8.
- **Test.** En `tests/test_alta.py`, `test_r7_el_ticket_tiene_once_campos` (reemplaza el set de ocho campos) y `test_r6_las_fechas_tienen_formato_utc_al_segundo`: regex `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$`. `test_r1_creado_es_el_momento_del_alta`: `creado` queda entre el instante previo y posterior al POST, truncado.
- **Código.** Columnas en `app/modelos.py`, `app/sla.py`, alta y `a_dict` en `app/main.py`.

## [x] T2 — Primera respuesta
- **Test.** `tests/test_sla.py::test_r2_primera_respuesta_por_prioridad`: urgente 1 h, alta 4 h, media 8 h, baja 24 h sobre `creado`.
- **Código.** Tabla `PLAZOS`.

## [x] T3 — Resolución
- **Test.** `test_r3_resolucion_por_prioridad`: 4, 24, 72 y 120 h.

## [x] T4 — Horas corridas
- **Test.** `test_r4_horas_corridas`: con el reloj fijado un sábado a las 23:30:00Z, `urgente` vence el domingo 00:30:00Z. La hora se fija parchando `app.sla.ahora`.

## [x] T5 — Consulta y listado
- **Test.** `test_r5_consulta_y_listado_devuelven_lo_guardado`: crear, consultar y listar; las tres fechas son iguales a las del alta.

## [x] T6 — Fechas en el alta
- **Test.** `test_r8_el_alta_rechaza_las_fechas`: cada una de las tres en el cuerpo da 422 `campo_no_permitido`.

## [x] T7 — Estado y nivel
- **Test.** `test_r9_vencer_no_cambia_estado_ni_nivel`: con el reloj adelantado más allá de los plazos, la consulta sigue en `abierto` y nivel `1`.
