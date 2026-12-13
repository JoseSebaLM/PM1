"""Prueba en frío: copia el proyecto a una carpeta limpia, crea un venv, instala y levanta la API (5 pasos).

Necesita red para `pip install` (puede tardar varios minutos la primera vez). No usa Docker ni toca tu venv.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx

RAIZ = Path(__file__).resolve().parent
IGNORAR = shutil.ignore_patterns(".git", ".venv", "venv", ".env", "__pycache__", "indice_gate2", "indice_docker", "logs", ".pytest_cache", "demre")


def main():
    pasos = []
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        clon = Path(tmp) / "clon"
        shutil.copytree(RAIZ, clon, ignore=IGNORAR)
        pasos.append(("1 copia limpia del proyecto (sin .env, .venv ni corpus/demre)", (clon / "servicio" / "main.py").exists() and not (clon / ".env").exists()))
        venv = Path(tmp) / "venv"
        pasos.append(("2 entorno virtual nuevo", subprocess.run([sys.executable, "-m", "venv", str(venv)], capture_output=True).returncode == 0))
        py = str(venv / ("Scripts" if os.name == "nt" else "bin") / "python")
        inst = subprocess.run([py, "-m", "pip", "install", "-q", "-r", "requirements-dev.txt"], cwd=clon, capture_output=True, text=True)
        pasos.append(("3 pip install -r requirements-dev.txt", inst.returncode == 0))
        ok_api = False
        if inst.returncode == 0:
            env = dict(os.environ, LLM_PROVEEDOR="mock", INDICE_DIR=str(Path(tmp) / "indice"), LOG_DIR=str(Path(tmp) / "logs"), GEMINI_API_KEY="", DEEPSEEK_API_KEY="")
            srv = subprocess.Popen([py, "-m", "uvicorn", "servicio.main:app", "--port", "8000", "--log-level", "warning"], cwd=clon, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            try:
                fin = time.time() + 90
                while time.time() < fin and not ok_api:
                    try:
                        ok_api = httpx.get("http://127.0.0.1:8000/salud", timeout=2).json().get("proveedor") == "mock"
                    except (httpx.HTTPError, ValueError):
                        time.sleep(0.5)
            finally:
                srv.terminate()
                srv.wait(timeout=10)
        pasos.append(("4 la API responde en /salud con proveedor mock", ok_api))
        t = subprocess.run([py, "-m", "pytest", "-q", "tests/test_api.py"], cwd=clon, capture_output=True, text=True) if inst.returncode == 0 else None
        pasos.append(("5 las pruebas de la API pasan en el clon", bool(t) and t.returncode == 0))
    for nombre, ok in pasos:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in pasos)
    print(f"{cumplidas} de {len(pasos)} comprobaciones cumplidas")
    return 0 if cumplidas == len(pasos) else 1


if __name__ == "__main__":
    sys.exit(main())
