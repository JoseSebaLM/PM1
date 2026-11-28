import riesgos


def test_hay_nueve_riesgos_con_ids_unicos():
    assert len(riesgos.RIESGOS) == 9 and len({r["id"] for r in riesgos.RIESGOS}) == 9


def test_el_residual_no_supera_al_inherente():
    assert all(riesgos.severidad(r["residual"]) <= riesgos.severidad(r["inherente"]) for r in riesgos.RIESGOS)


def test_los_mayores_residuales_son_parciales():
    mayores = [r for r in riesgos.RIESGOS if riesgos.severidad(r["residual"]) == riesgos.maximo_residual()]
    assert {r["id"] for r in mayores} == {"R-04", "R-09"} and all(r["estado"] == "parcial" for r in mayores)


def test_la_bateria_de_ataques_coincide_con_lo_declarado():
    assert riesgos.bateria_ataques()[2] == []
