from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app.db import engine
from app.modelos import Ticket

CUERPO = {
    "titulo": "Corte de red",
    "cliente": "Cliente Sintetico",
    "descripcion": "Sin enlace",
    "prioridad": "alta",
    "categoria": "software",
}


def encabezado(cliente):
    respuesta = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert respuesta.status_code == 200
    token = respuesta.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def crear(api, headers, **cambios):
    respuesta = api.post("/tickets", json={**CUERPO, **cambios}, headers=headers)
    assert respuesta.status_code == 201
    return respuesta.json()


def test_r7_lista_todos_los_tickets(cliente):
    headers = encabezado(cliente)
    vacio = cliente.get("/tickets", headers=headers)
    assert vacio.status_code == 200
    assert vacio.json() == []

    primero = crear(cliente, headers)
    segundo = crear(cliente, headers, titulo="Sin acceso", categoria="acceso")

    respuesta = cliente.get("/tickets", headers=headers)
    assert respuesta.status_code == 200
    tickets = respuesta.json()
    assert type(tickets) is list
    assert len(tickets) == 2
    assert primero in tickets
    assert segundo in tickets


def test_r8_los_filtros_se_cumplen_todos(cliente):
    headers = encabezado(cliente)
    coincide = crear(
        cliente,
        headers,
        **{"prioridad": "alta", "categoria": "software", "cliente": "Cliente Norte"},
    )
    crear(
        cliente,
        headers,
        **{"prioridad": "alta", "categoria": "hardware", "cliente": "Cliente Norte"},
    )
    crear(
        cliente,
        headers,
        **{"prioridad": "baja", "categoria": "software", "cliente": "Cliente Norte"},
    )
    respuesta = cliente.get(
        "/tickets",
        params={
            "prioridad": "alta",
            "categoria": "software",
            "cliente": "Cliente Norte",
        },
        headers=headers,
    )
    assert respuesta.status_code == 200
    assert respuesta.json() == [coincide]


def test_r8_sin_coincidencias_devuelve_lista_vacia(cliente):
    headers = encabezado(cliente)
    crear(cliente, headers)
    respuesta = cliente.get("/tickets", params={"prioridad": "baja"}, headers=headers)
    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_r9_prioridad_y_categoria_coinciden_exacto(cliente):
    headers = encabezado(cliente)
    ticket = crear(cliente, headers, prioridad="alta", categoria="software")
    por_prioridad = cliente.get("/tickets", params={"prioridad": "alta"}, headers=headers)
    por_categoria = cliente.get("/tickets", params={"categoria": "software"}, headers=headers)
    otra_prioridad = cliente.get("/tickets", params={"prioridad": "media"}, headers=headers)
    otra_categoria = cliente.get("/tickets", params={"categoria": "hardware"}, headers=headers)
    assert por_prioridad.status_code == 200
    assert por_categoria.status_code == 200
    assert ticket in por_prioridad.json()
    assert ticket in por_categoria.json()
    assert ticket not in otra_prioridad.json()
    assert ticket not in otra_categoria.json()


def test_r10_cliente_y_titulo_coinciden_sin_mayusculas(cliente):
    headers = encabezado(cliente)
    ticket = crear(cliente, headers, titulo="Corte de RED", cliente="Cliente Norte")
    for params in (
        {"titulo": "corte"},
        {"titulo": "  RED  "},
        {"cliente": "cliente"},
        {"cliente": "nor"},
    ):
        respuesta = cliente.get("/tickets", params=params, headers=headers)
        assert respuesta.status_code == 200, params
        assert ticket in respuesta.json(), params
    ajeno = cliente.get("/tickets", params={"cliente": "sur"}, headers=headers)
    assert ajeno.status_code == 200
    assert ticket not in ajeno.json()


def test_r10_el_filtro_de_texto_es_literal(cliente):
    headers = encabezado(cliente)
    con_porcentaje = crear(cliente, headers, titulo="100% listo")
    crear(cliente, headers, titulo="1000 listo")
    porcentaje = cliente.get("/tickets", params={"titulo": "100%"}, headers=headers)
    assert porcentaje.status_code == 200
    assert porcentaje.json() == [con_porcentaje]

    con_guion = crear(cliente, headers, titulo="a_b")
    crear(cliente, headers, titulo="axb")
    guion = cliente.get("/tickets", params={"titulo": "a_b"}, headers=headers)
    assert guion.status_code == 200
    assert guion.json() == [con_guion]

    con_barra = crear(cliente, headers, titulo="a\\b")
    barra = cliente.get("/tickets", params={"titulo": "a\\b"}, headers=headers)
    assert barra.status_code == 200
    assert barra.json() == [con_barra]


def test_r24_el_filtro_de_texto_distingue_acentos(cliente):
    headers = encabezado(cliente)
    acentuado = crear(cliente, headers, cliente="Ácme")
    sin_acento = crear(cliente, headers, cliente="Acme")
    minuscula = cliente.get("/tickets", params={"cliente": "ácme"}, headers=headers)
    assert minuscula.status_code == 200
    assert acentuado in minuscula.json()
    assert sin_acento not in minuscula.json()
    plano = cliente.get("/tickets", params={"cliente": "acme"}, headers=headers)
    assert plano.status_code == 200
    assert sin_acento in plano.json()
    assert acentuado not in plano.json()


def test_r24_el_filtro_no_colapsa_espacios_internos(cliente):
    headers = encabezado(cliente)
    ticket = crear(cliente, headers, titulo="corte de red")
    doble = cliente.get("/tickets", params={"titulo": "corte  de"}, headers=headers)
    simple = cliente.get("/tickets", params={"titulo": "corte de"}, headers=headers)
    assert doble.status_code == 200
    assert simple.status_code == 200
    assert ticket not in doble.json()
    assert ticket in simple.json()


def test_r11_rechaza_filtro_fuera_de_lista(cliente):
    headers = encabezado(cliente)
    casos = (
        ({"prioridad": "Alta"}, "prioridad_invalida"),
        ({"prioridad": ""}, "prioridad_invalida"),
        ({"categoria": "correo"}, "categoria_invalida"),
        ({"prioridad": "alta", "categoria": "correo"}, "categoria_invalida"),
    )
    for params, codigo in casos:
        respuesta = cliente.get("/tickets", params=params, headers=headers)
        assert respuesta.status_code == 422, params
        assert respuesta.json() == {"detail": codigo}


def test_r23_un_filtro_de_texto_vacio_se_rechaza(cliente):
    headers = encabezado(cliente)
    crear(cliente, headers)
    for campo in ("cliente", "titulo"):
        for valor in ("", "   "):
            respuesta = cliente.get(
                "/tickets",
                params={campo: valor},
                headers=headers,
            )
            assert respuesta.status_code == 422, (campo, valor)
            assert respuesta.json() == {"detail": "filtro_vacio"}
    sin_filtro = cliente.get("/tickets", headers=headers)
    assert sin_filtro.status_code == 200
    assert len(sin_filtro.json()) == 1


def test_r7_el_listado_sale_por_id_ascendente(cliente):
    headers = encabezado(cliente)
    primero = crear(cliente, headers)
    segundo = crear(cliente, headers, titulo="Sin acceso")

    respuesta = cliente.get("/tickets", headers=headers)
    assert respuesta.status_code == 200
    ids = [ticket["id"] for ticket in respuesta.json()]
    assert ids == sorted([primero["id"], segundo["id"]])


def test_r17_el_listado_sale_por_id_ascendente(cliente):
    # Se insertan fuera de orden para que el orden de inserción no alcance. Los ids son
    # altos para no chocar con la secuencia; el fixture `cliente` vacía la tabla en cada test.
    with Session(engine) as sesion:
        for identificador in (900000003, 900000001, 900000002):
            sesion.add(
                Ticket(
                    id=identificador,
                    estado="abierto",
                    nivel=1,
                    creado=AHORA,
                    vence_primera_respuesta=AHORA,
                    vence_resolucion=AHORA,
                    **CUERPO,
                )
            )
            sesion.commit()

    respuesta = cliente.get("/tickets", headers=encabezado(cliente))
    assert respuesta.status_code == 200
    ids = [ticket["id"] for ticket in respuesta.json()]
    assert ids == [900000001, 900000002, 900000003]


AHORA = datetime(2026, 1, 1, tzinfo=UTC)

CAMPOS_TICKET = {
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


def test_r29_forma_exacta_de_ticket_listado_y_sesion(cliente):
    sesion = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert sesion.status_code == 200
    assert set(sesion.json()) == {"token", "tipo"}
    assert sesion.json()["tipo"] == "bearer"
    headers = {"Authorization": f"Bearer {sesion.json()['token']}"}

    alta = cliente.post("/tickets", json=CUERPO, headers=headers)
    assert alta.status_code == 201
    ticket = alta.json()
    assert set(ticket) == CAMPOS_TICKET
    assert ticket["estado"] == "abierto"
    assert type(ticket["nivel"]) is int and ticket["nivel"] == 1

    consulta = cliente.get(f"/tickets/{ticket['id']}", headers=headers)
    assert consulta.status_code == 200
    assert consulta.json() == ticket

    listado = cliente.get("/tickets", headers=headers)
    assert listado.status_code == 200
    assert listado.json() == [ticket]
