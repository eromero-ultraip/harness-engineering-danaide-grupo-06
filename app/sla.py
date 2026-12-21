from datetime import UTC, datetime, timedelta

# prioridad -> (horas de primera respuesta, horas de resolución), horas corridas
PLAZOS = {
    "urgente": (1, 4),
    "alta": (4, 24),
    "media": (8, 72),
    "baja": (24, 120),
}


def ahora() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def vencimientos(creado: datetime, prioridad: str) -> tuple[datetime, datetime]:
    primera, resolucion = PLAZOS[prioridad]
    return creado + timedelta(hours=primera), creado + timedelta(hours=resolucion)


def texto(momento: datetime) -> str:
    return momento.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
