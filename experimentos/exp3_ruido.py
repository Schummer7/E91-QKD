"""4.3 Ruido del canal, y comparación espía/ruido en el plano (QBER, |S|)."""
from math import pi

import numpy as np

from e91.analisis import entropia_binaria, qber_canal, qber_eva, s_canal, s_eva, tasa_di
from e91.circuitos import ANGULOS_BOB, CANALES
from e91.protocolo import ejecutar_e91
from e91.util import COLORES, GRIS, MARCAS, guardar_fig, guardar_json, limite_clasico, plt


def umbral(cumple):
    """Mayor p de [0, 1] hasta el que cumple(p) es cierto."""
    xs = np.linspace(0, 1, 20_001)
    ok = np.array([cumple(x) for x in xs])
    return float(xs[np.argmin(ok) - 1])


ps = np.linspace(0, 0.5, 11)
x = np.linspace(0, 0.5, 100)
datos = {"umbrales_teoricos": {}, "medidas": {}}
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))
for k, (nombre, canal) in enumerate(CANALES.items()):
    rs = [ejecutar_e91(20_000, ruido=canal(p) if p else None, semilla=300 + 50 * k + n)
          for n, p in enumerate(ps)]
    datos["medidas"][nombre] = [{"p": round(float(p), 2), **r.resumen()} for p, r in zip(ps, rs)]
    datos["umbrales_teoricos"][nombre] = u = {
        "p_S=2": round(umbral(lambda p: s_canal(nombre, p) > 2), 3),
        "p_tasa_DI=0": round(umbral(lambda p: tasa_di(s_canal(nombre, p), qber_canal(nombre, p)) > 0), 3),
    }
    c, m = COLORES[k], MARCAS[k]
    # bit-flip y phase-flip dan el mismo |S|: marcadores huecos para que se vean ambos
    est = dict(color=c, mfc="white" if nombre == "phase-flip" else c,
               ms=10 if nombre == "phase-flip" else 6, zorder=2 if nombre == "phase-flip" else 3)
    ax1.plot(x, s_canal(nombre, x), color=c, lw=1.5, zorder=1)
    ax1.plot(ps, [abs(r.s) for r in rs], m, label=nombre, **est)
    ax2.plot(x, qber_canal(nombre, x), color=c, lw=1.5, zorder=1)
    ax2.plot(ps, [r.qber for r in rs], m, label=nombre, **est)
    print(f"{nombre:16} {u}")
limite_clasico(ax1)
ax1.set(xlabel="intensidad del ruido, p", ylabel="|S|", title="Parámetro CHSH")
ax2.set(xlabel="intensidad del ruido, p", ylabel="QBER", title="Tasa de error de la clave")
ax2.legend()
guardar_fig(fig, "exp3_ruido")

# --- Espía frente a ruido ----------------------------------------------------
fig, ax = plt.subplots(figsize=(7, 4.5))
f = np.linspace(0, 1, 11)
curvas = {
    "ruido despolarizante": (qber_canal("despolarizante", f / 2), s_canal("despolarizante", f / 2)),
    "espía, bases de Bob al azar": (qber_eva(f, ANGULOS_BOB), s_eva(f)),
    "espía, ángulo fijo 67,5°": (qber_eva(f, (3 * pi / 8,)), s_eva(f)),
}
for k, (nombre, (q, s)) in enumerate(curvas.items()):
    ax.plot(q, s, MARCAS[k] + "-", color=COLORES[k], label=nombre)
# frontera tasa_DI = 0: h(Q) = 1 - chi(S)
s = np.linspace(2.0001, 2 * 2**0.5, 300)
chi = entropia_binaria((1 + np.sqrt((s / 2) ** 2 - 1)) / 2)
q = np.linspace(0, 0.5, 5000)
borde = np.interp(1 - chi, entropia_binaria(q), q)
ax.fill_betweenx(s, 0, borde, color="#e6e5e0", zorder=0, lw=0, label="clave secreta posible (DI)")
limite_clasico(ax, x=0.249, ha="right")
ax.set(xlabel="QBER", ylabel="|S|", xlim=(0, 0.25), title="Espía y ruido en el plano (QBER, |S|), teoría")
ax.legend(loc="upper left", bbox_to_anchor=(1.0, 1.0))
guardar_fig(fig, "exp3_espia_vs_ruido")

for nombre, angs in {"espia_azar": ANGULOS_BOB, "espia_67.5": (3 * pi / 8,)}.items():
    datos["umbrales_teoricos"][nombre] = {
        "f_S=2": round(umbral(lambda f: s_eva(f) > 2), 3),
        "f_tasa_DI=0": round(umbral(lambda f: tasa_di(s_eva(f), qber_eva(f, angs)) > 0), 3),
    }
    print(f"{nombre:16} {datos['umbrales_teoricos'][nombre]}")
guardar_json("exp3_ruido", datos)
