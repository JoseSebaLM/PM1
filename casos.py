"""Casos HTTP de referencia (válidos e inválidos). Los comparten tests/test_api.py y verificar_servicio.py.

Cada caso: nombre, método, ruta, cuerpo (o None), estado esperado y texto que debe contener la respuesta.
"""

VALIDOS = [
    {"nombre": "salud", "metodo": "GET", "ruta": "/salud", "cuerpo": None, "estado": 200, "contiene": '"proveedor":"mock"'},
    {"nombre": "pregunta con cita", "metodo": "POST", "ruta": "/consultas",
     "cuerpo": {"pregunta": "¿Cómo se calcula la mediana de un conjunto de datos?"}, "estado": 200, "contiene": "pye_posicion.md"},
    {"nombre": "fuente existente", "metodo": "GET", "ruta": "/fuentes/pye_posicion.md", "cuerpo": None, "estado": 200, "contiene": "medidas de posición"},
]

INVALIDOS = [
    {"nombre": "fuente inexistente", "metodo": "GET", "ruta": "/fuentes/no_existe.md", "cuerpo": None, "estado": 404, "contiene": '"codigo":"no_encontrado"'},
    {"nombre": "ruta inexistente", "metodo": "GET", "ruta": "/nada", "cuerpo": None, "estado": 404, "contiene": '"codigo":"no_encontrado"'},
    {"nombre": "método no permitido", "metodo": "PUT", "ruta": "/salud", "cuerpo": None, "estado": 405, "contiene": '"codigo":"metodo_no_permitido"'},
    {"nombre": "pregunta vacía", "metodo": "POST", "ruta": "/consultas", "cuerpo": {"pregunta": "   "}, "estado": 422, "contiene": '"codigo":"solicitud_invalida"'},
    {"nombre": "pregunta demasiado larga", "metodo": "POST", "ruta": "/consultas", "cuerpo": {"pregunta": "a" * 2001}, "estado": 422, "contiene": '"codigo":"solicitud_invalida"'},
    {"nombre": "campo desconocido", "metodo": "POST", "ruta": "/consultas", "cuerpo": {"pregunta": "hola", "extra": 1}, "estado": 422, "contiene": '"codigo":"solicitud_invalida"'},
    {"nombre": "nombre de fuente inválido", "metodo": "GET", "ruta": "/fuentes/archivo.txt", "cuerpo": None, "estado": 422, "contiene": '"codigo":"solicitud_invalida"'},
]

TODOS = VALIDOS + INVALIDOS
