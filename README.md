# Gestión de tareas personales

Aplicación con Flask, HTML, CSS y JavaScript para registrar, listar, completar,
volver a dejar pendientes y eliminar tareas. El nombre y la descripción son
obligatorios. Los datos se guardan en `datos/tareas.json`, creado al registrar
la primera tarea. No requiere base de datos ni autenticación.

## Instalación y ejecución

Requiere Python 3.12. Desde la carpeta del proyecto, en PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe aplicacion.py
```

Abrir <http://localhost:5000>. Detener con `Ctrl+C`.
En Linux o macOS, sustituir `.\.venv\Scripts\python.exe` por `.venv/bin/python`.

## Pruebas

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Las pruebas usan archivos temporales y cubren registro, validación, estados,
eliminación, persistencia y concurrencia sin modificar las tareas personales.

## Docker

Con el motor Docker iniciado:

```sh
docker build -t ef-cs .
docker run -d --name tareas-personales -p 5000:5000 -v tareas_datos:/aplicacion/datos ef-cs
docker run --rm ef-cs python -m pytest -q -p no:cacheprovider
docker stop tareas-personales
docker start tareas-personales
```

Abrir <http://localhost:5000>. El contenedor ejecuta Waitress con un usuario sin
privilegios. El volumen `tareas_datos` conserva el JSON al recrear el contenedor.
La variable `ARCHIVO_TAREAS` permite cambiar la ubicación del archivo.

## Control de versiones

El desarrollo se realiza en `develop` y se integra en `main`. Ambas ramas usan
el remoto <https://github.com/silencer9504/ef_cs>.
