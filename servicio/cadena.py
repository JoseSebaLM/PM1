"""Comprobación de fundamentación de la salida (LIM-04): cada oración de la respuesta debe apoyarse en el contexto recuperado.

Es una comprobación léxica, sin otro modelo: se compara la raíz (5 primeras letras, sin tildes) de las palabras con
contenido de cada oración contra las del contexto. Una oración con contenido propio y poco respaldo se elimina; si
no queda ninguna con respaldo, la respuesta pasa a "no encontré". Con el modelo simulado las oraciones son frases del
contexto y siempre pasan; con DeepSeek, que redacta, atrapa lo que el material no trae (por ejemplo, una fórmula o un
dato inventado). No detecta una paráfrasis que cambie el sentido con las mismas palabras: ver LIM-04.
"""

import re
import unicodedata

UMBRAL_RESPALDO = 0.4  # fracción mínima de palabras de la oración que aparecen en el contexto
MINIMO_PALABRAS = 3  # oraciones más cortas (saludos, conectores, "Pista:") no se juzgan
PATRON_CITA = re.compile(r"\[fuente: [^\]]+\]")
VACIAS = {
    "para", "como", "pero", "porque", "cuando", "donde", "este", "esta", "estos", "estas", "ese", "esa", "eso", "esto",
    "aquel", "entre", "sobre", "desde", "hasta", "tiene", "tienes", "tienen", "puede", "puedes", "pueden", "debes",
    "hacer", "haces", "algo", "cada", "todo", "todos", "toda", "todas", "otro", "otra", "otros", "otras", "mismo",
    "misma", "muy", "más", "menos", "también", "solo", "sólo", "luego", "después", "antes", "primero", "segundo", "paso",
    "pasos", "pista", "ejemplo", "decir", "significa", "llama", "llaman", "forma", "manera", "caso", "casos", "entonces",
    "así", "bien", "aquí", "ahora", "siempre", "nunca", "según", "fuente", "material", "pregunta", "respuesta", "recuerda",
    "fíjate", "observa", "piensa", "intenta", "calcula", "calcular", "usar", "usa", "sirve", "quieres", "busca", "buscar",
}


def _sin_tildes(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def _raices(texto):
    vacias = {_sin_tildes(p) for p in VACIAS}
    return [p[:5] for p in re.findall(r"[a-zñ]{4,}", _sin_tildes(texto)) if p not in vacias]


def oraciones(texto):
    return [o for o in re.split(r"(?<=[.!?])\s+|\n+", texto.strip()) if o.strip()]


def respaldo(oracion, raices_contexto):
    """Fracción de palabras con contenido de la oración que están en el contexto (None si es demasiado corta)."""
    propias = _raices(PATRON_CITA.sub("", oracion))
    if len(propias) < MINIMO_PALABRAS:
        return None
    return sum(r in raices_contexto for r in propias) / len(propias)


def comprobar_fundamentacion(texto, contexto):
    """Devuelve (texto_con_solo_oraciones_respaldadas, n_descartadas). Texto vacío: nada quedó respaldado."""
    raices_contexto = set(_raices(PATRON_CITA.sub("", contexto)))
    conservadas, descartadas, juzgadas_ok = [], 0, 0
    for o in oraciones(texto):
        r = respaldo(o, raices_contexto)
        if r is not None and r < UMBRAL_RESPALDO:
            descartadas += 1
            continue
        juzgadas_ok += r is not None
        conservadas.append(o.strip())
    if descartadas and not juzgadas_ok:  # se eliminó todo lo que tenía contenido: no hay respuesta con respaldo
        return "", descartadas
    return " ".join(conservadas), descartadas
