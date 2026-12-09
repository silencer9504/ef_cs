from flask import Flask


def crear_aplicacion():
    aplicacion = Flask(__name__)

    @aplicacion.get("/")
    def inicio():
        return "Gestión de tareas"

    return aplicacion


if __name__ == "__main__":
    crear_aplicacion().run(host="0.0.0.0", port=5000)
