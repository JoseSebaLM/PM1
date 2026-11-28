"""Comprueba las mitigaciones de IA que PM1 sí implementa. La comprobación de fundamentación en la salida NO existe (LIM-04)
y se cuenta como no cumplida: es el pendiente más importante antes de usar un modelo real."""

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
]


def main():
    resultados = []
    for nombre, id_prueba in MITIGACIONES:
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", id_prueba], cwd=RAIZ, capture_output=True)
        resultados.append((nombre, r.returncode == 0))
    existe = (RAIZ / "servicio" / "cadena.py").exists()
    resultados.append(("comprobación de fundamentación de la salida (servicio/cadena.py): NO IMPLEMENTADA, ver LIM-04", existe))
    for nombre, ok in resultados:
        print(("cumplida " if ok else "FALLA    ") + nombre)
    cumplidas = sum(ok for _, ok in resultados)
    print(f"{cumplidas} de {len(resultados)} comprobaciones cumplidas")
    return 0 if cumplidas == len(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
