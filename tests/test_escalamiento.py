import time
from datetime import UTC, datetime

import jwt
from sqlalchemy.orm import Session

from app.config import TOKEN_SECRETO
from app.db import engine
from app.modelos import Escalamiento
from tests.test_alta import encabezado
from tests.test_sla import FORMATO, alta


def escalar(cliente, ticket_id, headers=None, **kwargs):
    if headers is None:
        headers = encabezado(cliente)
    return cliente.post(f"/tickets/{ticket_id}/escalamientos", headers=headers, **kwargs)


def consultar(cliente, ticket_id):
    return cliente.get(f"/tickets/{ticket_id}", headers=encabezado(cliente)).json()


def test_r1_escalar_sube_un_nivel(cliente):
    ticket = alta(cliente, "alta")
    for esperado in (2, 3):
        assert escalar(cliente, ticket["id"]).json()["nivel"] == esperado
        assert consultar(cliente, ticket["id"])["nivel"] == esperado


def test_r2_escalar_devuelve_el_ticket(cliente):
    ticket = alta(cliente, "alta")
    respuesta = escalar(cliente, ticket["id"])
    assert respuesta.status_code == 200
    assert respuesta.json() == {**ticket, "nivel": 2}
    assert len(respuesta.json()) == 11


def test_r3_escalar_no_cambia_otros_campos(cliente):
    ticket = alta(cliente, "urgente")
    escalar(cliente, ticket["id"])
    assert consultar(cliente, ticket["id"]) == {**ticket, "nivel": 2}


def historial(cliente, ticket_id, headers=None):
    if headers is None:
        headers = encabezado(cliente)
    return cliente.get(f"/tickets/{ticket_id}/escalamientos", headers=headers)


def test_r4_escalar_registra_nivel_momento_y_agente(cliente, monkeypatch):
    ticket = alta(cliente, "alta")
    con_fraccion = datetime(2026, 12, 19, 23, 30, 5, 900000, tzinfo=UTC)
    monkeypatch.setattr(
        "app.sla.datetime",
        type("D", (), {"now": staticmethod(lambda tz: con_fraccion)}),
    )
    ahora = int(time.time())
    token = jwt.encode(
        {"sub": "otra-agente", "rol": "agente", "exp": ahora + 3600},
        TOKEN_SECRETO,
        algorithm="HS256",
    )
    escalar(cliente, ticket["id"], headers={"Authorization": f"Bearer {token}"})
    assert historial(cliente, ticket["id"]).json() == [
        {"nivel": 2, "momento": "2026-12-19T23:30:05Z", "agente": "otra-agente"}
    ]
    with Session(engine) as sesion:
        guardado = sesion.get(Escalamiento, (ticket["id"], 2))
        assert guardado.momento.microsecond == 0


def test_r7_el_historial_sale_ordenado_por_nivel(cliente):
    ticket = alta(cliente, "alta")
    momento = datetime(2026, 12, 19, 23, 30, 5, tzinfo=UTC)
    with Session(engine) as sesion:
        for nivel in (3, 2):
            sesion.add(
                Escalamiento(
                    ticket_id=ticket["id"],
                    nivel=nivel,
                    momento=momento,
                    agente="agente",
                )
            )
            sesion.flush()
        sesion.commit()
    respuesta = historial(cliente, ticket["id"])
    assert respuesta.status_code == 200
    assert [entrada["nivel"] for entrada in respuesta.json()] == [2, 3]


def test_r7_sin_escalamientos_el_historial_es_vacio(cliente):
    ticket = alta(cliente, "alta")
    respuesta = historial(cliente, ticket["id"])
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_r8_cada_entrada_tiene_tres_campos(cliente):
    ticket = alta(cliente, "alta")
    escalar(cliente, ticket["id"])
    (entrada,) = historial(cliente, ticket["id"]).json()
    assert set(entrada) == {"nivel", "momento", "agente"}
    assert type(entrada["nivel"]) is int
    assert type(entrada["agente"]) is str
    assert FORMATO.match(entrada["momento"])


def en_nivel_3(cliente):
    ticket = alta(cliente, "alta")
    escalar(cliente, ticket["id"])
    escalar(cliente, ticket["id"])
    return ticket["id"]


def test_r5_en_nivel_3_se_rechaza(cliente):
    respuesta = escalar(cliente, en_nivel_3(cliente))
    assert respuesta.status_code == 409
    assert respuesta.json() == {"detail": "nivel_maximo"}


def test_r6_el_rechazo_no_cambia_ticket_ni_historial(cliente):
    ticket_id = en_nivel_3(cliente)
    ticket = consultar(cliente, ticket_id)
    entradas = historial(cliente, ticket_id).json()
    escalar(cliente, ticket_id)
    assert consultar(cliente, ticket_id) == ticket
    assert historial(cliente, ticket_id).json() == entradas


def rutas(cliente, ticket_id, headers):
    return (
        escalar(cliente, ticket_id, headers=headers),
        historial(cliente, ticket_id, headers=headers),
    )


def test_r9_sin_token_valido_se_rechaza(cliente):
    existe = alta(cliente, "alta")["id"]
    for headers in ({}, {"Authorization": "Basic abc"}, {"Authorization": "Bearer x"}):
        for ticket_id in (existe, 999999):
            for respuesta in rutas(cliente, ticket_id, headers):
                assert respuesta.status_code == 401
                assert respuesta.json() == {"detail": "token_invalido"}
    assert consultar(cliente, existe)["nivel"] == 1


def test_r10_otro_rol_se_rechaza(cliente):
    existe = alta(cliente, "alta")["id"]
    token = cliente.post(
        "/sesion",
        json={"usuario": "operaciones", "contrasena": "operaciones-sintetico"},
    ).json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    for ticket_id in (existe, 999999):
        for respuesta in rutas(cliente, ticket_id, headers):
            assert respuesta.status_code == 403
            assert respuesta.json() == {"detail": "rol_no_autorizado"}
    assert consultar(cliente, existe)["nivel"] == 1


def test_r11_identificador_invalido(cliente):
    for ticket_id in ("abc", "1.5", "0", "-1"):
        for respuesta in rutas(cliente, ticket_id, None):
            assert respuesta.status_code == 422, ticket_id
            assert respuesta.json() == {"detail": "identificador_invalido"}


def test_r12_identificador_inexistente(cliente):
    for respuesta in rutas(cliente, 999999, None):
        assert respuesta.status_code == 404
        assert respuesta.json() == {"detail": "identificador_inexistente"}


CUERPOS = ({"content": b"{}"}, {"json": {"nivel": 3}}, {"content": b"texto suelto"})


def test_r13_escalar_con_cuerpo_se_rechaza(cliente):
    ticket = alta(cliente, "alta")
    for cuerpo in CUERPOS:
        respuesta = escalar(cliente, ticket["id"], **cuerpo)
        assert respuesta.status_code == 422, cuerpo
        assert respuesta.json() == {"detail": "campo_no_permitido"}
    assert consultar(cliente, ticket["id"]) == ticket
    assert historial(cliente, ticket["id"]).json() == []


def test_r13_el_cuerpo_se_mira_antes_que_el_nivel(cliente):
    respuesta = escalar(cliente, en_nivel_3(cliente), json={"nivel": 3})
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "campo_no_permitido"}


def test_r13_el_cuerpo_se_mira_despues_de_la_existencia(cliente):
    respuesta = escalar(cliente, 999999, content=b"{}")
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "identificador_inexistente"}


ENORMES = ("2147483648", "9223372036854775808", "9" * 5000)


def test_r11_digitos_que_no_son_un_entero(cliente):
    for ticket_id in ("%C2%B2", "%D9%A3", "000"):
        for respuesta in rutas(cliente, ticket_id, None):
            assert respuesta.status_code == 422, ticket_id
            assert respuesta.json() == {"detail": "identificador_invalido"}


def test_r12_identificador_mas_grande_que_la_columna(cliente):
    for ticket_id in ENORMES:
        for respuesta in rutas(cliente, ticket_id, None):
            assert respuesta.status_code == 404, ticket_id[:20]
            assert respuesta.json() == {"detail": "identificador_inexistente"}


def test_r13_token_rol_e_identificador_se_miran_antes_que_el_cuerpo(cliente):
    existe = alta(cliente, "alta")["id"]
    token = cliente.post(
        "/sesion",
        json={"usuario": "operaciones", "contrasena": "operaciones-sintetico"},
    ).json()["token"]
    casos = (
        (existe, {}, 401, "token_invalido"),
        (existe, {"Authorization": f"Bearer {token}"}, 403, "rol_no_autorizado"),
        ("abc", None, 422, "identificador_invalido"),
    )
    for ticket_id, headers, codigo, detalle in casos:
        respuesta = escalar(cliente, ticket_id, headers=headers, content=b"{}")
        assert respuesta.status_code == codigo, detalle
        assert respuesta.json() == {"detail": detalle}
