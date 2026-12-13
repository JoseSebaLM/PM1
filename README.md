# PM1: servicio de preguntas de Matemática M1 PAES con fuente

Gate 1, 2 y 3 · Especialización en Desarrollo con IA Generativa (Skillnest · Accenture). El bootcamp autoriza un editor con IA y usé **Claude Code** como asistente; cada commit lo declara.

## Qué es

Un servicio HTTP que responde dudas de matemática M1 de la PAES **citando el archivo del material revisado** del que sale la respuesta, rechaza órdenes hostiles y dice "no encontré" en vez de inventar. Es el servicio RAG del Gate 2 (`servicio_rag.py`) envuelto en una API FastAPI (`servicio/`), con imagen Docker y una interfaz mínima.

**Modelo.** El uso real y la demo corren con **DeepSeek** (`LLM_PROVEEDOR=deepseek`, modelo `deepseek-chat`, clave en `.env`). El proveedor simulado `mock` sigue disponible como respaldo sin costo ni red: es el valor por omisión, el que usan las pruebas automáticas y el que levanta Docker si no se indica otro; extrae frases del material y no redacta. La medición de costo y latencia (`docs/medicion_rag.json`) declara en su campo `modo` con qué proveedor se hizo. Con DeepSeek, el proveedor recibe la pregunta (con los datos personales ya redactados) y los fragmentos recuperados; nada más.

**Corpus.** El del repositorio y la imagen es `corpus/semilla` (8 resúmenes propios). El material del DEMRE (`corpus/demre`) solo se usa en local para evaluar y no va en el repositorio ni en la imagen. Decisiones de fragmentación y de embeddings: D-07 y D-08 en `docs/decisiones.md`; `EMBEDDINGS=fastembed` activa embeddings semánticos locales (opcional, `requirements-embeddings.txt`).

Contenido anterior (Gate 1 con Gemini y Gate 2 por línea de comandos): [docs/README_gate1_gate2.md](docs/README_gate1_gate2.md).

## Requisitos

- Python 3.11 o superior (probado con 3.13 en Linux; la imagen usa 3.12) y Git.
- Docker con Compose, solo para la ejecución contenerizada.
- Sin clave todo funciona con el proveedor simulado (`mock`). Para el modelo real: una clave de DeepSeek en `DEEPSEEK_API_KEY`.

## Instalación

```bash
git clone https://github.com/JoseSebaLM/PM1.git
cd PM1
python -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
cp .env.example .env               # Windows: Copy-Item .env.example .env (con LLM_PROVEEDOR=mock funciona sin clave)
```

Para usar DeepSeek, edita `.env` (nunca se sube a Git ni entra a la imagen):

```
LLM_PROVEEDOR=deepseek
DEEPSEEK_API_KEY=<tu clave>
```

`docker compose` toma esas variables del `.env` y las pasa al contenedor `api`; la clave no queda escrita en `compose.yaml` ni en la imagen. Las verificaciones del Gate 3 (`verificar_gate3.py`, `ensayo_demo.py`, `verificar_stack.py`) aceptan el proveedor configurado en `LLM_PROVEEDOR` (`mock` por omisión; `deepseek` si lo defines, con costo y red). `ensayo_demo.py` y las pruebas automáticas siguen usando el simulado a propósito, para ser deterministas y gratuitas.

## Ejecución

Con Docker (api en el puerto 8000, interfaz en el 8001):

```bash
docker compose up -d --build --wait
curl -s localhost:8000/salud
docker compose down
```

Sin Docker:

```bash
python -m uvicorn servicio.main:app --port 8000
python servicio_rag.py "¿Qué es la mediana?"      # el servicio del Gate 2 por terminal
python servicio_rag.py --indexar                  # indexar material nuevo CON aprobación humana (no existe por HTTP)
```

Comandos del Gate 3:

| Comando | Qué hace |
|---|---|
| `python ensayo_demo.py` | Ensaya los 7 pasos de la demo con cronómetro (puertos 8000 y 8001 libres) |
| `python ensayo_demo.py --respaldo` | Reescribe `docs/demo_respaldo.md` (plan B) |
| `python ensayo_demo.py --comprobar` | Falla si el respaldo está desactualizado |
| `python medir_guion.py` | Mide `docs/defensa.md` (9 reglas) |
| `python verificar_gate3.py` | Verificador sin Docker (como máximo PROVISIONAL) |
| `python verificar_gate3.py --con-docker --escribir` | Verificador completo; escribe `docs/gate3.md` |
| `python riesgos.py --escribir` | Regenera `docs/matriz_riesgos.md` |
| `python matriz_pruebas.py --escribir` | Regenera `docs/matriz_pruebas.md` |
| `python generar_api_md.py` | Regenera `docs/api.md` ejecutando ejemplos reales |
| `python buscar_secretos.py` | Busca claves y comprueba `.gitignore` y `.dockerignore` |

## Endpoints

Detalle y ejemplos reales generados: [docs/api.md](docs/api.md). Documentación interactiva en `http://localhost:8000/docs`.

| Método y ruta | Qué hace | Errores |
|---|---|---|
| `GET /salud` | Estado y proveedor activo (`"proveedor":"mock"` por omisión, `"deepseek"` si está configurado) | 500 |
| `POST /consultas` | Cuerpo `{"pregunta": "..."}` (hasta 2.000 caracteres); responde `respuesta`, `fuentes`, `trace_id`, `proveedor` | 422, 503, 500 |
| `GET /fuentes/{nombre}` | Resumen de un archivo de `corpus/semilla`, por ejemplo `pye_posicion.md` | 404, 422, 500 |

Todo error tiene la forma `{"error": {"codigo": "...", "mensaje": "..."}}`. Con `LLM_PROVEEDOR=gemini` o `deepseek` sin su clave, `/consultas` responde 503 `modelo_no_disponible`. Las claves van solo en variables de entorno o en `.env` (ignorado por Git y por Docker); nunca en la imagen ni en `compose.yaml`.

## Decisiones

Resumen (detalle, alternativas y costos en [docs/decisiones.md](docs/decisiones.md)): D-01 recuperar sobre material revisado en vez de ajustar un modelo; D-02 proveedor simulado por omisión (respaldo sin costo) y modelo real sin clave falla a la vista; D-03 contrato en cada borde y errores uniformes; D-04 la indexación con aprobación humana no se expone por HTTP; D-05 recuperación léxica por hashing; D-06 la interfaz espera a que la API esté sana. Diseño: [ficha](docs/ficha_diseno_funcional.md) y [diagrama](docs/diagrama_gate3.md).

## Limitaciones

Detalle en [docs/limitaciones.md](docs/limitaciones.md): la búsqueda no reconoce sinónimos (LIM-01); `fuentes` ya trae solo lo citado (LIM-02, resuelta); el filtro de inyección es por patrones (LIM-03); la comprobación de fundamentación de la salida (`servicio/cadena.py`) es léxica, no semántica (LIM-04); el modelo real es un servicio externo y el corpus de la demo es propio (LIM-05); el diagrama ya está como imagen en `docs/diagrama_gate3.png` (LIM-06, resuelta). Riesgos: [docs/matriz_riesgos.md](docs/matriz_riesgos.md). Estado del Gate: `docs/gate3.md` (se genera con el verificador).

## Pruebas

```bash
python -m pytest -q                  # todas las pruebas (Gate 2, API y parciales)
python -m pytest tests/test_api.py -q
python verificar_servicio.py         # casos HTTP válidos e inválidos
python verificar_matriz.py           # matriz de pruebas: docs/matriz_pruebas.md
python verificar_riesgos.py          # matriz de riesgos ejecutable
```

Casos y escenarios: `casos.py`, `escenarios.py`, [docs/bitacora_ajustes.md](docs/bitacora_ajustes.md). Plan: [docs/pruebas_parciales.md](docs/pruebas_parciales.md).
