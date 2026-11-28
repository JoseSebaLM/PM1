# Imagen del servicio PM1 (Gate 3). Python con versión fija, usuario sin privilegios, healthcheck.
FROM python:3.12.8-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LLM_PROVEEDOR=mock \
    INDICE_DIR=/datos/indice \
    LOG_DIR=/datos/logs

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY servicio/ servicio/
COPY interfaz/ interfaz/
COPY prompts/versiones.json prompts/versiones.json
COPY corpus/semilla/ corpus/semilla/

RUN useradd --create-home --uid 10001 appuser \
    && mkdir -p /datos/indice /datos/logs \
    && chown -R appuser:appuser /datos /app
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=5s --start-period=40s --retries=5 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/salud', timeout=3).status == 200 else 1)"

CMD ["python", "-m", "uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
