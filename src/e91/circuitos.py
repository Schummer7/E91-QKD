"""Circuitos del protocolo E91.

qubit 0 = Alice, qubit 1 = Bob. Los ángulos son direcciones en el plano XZ de
la esfera de Bloch: 0 es la base Z y pi/2 es la base X.
"""
from math import pi

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.noise import (
    amplitude_damping_error,
    depolarizing_error,
    pauli_error,
)

ANGULOS_ALICE = (0, pi / 4, pi / 2)  # a1, a2, a3
ANGULOS_BOB = (pi / 4, pi / 2, 3 * pi / 4)  # b1, b2, b3

# Índices (i, j) de las parejas de bases
PARES_CLAVE = ((1, 0), (2, 1))  # a2=b1, a3=b2: misma dirección
PARES_CHSH = {(0, 0): +1, (0, 2): -1, (2, 0): +1, (2, 2): +1}  # signo en S

CANALES = {
    "despolarizante": lambda p: depolarizing_error(p, 1),
    "bit-flip": lambda p: pauli_error([("X", p), ("I", 1 - p)]),
    "phase-flip": lambda p: pauli_error([("Z", p), ("I", 1 - p)]),
    "amortiguamiento": lambda p: amplitude_damping_error(p),
}


def preparar_singlete(qc: QuantumCircuit) -> None:
    """|00> -> (|01> - |10>)/sqrt(2): resultados opuestos en cualquier base."""
    qc.x([0, 1])
    qc.h(0)
    qc.cx(0, 1)


def circuito_e91(angulo_a, angulo_b, angulo_eva=None, ruido=None) -> QuantumCircuit:
    """Una ronda: fuente -> canal ruidoso -> Eva (opcional) -> medidas.

    angulo_eva: si no es None, Eva mide el qubit de Bob en esa dirección y le
        reenvía el estado que ha obtenido.
    ruido: QuantumError de Aer aplicado al qubit de Bob.
    """
    qc = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(2, "ab"))
    preparar_singlete(qc)
    qc.barrier()
    if ruido is not None:
        qc.append(ruido, [1])
    if angulo_eva is not None:
        c_eva = ClassicalRegister(1, "eva")
        qc.add_register(c_eva)
        qc.ry(-angulo_eva, 1)  # gira su base a Z...
        qc.measure(1, c_eva[0])  # ...mide (colapsa el entrelazamiento)...
        qc.ry(angulo_eva, 1)  # ...y reenvía el estado medido
        qc.barrier()
    qc.ry(-angulo_a, 0)
    qc.ry(-angulo_b, 1)
    qc.measure([0, 1], [0, 1])
    return qc
