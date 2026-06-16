#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║          PREDICTOR DE PARTIDOS - COPA DEL MUNDO 2026                       ║
║          Modelo Monte Carlo + Ranking FIFA + Head-to-Head                  ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

import random
import math
import time
import os
import sys
from datetime import datetime
from io import StringIO

# ─────────────────────────────────────────────────────────────────────────────
# RANKING FIFA (Junio 2026 - oficial, fuente ESPN/FIFA pre-Mundial)
# ─────────────────────────────────────────────────────────────────────────────
RANKING_FIFA = {
    "Argentina":        1,
    "Francia":          2,
    "España":           3,
    "Inglaterra":       4,
    "Portugal":         5,
    "Brasil":           6,
    "Países Bajos":     7,
    "Bélgica":          8,
    "Alemania":         9,
    "Croacia":         10,
    "Italia":          11,
    "Colombia":        13,
    "México":          14,
    "Senegal":         15,
    "Uruguay":         16,
    "Estados Unidos":  17,
    "Japón":           18,
    "Suiza":           19,
    "Irán":            20,
    "Dinamarca":       21,
    "Turquía":         22,
    "Ecuador":         23,
    "Austria":         24,
    "Corea del Sur":   25,
    "Nigeria":         26,
    "Australia":       27,
    "Argelia":         28,
    "Egipto":          29,
    "Canadá":          30,
    "Noruega":         31,
    "Ucrania":         32,
    "Costa de Marfil": 33,
    "Panamá":          34,
    "Chile":           37,
    "Suecia":          38,
    "Hungría":         39,
    "Rep. Checa":      40,
    "Paraguay":        41,
    "Escocia":         42,
    "Serbia":          43,
    "Camerún":         44,
    "Túnez":           45,
    "Congo DR":        46,
    "Eslovaquia":      47,
    "Grecia":          48,
    "Venezuela":       49,
    "Uzbekistán":      50,
    "Perú":            55,
    "Qatar":           56,
    "Irak":            57,
    "Georgia":         60,
    "Sudáfrica":       60,
    "Arabia Saudita":  61,
    "Jordania":        63,
    "Bosnia-Herz.":    64,
    "Marruecos":       65,
    "Cabo Verde":      67,
    "Ghana":           73,
    "Nueva Zelanda":   85,
    "Haiti":           83,
    "Curazao":         82,
    "Jamaica":         83,
}

# ─────────────────────────────────────────────────────────────────────────────
# FIXTURE COMPLETO - FASE DE GRUPOS MUNDIAL 2026
# Organizados por Grupo (A-L) · Fuente oficial FIFA
# ─────────────────────────────────────────────────────────────────────────────
GRUPOS = {
    "A": [
        ( 1, "México",          "Sudáfrica"),
        ( 2, "Corea del Sur",   "Rep. Checa"),
        (28, "México",          "Corea del Sur"),
        (25, "Rep. Checa",      "Sudáfrica"),
        (53, "Sudáfrica",       "Corea del Sur"),
        (54, "Rep. Checa",      "México"),
    ],
    "B": [
        ( 3, "Canadá",          "Bosnia-Herz."),
        ( 5, "Qatar",           "Suiza"),
        (26, "Suiza",           "Bosnia-Herz."),
        (27, "Canadá",          "Qatar"),
        (49, "Suiza",           "Canadá"),
        (50, "Bosnia-Herz.",    "Qatar"),
    ],
    "C": [
        ( 6, "Brasil",          "Marruecos"),
        ( 7, "Haiti",           "Escocia"),
        (30, "Escocia",         "Marruecos"),
        (31, "Brasil",          "Haiti"),
        (51, "Escocia",         "Brasil"),
        (52, "Marruecos",       "Haiti"),
    ],
    "D": [
        ( 4, "Estados Unidos",  "Paraguay"),
        ( 8, "Australia",       "Turquía"),
        (29, "Estados Unidos",  "Australia"),
        (32, "Turquía",         "Paraguay"),
        (59, "Turquía",         "Estados Unidos"),
        (60, "Paraguay",        "Australia"),
    ],
    "E": [
        ( 9, "Alemania",        "Curazao"),
        (11, "Costa de Marfil", "Ecuador"),
        (34, "Alemania",        "Costa de Marfil"),
        (35, "Ecuador",         "Curazao"),
        (55, "Ecuador",         "Alemania"),
        (56, "Curazao",         "Costa de Marfil"),
    ],
    "F": [
        (10, "Países Bajos",    "Japón"),
        (12, "Suecia",          "Túnez"),
        (33, "Países Bajos",    "Suecia"),
        (36, "Túnez",           "Japón"),
        (57, "Túnez",           "Países Bajos"),
        (58, "Japón",           "Suecia"),
    ],
    "G": [
        (14, "Bélgica",         "Egipto"),
        (16, "Irán",            "Nueva Zelanda"),
        (38, "Bélgica",         "Irán"),
        (40, "Nueva Zelanda",   "Egipto"),
        (65, "Nueva Zelanda",   "Bélgica"),
        (66, "Egipto",          "Irán"),
    ],
    "H": [
        (13, "España",          "Cabo Verde"),
        (15, "Arabia Saudita",  "Uruguay"),
        (37, "España",          "Arabia Saudita"),
        (39, "Uruguay",         "Cabo Verde"),
        (63, "Uruguay",         "España"),
        (64, "Cabo Verde",      "Arabia Saudita"),
    ],
    "I": [
        (17, "Francia",         "Senegal"),
        (18, "Irak",            "Noruega"),
        (42, "Francia",         "Irak"),
        (43, "Noruega",         "Senegal"),
        (61, "Senegal",         "Irak"),
        (62, "Noruega",         "Francia"),
    ],
    "J": [
        (19, "Argentina",       "Argelia"),
        (20, "Austria",         "Jordania"),
        (41, "Argentina",       "Austria"),
        (44, "Jordania",        "Argelia"),
        (71, "Jordania",        "Argentina"),
        (72, "Argelia",         "Austria"),
    ],
    "K": [
        (21, "Portugal",        "Congo DR"),
        (24, "Uzbekistán",      "Colombia"),
        (45, "Portugal",        "Uzbekistán"),
        (48, "Colombia",        "Congo DR"),
        (69, "Colombia",        "Portugal"),
        (70, "Congo DR",        "Uzbekistán"),
    ],
    "L": [
        (22, "Inglaterra",      "Croacia"),
        (23, "Ghana",           "Panamá"),
        (46, "Inglaterra",      "Ghana"),
        (47, "Panamá",          "Croacia"),
        (67, "Panamá",          "Inglaterra"),
        (68, "Croacia",         "Ghana"),
    ],
}

# Diccionario plano para búsqueda rápida por número
PARTIDOS = {n: (a, b) for partidos in GRUPOS.values() for n, a, b in partidos}

# ─────────────────────────────────────────────────────────────────────────────
# CARPETA DE RESULTADOS
# ─────────────────────────────────────────────────────────────────────────────
CARPETA_RESULTADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")


def inicializar_carpeta_resultados():
    if not os.path.exists(CARPETA_RESULTADOS):
        os.makedirs(CARPETA_RESULTADOS)


def nombre_archivo(equipo_a, equipo_b):
    ea = equipo_a.replace(" ", "").replace(".", "")
    eb = equipo_b.replace(" ", "").replace(".", "")
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    return os.path.join(CARPETA_RESULTADOS, f"{ea}_vs_{eb}_{ts}.txt")


# ─────────────────────────────────────────────────────────────────────────────
# ESCRITURA DUAL: pantalla + buffer TXT
# ─────────────────────────────────────────────────────────────────────────────
_buffer_txt = None


def iniciar_captura():
    global _buffer_txt
    _buffer_txt = StringIO()


def salida(texto="", fin="\n"):
    print(texto, end=fin)
    if _buffer_txt is not None:
        _buffer_txt.write(texto + fin)


def guardar_resultado(ruta):
    global _buffer_txt
    if _buffer_txt is None:
        return
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(_buffer_txt.getvalue())
    _buffer_txt = None


# ─────────────────────────────────────────────────────────────────────────────

def limpiar_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')


def banner():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║        ⚽  PREDICTOR MUNDIAL 2026 - MODELO MONTE CARLO  ⚽                 ║
║                                                                            ║
║        [ Ranking FIFA + Head-to-Head + Simulación Estocástica ]           ║
║                                                                            ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")


def separador(char="─", ancho=78, capturar=False):
    linea = char * ancho
    if capturar:
        salida(linea)
    else:
        print(linea)


def titulo_seccion(texto, capturar=False):
    if capturar:
        salida()
        salida("═" * 78)
        salida(f"  ▶  {texto}")
        salida("═" * 78)
    else:
        print()
        separador("═")
        print(f"  ▶  {texto}")
        separador("═")


def ranking_a_fuerza(ranking):
    fuerza_base = 100 - (math.log(ranking) / math.log(200)) * 60
    return max(10, min(100, fuerza_base))


def calcular_factor_h2h(resultados_h2h, equipo_a, equipo_b):
    """
    Calcula el factor de ajuste H2H con peso progresivo según cantidad de partidos.

    Escala de confianza:
      1 partido  →  peso 0.20  (20% H2H, 80% ranking FIFA)
      2 partidos →  peso 0.40
      3 partidos →  peso 0.60
      4 partidos →  peso 0.75
      5+ partidos → peso 0.90  (máximo — siempre algo de ranking)

    Con pocos partidos el H2H apenas mueve el factor.
    Con muchos partidos el H2H domina la corrección.
    """
    if not resultados_h2h:
        return 1.0, 1.0

    victorias_a   = 0
    empates       = 0
    victorias_b   = 0
    goles_a_total = 0
    goles_b_total = 0

    for resultado in resultados_h2h:
        ga, gb = resultado
        goles_a_total += ga
        goles_b_total += gb
        if ga > gb:
            victorias_a += 1
        elif gb > ga:
            victorias_b += 1
        else:
            empates += 1

    total     = len(resultados_h2h)
    tasa_a    = (victorias_a + 0.5 * empates) / total
    tasa_b    = (victorias_b + 0.5 * empates) / total
    dif_goles = (goles_a_total - goles_b_total) / total

    # ── Peso progresivo según cantidad de partidos ──
    tabla_pesos = {1: 0.20, 2: 0.40, 3: 0.60, 4: 0.75}
    peso = tabla_pesos.get(total, 0.90)   # 5+ partidos → 0.90

    # Factor bruto (sin ponderar) — igual que antes
    factor_a_bruto = 1.0 + (tasa_a - 0.5) * 0.4 + dif_goles * 0.05
    factor_b_bruto = 1.0 + (tasa_b - 0.5) * 0.4 - dif_goles * 0.05

    # Interpolar entre neutro (1.0) y factor bruto según el peso
    # peso=0.20 → casi neutro | peso=0.90 → casi factor bruto
    factor_a = 1.0 + (factor_a_bruto - 1.0) * peso
    factor_b = 1.0 + (factor_b_bruto - 1.0) * peso

    return max(0.7, factor_a), max(0.7, factor_b)


def simular_partido(fuerza_a, fuerza_b, factor_a=1.0, factor_b=1.0):
    fa = fuerza_a * factor_a
    fb = fuerza_b * factor_b
    total    = fa + fb
    lambda_a = (fa / total) * 2.6
    lambda_b = (fb / total) * 2.6

    def poisson(lam):
        L = math.exp(-lam)
        k = 0
        p = 1.0
        while p > L:
            k += 1
            p *= random.random()
        return k - 1

    goles_a = poisson(lambda_a)
    goles_b = poisson(lambda_b)

    if goles_a > goles_b:
        return 'A', goles_a, goles_b
    elif goles_b > goles_a:
        return 'B', goles_a, goles_b
    else:
        return 'E', goles_a, goles_b


def barra_progreso(actual, total, ancho=50):
    pct   = actual / total
    lleno = int(ancho * pct)
    barra = "█" * lleno + "░" * (ancho - lleno)
    print(f"\r  [{barra}] {pct*100:5.1f}%  ({actual:,}/{total:,})", end="", flush=True)


def ejecutar_simulacion(equipo_a, equipo_b, fuerza_a, fuerza_b,
                        factor_a, factor_b, n_simulaciones):
    victorias_a   = 0
    victorias_b   = 0
    empates       = 0
    goles_a_total = 0
    goles_b_total = 0
    marcadores    = {}

    print()
    print(f"  Simulando {n_simulaciones:,} partidos...")
    print()

    paso = max(1, n_simulaciones // 100)

    for i in range(1, n_simulaciones + 1):
        resultado, ga, gb = simular_partido(fuerza_a, fuerza_b, factor_a, factor_b)
        goles_a_total += ga
        goles_b_total += gb
        marcador = f"{ga}-{gb}"
        marcadores[marcador] = marcadores.get(marcador, 0) + 1

        if resultado == 'A':
            victorias_a += 1
        elif resultado == 'B':
            victorias_b += 1
        else:
            empates += 1

        if i % paso == 0 or i == n_simulaciones:
            barra_progreso(i, n_simulaciones)

    print()

    top_marcadores = sorted(marcadores.items(), key=lambda x: x[1], reverse=True)[:8]

    return {
        "victorias_a":    victorias_a,
        "victorias_b":    victorias_b,
        "empates":        empates,
        "goles_a_prom":   goles_a_total / n_simulaciones,
        "goles_b_prom":   goles_b_total / n_simulaciones,
        "top_marcadores": top_marcadores,
        "total":          n_simulaciones
    }


def mostrar_resultados(equipo_a, equipo_b, ranking_a, ranking_b,
                       fuerza_a, fuerza_b, stats, n_sim, h2h):
    total = stats["total"]
    pct_a = stats["victorias_a"] / total * 100
    pct_b = stats["victorias_b"] / total * 100
    pct_e = stats["empates"]     / total * 100

    ts_legible = datetime.now().strftime("%d/%m/%Y  %H:%M")

    titulo_seccion(f"RESULTADOS: {equipo_a.upper()}  vs  {equipo_b.upper()}", capturar=True)

    salida(f"  Generado el: {ts_legible}   |   Simulaciones: {n_sim:,}")
    salida()

    salida(f"  ┌─────────────────────────────┐     ┌─────────────────────────────┐")
    salida(f"  │  {equipo_a:<27} │  VS │  {equipo_b:<27} │")
    salida(f"  │  Ranking FIFA:  #{ranking_a:<10} │     │  Ranking FIFA:  #{ranking_b:<10} │")
    salida(f"  │  Índice de fuerza: {fuerza_a:<7.1f}  │     │  Índice de fuerza: {fuerza_b:<7.1f}  │")
    salida(f"  └─────────────────────────────┘     └─────────────────────────────┘")
    salida()

    if h2h:
        salida(f"  Historial H2H ingresado ({len(h2h)} partido(s)):")
        for idx, (ga, gb) in enumerate(h2h, 1):
            if ga > gb:
                res = f"{equipo_a} ganó"
            elif gb > ga:
                res = f"{equipo_b} ganó"
            else:
                res = "Empate"
            salida(f"    #{idx}  {equipo_a} {ga} - {gb} {equipo_b}   ({res})")
        salida()

    separador("─", capturar=True)
    salida(f"  {'PROBABILIDADES DE RESULTADO':^74}")
    separador("─", capturar=True)

    ancho_barra = 40

    def barra_pct(pct, char_lleno="▓", char_vacio="░"):
        lleno = int(ancho_barra * pct / 100)
        return char_lleno * lleno + char_vacio * (ancho_barra - lleno)

    if pct_a > pct_b and pct_a > pct_e:
        pred = f"⭐ FAVORITO: {equipo_a}"
    elif pct_b > pct_a and pct_b > pct_e:
        pred = f"⭐ FAVORITO: {equipo_b}"
    else:
        pred = "⭐ PARTIDO MUY PAREJO - Empate probable"

    salida()
    salida(f"  🏆 Victoria {equipo_a:<20}  {pct_a:5.1f}%  {barra_pct(pct_a)}")
    salida(f"  🤝 Empate   {'':20}  {pct_e:5.1f}%  {barra_pct(pct_e, '▒', '░')}")
    salida(f"  🏆 Victoria {equipo_b:<20}  {pct_b:5.1f}%  {barra_pct(pct_b)}")
    salida()
    salida(f"  {pred}")
    salida()

    separador("─", capturar=True)
    salida(f"  {'GOLES ESPERADOS (PROMEDIO)':^74}")
    separador("─", capturar=True)
    salida()
    salida(f"  {equipo_a:<25}  ⚽  {stats['goles_a_prom']:.2f}  goles por partido")
    salida(f"  {equipo_b:<25}  ⚽  {stats['goles_b_prom']:.2f}  goles por partido")
    salida(f"  Total esperado:                {stats['goles_a_prom'] + stats['goles_b_prom']:.2f}  goles por partido")
    salida()

    separador("─", capturar=True)
    salida(f"  {'TOP 8 MARCADORES MÁS FRECUENTES':^74}")
    separador("─", capturar=True)
    salida()
    for idx, (marcador, cnt) in enumerate(stats["top_marcadores"], 1):
        pct_marc = cnt / total * 100
        ga, gb   = map(int, marcador.split("-"))
        if ga > gb:
            ganador_marc = f"→ {equipo_a}"
        elif gb > ga:
            ganador_marc = f"→ {equipo_b}"
        else:
            ganador_marc = "→ Empate"
        barra = "█" * int(pct_marc * 2) + "░" * (20 - int(pct_marc * 2))
        salida(f"  {idx:2}. [{marcador:>5}]  {ganador_marc:<28}  {pct_marc:5.2f}%  {barra}")
    salida()

    separador("─", capturar=True)
    salida(f"  {'SEMÁFORO DE INTERPRETACIÓN':^74}")
    separador("─", capturar=True)

    max_pct = max(pct_a, pct_b, pct_e)
    comp    = 100 - max_pct

    if pct_a >= pct_b and pct_a >= pct_e:
        lider, rival = equipo_a, equipo_b
        pct_lider, pct_rival, pct_emp = pct_a, pct_b, pct_e
    elif pct_b >= pct_a and pct_b >= pct_e:
        lider, rival = equipo_b, equipo_a
        pct_lider, pct_rival, pct_emp = pct_b, pct_a, pct_e
    else:
        lider = None

    if max_pct > 70:
        color     = "🟢 VERDE"
        titulo    = "FAVORITO SÓLIDO"
        barra_sem = "████████████  (12/12)"
        if lider:
            lectura = (
                f"  {lider} es el claro favorito con {pct_lider:.1f}% de probabilidad\n"
                f"  de victoria. Solo {comp:.1f}% de las simulaciones dan un resultado\n"
                f"  diferente. La diferencia con {rival} ({pct_rival:.1f}%) y el\n"
                f"  empate ({pct_emp:.1f}%) es muy amplia.\n\n"
                f"  ▶ Lectura: Apuesta con relativa confianza por {lider},\n"
                f"    aunque en el fútbol nada es 100% seguro."
            )
        else:
            lectura = (
                f"  Sorprendentemente el empate domina con {pct_e:.1f}%.\n"
                f"  {equipo_a} ({pct_a:.1f}%) y {equipo_b} ({pct_b:.1f}%) tienen\n"
                f"  probabilidades muy similares de ganar."
            )
    elif max_pct > 55:
        color     = "🟡 AMARILLO"
        titulo    = "LIGERO FAVORITO"
        barra_sem = "████████░░░░  (8/12)"
        if lider:
            lectura = (
                f"  {lider} tiene ventaja con {pct_lider:.1f}%, pero la brecha\n"
                f"  es moderada. El {comp:.1f}% restante se reparte entre\n"
                f"  el empate ({pct_emp:.1f}%) y {rival} ({pct_rival:.1f}%).\n\n"
                f"  ▶ Lectura: {lider} es favorito, pero {rival} tiene opciones\n"
                f"    reales. Un empate tampoco sería sorpresa."
            )
        else:
            lectura = (
                f"  El empate lidera con {pct_e:.1f}%, seguido de cerca por\n"
                f"  {equipo_a} ({pct_a:.1f}%) y {equipo_b} ({pct_b:.1f}%).\n\n"
                f"  ▶ Lectura: Partido equilibrado donde el empate es\n"
                f"    el resultado más frecuente en las simulaciones."
            )
    elif max_pct > 45:
        color     = "🟠 NARANJA"
        titulo    = "PARTIDO ABIERTO"
        barra_sem = "█████░░░░░░░  (5/12)"
        if lider:
            lectura = (
                f"  {lider} lidera apenas con {pct_lider:.1f}%, pero la diferencia\n"
                f"  con el empate ({pct_emp:.1f}%) y {rival} ({pct_rival:.1f}%)\n"
                f"  es pequeña. Los 3 resultados son perfectamente viables.\n\n"
                f"  ▶ Lectura: No hay favorito real. Casi 1 de cada 2 veces\n"
                f"    {lider} NO gana. Cualquier resultado es esperable."
            )
        else:
            lectura = (
                f"  El empate encabeza con {pct_e:.1f}%, muy cerca de\n"
                f"  {equipo_a} ({pct_a:.1f}%) y {equipo_b} ({pct_b:.1f}%).\n\n"
                f"  ▶ Lectura: Los 3 resultados tienen probabilidades\n"
                f"    muy similares. Partido completamente abierto."
            )
    else:
        color     = "🔴 ROJO"
        titulo    = "ALTA INCERTIDUMBRE"
        barra_sem = "██░░░░░░░░░░  (2/12)"
        lectura   = (
            f"  Ningún resultado supera el 45%. El modelo no puede\n"
            f"  identificar un favorito. {equipo_a} ({pct_a:.1f}%),\n"
            f"  empate ({pct_e:.1f}%) y {equipo_b} ({pct_b:.1f}%) están\n"
            f"  prácticamente igualados.\n\n"
            f"  ▶ Lectura: El fútbol en estado puro. Cualquier\n"
            f"    pronóstico es tan válido como otro."
        )

    salida()
    salida(f"  {color}  —  {titulo}")
    salida(f"  {barra_sem}")
    salida()
    salida(lectura)
    salida()
    salida("  ┌─────────────────────────────────────────────────────────────────┐")
    salida("  │  REFERENCIA RÁPIDA                                              │")
    salida("  │  🟢 >70%  Favorito sólido    │  🟠 45-55%  Partido abierto    │")
    salida("  │  🟡 55-70% Ligero favorito   │  🔴 <45%   Alta incertidumbre  │")
    salida("  └─────────────────────────────────────────────────────────────────┘")
    salida(f"  Simulaciones ejecutadas: {n_sim:,}")
    salida()
    separador("═", capturar=True)


def ingresar_h2h(equipo_a, equipo_b):
    titulo_seccion(f"HISTORIAL H2H: {equipo_a} vs {equipo_b}")
    print(f"""
  Ingresa los resultados de enfrentamientos anteriores entre estos equipos.
  Formato: GOLES_{equipo_a[:3].upper()} GOLES_{equipo_b[:3].upper()}   (ej: 2 1)
  Presiona ENTER sin datos para terminar (o si no hay historial).
""")

    resultados = []
    i = 1
    while True:
        try:
            entrada = input(f"  Partido #{i} ({equipo_a} vs {equipo_b}): ").strip()
            if not entrada:
                break
            partes = entrada.split()
            if len(partes) != 2:
                print("  ⚠  Formato incorrecto. Usa: GOL_A GOL_B  (ej: 2 1)")
                continue
            ga, gb = int(partes[0]), int(partes[1])
            resultados.append((ga, gb))
            print(f"     ✓ Registrado: {equipo_a} {ga} - {gb} {equipo_b}")
            i += 1
        except ValueError:
            print("  ⚠  Solo números enteros por favor.")
        except KeyboardInterrupt:
            break

    return resultados


def seleccionar_partido():
    """Muestra el fixture organizado por grupos y devuelve (equipo_a, equipo_b)."""
    while True:
        titulo_seccion("FIXTURE MUNDIAL 2026 - FASE DE GRUPOS")
        print()

        for letra, partidos in GRUPOS.items():
            # Encabezado del grupo con los 4 equipos
            equipos_grupo = []
            vistos = set()
            for _, a, b in partidos:
                if a not in vistos:
                    equipos_grupo.append(a)
                    vistos.add(a)
                if b not in vistos:
                    equipos_grupo.append(b)
                    vistos.add(b)
            encabezado = "  ·  ".join(equipos_grupo)
            print(f"  ── GRUPO {letra}  [{encabezado}]")
            for n, a, b in partidos:
                ra = RANKING_FIFA[a]
                rb = RANKING_FIFA[b]
                print(f"    {n:>2}.  {a:<22} vs  {b:<22}  (#{ra} vs #{rb})")
            print()

        separador()
        try:
            entrada = input("  → Elige número de partido [1-72]: ").strip()
            n = int(entrada)
            if n in PARTIDOS:
                equipo_a, equipo_b = PARTIDOS[n]
                print(f"\n  ✓ Partido #{n}:  {equipo_a}  vs  {equipo_b}")
                print(f"     Ranking FIFA:  #{RANKING_FIFA[equipo_a]}  vs  #{RANKING_FIFA[equipo_b]}")
                time.sleep(1.2)
                return equipo_a, equipo_b
            else:
                print("  ⚠  Número fuera de rango. Elige entre 1 y 72.")
        except ValueError:
            print("  ⚠  Ingresa solo el número del partido.")
        time.sleep(0.5)


def configurar_simulacion():
    titulo_seccion("CONFIGURACIÓN DEL MODELO")
    print("""
  Número de simulaciones Monte Carlo:

    1. Rápido    →    10,000  simulaciones
    2. Estándar  →   100,000  simulaciones  (recomendado)
    3. Preciso   → 1,000,000  simulaciones
    4. Personalizado

""")
    while True:
        try:
            op = input("  Elige opción [1-4]: ").strip()
            if op == "1":   return 10_000
            elif op == "2": return 100_000
            elif op == "3": return 1_000_000
            elif op == "4":
                n = int(input("  Número de simulaciones: ").replace(",", "").replace(".", ""))
                if n < 1000:
                    print("  ⚠  Mínimo 1,000 simulaciones.")
                    continue
                return n
            else:
                print("  ⚠  Elige entre 1 y 4.")
        except ValueError:
            print("  ⚠  Solo números por favor.")


def menu_principal():
    inicializar_carpeta_resultados()
    limpiar_pantalla()
    banner()
    print("""
  Bienvenido al Predictor de Partidos del Mundial 2026.

  Este modelo usa:
  ✦ Fixture completo  →  72 partidos organizados por Grupo (A-L)
  ✦ Ranking FIFA      →  índice de fuerza relativa de cada selección
  ✦ Historial H2H     →  factor de ajuste por enfrentamientos directos
  ✦ Monte Carlo       →  miles de simulaciones con distribución de Poisson
  ✦ Incertidumbre     →  el fútbol es fútbol: todo puede pasar

  Ranking actualizado a Junio 2026 (fuente oficial FIFA/ESPN).
  Los resultados se guardan automáticamente en:  resultados/
""")
    separador()
    input("  Presiona ENTER para comenzar... ")

    while True:
        limpiar_pantalla()
        banner()

        # ── Selección directa del partido del fixture ──
        equipo_a, equipo_b = seleccionar_partido()

        # ── Historial H2H ──
        limpiar_pantalla()
        banner()
        h2h = ingresar_h2h(equipo_a, equipo_b)

        # ── Configurar simulación ──
        limpiar_pantalla()
        banner()
        n_sim = configurar_simulacion()

        # ── Calcular fuerzas ──
        ranking_a = RANKING_FIFA[equipo_a]
        ranking_b = RANKING_FIFA[equipo_b]
        fuerza_a  = ranking_a_fuerza(ranking_a)
        fuerza_b  = ranking_a_fuerza(ranking_b)
        factor_a, factor_b = calcular_factor_h2h(h2h, equipo_a, equipo_b)

        # ── Simular ──
        limpiar_pantalla()
        banner()
        print(f"\n  PARTIDO:  {equipo_a}  vs  {equipo_b}")
        print(f"  Ranking:  #{ranking_a} vs #{ranking_b}")
        print(f"  Fuerza:   {fuerza_a:.1f} vs {fuerza_b:.1f}")
        if h2h:
            print(f"  H2H:      {len(h2h)} partido(s) registrado(s)")
            print(f"  Factor H2H: {equipo_a} x{factor_a:.3f} | {equipo_b} x{factor_b:.3f}")

        stats = ejecutar_simulacion(
            equipo_a, equipo_b, fuerza_a, fuerza_b,
            factor_a, factor_b, n_sim
        )

        # ── Mostrar y guardar ──
        ruta_txt = nombre_archivo(equipo_a, equipo_b)
        iniciar_captura()

        limpiar_pantalla()
        banner()
        mostrar_resultados(
            equipo_a, equipo_b, ranking_a, ranking_b,
            fuerza_a, fuerza_b, stats, n_sim, h2h
        )

        guardar_resultado(ruta_txt)
        print(f"  💾 Resultado guardado en:  resultados/{os.path.basename(ruta_txt)}")
        separador()

        print()
        resp = input("  ¿Simular otro partido? [S/N]: ").strip().lower()
        if resp not in ("s", "si", "sí", "y", "yes"):
            limpiar_pantalla()
            banner()
            print("""
  ¡Gracias por usar el Predictor del Mundial 2026!

  Recuerda: "En el fútbol, hasta el marcador puede ser un resultado de capote."
                                                — La sabiduría popular

""")
            separador()
            break


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\n  [Programa interrumpido por el usuario]\n")
        sys.exit(0)