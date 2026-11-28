"""Convierte los PDF oficiales del DEMRE (temario, pruebas, clavijeros) en texto indexable.

Uso:  python -m src.preparar_demre "<carpeta con los PDF>" [corpus/demre]

Solo procesa los PDF cuyo nombre indica que son material DEMRE de M1 (temario, prueba o clavijero)
y descarta material de terceros. El texto queda en corpus/demre/, carpeta que NO se sube a Git
(son documentos de terceros: cada persona los genera desde sus propios PDF).
"""

import re
import sys
from pathlib import Path

from pypdf import PdfReader

DESTINO = "corpus/demre"


def clasificar(nombre):
    """Devuelve (tipo, nombre_de_salida) o None si el archivo no es material DEMRE de M1."""
    minusculas = nombre.lower()
    anio = re.search(r"(20\d\d)", nombre)
    if "temario" in minusculas:
        return "temario", "demre_temario_m1_admision_2027.md"
    if "clavijero" in minusculas:
        edicion = "invierno" if "inv" in minusculas else "regular"
        anios = re.findall(r"(?:PA|^)(20\d\d)", nombre) or ([anio.group(1)] if anio else ["s_f"])
        return "clavijero", f"demre_clavijero_m1_{edicion}_{anios[-1]}.md"
    if "oficial" in minusculas or re.search(r"paes-regular-matematica1", minusculas):
        edicion = "invierno" if "invierno" in minusculas else "regular"
        anios = re.findall(r"-p(20\d\d)", minusculas)
        return "prueba", f"demre_prueba_m1_{edicion}_{anios[-1] if anios else 's_f'}.md"
    return None


def limpiar(texto):
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def main(origen, destino=DESTINO):
    Path(destino).mkdir(parents=True, exist_ok=True)
    for ruta in sorted(Path(origen).glob("*.pdf")):
        clase = clasificar(ruta.name)
        if not clase:
            print(f"Omitido (no es material DEMRE de M1): {ruta.name}")
            continue
        tipo, salida = clase
        paginas = [p.extract_text() or "" for p in PdfReader(str(ruta)).pages]
        cuerpo = f"# DEMRE M1 ({tipo}) - {ruta.name}\n\n" + "\n\n".join(limpiar(p) for p in paginas if p.strip())
        (Path(destino) / salida).write_text(cuerpo, encoding="utf-8")
        print(f"{salida}: {len(cuerpo)} caracteres, {len(paginas)} páginas")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], *(sys.argv[2:3]))
