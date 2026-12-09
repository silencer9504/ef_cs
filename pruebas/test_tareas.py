import json
from concurrent.futures import ThreadPoolExecutor

import pytest

from aplicacion import crear_aplicacion


@pytest.fixture
def aplicacion(tmp_path):
    return crear_aplicacion(
        {"TESTING": True, "ARCHIVO_TAREAS": tmp_path / "datos" / "tareas.json"}
    )


@pytest.fixture
def cliente(aplicacion):
    return aplicacion.test_client()


def leer_archivo(aplicacion):
    return json.loads(aplicacion.config["ARCHIVO_TAREAS"].read_text(encoding="utf-8"))


def registrar_ejemplo(cliente):
    return cliente.post(
        "/tareas", json={"nombre": "Estudiar", "descripcion": "Repasar Python"}
    ).get_json()


def test_inicio_y_listado_vacio(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert "Tareas personales" in respuesta.get_data(as_text=True)
    assert cliente.get("/tareas").get_json() == []
    assert cliente.get("/estaticos/estilos.css").status_code == 200
    assert cliente.get("/estaticos/tareas.js").status_code == 200


def test_registro_guarda_y_lista_tarea(cliente, aplicacion):
    respuesta = cliente.post(
        "/tareas", json={"nombre": "  Estudiar  ", "descripcion": "  Repasar Python  "}
    )
    assert respuesta.status_code == 201
    tarea = respuesta.get_json()
    assert tarea["nombre"] == "Estudiar"
    assert tarea["descripcion"] == "Repasar Python"
    assert tarea["completada"] is False
    assert tarea["id"]
    assert leer_archivo(aplicacion) == [tarea]
    assert cliente.get("/tareas").get_json() == [tarea]


@pytest.mark.parametrize(
    "contenido",
    [
        {},
        {"nombre": "", "descripcion": "Descripción"},
        {"nombre": "   ", "descripcion": "Descripción"},
        {"nombre": "Nombre", "descripcion": ""},
        {"nombre": "Nombre", "descripcion": " \n "},
        {"nombre": "Nombre"},
        {"descripcion": "Descripción"},
        {"nombre": 25, "descripcion": "Descripción"},
        {"nombre": "Nombre", "descripcion": None},
        [],
        "texto",
    ],
)
def test_registro_rechaza_campos_invalidos(cliente, aplicacion, contenido):
    respuesta = cliente.post("/tareas", json=contenido)
    assert respuesta.status_code == 400
    assert respuesta.get_json()["error"]
    assert cliente.get("/tareas").get_json() == []
    assert not aplicacion.config["ARCHIVO_TAREAS"].exists()


def test_registro_rechaza_json_malformado(cliente):
    respuesta = cliente.post("/tareas", data="{", content_type="application/json")
    assert respuesta.status_code == 400
    assert cliente.get("/tareas").get_json() == []


def test_cambio_a_completada_y_pendiente(cliente, aplicacion):
    tarea = registrar_ejemplo(cliente)
    for estado in [True, False]:
        respuesta = cliente.patch(
            f"/tareas/{tarea['id']}", json={"completada": estado}
        )
        assert respuesta.status_code == 200
        assert respuesta.get_json()["completada"] is estado
        assert leer_archivo(aplicacion)[0]["completada"] is estado
        assert cliente.get("/tareas").get_json()[0]["completada"] is estado


@pytest.mark.parametrize("estado", [None, "false", 0, 1, [], {}])
def test_cambio_rechaza_estados_invalidos(cliente, aplicacion, estado):
    tarea = registrar_ejemplo(cliente)
    respuesta = cliente.patch(
        f"/tareas/{tarea['id']}", json={"completada": estado}
    )
    assert respuesta.status_code == 400
    assert leer_archivo(aplicacion) == [tarea]


@pytest.mark.parametrize("contenido", [{}, [], "texto"])
def test_cambio_rechaza_cuerpo_invalido(cliente, contenido):
    tarea = registrar_ejemplo(cliente)
    respuesta = cliente.patch(f"/tareas/{tarea['id']}", json=contenido)
    assert respuesta.status_code == 400


def test_eliminacion_conserva_otras_tareas(cliente, aplicacion):
    primera = registrar_ejemplo(cliente)
    segunda = registrar_ejemplo(cliente)
    assert primera["id"] != segunda["id"]
    respuesta = cliente.delete(f"/tareas/{primera['id']}")
    assert respuesta.status_code == 200
    assert leer_archivo(aplicacion) == [segunda]
    assert cliente.get("/tareas").get_json() == [segunda]
    assert cliente.delete(f"/tareas/{segunda['id']}").status_code == 200
    assert leer_archivo(aplicacion) == []


def test_operaciones_sobre_tarea_inexistente(cliente, aplicacion):
    tarea = registrar_ejemplo(cliente)
    assert cliente.patch("/tareas/inexistente", json={"completada": True}).status_code == 404
    assert cliente.delete("/tareas/inexistente").status_code == 404
    assert leer_archivo(aplicacion) == [tarea]


def test_persistencia_entre_instancias(cliente, aplicacion):
    tarea = registrar_ejemplo(cliente)
    otra_aplicacion = crear_aplicacion(
        {"TESTING": True, "ARCHIVO_TAREAS": aplicacion.config["ARCHIVO_TAREAS"]}
    )
    assert otra_aplicacion.test_client().get("/tareas").get_json() == [tarea]


def test_registros_concurrentes_no_pierden_tareas(aplicacion):
    def registrar(numero):
        with aplicacion.test_client() as cliente:
            return cliente.post(
                "/tareas",
                json={"nombre": f"Tarea {numero}", "descripcion": "Prueba concurrente"},
            ).status_code

    with ThreadPoolExecutor(max_workers=4) as ejecutor:
        resultados = list(ejecutor.map(registrar, range(12)))
    assert resultados == [201] * 12
    tareas = leer_archivo(aplicacion)
    assert len(tareas) == 12
    assert len({tarea["id"] for tarea in tareas}) == 12
