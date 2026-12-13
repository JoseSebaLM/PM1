"""Verificador del Gate 3: ejecuta las comprobaciones del proyecto, calcula el puntaje con rubrica_gate3.py y decide.

Uso:
  python verificar_gate3.py                         sin Docker: como maximo PROVISIONAL
  python verificar_gate3.py --con-docker            ejecuta tambien stack, ejecucion y registro (APRUEBA exige esto)
  python verificar_gate3.py --con-docker --escribir escribe ademas docs/gate3.md
Codigos de salida: 0 APRUEBA, 1 NO APRUEBA, 2 PROVISIONAL.
"""

import hashlib
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from dotenv import load_dotenv

import rubrica_gate3 as rubrica

RAIZ = Path(__file__).resolve().parent
TOPE = 300


def ejecutar(fuente):
    """Corre una fuente y devuelve (cumplidas, total, nota). Una fuente que no existe vale 0."""
    orden, _ = rubrica.FUENTES[fuente]
    orden = [sys.executable if p == "python" else p for p in orden]
    script = next((p for p in orden[1:] if p.endswith(".py") and not p.startswith("-")), None)
    if script and not (RAIZ / script).exists() and orden[1] != "-m":
        return 0, 1, f"no existe {script}"
    try:
        r = subprocess.run(orden, cwd=RAIZ, capture_output=True, text=True, timeout=TOPE)
    except subprocess.TimeoutExpired:
        return 0, 1, f"paso de {TOPE} s"
    texto = r.stdout + r.stderr
    m = re.findall(r"(\d+) de (\d+) (?:comprobaciones|escenarios|pasos)", texto)
    if m:
        cumplidas, total = map(int, m[-1])
        if r.returncode != 0 and cumplidas == total:
            cumplidas -= 1
        return cumplidas, total, ""
    p = re.search(r"(\d+) passed", texto)
    f = re.search(r"(\d+) failed", texto)
    if p:
        ok, mal = int(p.group(1)), int(f.group(1)) if f else 0
        return (ok, ok + mal, "") if r.returncode == 0 else (ok, ok + mal + 1, "")
    return (1, 1, "") if r.returncode == 0 else (0, 1, "")


def estado_nc(nc, resultados, fallan_nc):
    if nc["id"] in fallan_nc:
        return "FALLA"
    if nc["evaluador"]:
        return "EVALUA (lo confirma el evaluador: " + nc["evaluador"] + ")"
    omitidas = [f for f in nc["fuentes"] if f not in resultados]
    return "SIN EVIDENCIA COMPLETA (omitidas, requieren Docker: " + ", ".join(omitidas) + ")" if omitidas else "cumplido"


def nota(puntaje):
    return 1.0 + 3.0 * puntaje / 60 if puntaje < rubrica.UMBRAL else 4.0 + 3.0 * (puntaje - 60) / 40


def proveedor_configurado():
    """El proveedor con que corre el stack: el del entorno o, si no, el de .env (igual que Compose); mock por omision."""
    load_dotenv(RAIZ / ".env")
    return os.getenv("LLM_PROVEEDOR", "mock") or "mock"


def main(argumentos):
    con_docker = "--con-docker" in argumentos
    faltan = [(n, a) for n, archivos in rubrica.ENTREGABLES for a in archivos if not (RAIZ / a).exists()]
    for n, a in faltan:
        print(f"FALTA {n} -> {a}")
    if faltan:
        print(f"{len({n for n, _ in faltan})} de {len(rubrica.ENTREGABLES)} entregables incompletos: no hay nada que evaluar")
        return 1
    if con_docker:
        subprocess.run(["docker", "compose", "down"], cwd=RAIZ, capture_output=True)
    resultados = {}
    for fuente, (_, docker) in rubrica.FUENTES.items():
        if docker and not con_docker:
            print(f"omitida   {fuente} (requiere Docker)")
            continue
        resultados[fuente] = ejecutar(fuente)
        c, t, nota_ = resultados[fuente]
        print(f"{'cumplida ' if c == t else 'FALLA    '}{fuente}: {c} de {t}" + (f" ({nota_})" if nota_ else ""))
    puntos = {}
    for crit in rubrica.CRITERIOS:
        fracciones = [resultados[f][0] / resultados[f][1] for f in crit["fuentes"] if f in resultados]
        puntos[crit["id"]] = crit["peso"] * sum(fracciones) / len(fracciones) if fracciones else 0.0
    puntaje = round(sum(puntos.values()), 1)
    fallan_nc = []
    for nc in rubrica.NO_COMPENSABLES:
        ejecutadas = [f for f in nc["fuentes"] if f in resultados]
        if nc["fuentes"] and (not ejecutadas or any(resultados[f][0] != resultados[f][1] for f in ejecutadas)):
            fallan_nc.append(nc["id"])
    sin_docker = [f for f, (_, d) in rubrica.FUENTES.items() if d and f not in resultados]
    respaldo_ok = True
    if "respaldo" in resultados:
        respaldo_ok = resultados["respaldo"][0] == resultados["respaldo"][1]
    print()
    for crit in rubrica.CRITERIOS:
        print(f"{crit['id']} {crit['nombre']}: {puntos[crit['id']]:.1f} de {crit['peso']}")
    for nc in rubrica.NO_COMPENSABLES:
        print(f"{nc['id']} {nc['nombre']}: {estado_nc(nc, resultados, fallan_nc)}")
    if fallan_nc or puntaje < rubrica.UMBRAL:
        resultado, codigo = "NO APRUEBA", 1
    elif sin_docker or not respaldo_ok:
        resultado, codigo = ("NO APRUEBA", 1) if con_docker else ("PROVISIONAL", 2)
    else:
        resultado, codigo = "APRUEBA", 0
    if con_docker and codigo == 2:
        resultado, codigo = "NO APRUEBA", 1
    print(f"\nModo: {'con Docker' if con_docker else 'sin Docker'}. Puntaje: {puntaje} de 100. Nota: {nota(puntaje):.1f}. Resultado: {resultado}")
    if "--escribir" in argumentos:
        escribir(resultados, puntos, puntaje, fallan_nc, resultado, con_docker, sin_docker)
        print("docs/gate3.md escrito")
    return codigo


def escribir(resultados, puntos, puntaje, fallan_nc, resultado, con_docker, sin_docker):
    proveedor = proveedor_configurado()
    modelo = "SIMULADO (mock)" if proveedor == "mock" else f"REAL ({proveedor})"
    huella = hashlib.sha256(repr(sorted(resultados.items())).encode()).hexdigest()[:12]
    L = ["# Informe del Gate 3 (generado)", "", f"- Fecha: {time.strftime('%Y-%m-%d %H:%M')}", f"- Modo: {'con Docker' if con_docker else 'sin Docker (fuentes con Docker omitidas: ' + ', '.join(sin_docker) + ')'}", f"- Modelo en el stack: {modelo if con_docker else 'no se levanto el stack'}",
         f"- Huella de la evidencia: `{huella}`", f"- Puntaje: {puntaje} de 100 (umbral {rubrica.UMBRAL})", f"- Nota: {nota(puntaje):.1f}", f"- Resultado: {resultado}", "",
         "| ID | Criterio | Peso | Puntos | Evidencia |", "|---|---|---|---|---|"]
    for c in rubrica.CRITERIOS:
        ev = ", ".join(f"{f} {resultados[f][0]}/{resultados[f][1]}" if f in resultados else f"{f} omitida" for f in c["fuentes"])
        L.append(f"| {c['id']} | {c['nombre']} | {c['peso']} | {puntos[c['id']]:.1f} | {ev} |")
    L += ["", "| ID | No compensable | Estado |", "|---|---|---|"]
    for nc in rubrica.NO_COMPENSABLES:
        L.append(f"| {nc['id']} | {nc['nombre']} | {estado_nc(nc, resultados, fallan_nc)} |")
    L += ["", "## Lo que este informe no demuestra", "", "- Que la presentacion se haya construido: solo se mide el guion.",
          "- Que el tiempo de la demo sea el de una persona real: es una estimacion con 130 palabras por minuto.",
          "- Que los criterios no compensables sean los definitivos: son una propuesta que el validador debe confirmar.",
          "- Lo que solo confirma el evaluador (NC-3 y la parte de datos simulados de NC-4).",
          "- Que el modelo sea real: la corrida uso el simulado (mock)." if proveedor == "mock" else
          f"- Que {proveedor} responda siempre igual: el modelo real no es determinista y las pruebas automaticas usan mock."]
    if not con_docker:
        L.append("- Lo que viva en los contenedores: este informe se genero sin Docker.")
    (RAIZ / "docs" / "gate3.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
