"""Objetivo 5: E91 frente a BB84 con el mismo espía."""
from math import pi

import numpy as np

from e91.bb84 import ejecutar_bb84
from e91.circuitos import ANGULOS_BOB
from e91.protocolo import ejecutar_e91
from e91.util import COLORES, MARCAS, guardar_fig, guardar_json, plt

N = 20_000
fs = np.linspace(0, 1, 11)
bb = [ejecutar_bb84(N, f, semilla=500 + k) for k, f in enumerate(fs)]
ea = [ejecutar_e91(N, f, ANGULOS_BOB, semilla=600 + k) for k, f in enumerate(fs)]
eb = [ejecutar_e91(N, f, (3 * pi / 8,), semilla=700 + k) for k, f in enumerate(fs)]

guardar_json("exp5_bb84", {
    "rondas": N,
    "bits_clave": {"BB84": bb[0]["bits_clave"], "E91": len(ea[0].clave_alice)},
    "f": [round(float(f), 2) for f in fs],
    "QBER_BB84": [round(d["qber"], 4) for d in bb],
    "QBER_E91_azar": [round(r.qber, 4) for r in ea],
    "QBER_E91_67.5": [round(r.qber, 4) for r in eb],
})
print(f"Bits de clave con {N} qubits/pares: BB84 {bb[0]['bits_clave']}, E91 {len(ea[0].clave_alice)}")

fig, ax = plt.subplots(figsize=(6.5, 4))
for k, (nombre, y) in enumerate({
    "BB84": [d["qber"] for d in bb],
    "E91, espía al azar": [r.qber for r in ea],
    "E91, espía a 67,5°": [r.qber for r in eb],
}.items()):
    ax.plot(fs, y, MARCAS[k] + "-", color=COLORES[k], label=nombre)
ax.set(xlabel="fracción interceptada, f", ylabel="QBER", title="Errores que delatan al espía")
ax.legend()
guardar_fig(fig, "exp5_bb84")
