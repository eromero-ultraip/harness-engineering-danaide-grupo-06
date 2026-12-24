# Tareas — MDA-5 Escalar de nivel

Plan: [plan.md](plan.md). Spec: [spec.md](spec.md). Cada tarea: test, verlo fallar, código, verde. Los tests van en `tests/test_escalamiento.py`.

| Tarea | Criterios | Depende de |
| --- | --- | --- |
| [x] T1 Subir un nivel | R1, R2, R3 | — |
| [x] T2 Guardar y consultar el historial | R4, R7, R8 | T1 |
| [x] T3 Tope en nivel 3 | R5, R6 | T2 |
| [x] T4 Token y rol | R9, R10 | T2 |
| [x] T5 Identificador | R11, R12 | T2 |
| [x] T6 Cuerpo rechazado | R13 | T3 |
| [x] T7 Identificadores que daban 500 | R11, R12 | T5 |
| [x] T8 Tests reforzados tras la revisión | R4, R7, R13 | T6 |

T4 y T5 pueden pasar apenas se escriben, porque las rutas de T1 y T2 ya reusan esas reglas (D6). Para verlos fallar, quitar la regla un momento y volver a ponerla.

## [x] T1 — Subir un nivel

- Criterios: R1, R2, R3. Decisiones: D1, D3, D6.
- **Test.** `test_r1_escalar_sube_un_nivel` (1→2→3), `test_r2_escalar_devuelve_el_ticket` (200, once campos) y `test_r3_escalar_no_cambia_otros_campos`.
- **Código.** `POST /tickets/{id}/escalamientos` en `app/main.py`.

## [x] T2 — Historial

- Criterios: R4, R7, R8. Decisiones: D2, D4, D7.
- **Test.** `test_r4_escalar_registra_nivel_momento_y_agente` (con `app.sla.ahora` parchado), `test_r7_el_historial_sale_ordenado_por_nivel`, `test_r7_sin_escalamientos_el_historial_es_vacio` y `test_r8_cada_entrada_tiene_tres_campos`.
- **Código.** Modelo `Escalamiento` en `app/modelos.py`; alta de la fila y `GET` en `app/main.py`.

## [x] T3 — Tope en nivel 3

- Criterios: R5, R6. Decisiones: D3.
- **Test.** `test_r5_en_nivel_3_se_rechaza` (409 `nivel_maximo`) y `test_r6_el_rechazo_no_cambia_ticket_ni_historial`.
- **Código.** Comprobación del nivel antes de subirlo.

## [x] T4 — Token y rol

- Criterios: R9, R10. Decisiones: D6.
- **Test.** `test_r9_sin_token_valido_se_rechaza` y `test_r10_otro_rol_se_rechaza`, para las dos rutas, también con un identificador que no existe.

## [x] T5 — Identificador

- Criterios: R11, R12. Decisiones: D6.
- **Test.** `test_r11_identificador_invalido` (texto, decimal, cero, negativo) y `test_r12_identificador_inexistente`, para las dos rutas.

## [x] T6 — Cuerpo rechazado

- Criterios: R13 (y R6). Decisiones: D5.
- **Test.** `test_r13_escalar_con_cuerpo_se_rechaza` (`{}`, `{"nivel": 3}` y texto suelto; en nivel 3 gana `campo_no_permitido`; con identificador inexistente gana 404). El ticket y el historial no cambian.
- **Código.** Lectura del cuerpo crudo en el `POST`.

## [x] T7 — Identificadores que daban 500

- Criterios: R11, R12. Decisiones: D8.
- **Test.** `test_r11_digitos_que_no_son_un_entero` y `test_r12_identificador_mas_grande_que_la_columna`; en `tests/test_consulta.py`, los dos casos de `GET /tickets/{id}`.
- **Código.** `identificador_valido` en `app/main.py`.

## [x] T8 — Tests reforzados tras la revisión

- Criterios: R4, R7, R13.
- **Test.** R4 comprueba el truncado y que `agente` salga del token; R7 inserta las filas desordenadas; R13 comprueba que token, rol e identificador inválido ganan al cuerpo.
