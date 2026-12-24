from tests.test_alta import encabezado
from tests.test_sla import alta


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
