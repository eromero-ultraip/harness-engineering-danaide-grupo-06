import re
from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.db import engine
from app.modelos import Ticket
from tests.test_alta import CUERPO, encabezado

FORMATO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def parsear(texto):
    return datetime.strptime(texto, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def test_r7_el_ticket_tiene_once_campos(cliente):
    ticket = cliente.post("/tickets", json=CUERPO, headers=encabezado(cliente)).json()
    assert set(ticket) == {
        "id",
        "titulo",
        "cliente",
        "descripcion",
        "prioridad",
        "categoria",
        "estado",
        "nivel",
        "creado",
        "vence_primera_respuesta",
        "vence_resolucion",
    }


def test_r6_las_fechas_tienen_formato_utc_al_segundo(cliente):
    ticket = cliente.post("/tickets", json=CUERPO, headers=encabezado(cliente)).json()
    for campo in ("creado", "vence_primera_respuesta", "vence_resolucion"):
        assert FORMATO.match(ticket[campo]), campo


def test_r1_creado_es_el_momento_del_alta(cliente):
    headers = encabezado(cliente)
    antes = datetime.now(UTC).replace(microsecond=0)
    ticket = cliente.post("/tickets", json=CUERPO, headers=headers).json()
    despues = datetime.now(UTC)
    assert antes <= parsear(ticket["creado"]) <= despues


def test_r1_creado_y_vencimientos_salen_truncados_al_segundo(cliente, monkeypatch):
    con_fraccion = datetime(2026, 12, 18, 12, 0, 0, 900000, tzinfo=UTC)
    monkeypatch.setattr("app.sla.datetime", type("D", (), {"now": staticmethod(lambda tz: con_fraccion)}))
    ticket = alta(cliente, "urgente")
    assert ticket["creado"] == "2026-12-18T12:00:00Z"
    assert ticket["vence_primera_respuesta"] == "2026-12-18T13:00:00Z"
    assert ticket["vence_resolucion"] == "2026-12-18T16:00:00Z"
    with Session(engine) as sesion:
        guardado = sesion.get(Ticket, ticket["id"])
        assert guardado.creado.microsecond == 0
        assert guardado.vence_primera_respuesta.microsecond == 0


def alta(cliente, prioridad):
    return cliente.post(
        "/tickets", json={**CUERPO, "prioridad": prioridad}, headers=encabezado(cliente)
    ).json()


def horas(ticket, campo):
    return (parsear(ticket[campo]) - parsear(ticket["creado"])).total_seconds() / 3600


def test_r2_primera_respuesta_por_prioridad(cliente):
    for prioridad, esperado in (("urgente", 1), ("alta", 4), ("media", 8), ("baja", 24)):
        ticket = alta(cliente, prioridad)
        assert horas(ticket, "vence_primera_respuesta") == esperado, prioridad


def test_r3_resolucion_por_prioridad(cliente):
    for prioridad, esperado in (("urgente", 4), ("alta", 24), ("media", 72), ("baja", 120)):
        ticket = alta(cliente, prioridad)
        assert horas(ticket, "vence_resolucion") == esperado, prioridad


def test_r4_horas_corridas_sin_descontar_fin_de_semana(cliente, monkeypatch):
    sabado = datetime(2026, 12, 19, 23, 30, 0, tzinfo=UTC)
    monkeypatch.setattr("app.sla.ahora", lambda: sabado)
    ticket = alta(cliente, "urgente")
    assert ticket["creado"] == "2026-12-19T23:30:00Z"
    assert ticket["vence_primera_respuesta"] == "2026-12-20T00:30:00Z"
    assert ticket["vence_resolucion"] == "2026-12-20T03:30:00Z"


def test_r5_consulta_y_listado_devuelven_lo_guardado(cliente):
    headers = encabezado(cliente)
    ticket = cliente.post("/tickets", json=CUERPO, headers=headers).json()
    consulta = cliente.get(f"/tickets/{ticket['id']}", headers=headers).json()
    listado = cliente.get("/tickets", headers=headers).json()
    assert consulta == ticket
    assert listado == [ticket]


def test_r8_el_alta_rechaza_las_fechas(cliente):
    headers = encabezado(cliente)
    for campo in ("creado", "vence_primera_respuesta", "vence_resolucion"):
        r = cliente.post(
            "/tickets", json={**CUERPO, campo: "2026-01-01T00:00:00Z"}, headers=headers
        )
        assert r.status_code == 422
        assert r.json() == {"detail": "campo_no_permitido"}


def test_r9_vencer_no_cambia_estado_ni_nivel(cliente, monkeypatch):
    pasado = datetime(2020, 1, 1, tzinfo=UTC)
    monkeypatch.setattr("app.sla.ahora", lambda: pasado)
    ticket = alta(cliente, "urgente")
    monkeypatch.undo()
    assert parsear(ticket["vence_resolucion"]) < datetime.now(UTC)
    consulta = cliente.get(f"/tickets/{ticket['id']}", headers=encabezado(cliente)).json()
    listado = cliente.get("/tickets", headers=encabezado(cliente)).json()
    assert listado == [consulta]
    assert consulta["estado"] == "abierto"
    assert consulta["nivel"] == 1
