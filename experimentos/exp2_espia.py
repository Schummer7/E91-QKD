"""4.2 Ataque de interceptar y reenviar sobre una fracción f de los pares.

Dos espías: uno elige al azar entre las bases de Bob y otro usa siempre 67,5
grados, justo entre las dos direcciones de clave, para causar menos errores.
"""
from math import pi

import numpy as np

from e91.analisis import qber_eva, s_eva
from e91.circuitos import ANGULOS_BOB
from e91.protocolo import ejecutar_e91
from e91.util import COLORES, GRIS, MARCAS, guardar_fig, guardar_json, limite_clasico, plt

ESPIAS = {"bases de Bob al azar": ANGULOS_BOB, "ángulo fijo 67,5°": (3 * pi / 8,)}
fs = np.linspace(0, 1, 11)
datos = {}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
x = np.linspace(0, 1, 100)
ax1.plot(x, s_eva(x), color=GRIS, lw=1.5, label="teoría (igual para ambos)")

for k, (nombre, angulos) in enumerate(ESPIAS.items()):
    rs = [ejecutar_e91(20_000, f, angulos, semilla=200 + 50 * k + n) for n, f in enumerate(fs)]
    datos[nombre] = [{"f": round(float(f), 2), **r.resumen()} for f, r in zip(fs, rs)]
    c, m = COLORES[k], MARCAS[k]
    ax1.errorbar(fs, [abs(r.s) for r in rs], [2 * r.sigma_s for r in rs], fmt=m, color=c, label=nombre)
    ax2.plot(x, qber_eva(x, angulos), color=c, lw=1.5)
    ax2.plot(fs, [r.qber for r in rs], m, color=c, label=nombre)
    print(nombre)
    for d in datos[nombre]:
        print(f"  f={d['f']:.1f} S={d['S']:+.3f} QBER={d['QBER']:.3f} "
              f"Eva acierta {d['acierto_eva']:.3f} -> {d['veredicto']}")

f_c = 2 - 2**0.5
ax1.axvline(f_c, color=GRIS, ls=":", lw=1.2)
ax1.text(f_c + 0.01, 2.72, f"f = {f_c:.2f}", color=GRIS, fontsize=9)
limite_clasico(ax1)
ax1.set(xlabel="fracción de pares interceptados, f", ylabel="|S|", title="Parámetro CHSH")
ax1.legend(loc="lower left")
ax2.set(xlabel="fracción de pares interceptados, f", ylabel="QBER", title="Tasa de error de la clave")
ax2.legend()
guardar_json("exp2_espia", datos)
guardar_fig(fig, "exp2_espia")
