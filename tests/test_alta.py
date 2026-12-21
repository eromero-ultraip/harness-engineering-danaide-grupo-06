CUERPO = {
    "titulo": "Corte de red",
    "cliente": "Cliente Sintetico",
    "descripcion": "Sin enlace",
    "prioridad": "alta",
    "categoria": "software",
}

PRIORIDADES = ("baja", "media", "alta", "urgente")
CATEGORIAS = ("acceso", "hardware", "software", "conectividad")


def encabezado(cliente):
    respuesta = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert respuesta.status_code == 200
    token = respuesta.json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_r1_un_agente_crea_un_ticket_abierto_en_nivel_1(cliente):
    respuesta = cliente.post("/tickets", json=CUERPO, headers=encabezado(cliente))
    assert respuesta.status_code == 201
    ticket = respuesta.json()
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
    assert ticket["titulo"] == CUERPO["titulo"]
    assert ticket["cliente"] == CUERPO["cliente"]
    assert ticket["descripcion"] == CUERPO["descripcion"]
    assert ticket["prioridad"] == CUERPO["prioridad"]
    assert ticket["categoria"] == CUERPO["categoria"]
    assert ticket["estado"] == "abierto"
    assert type(ticket["nivel"]) is int
    assert ticket["nivel"] == 1


def test_r1_acepta_cada_prioridad_y_cada_categoria(cliente):
    headers = encabezado(cliente)
    for prioridad in PRIORIDADES:
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, "prioridad": prioridad},
            headers=headers,
        )
        assert respuesta.status_code == 201, prioridad
        assert respuesta.json()["prioridad"] == prioridad
    for categoria in CATEGORIAS:
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, "categoria": categoria},
            headers=headers,
        )
        assert respuesta.status_code == 201, categoria
        assert respuesta.json()["categoria"] == categoria


def test_r2_rechaza_alta_sin_campo_o_en_blanco(cliente):
    headers = encabezado(cliente)
    textos = {
        "titulo": ("titulo_obligatorio", "titulo_invalido"),
        "cliente": ("cliente_obligatorio", "cliente_invalido"),
        "descripcion": ("descripcion_obligatoria", "descripcion_invalida"),
    }
    for campo, (obligatorio, invalido) in textos.items():
        for valor in ("", "   "):
            respuesta = cliente.post(
                "/tickets",
                json={**CUERPO, campo: valor},
                headers=headers,
            )
            assert respuesta.status_code == 422, (campo, valor)
            assert respuesta.json() == {"detail": obligatorio}
        cuerpo = dict(CUERPO)
        del cuerpo[campo]
        ausente = cliente.post("/tickets", json=cuerpo, headers=headers)
        assert ausente.status_code == 422, campo
        assert ausente.json() == {"detail": obligatorio}
        numero = cliente.post(
            "/tickets",
            json={**CUERPO, campo: 12},
            headers=headers,
        )
        assert numero.status_code == 422, campo
        assert numero.json() == {"detail": invalido}
    for campo, codigo in (
        ("prioridad", "prioridad_obligatoria"),
        ("categoria", "categoria_obligatoria"),
    ):
        cuerpo = dict(CUERPO)
        del cuerpo[campo]
        respuesta = cliente.post("/tickets", json=cuerpo, headers=headers)
        assert respuesta.status_code == 422, campo
        assert respuesta.json() == {"detail": codigo}


def test_r3_rechaza_prioridad_fuera_de_lista(cliente):
    headers = encabezado(cliente)
    for valor in ("critica", "Alta", "alta ", "", None, 4):
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, "prioridad": valor},
            headers=headers,
        )
        assert respuesta.status_code == 422, valor
        assert respuesta.json() == {"detail": "prioridad_invalida"}


def test_r4_rechaza_categoria_fuera_de_lista(cliente):
    headers = encabezado(cliente)
    for valor in ("correo", "Software", "software ", "", None):
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, "categoria": valor},
            headers=headers,
        )
        assert respuesta.status_code == 422, valor
        assert respuesta.json() == {"detail": "categoria_invalida"}


def test_r22_informa_un_solo_error_de_alta(cliente):
    headers = encabezado(cliente)
    cuerpo = dict(CUERPO)
    del cuerpo["titulo"]
    del cuerpo["cliente"]
    respuesta = cliente.post("/tickets", json=cuerpo, headers=headers)
    assert respuesta.status_code == 422
    assert respuesta.json() == {"detail": "titulo_obligatorio"}


def test_r21_guarda_el_texto_sin_espacios_de_los_extremos(cliente):
    headers = encabezado(cliente)
    respuesta = cliente.post(
        "/tickets",
        json={
            **CUERPO,
            "titulo": "  Corte de red  ",
            "cliente": "  Cliente Sintetico  ",
            "descripcion": "  \nSin enlace\n  ",
        },
        headers=headers,
    )
    assert respuesta.status_code == 201
    ticket = respuesta.json()
    assert ticket["titulo"] == "Corte de red"
    assert ticket["cliente"] == "Cliente Sintetico"
    assert ticket["descripcion"] == "Sin enlace"
    interno = cliente.post(
        "/tickets",
        json={**CUERPO, "titulo": "corte  de red"},
        headers=headers,
    )
    assert interno.status_code == 201
    assert interno.json()["titulo"] == "corte  de red"


def test_r20_acepta_un_texto_largo(cliente):
    headers = encabezado(cliente)
    largo = "a" * 4000
    respuesta = cliente.post(
        "/tickets",
        json={**CUERPO, "titulo": largo, "cliente": largo, "descripcion": largo},
        headers=headers,
    )
    assert respuesta.status_code == 201
    ticket = respuesta.json()
    assert ticket["titulo"] == largo
    assert ticket["cliente"] == largo
    assert ticket["descripcion"] == largo


def test_r25_rechaza_un_campo_extra_en_el_alta(cliente):
    headers = encabezado(cliente)
    for extra in ({"estado": "cerrado"}, {"nivel": 3}):
        respuesta = cliente.post(
            "/tickets",
            json={**CUERPO, **extra},
            headers=headers,
        )
        assert respuesta.status_code == 422, extra
        assert respuesta.json() == {"detail": "campo_no_permitido"}


def test_r27_permite_el_mismo_titulo(cliente):
    headers = encabezado(cliente)
    primera = cliente.post("/tickets", json=CUERPO, headers=headers)
    segunda = cliente.post("/tickets", json=CUERPO, headers=headers)
    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert primera.json()["id"] != segunda.json()["id"]


def test_r1_el_identificador_es_entero_y_crece(cliente):
    headers = encabezado(cliente)
    primera = cliente.post("/tickets", json=CUERPO, headers=headers)
    segunda = cliente.post("/tickets", json=CUERPO, headers=headers)
    assert primera.status_code == 201
    assert segunda.status_code == 201
    primero = primera.json()["id"]
    segundo = segunda.json()["id"]
    assert type(primero) is int
    assert type(segundo) is int
    assert segundo > primero


def test_r16_el_identificador_es_entero_mayor_o_igual_a_1_y_crece(cliente):
    headers = encabezado(cliente)
    ids = []
    for _ in range(3):
        respuesta = cliente.post("/tickets", json=CUERPO, headers=headers)
        assert respuesta.status_code == 201
        ids.append(respuesta.json()["id"])
    for identificador in ids:
        assert type(identificador) is int
        assert identificador >= 1
    assert ids[0] < ids[1] < ids[2]


def test_r28_rechaza_titulo_cliente_o_descripcion_que_no_son_texto(cliente):
    headers = encabezado(cliente)
    codigos = {
        "titulo": "titulo_invalido",
        "cliente": "cliente_invalido",
        "descripcion": "descripcion_invalida",
    }
    for campo, codigo in codigos.items():
        for valor in (12, 1.5, True, ["texto"], {"texto": "x"}):
            respuesta = cliente.post(
                "/tickets",
                json={**CUERPO, campo: valor},
                headers=headers,
            )
            assert respuesta.status_code == 422, (campo, valor)
            assert respuesta.json() == {"detail": codigo}, (campo, valor)
    assert cliente.get("/tickets", headers=headers).json() == []
