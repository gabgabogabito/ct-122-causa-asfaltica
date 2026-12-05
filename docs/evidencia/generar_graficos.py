"""Genera los gráficos de la sección 1 del README (Problema e impacto).

Cada número de este archivo aparece textualmente en la fuente indicada junto a él.
Los porcentajes marcados como "cálculo propio" se derivan de esos números y así se
declara en el pie del gráfico. Ejecutar desde la raíz del repositorio:

    python docs/evidencia/generar_graficos.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

SALIDA = Path(__file__).resolve().parent

# Paleta de docs/deterioro-pavimento.png para mantener la identidad visual.
FONDO = "#f6f8f8"
TINTA = "#13303f"
GRIS = "#4f6470"
VERDE = "#0f7f7a"
NARANJA = "#a35110"
ROJO = "#9b3a3a"
CLARO = "#c9d4d8"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.facecolor": FONDO,
    "axes.facecolor": FONDO,
    "axes.edgecolor": CLARO,
    "text.color": TINTA,
    "axes.labelcolor": GRIS,
    "xtick.color": GRIS,
    "ytick.color": TINTA,
})


def encabezado(fig, titulo, subtitulo, pie):
    fig.text(0.04, 0.95, titulo, fontsize=19, weight="bold", va="top")
    fig.text(0.04, 0.875, subtitulo, fontsize=12, color=GRIS, va="top")
    fig.text(0.04, 0.03, pie, fontsize=8.6, color=GRIS, va="bottom", linespacing=1.45)


def limpiar(ax):
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.tick_params(axis="y", length=0)


def km(valor):
    return f"{valor:,.0f}".replace(",", " ")


# ---------------------------------------------------------------------------
# 1. Red vial del Perú: cuánto está pavimentado y en qué condición se reporta
# ---------------------------------------------------------------------------
def grafico_red_vial():
    # MTC/OGPP, "Red vial existente del SINAC según superficie de rodadura", corte dic. 2024 (km).
    redes = [
        ("Red nacional", 22_871, 4_654),
        ("Red departamental", 6_992, 20_740),
        ("Red vecinal", 4_144, 116_452),
    ]
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16, 7.2), dpi=110, gridspec_kw={"width_ratios": [1, 1.05], "wspace": 0.7}
    )
    fig.subplots_adjust(left=0.13, right=0.94, top=0.72, bottom=0.25)

    for i, (nombre, pav, nopav) in enumerate(redes):
        total = pav + nopav
        p = 100 * pav / total
        ax1.barh(i, p, color=VERDE, height=0.55)
        ax1.barh(i, 100 - p, left=p, color=CLARO, height=0.55)
        ax1.text(p + 1.5 if p < 15 else p - 1.5, i, f"{p:.1f} %".replace(".", ","),
                 va="center", ha="left" if p < 15 else "right",
                 color=TINTA if p < 15 else "white", weight="bold", fontsize=12)
        ax1.text(101, i, f"total:\n{km(total)} km", va="center", fontsize=9.5, color=GRIS)
    ax1.set_yticks(range(len(redes)), [r[0] for r in redes], fontsize=12)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 100)
    ax1.set_xlabel("% de la longitud de cada red (0–100 %)", fontsize=10)
    ax1.set_title("Superficie pavimentada por red (dic. 2024)", loc="left", fontsize=13,
                  weight="bold", pad=12)
    limpiar(ax1)

    # Tres fuentes oficiales con alcances distintos: cada barra suma 100 % de SU universo.
    condicion = [
        ("Ruta PE-3ND: 83,861 km\nde tramos evaluados (2025)",
         [(28.79, "Pésimo 28,79 %", ROJO), (68.14, "Malo 68,14 %", NARANJA),
          (3.07, "Regular 3,07 %", CLARO)]),
        ("Red nacional pavimentada\nno concesionada (2024)",
         [(41.5, "Buen estado 41,5 %", VERDE),
          (58.5, "Sin desglose público 58,5 %", CLARO)]),
        ("Lima y Callao: 49 puntos\ncríticos supervisados (2019)",
         [(100 * 35 / 49, "Mal estado 35 de 49", NARANJA),
          (100 * 14 / 49, "Buen estado 14", CLARO)]),
    ]
    for i, (nombre, partes) in enumerate(condicion):
        izq = 0
        for valor, etiqueta, color in partes:
            ax2.barh(i, valor, left=izq, color=color, height=0.55, edgecolor=FONDO, linewidth=1.5)
            if valor >= 14:
                oscuro = color in (CLARO,)
                ax2.text(izq + valor / 2, i, etiqueta, ha="center", va="center", fontsize=9.6,
                         color=TINTA if oscuro else "white", weight="bold")
            izq += valor
    ax2.text(101, 0, "Regular\n3,07 %", va="center", fontsize=9, color=GRIS)
    ax2.set_yticks(range(len(condicion)), [c[0] for c in condicion], fontsize=10.5)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 100)
    ax2.set_xlabel("% de cada universo evaluado (0–100 %)", fontsize=10)
    ax2.set_title("Condición reportada por fuentes oficiales", loc="left", fontsize=13,
                  weight="bold", pad=12)
    limpiar(ax2)

    encabezado(
        fig,
        "Gran parte de la red vial peruana no está pavimentada o no está en buen estado",
        "Cada barra usa su propia fuente y su propio universo. No se suman ni se comparan entre sí.",
        "Fuentes: MTC/OGPP, Red vial existente del SINAC según superficie de rodadura, corte dic. 2024 (km; % de cálculo propio). "
        "MTC, R.M. 455-2025-MTC/01.02 (El Peruano), Ruta PE-3ND.\n"
        "Provías Nacional, Informe N.° 2180-2025-MTC/20.4, ficha AEI.01.01, p. 4 (datos al cierre de 2024; el resto no se desglosa). "
        "Defensoría del Pueblo, Informe de Adjuntía N.° 001-2019-DP/AMASPPI.SP, p. 17.\n"
        "Elaboración propia: Causa Asfáltica, CT-122.",
    )
    fig.savefig(SALIDA / "red-vial-peru.png", facecolor=FONDO)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2. Tiempos de la campaña de tesis: calzada vs. gabinete
# ---------------------------------------------------------------------------
def grafico_tiempos():
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(16, 7.4), dpi=110, gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.75}
    )
    fig.subplots_adjust(left=0.19, right=0.95, top=0.72, bottom=0.25)

    # Tabla N.° 24 de la tesis (minutos medidos en la campaña de Javier Prado, flujo de grietas/PCI).
    tareas = [
        ("Inspección a pie\n(UM001–UM003)", 90, ROJO, "En calzada"),
        ("Toma en vehículo\n(tramo de 16 unidades)", 15, VERDE, "En calzada"),
        ("Pase de apuntes a Excel\n(UM001–UM003)", 80, NARANJA, "Gabinete"),
        ("Revisión con visor de tesis\n(UM001–UM003)*", 320, GRIS, "Gabinete"),
    ]
    for i, (nombre, minutos, color, lugar) in enumerate(tareas):
        ax1.barh(i, minutos, color=color, height=0.6)
        ax1.text(minutos + 5, i, f"{minutos} min · {lugar.lower()}", va="center", fontsize=11,
                 weight="bold", color=TINTA)
    ax1.set_yticks(range(len(tareas)), [t[0] for t in tareas], fontsize=11)
    ax1.invert_yaxis()
    ax1.set_xlim(0, 420)
    ax1.set_xlabel("Minutos medidos (eje desde 0)", fontsize=10)
    ax1.set_title("Medido en la campaña de tesis", loc="left", fontsize=13, weight="bold", pad=12)
    limpiar(ax1)

    # Tabla N.° 25 y §8.3: proyección lineal, no medición.
    proy = [("A pie, 15 unidades\n(30 min por unidad)", 450, ROJO, "7 h 30 min"),
            ("Pasada en vehículo\n(tramo completo)", 15, VERDE, "15 min")]
    for i, (nombre, minutos, color, etiqueta) in enumerate(proy):
        ax2.barh(i, minutos, color=color, height=0.55)
        ax2.text(minutos + 8, i, etiqueta, va="center", fontsize=12, weight="bold")
    ax2.set_yticks(range(len(proy)), [p[0] for p in proy], fontsize=11)
    ax2.invert_yaxis()
    ax2.set_xlim(0, 560)
    ax2.set_xlabel("Minutos en calzada (eje desde 0)", fontsize=10)
    ax2.set_title("Proyección de tiempo en calzada", loc="left", fontsize=13, weight="bold", pad=12)
    ax2.text(0, 1.8, "Proyección lineal de la tesis (15 × 30 min).\nExcluye todo el trabajo de gabinete.",
             fontsize=9.5, color=GRIS, style="italic")
    limpiar(ax2)

    encabezado(
        fig,
        "Medir a pie concentra el tiempo junto al tránsito; el gabinete no desaparece",
        "Campaña previa del equipo en la vía auxiliar de Javier Prado Este (flujo PCI de grietas; los baches se midieron a pie).",
        "* Los 320 min no incluyen inferencia, extracción de fotogramas, recorte, mosaico ni filtros. El visor estaba en desarrollo.\n"
        "Fuente: Muñoz Valiente y Salhua Vicuña (2026), proyecto final de carrera, UTEC, tablas N.° 24 y N.° 25 y §8.3. "
        "Ingeniero con conocimiento de PCI; unidades de ~250 m².\n"
        "Elaboración propia: Causa Asfáltica, CT-122. Los tiempos de Chapa Tu Bache requieren un piloto propio.",
    )
    fig.savefig(SALIDA / "tiempos-campo-gabinete.png", facecolor=FONDO)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Riesgo de trabajar junto al tránsito (EE. UU., referencia internacional)
# ---------------------------------------------------------------------------
def grafico_zonas_trabajo():
    fig, ax = plt.subplots(figsize=(16, 5.6), dpi=110)
    fig.subplots_adjust(left=0.30, right=0.93, top=0.66, bottom=0.30)

    # NIOSH Science Bulletin (10 abr. 2024), datos BLS CFOI 2011–2022.
    filas = [
        ("Muertes laborales en obras viales\n(EE. UU., 2011–2022)", 1462, GRIS, "1 462"),
        ("…de ellas, trabajadores atropellados\npor un vehículo en la zona de obra", 650, ROJO, "650 (44 %)"),
    ]
    for i, (nombre, valor, color, etiqueta) in enumerate(filas):
        ax.barh(i, valor, color=color, height=0.55)
        ax.text(valor + 15, i, etiqueta, va="center", fontsize=13, weight="bold")
    ax.set_yticks(range(len(filas)), [f[0] for f in filas], fontsize=11.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 1700)
    ax.set_xlabel("Trabajadores fallecidos (eje desde 0)", fontsize=10)
    limpiar(ax)

    encabezado(
        fig,
        "En obras viales, casi la mitad de las muertes laborales fueron atropellos",
        "Referencia internacional: no hay una estadística equivalente publicada para inspectores de pavimento en el Perú.",
        "Fuente: NIOSH Science Bulletin, 10 abr. 2024, con datos del BLS Census of Fatal Occupational Injuries 2011–2022.\n"
        "Alcance: todos los trabajadores en obras viales de EE. UU., no solo inspectores. Elaboración propia: Causa Asfáltica, CT-122.",
    )
    fig.savefig(SALIDA / "riesgo-zonas-trabajo.png", facecolor=FONDO)
    plt.close(fig)


if __name__ == "__main__":
    grafico_red_vial()
    grafico_tiempos()
    grafico_zonas_trabajo()
    print("Gráficos guardados en", SALIDA)
