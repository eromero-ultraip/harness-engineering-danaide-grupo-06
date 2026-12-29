# MDA-9
from tests.test_alta import CUERPO, encabezado


def test_un_error_de_la_base_responde_500_sin_cortar_la_conexion(cliente):
    # PostgreSQL no guarda el caracter nulo. Una excepcion que sale de la app hace que el servidor
    # corte la conexion, y el front puede estar reusandola para otro pedido. TestClient la relanza.
    respuesta = cliente.post(
        "/tickets", json={**CUERPO, "titulo": "Corte\0"}, headers=encabezado(cliente)
    )
    assert respuesta.status_code == 500
    assert respuesta.text == "Internal Server Error"
