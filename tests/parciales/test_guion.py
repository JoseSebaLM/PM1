import medir_guion as mg


def test_secciones_se_leen_en_orden():
    texto = "## 1. Problema (1 min)\nhola\n## 2. Arquitectura (2 min)\nchao\n"
    assert [(n, m) for n, m, _ in mg.secciones(texto)] == [("problema", 1), ("arquitectura", 2)]


def test_lo_hablado_excluye_tablas_listas_y_codigo():
    cuerpo = "una dos tres\n| a | b |\n- lista larga\n```\ncodigo aqui\n```\ncuatro"
    assert mg.hablado(cuerpo) == ["una", "dos", "tres", "cuatro"]


def test_el_guion_real_tiene_las_cinco_secciones():
    assert [n for n, _, _ in mg.secciones(mg.GUION.read_text(encoding="utf-8"))] == mg.ORDEN


def test_una_seccion_pasada_de_palabras_se_detecta():
    cuerpo = " ".join(["palabra"] * 131)
    assert len(mg.hablado(cuerpo)) > 1 * mg.PALABRAS_POR_MINUTO
