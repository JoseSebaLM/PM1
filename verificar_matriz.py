"""Seis reglas sobre la matriz de pruebas (matriz_pruebas.py y docs/matriz_pruebas.md)."""

import sys

import matriz_pruebas as mp


def main():
    filas, con_cita, n, maximo = mp.ejecutar()
    tipos = {m["tipo"] for m, _, _ in filas}
    ficha = (mp.RAIZ / "docs" / "ficha_diseno_funcional.md").read_text(encoding="utf-8")
    reglas = [
        ("MATRIZ-1 cuatro o más escenarios", len(filas) >= 4),
        ("MATRIZ-2 hay válidos, inválidos y de borde", {"válido", "inválido", "borde"} <= tipos),
        ("MATRIZ-3 cada escenario cita un criterio que existe en la ficha", all(m["criterio"] in ficha for m, _, _ in filas)),
        ("MATRIZ-4 todos los escenarios cumplen lo esperado", all(ok for _, _, ok in filas)),
        ("MATRIZ-5 los RNF medidos cumplen la ficha (9 de 10 con fuente, menos de 2,0 s)", con_cita >= 9 and maximo < 2.0),
        ("MATRIZ-6 docs/matriz_pruebas.md coincide con una ejecución nueva", mp.RUTA.exists() and mp.RUTA.read_text(encoding="utf-8") == mp.documento(filas, con_cita, n, maximo)),
    ]
    for nombre, ok in reglas:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in reglas)
    print(f"{cumplidas} de {len(reglas)} comprobaciones cumplidas")
    return 0 if cumplidas == len(reglas) else 1


if __name__ == "__main__":
    sys.exit(main())
