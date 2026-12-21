from datetime import UTC, datetime, timedelta


def ahora() -> datetime:
    return datetime.now(UTC).replace(microsecond=0)


def vencimientos(creado: datetime, prioridad: str) -> tuple[datetime, datetime]:
    return creado, creado


def texto(momento: datetime) -> str:
    return momento.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
