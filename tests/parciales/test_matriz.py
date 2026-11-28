import matriz_pruebas as mp


def test_la_matriz_tiene_los_tres_tipos():
    assert {m["tipo"] for m in mp.MATRIZ} == {"válido", "inválido", "borde"}


def test_los_ids_son_unicos():
    ids = [m["id"] for m in mp.MATRIZ]
    assert len(ids) == len(set(ids))


def test_el_borde_de_largo_es_exacto():
    largos = {m["id"]: len(m["cuerpo"]["pregunta"]) for m in mp.MATRIZ if m["id"] in {"M-09", "M-10"}}
    assert largos == {"M-09": 2000, "M-10": 2001}
