"""BB84 con interceptar-y-reenviar, para compararlo con E91."""
from itertools import product

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer import AerSimulator


def circuito_bb84(bit, base_a, base_b, base_eva=None):
    """Bases: 0 = Z, 1 = X."""
    qc = QuantumCircuit(QuantumRegister(1, "q"), ClassicalRegister(1, "b"))
    if bit:
        qc.x(0)
    if base_a:
        qc.h(0)
    if base_eva is not None:
        c = ClassicalRegister(1, "eva")
        qc.add_register(c)
        if base_eva:
            qc.h(0)
        qc.measure(0, c[0])
        if base_eva:
            qc.h(0)
    if base_b:
        qc.h(0)
    qc.measure(0, 0)
    return qc


def ejecutar_bb84(n, fraccion_eva=0.0, semilla=None):
    """Devuelve {"qber", "bits_clave"}."""
    rng = np.random.default_rng(semilla)
    sim = AerSimulator()
    bit, ba, bb = rng.integers(0, 2, (3, n))
    eva = np.where(rng.random(n) < fraccion_eva, rng.integers(0, 2, n), -1)
    bit_b = np.zeros(n, int)
    for x, i, j, e in product((0, 1), (0, 1), (0, 1), (-1, 0, 1)):
        idx = np.flatnonzero((bit == x) & (ba == i) & (bb == j) & (eva == e))
        if len(idx) == 0:
            continue
        qc = circuito_bb84(x, i, j, e if e >= 0 else None)
        mem = (
            sim.run(qc, shots=len(idx), memory=True, seed_simulator=int(rng.integers(2**31)))
            .result()
            .get_memory()
        )
        bit_b[idx] = [int(m[-1]) for m in mem]
    ok = ba == bb
    return {"qber": float(np.mean(bit[ok] != bit_b[ok])), "bits_clave": int(ok.sum())}
