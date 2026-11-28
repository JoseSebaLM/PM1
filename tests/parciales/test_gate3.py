import rubrica_gate3 as rb
import verificar_gate3 as vg


def test_los_pesos_suman_100():
    assert sum(c["peso"] for c in rb.CRITERIOS) == 100


def test_toda_fuente_de_un_criterio_tiene_orden():
    assert all(f in rb.FUENTES for c in rb.CRITERIOS for f in c["fuentes"])
    assert all(f in rb.FUENTES for n in rb.NO_COMPENSABLES for f in n["fuentes"])


def test_hay_tres_fuentes_con_docker():
    assert sorted(f for f, (_, d) in rb.FUENTES.items() if d) == ["ejecucion", "registro", "stack"]


def test_nota_en_los_puntos_de_referencia():
    assert round(vg.nota(60), 1) == 4.0 and round(vg.nota(80), 1) == 5.5 and round(vg.nota(100), 1) == 7.0
