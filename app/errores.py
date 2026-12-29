import logging

from fastapi import Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy.exc import DBAPIError

registro = logging.getLogger("uvicorn.error")

OBLIGATORIOS = {
    "usuario": "usuario_obligatorio",
    "contrasena": "contrasena_obligatoria",
}

TEXTOS = (
    ("titulo", "titulo_obligatorio", "titulo_invalido"),
    ("cliente", "cliente_obligatorio", "cliente_invalido"),
    ("descripcion", "descripcion_obligatoria", "descripcion_invalida"),
)
PRIORIDADES = ("baja", "media", "alta", "urgente")
CATEGORIAS = ("acceso", "hardware", "software", "conectividad")


def codigo_alta(cuerpo: object) -> str | None:
    if not isinstance(cuerpo, dict):
        return "campo_no_permitido"
    for campo, obligatorio, invalido in TEXTOS:
        if campo not in cuerpo:
            return obligatorio
        valor = cuerpo[campo]
        if not isinstance(valor, str):
            return invalido
        if valor.strip() == "":
            return obligatorio
    if "prioridad" not in cuerpo:
        return "prioridad_obligatoria"
    if cuerpo["prioridad"] not in PRIORIDADES:
        return "prioridad_invalida"
    if "categoria" not in cuerpo:
        return "categoria_obligatoria"
    if cuerpo["categoria"] not in CATEGORIAS:
        return "categoria_invalida"
    if set(cuerpo) - {"titulo", "cliente", "descripcion", "prioridad", "categoria"}:
        return "campo_no_permitido"
    return None


def error(status_code: int, codigo: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": codigo})


async def validacion(request: Request, exc: RequestValidationError) -> JSONResponse:
    faltantes = {e["loc"][-1] for e in exc.errors() if e["type"] == "missing"}
    for campo, codigo in OBLIGATORIOS.items():
        if campo in faltantes:
            return error(422, codigo)
    return await request_validation_exception_handler(request, exc)


async def error_de_base(request: Request, exc: DBAPIError) -> PlainTextResponse:
    """El mismo 500 que da una excepción sin manejar, pero sin que el servidor corte la conexión."""
    # exc.orig: sin la consulta ni sus parámetros, que traen los datos del ticket.
    registro.error("Error de la base de datos en %s %s: %r", request.method, request.url.path, exc.orig)
    return PlainTextResponse("Internal Server Error", status_code=500)
