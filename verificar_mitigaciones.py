"""Comprueba las mitigaciones de IA que PM1 implementa, cada una con la prueba que la demuestra. La comprobación de
fundamentación de la salida (servicio/cadena.py) es léxica: sus límites están en LIM-04."""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
MITIGACIONES = [
    ("filtro de inyección en la entrada", "tests/test_seguridad_observabilidad.py::test_filtro_usa_page_content_y_descarta_inyeccion"),
    ("redacción de datos personales antes del modelo", "tests/test_indexacion_rag.py::test_el_proveedor_externo_no_recibe_datos_personales_ni_inyecciones"),
    ("cita real garantizada y citas inventadas eliminadas", "tests/test_indexacion_rag.py::test_cita_inventada_se_elimina_y_se_deja_la_real"),
    ("sin material, no se inventa una cita", "tests/test_indexacion_rag.py::test_pregunta_fuera_del_material_no_inventa_cita"),
    ("modelo caído no tumba el servicio", "tests/test_indexacion_rag.py::test_fallo_del_proveedor_no_tumba_el_servicio"),
    ("modelo real sin clave falla a la vista (503)", "tests/test_api.py::test_modelo_real_sin_llave_responde_503"),
    ("comprobación de fundamentación de la salida (servicio/cadena.py)", "tests/test_cadena.py"),
]


def main():
    resultados = []
    for nombre, id_prueba in MITIGACIONES:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", id_prueba], cwd=RAIZ, capture_output=True)
        resultados.append((nombre, r.returncode == 0))
    usada = "comprobar_fundamentacion" in (RAIZ / "servicio" / "logica.py").read_text(encoding="utf-8")
    resultados.append(("la API aplica la comprobación de fundamentación a cada respuesta", (RAIZ / "servicio" / "cadena.py").exists() and usada))
    for nombre, ok in resultados:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in resultados)
    print(f"{cumplidas} de {len(resultados)} comprobaciones cumplidas")
    return 0 if cumplidas == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
