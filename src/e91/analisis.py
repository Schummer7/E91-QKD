"""Estadística y predicciones teóricas (deducidas en docs/teoria.md)."""
from math import pi, sqrt

import numpy as np

S_CUANTICO = 2 * sqrt(2)


def entropia_binaria(x):
    x = np.clip(x, 1e-15, 1 - 1e-15)
    return -x * np.log2(x) - (1 - x) * np.log2(1 - x)


def tasa_di(s, qber) -> float:
    """Tasa de clave secreta independiente del dispositivo (Acín et al. 2007).

    Cota asintótica, en bits secretos por bit de clave tamizada. 0 = abortar.
    """
    s = min(abs(s), S_CUANTICO)
    if s <= 2 or qber >= 0.5:
        return 0.0
    holevo = entropia_binaria((1 + sqrt((s / 2) ** 2 - 1)) / 2)
    return max(0.0, float(1 - entropia_binaria(qber) - holevo))


def chsh_desde_correlaciones(datos):
    """datos: {(i, j): (E, n)}. Devuelve (S, sigma_S)."""
    from .circuitos import PARES_CHSH

    s = sum(signo * datos[par][0] for par, signo in PARES_CHSH.items())
    var = sum((1 - datos[p][0] ** 2) / datos[p][1] for p in PARES_CHSH)
    return s, sqrt(var)


# --- Teoría: el canal contrae los ejes X y Z de Bob por factores tx, tz ------
def contraccion(canal: str, p):
    """(tx, tz) de cada canal."""
    return {
        "despolarizante": (1 - p, 1 - p),
        "bit-flip": (1 + 0 * p, 1 - 2 * p),
        "phase-flip": (1 - 2 * p, 1 + 0 * p),
        "amortiguamiento": (np.sqrt(1 - p), 1 - p),
    }[canal]


def s_canal(canal, p):
    tx, tz = contraccion(canal, p)
    return sqrt(2) * (tx + tz)


def qber_canal(canal, p):
    tx, tz = contraccion(canal, p)
    return (1 - ((tx + tz) / 2 + tx) / 2) / 2


def s_eva(f):
    """|S| si Eva intercepta una fracción f. No depende del ángulo que use."""
    return sqrt(2) * (2 - f)


def qber_eva(f, angulos):
    """QBER si Eva elige al azar entre `angulos`."""
    errores = [np.sin(t - phi) ** 2 / 2 for t in (pi / 4, pi / 2) for phi in angulos]
    return f * np.mean(errores)
