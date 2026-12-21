from datetime import UTC, datetime, timedelta

# prioridad -> horas de primera respuesta (horas corridas)
PRIMERA_RESPUESTA = {"urgente": 1, "alta": 4, "media": 8, "baja": 24}


def ahora() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def vencimientos(creado: datetime, prioridad: str) -> tuple[datetime, datetime]:
    primera = creado + timedelta(hours=PRIMERA_RESPUESTA[prioridad])
    return primera, creado


def texto(momento: datetime) -> str:
    return momento.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
