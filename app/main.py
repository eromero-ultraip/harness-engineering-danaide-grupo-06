import time
from contextlib import asynccontextmanager

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.config import TOKEN_HORAS, TOKEN_SECRETO
from app.db import engine
from app.errores import CATEGORIAS, PRIORIDADES, codigo_alta, error_de_base, validacion
from app.modelos import Base, Escalamiento, Ticket, Usuario
from app import sla
from app.semilla import cargar, hasher


NIVEL_MAXIMO = 3
ID_MAXIMO = 2**31 - 1


@asynccontextmanager
async def lifespan(_aplicacion: FastAPI):
    Base.metadata.create_all(engine)
    cargar()
    yield


app = FastAPI(lifespan=lifespan)
app.add_exception_handler(RequestValidationError, validacion)
app.add_exception_handler(DBAPIError, error_de_base)


class Credenciales(BaseModel):
    usuario: str
    contrasena: str


def exigir_agente(authorization: str | None = Header(default=None)):
    esquema, _, token = (authorization or "").partition(" ")
    if esquema != "Bearer" or not token:
        raise HTTPException(status_code=401, detail="token_invalido")
    try:
        datos = jwt.decode(
            token,
            TOKEN_SECRETO,
            algorithms=["HS256"],
            options={"require": ["exp"]},
        )
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="token_invalido")
    if datos.get("rol") != "agente":
        raise HTTPException(status_code=403, detail="rol_no_autorizado")
    return datos


async def leer_cuerpo(request: Request) -> bytes:
    return await request.body()


def patron_literal(texto: str) -> str:
    recortado = texto.strip()
    escapado = (
        recortado.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    )
    return f"%{escapado}%"


def a_dict(ticket: Ticket):
    return {
        "id": ticket.id,
        "titulo": ticket.titulo,
        "cliente": ticket.cliente,
        "descripcion": ticket.descripcion,
        "prioridad": ticket.prioridad,
        "categoria": ticket.categoria,
        "estado": ticket.estado,
        "nivel": ticket.nivel,
        "creado": sla.texto(ticket.creado),
        "vence_primera_respuesta": sla.texto(ticket.vence_primera_respuesta),
        "vence_resolucion": sla.texto(ticket.vence_resolucion),
    }


@app.get("/", include_in_schema=False)
def raiz():
    return RedirectResponse(url="/docs")


@app.post("/sesion")
def iniciar_sesion(cuerpo: Credenciales):
    with Session(engine) as sesion:
        usuario = sesion.scalar(select(Usuario).where(Usuario.usuario == cuerpo.usuario))
        if usuario is None or not hasher.verify(cuerpo.contrasena, usuario.hash_contrasena):
            raise HTTPException(status_code=401, detail="credenciales_invalidas")
        ahora = int(time.time())
        token = jwt.encode(
            {
                "sub": usuario.usuario,
                "rol": usuario.rol,
                "iat": ahora,
                "exp": ahora + TOKEN_HORAS * 3600,
            },
            TOKEN_SECRETO,
            algorithm="HS256",
        )
    return {"token": token, "tipo": "bearer"}


@app.post("/tickets", status_code=201)
def crear_ticket(cuerpo: dict, _agente=Depends(exigir_agente)):
    codigo = codigo_alta(cuerpo)
    if codigo is not None:
        raise HTTPException(status_code=422, detail=codigo)
    creado = sla.ahora()
    primera, resolucion = sla.vencimientos(creado, cuerpo["prioridad"])
    with Session(engine) as sesion:
        ticket = Ticket(
            titulo=cuerpo["titulo"].strip(),
            cliente=cuerpo["cliente"].strip(),
            descripcion=cuerpo["descripcion"].strip(),
            prioridad=cuerpo["prioridad"],
            categoria=cuerpo["categoria"],
            estado="abierto",
            nivel=1,
            creado=creado,
            vence_primera_respuesta=primera,
            vence_resolucion=resolucion,
        )
        sesion.add(ticket)
        sesion.commit()
        sesion.refresh(ticket)
        return a_dict(ticket)


def identificador_valido(valor: str) -> int:
    digitos = valor.lstrip("0")
    if not (valor.isascii() and valor.isdigit()) or not digitos:
        raise HTTPException(status_code=422, detail="identificador_invalido")
    # Un entero que no entra en la columna no puede existir. El largo se mira
    # antes de convertir porque int() rechaza textos de miles de dígitos.
    if len(digitos) > len(str(ID_MAXIMO)) or int(digitos) > ID_MAXIMO:
        raise HTTPException(status_code=404, detail="identificador_inexistente")
    return int(digitos)


@app.get("/tickets/{id}")
def consultar_ticket(id: str, _agente=Depends(exigir_agente)):
    numero = identificador_valido(id)
    with Session(engine) as sesion:
        ticket = sesion.get(Ticket, numero)
        if ticket is None:
            raise HTTPException(status_code=404, detail="identificador_inexistente")
        return a_dict(ticket)


@app.post("/tickets/{id}/escalamientos")
def escalar_ticket(
    id: str,
    agente=Depends(exigir_agente),
    cuerpo: bytes = Depends(leer_cuerpo),
):
    numero = identificador_valido(id)
    with Session(engine) as sesion:
        ticket = sesion.get(Ticket, numero, with_for_update=True)
        if ticket is None:
            raise HTTPException(status_code=404, detail="identificador_inexistente")
        if cuerpo:
            raise HTTPException(status_code=422, detail="campo_no_permitido")
        if ticket.nivel >= NIVEL_MAXIMO:
            raise HTTPException(status_code=409, detail="nivel_maximo")
        ticket.nivel += 1
        sesion.add(
            Escalamiento(
                ticket_id=ticket.id,
                nivel=ticket.nivel,
                momento=sla.ahora(),
                agente=agente["sub"],
            )
        )
        sesion.commit()
        sesion.refresh(ticket)
        return a_dict(ticket)


@app.get("/tickets/{id}/escalamientos")
def consultar_escalamientos(id: str, _agente=Depends(exigir_agente)):
    numero = identificador_valido(id)
    with Session(engine) as sesion:
        if sesion.get(Ticket, numero) is None:
            raise HTTPException(status_code=404, detail="identificador_inexistente")
        consulta = (
            select(Escalamiento)
            .where(Escalamiento.ticket_id == numero)
            .order_by(Escalamiento.nivel)
        )
        return [
            {
                "nivel": entrada.nivel,
                "momento": sla.texto(entrada.momento),
                "agente": entrada.agente,
            }
            for entrada in sesion.scalars(consulta)
        ]


@app.get("/tickets")
def listar_tickets(
    prioridad: str | None = None,
    categoria: str | None = None,
    cliente: str | None = None,
    titulo: str | None = None,
    _agente=Depends(exigir_agente),
):
    if prioridad is not None and prioridad not in PRIORIDADES:
        raise HTTPException(status_code=422, detail="prioridad_invalida")
    if categoria is not None and categoria not in CATEGORIAS:
        raise HTTPException(status_code=422, detail="categoria_invalida")
    if (cliente is not None and cliente.strip() == "") or (
        titulo is not None and titulo.strip() == ""
    ):
        raise HTTPException(status_code=422, detail="filtro_vacio")
    with Session(engine) as sesion:
        consulta = select(Ticket).order_by(Ticket.id)
        if prioridad is not None:
            consulta = consulta.where(Ticket.prioridad == prioridad)
        if categoria is not None:
            consulta = consulta.where(Ticket.categoria == categoria)
        if cliente is not None:
            consulta = consulta.where(
                Ticket.cliente.ilike(patron_literal(cliente), escape="\\")
            )
        if titulo is not None:
            consulta = consulta.where(
                Ticket.titulo.ilike(patron_literal(titulo), escape="\\")
            )
        tickets = sesion.scalars(consulta).all()
        return [a_dict(ticket) for ticket in tickets]
