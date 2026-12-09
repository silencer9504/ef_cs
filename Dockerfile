FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ARCHIVO_TAREAS=/aplicacion/datos/tareas.json

WORKDIR /aplicacion

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && useradd --create-home --uid 10001 tareas \
    && mkdir -p datos \
    && chown tareas:tareas datos

COPY aplicacion.py .
COPY plantillas/ plantillas/
COPY estaticos/ estaticos/
COPY pruebas/ pruebas/

USER tareas
VOLUME ["/aplicacion/datos"]
EXPOSE 5000

CMD ["waitress-serve", "--call", "--listen=0.0.0.0:5000", "aplicacion:crear_aplicacion"]
