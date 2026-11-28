"""Recuperación con fuente y evaluación con precisión y exhaustividad (Bloques 26 y 27)."""

import json
import time


def recuperar(almacen, pregunta, k=2):
    """Devuelve los k fragmentos más cercanos a la pregunta."""
    return almacen.as_retriever(search_kwargs={"k": k}).invoke(pregunta)


def evaluar_recuperacion(almacen, casos, k=2):
    """Mide precisión@k y exhaustividad@k sobre casos {pregunta, fuentes_pertinentes}.

    Precisión: de los k recuperados, cuántos vienen de una fuente pertinente.
    Exhaustividad: de las fuentes pertinentes, cuántas aparecen entre los recuperados. Cuando hay más
    de k fuentes pertinentes (por ejemplo, un dato repetido en 9 documentos) se divide por k, porque
    con k resultados no se puede recuperar más de k fuentes.
    """
    if not casos:
        raise ValueError("No hay casos de evaluación: el archivo de casos está vacío.")
    detalle = []
    for caso in casos:
        inicio = time.perf_counter()
        recuperados = recuperar(almacen, caso["pregunta"], k)
        segundos = time.perf_counter() - inicio
        fuentes = [d.metadata["fuente"] for d in recuperados]
        pertinentes = set(caso["fuentes_pertinentes"])
        aciertos = [f for f in fuentes if f in pertinentes]
        detalle.append({
            "pregunta": caso["pregunta"],
            "fuentes_recuperadas": fuentes,
            "precision": len(aciertos) / len(fuentes) if fuentes else 0.0,
            "exhaustividad": len(set(aciertos)) / min(k, len(pertinentes)),
            "segundos": round(segundos, 4),
        })
    n = len(detalle)
    return {
        "k": k,
        "casos": n,
        "precision_media": round(sum(d["precision"] for d in detalle) / n, 3),
        "exhaustividad_media": round(sum(d["exhaustividad"] for d in detalle) / n, 3),
        "detalle": detalle,
    }


def guardar_evaluacion(resultado, ruta):
    """Guarda el resultado sin sobrescribir corridas anteriores: agrega una entrada fechada."""
    historial = []
    try:
        with open(ruta, encoding="utf-8") as archivo:
            historial = json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    historial.append({"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), **resultado})
    with open(ruta, "w", encoding="utf-8") as archivo:
        json.dump(historial, archivo, ensure_ascii=False, indent=2)
