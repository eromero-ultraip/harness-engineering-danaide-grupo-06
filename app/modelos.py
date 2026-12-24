from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario: Mapped[str] = mapped_column(Text, unique=True)
    hash_contrasena: Mapped[str] = mapped_column(Text)
    rol: Mapped[str] = mapped_column(Text)


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(primary_key=True)
    titulo: Mapped[str] = mapped_column(Text)
    cliente: Mapped[str] = mapped_column(Text)
    descripcion: Mapped[str] = mapped_column(Text)
    prioridad: Mapped[str] = mapped_column(Text)
    categoria: Mapped[str] = mapped_column(Text)
    estado: Mapped[str] = mapped_column(Text)
    nivel: Mapped[int]
    creado: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    vence_primera_respuesta: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    vence_resolucion: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class Escalamiento(Base):
    __tablename__ = "escalamientos"

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey("tickets.id", ondelete="CASCADE"), primary_key=True
    )
    nivel: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    momento: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    agente: Mapped[str] = mapped_column(Text)
