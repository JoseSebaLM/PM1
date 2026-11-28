import ensayo_demo as ed


def test_la_demo_tiene_siete_pasos_numerados():
    assert [p["id"] for p in ed.PASOS] == [f"PASO-{n}" for n in range(1, 8)]


def test_el_trace_id_se_normaliza():
    assert ed.normalizar('{"trace_id":"trace-ab12cd34"}') == '{"trace_id":"trace-X"}'


def test_el_tiempo_estimado_cabe_en_dos_minutos():
    assert ed.tiempo_estimado() <= ed.MINUTOS_DE_DEMO * 60


def test_el_paso_sin_modelo_usa_el_otro_puerto():
    assert ed.PASOS[-1]["puerto"] == ed.PUERTO_SIN_MODELO and ed.PASOS[-1]["estado"] == 503
