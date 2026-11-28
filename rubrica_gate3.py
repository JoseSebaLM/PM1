"""Rúbrica del Gate 3 como datos (pesos, umbral, no compensables, fuentes). No se modifica para cambiar un resultado."""

UMBRAL = 60

CRITERIOS = [
    {"id": "C1", "nombre": "Problema, requerimientos y arquitectura", "peso": 10, "fuentes": ["ficha", "decisiones"]},
    {"id": "C2", "nombre": "Funcionamiento end-to-end", "peso": 25, "fuentes": ["frio", "demo", "stack", "ejecucion"]},
    {"id": "C3", "nombre": "Integracion IA, orquestacion y RAG", "peso": 15, "fuentes": ["mitigaciones", "ia"]},
    {"id": "C4", "nombre": "Backend FastAPI y Docker", "peso": 15, "fuentes": ["servicio", "api_md", "dockerfile", "compose"]},
    {"id": "C5", "nombre": "QA, pruebas y evaluacion de calidad", "peso": 10, "fuentes": ["pytest", "matriz", "parciales"]},
    {"id": "C6", "nombre": "Seguridad, riesgos y trazabilidad", "peso": 10, "fuentes": ["riesgos", "secretos", "registro"]},
    {"id": "C7", "nombre": "Documentacion tecnica", "peso": 5, "fuentes": ["readme", "transferencia"]},
    {"id": "C8", "nombre": "Demo y defensa tecnica", "peso": 10, "fuentes": ["guion", "demo", "respaldo"]},
]

NO_COMPENSABLES = [
    {"id": "NC-1", "nombre": "La solucion se ejecuta de punta a punta en el entorno contenerizado", "fuentes": ["frio", "demo", "stack", "ejecucion"], "evaluador": None},
    {"id": "NC-2", "nombre": "El servicio expone endpoints funcionales y validados", "fuentes": ["servicio"], "evaluador": None},
    {"id": "NC-3", "nombre": "La demo se ejecuta en vivo sobre la solucion construida, no sobre material grabado", "fuentes": [], "evaluador": "Que la demostracion corra en vivo, en la defensa."},
    {"id": "NC-4", "nombre": "Sin credenciales ni datos reales en el repositorio ni en el corpus", "fuentes": ["secretos"], "evaluador": "Que los datos del corpus sean simulados."},
]

# Las pruebas de la fuente `ia` son las de PM1 (RAG, recuperacion, cliente, seguridad, supervision y API), no las del proyecto de referencia.
PRUEBAS_IA = ["tests/test_indexacion_rag.py", "tests/test_cliente.py", "tests/test_seguridad_observabilidad.py", "test_gate2.py", "tests/test_api.py"]

# fuente -> (orden, requiere Docker)
FUENTES = {
    "ficha": (["python", "verificar_ficha_completa.py"], False),
    "decisiones": (["python", "verificar_decisiones.py"], False),
    "frio": (["python", "probar_en_frio.py"], False),
    "demo": (["python", "ensayo_demo.py"], False),
    "respaldo": (["python", "ensayo_demo.py", "--comprobar"], False),
    "mitigaciones": (["python", "verificar_mitigaciones.py"], False),
    "ia": (["python", "-m", "pytest", "-q", *PRUEBAS_IA], False),
    "servicio": (["python", "verificar_servicio.py"], False),
    "api_md": (["python", "generar_api_md.py", "--comprobar"], False),
    "dockerfile": (["python", "verificar_dockerfile.py"], False),
    "compose": (["python", "verificar_entrega.py"], False),
    "pytest": (["python", "-m", "pytest", "-q"], False),
    "matriz": (["python", "verificar_matriz.py"], False),
    "parciales": (["python", "verificar_parciales.py"], False),
    "riesgos": (["python", "verificar_riesgos.py"], False),
    "secretos": (["python", "buscar_secretos.py"], False),
    "readme": (["python", "verificar_readme.py"], False),
    "transferencia": (["python", "verificar_transferencia.py"], False),
    "guion": (["python", "medir_guion.py"], False),
    "stack": (["python", "verificar_stack.py"], True),
    "ejecucion": (["python", "verificar_ejecucion.py"], True),
    "registro": (["python", "verificar_registro.py"], True),
}

ENTREGABLES = [
    ("Codigo y contenedor", ["servicio/main.py", "Dockerfile", "compose.yaml"]),
    ("README tecnico", ["README.md"]),
    ("Matrices de prueba y riesgo", ["docs/matriz_pruebas.md", "docs/matriz_riesgos.md"]),
    ("Demo en vivo", ["ensayo_demo.py", "docs/demo_respaldo.md"]),
    ("Presentacion ejecutiva (guion)", ["docs/defensa.md"]),
]
