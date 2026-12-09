import json
import os
import tempfile
from pathlib import Path
from threading import RLock
from uuid import uuid4

from flask import Flask, jsonify, render_template, request


def crear_aplicacion(configuracion=None):
    aplicacion = Flask(__name__, template_folder="plantillas", static_folder="estaticos")
    aplicacion.config.from_mapping(
        ARCHIVO_TAREAS=os.environ.get(
            "ARCHIVO_TAREAS", str(Path(__file__).parent / "datos" / "tareas.json")
        )
    )
    if configuracion:
        aplicacion.config.update(configuracion)
    bloqueo = RLock()

    def leer_tareas():
        archivo = Path(aplicacion.config["ARCHIVO_TAREAS"])
        if not archivo.exists():
            return []
        return json.loads(archivo.read_text(encoding="utf-8"))

    def guardar_tareas(tareas):
        archivo = Path(aplicacion.config["ARCHIVO_TAREAS"])
        archivo.parent.mkdir(parents=True, exist_ok=True)
        temporal = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=archivo.parent,
                suffix=".temporal",
                delete=False,
            ) as salida:
                temporal = Path(salida.name)
                json.dump(tareas, salida, ensure_ascii=False, indent=2)
                salida.flush()
                os.fsync(salida.fileno())
            temporal.replace(archivo)
        finally:
            if temporal is not None:
                temporal.unlink(missing_ok=True)

    @aplicacion.get("/")
    def inicio():
        return render_template("inicio.html")

    @aplicacion.get("/tareas")
    def listar_tareas():
        with bloqueo:
            return jsonify(leer_tareas())

    @aplicacion.post("/tareas")
    def registrar_tarea():
        contenido = request.get_json(silent=True)
        if not isinstance(contenido, dict):
            return jsonify(error="Envía el nombre y la descripción de la tarea."), 400
        nombre = contenido.get("nombre")
        descripcion = contenido.get("descripcion")
        if (
            not isinstance(nombre, str)
            or not nombre.strip()
            or not isinstance(descripcion, str)
            or not descripcion.strip()
        ):
            return jsonify(error="El nombre y la descripción son obligatorios."), 400
        tarea = {
            "id": str(uuid4()),
            "nombre": nombre.strip(),
            "descripcion": descripcion.strip(),
            "completada": False,
        }
        with bloqueo:
            tareas = leer_tareas()
            tareas.append(tarea)
            guardar_tareas(tareas)
        return jsonify(tarea), 201

    @aplicacion.patch("/tareas/<identificador>")
    def cambiar_estado(identificador):
        contenido = request.get_json(silent=True)
        if not isinstance(contenido, dict) or not isinstance(
            contenido.get("completada"), bool
        ):
            return jsonify(error="El estado debe ser verdadero o falso."), 400
        with bloqueo:
            tareas = leer_tareas()
            for tarea in tareas:
                if tarea["id"] == identificador:
                    tarea["completada"] = contenido["completada"]
                    guardar_tareas(tareas)
                    return jsonify(tarea)
        return jsonify(error="La tarea no existe."), 404

    @aplicacion.delete("/tareas/<identificador>")
    def eliminar_tarea(identificador):
        with bloqueo:
            tareas = leer_tareas()
            restantes = [tarea for tarea in tareas if tarea["id"] != identificador]
            if len(restantes) == len(tareas):
                return jsonify(error="La tarea no existe."), 404
            guardar_tareas(restantes)
        return jsonify(mensaje="Tarea eliminada.")

    return aplicacion


if __name__ == "__main__":
    crear_aplicacion().run(host="0.0.0.0", port=5000)
