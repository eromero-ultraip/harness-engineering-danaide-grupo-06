# Plan — MDA-4 SLA por prioridad

Spec: [spec.md](spec.md). Acuerdos: [constitution.md](../../constitution.md). Este plan no modifica el spec.

## Enfoque

Al crear el ticket se guardan tres columnas nuevas: `creado`, `vence_primera_respuesta` y `vence_resolucion`. Los plazos salen de una tabla fija en código, por prioridad, y se suman en horas corridas. Consulta y listado leen lo guardado; nada se recalcula.

## Decisiones por defecto

| Id | Decisión | Por qué | Alternativa descartada | Criterios |
| --- | --- | --- | --- | --- |
| D1 | Las tres fechas son columnas `timestamptz` en `tickets`, guardadas en UTC. | Se guardan una vez y no cambian aunque pase el tiempo. | Recalcular al consultar. | R1, R2, R3, R5 |
| D2 | `creado` = `datetime.now(UTC)` con `microsecond=0`. Los vencimientos se suman a ese valor ya truncado. | El spec pide calcular desde el valor truncado. | Truncar solo al escribir. | R1, R2, R3 |
| D3 | Tabla `PLAZOS` en `app/sla.py`: prioridad → (horas primera respuesta, horas resolución). Suma con `timedelta(hours=...)`. | Plazos fijos, horas corridas, sin calendario. | Configurable por API o base. | R2, R3, R4 |
| D4 | Serialización en `a_dict` con `strftime("%Y-%m-%dT%H:%M:%SZ")` sobre la fecha en UTC. | Formato exacto sin fracciones. | Dejar el formato de Pydantic. | R6, R7 |
| D5 | `codigo_alta` rechaza `creado`, `vence_primera_respuesta` y `vence_resolucion` con `campo_no_permitido`. Ya lo cubre la regla de campos de más; se agrega un test que lo traba. | Sin código nuevo de rechazo. | Código propio. | R8 |
| D6 | No se agrega ningún cambio de estado ni de nivel al vencer. | El escalamiento es de MDA-6. | Marcar vencido acá. | R9 |
| D7 | Base sin migraciones: se recrea el volumen (`docker compose down -v`) porque `create_all` no altera tablas. Los datos son sintéticos. | Respuesta a la pregunta abierta de tickets anteriores. | Alembic o backfill. | R5 |
| D8 | El test del R29 de MDA-1 (`test_alta.py`) se actualiza a once campos. Se avisa al equipo en el PR. | El R7 de este spec reemplaza esa parte del R29. | Dejar los dos tests en conflicto. | R7 |

## Riesgos

- Una base vieja sin las columnas rompe el alta: hay que recrearla (D7).
- Los tests del alta de MDA-1 comparan ocho campos: se actualizan en T1.
