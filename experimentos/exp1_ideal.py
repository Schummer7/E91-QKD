"""4.1 Simulador ideal, sin espía ni ruido."""
import numpy as np

from e91.circuitos import ANGULOS_ALICE, ANGULOS_BOB
from e91.protocolo import cifrar_otp, ejecutar_e91
from e91.util import COLORES, GRIS, guardar_fig, guardar_json, plt

r = ejecutar_e91(20_000, semilla=1)
datos = r.resumen()
datos["E"] = {f"a{i+1}b{j+1}": round(e, 4) for (i, j), (e, _) in r.correlaciones.items()}

mensaje = "Mensaje secreto de Alice"
cifrado = cifrar_otp(mensaje.encode(), r.clave_alice)
datos["otp"] = {
    "mensaje": mensaje,
    "cifrado_hex": cifrado.hex(),
    "descifrado": cifrar_otp(cifrado, r.clave_bob).decode(errors="replace"),
}
guardar_json("exp1_ideal", datos)
for k, v in datos.items():
    print(f"{k:12} {v}")

fig, ax = plt.subplots(figsize=(6.5, 4))
x = np.linspace(-140, 60, 200)
ax.plot(x, -np.cos(np.radians(x)), color=GRIS, lw=1.5, label="teoría: −cos(a − b)")
dif = [np.degrees(ANGULOS_ALICE[i] - ANGULOS_BOB[j]) for i, j in r.correlaciones]
ax.plot(dif, [e for e, _ in r.correlaciones.values()], "o",
        color=COLORES[0], label="simulación (9 parejas de bases)")
ax.set(xlabel="a − b (grados)", ylabel="correlación E(a, b)", xlim=(-140, 60),
       title=f"E91 ideal: S = {r.s:.3f} ± {r.sigma_s:.3f}")
ax.legend()
guardar_fig(fig, "exp1_correlaciones")
