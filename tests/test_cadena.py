"""Comprobación de fundamentación de la salida (servicio/cadena.py, LIM-04) y fuentes solo citadas (LIM-02)."""

import ast
from pathlib import Path

from langchain_core.documents import Document

from servicio.cadena import comprobar_fundamentacion
from src.indexacion import abrir_indice
from src.rag import RESPUESTA_NO_ENCONTRADO, ServicioRAG

RAIZ = Path(__file__).resolve().parent.parent
CONTEXTO = (Path(RAIZ / "corpus" / "semilla" / "pye_posicion.md").read_text(encoding="utf-8"))


def test_respuesta_redactada_con_el_material_se_conserva():
    # Redacción al estilo de DeepSeek: parafrasea y guía, pero con las ideas del material.
    texto = ("¡Buena pregunta! La mediana es el valor central de los datos cuando los ordenas de menor a mayor [fuente: pye_posicion.md]. "
             "Si la cantidad de datos es impar, tomas el dato del medio; si es par, calculas el promedio de los dos datos centrales [fuente: pye_posicion.md]. "
             "Pista: un error típico es no ordenar antes los datos.")
    respaldado, descartadas = comprobar_fundamentacion(texto, CONTEXTO)
    assert descartadas == 0 and respaldado == texto


def test_oracion_inventada_se_elimina_y_queda_lo_respaldado():
    texto = ("La mediana es el valor central de los datos ordenados [fuente: pye_posicion.md]. "
             "Fue propuesta por Galton en Inglaterra durante el siglo diecinueve para estudiar herencia biológica.")
    respaldado, descartadas = comprobar_fundamentacion(texto, CONTEXTO)
    assert descartadas == 1 and "Galton" not in respaldado and "valor central" in respaldado


def test_respuesta_sin_ningun_respaldo_queda_vacia():
    texto = "La fotosíntesis transforma energía luminosa en glucosa dentro de los cloroplastos vegetales."
    assert comprobar_fundamentacion(texto, CONTEXTO) == ("", 1)


def test_respuesta_breve_no_se_juzga():
    assert comprobar_fundamentacion("Ordena los datos. [fuente: pye_posicion.md]", CONTEXTO)[1] == 0


def _servicio(tmp_path, texto, fuentes=("pye_posicion.md", "pye_datos.md")):
    almacen = abrir_indice(str(tmp_path / "i"))
    cuerpos = {"pye_posicion.md": CONTEXTO, "pye_datos.md": (RAIZ / "corpus" / "semilla" / "pye_datos.md").read_text(encoding="utf-8")}
    almacen.add_documents([Document(page_content=cuerpos[f], metadata={"fuente": f}) for f in fuentes], ids=list(fuentes))

    class Fijo:
        nombre, modelo = "deepseek", "deepseek-chat"

        def generar(self, sistema, usuario):
            return {"texto": texto, "tokens_entrada": 10, "tokens_salida": 10}

    return ServicioRAG(almacen, Fijo(), ruta_consumo=tmp_path / "c.jsonl", verificador=comprobar_fundamentacion)


def test_servicio_responde_no_encontre_si_nada_tiene_respaldo(tmp_path):
    r = _servicio(tmp_path, "La fotosíntesis transforma energía luminosa en glucosa dentro de los cloroplastos vegetales.").responder("¿Qué es la mediana?")
    assert r["respuesta"] == RESPUESTA_NO_ENCONTRADO and r["fuentes"] == []


def test_fuentes_solo_las_citadas(tmp_path):
    r = _servicio(tmp_path, "La mediana es el valor central de los datos ordenados [fuente: pye_posicion.md].").responder("¿Qué es la mediana de los datos?")
    assert r["fuentes"] == ["pye_posicion.md"] and "[fuente: pye_posicion.md]" in r["respuesta"]


def test_carpetas_temporales_toleran_windows():
    # WinError 32: en Windows, Chroma deja tomado data_level0.bin y borrar la carpeta temporal tumbaba los verificadores.
    sin_tolerancia = []
    for ruta in [*RAIZ.glob("*.py"), *RAIZ.glob("docs/*.py"), *RAIZ.glob("src/*.py"), *RAIZ.glob("servicio/*.py")]:
        for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8"))):
            if isinstance(nodo, ast.Call) and getattr(nodo.func, "attr", "") == "TemporaryDirectory":
                if not any(k.arg == "ignore_cleanup_errors" for k in nodo.keywords):
                    sin_tolerancia.append(ruta.name)
    assert sin_tolerancia == []
