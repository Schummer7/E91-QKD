"""Guardado de resultados y estilo de las gráficas."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DIR = Path(__file__).resolve().parents[2] / "resultados"
COLORES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
MARCAS = ["o", "s", "^", "D"]
GRIS = "#52514e"

plt.rcParams.update({
    "figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e5e0",
    "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.edgecolor": "#b5b4ae",
    "axes.labelcolor": GRIS, "xtick.color": GRIS, "ytick.color": GRIS,
    "lines.linewidth": 2, "lines.markersize": 6, "legend.frameon": False,
})


def guardar_json(nombre, datos):
    DIR.mkdir(exist_ok=True)
    texto = json.dumps(datos, indent=2, ensure_ascii=False) + "\n"
    (DIR / f"{nombre}.json").write_text(texto, encoding="utf-8")


def guardar_fig(fig, nombre):
    DIR.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(DIR / f"{nombre}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def limite_clasico(ax, x=0.0, ha="left"):
    ax.axhline(2, color=GRIS, ls="--", lw=1.2)
    ax.text(x, 1.97, "límite clásico |S| = 2", color=GRIS, va="top", ha=ha, fontsize=9)
