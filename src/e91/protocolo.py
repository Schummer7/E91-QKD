"""Ejecución del protocolo E91 completo en Qiskit Aer."""
from dataclasses import dataclass, field

import numpy as np
from qiskit_aer import AerSimulator

from .analisis import chsh_desde_correlaciones, tasa_di
from .circuitos import (
    ANGULOS_ALICE,
    ANGULOS_BOB,
    PARES_CLAVE,
    circuito_e91,
)


@dataclass
class Resultado:
    """Registro ronda a ronda. bit_eva vale -1 donde Eva no ha interceptado."""

    base_a: np.ndarray
    base_b: np.ndarray
    bit_a: np.ndarray
    bit_b: np.ndarray
    bit_eva: np.ndarray
    correlaciones: dict = field(init=False)

    def __post_init__(self):
        signo = 1 - 2 * (self.bit_a ^ self.bit_b)  # +1 si coinciden, -1 si no
        self.correlaciones = {}
        for i in range(3):
            for j in range(3):
                m = (self.base_a == i) & (self.base_b == j)
                if m.any():
                    self.correlaciones[i, j] = (float(signo[m].mean()), int(m.sum()))
        self.s, self.sigma_s = chsh_desde_correlaciones(self.correlaciones)

        m = np.zeros(len(self.bit_a), dtype=bool)
        for i, j in PARES_CLAVE:
            m |= (self.base_a == i) & (self.base_b == j)
        self.clave_alice = self.bit_a[m]
        self.clave_bob = 1 - self.bit_b[m]  # singlete: anticorrelados, Bob invierte
        # La simulación ve ambas claves. En la realidad se estima revelando una
        # muestra de la clave, que después se descarta.
        self.qber = float(np.mean(self.clave_alice != self.clave_bob))
        # Fracción de la clave de Bob que Eva conoce (si no intercepta, adivina)
        eva = self.bit_eva[m]
        acierto = np.where(eva < 0, 0.5, eva == self.bit_b[m])
        self.acierto_eva = float(acierto.mean())

    @property
    def tasa(self):
        return tasa_di(self.s, self.qber)

    @property
    def seguro(self):
        """Hay violación de CHSH a 3 sigmas y queda clave secreta extraíble."""
        return abs(self.s) - 3 * self.sigma_s > 2 and self.tasa > 0

    def resumen(self):
        return {
            "rondas": len(self.bit_a),
            "S": round(self.s, 4),
            "sigma_S": round(self.sigma_s, 4),
            "QBER": round(self.qber, 4),
            "bits_clave": len(self.clave_alice),
            "tasa_DI": round(self.tasa, 4),
            "acierto_eva": round(self.acierto_eva, 4),
            "veredicto": "CLAVE ACEPTADA" if self.seguro else "ABORTAR",
        }


def ejecutar_e91(n, fraccion_eva=0.0, angulos_eva=ANGULOS_BOB, ruido=None, semilla=None):
    """Simula n pares entrelazados.

    Las bases (y la acción de Eva) se sortean en cada ronda. Las rondas con la
    misma configuración se agrupan en un único circuito con tantos shots como
    rondas: como son independientes, equivale a lanzarlas una a una.
    """
    rng = np.random.default_rng(semilla)
    sim = AerSimulator()
    base_a, base_b = rng.integers(0, 3, n), rng.integers(0, 3, n)
    eva = np.where(
        rng.random(n) < fraccion_eva, rng.integers(0, len(angulos_eva), n), -1
    )
    bit_a, bit_b = np.zeros(n, int), np.zeros(n, int)
    bit_eva = np.full(n, -1)

    for i, j, e in sorted(set(zip(base_a.tolist(), base_b.tolist(), eva.tolist()))):
        idx = np.flatnonzero((base_a == i) & (base_b == j) & (eva == e))
        qc = circuito_e91(
            ANGULOS_ALICE[i],
            ANGULOS_BOB[j],
            angulos_eva[e] if e >= 0 else None,
            ruido,
        )
        memoria = (
            sim.run(qc, shots=len(idx), memory=True, seed_simulator=int(rng.integers(2**31)))
            .result()
            .get_memory()
        )
        # Qiskit es little-endian: "ba", o "e ba" si está Eva
        bit_a[idx] = [int(m[-1]) for m in memoria]
        bit_b[idx] = [int(m[-2]) for m in memoria]
        if e >= 0:
            bit_eva[idx] = [int(m[0]) for m in memoria]
    return Resultado(base_a, base_b, bit_a, bit_b, bit_eva)


def cifrar_otp(datos: bytes, clave) -> bytes:
    """Cifrado de un solo uso (XOR). Cifrar y descifrar es la misma operación."""
    if len(clave) < 8 * len(datos):
        raise ValueError(f"Hacen falta {8 * len(datos)} bits de clave y hay {len(clave)}")
    k = np.packbits(np.asarray(clave[: 8 * len(datos)], dtype=np.uint8)).tobytes()
    return bytes(x ^ y for x, y in zip(datos, k))
