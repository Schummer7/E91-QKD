from math import pi, sqrt

import numpy as np
import pytest
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

from e91.analisis import qber_canal, qber_eva, s_canal, s_eva, tasa_di
from e91.bb84 import ejecutar_bb84
from e91.circuitos import ANGULOS_BOB, CANALES, preparar_singlete
from e91.protocolo import cifrar_otp, ejecutar_e91

N = 20_000


def test_fuente_es_el_singlete():
    qc = QuantumCircuit(2)
    preparar_singlete(qc)
    objetivo = Statevector(np.array([0, 1, -1, 0]) / sqrt(2))
    assert Statevector(qc).equiv(objetivo)


def test_ideal():
    r = ejecutar_e91(N, semilla=1)
    assert abs(r.s + 2 * sqrt(2)) < 4 * r.sigma_s  # signo incluido
    assert r.qber == 0
    assert r.seguro
    assert abs(len(r.clave_alice) / N - 2 / 9) < 0.015
    assert abs(r.clave_alice.mean() - 0.5) < 0.04


@pytest.mark.parametrize("angulos", [ANGULOS_BOB, (3 * pi / 8,), (0.3,)])
@pytest.mark.parametrize("f", [0.4, 1.0])
def test_espia_coincide_con_teoria(f, angulos):
    r = ejecutar_e91(N, f, angulos, semilla=2)
    assert abs(abs(r.s) - s_eva(f)) < 4 * r.sigma_s
    assert abs(r.qber - qber_eva(f, angulos)) < 0.03
    if f == 1:
        assert abs(r.s) < 2 and not r.seguro


@pytest.mark.parametrize("canal", CANALES)
def test_ruido_coincide_con_teoria(canal):
    r = ejecutar_e91(N, ruido=CANALES[canal](0.2), semilla=3)
    assert abs(abs(r.s) - s_canal(canal, 0.2)) < 4 * r.sigma_s
    assert abs(r.qber - qber_canal(canal, 0.2)) < 0.03


def test_tasa_di():
    assert tasa_di(2 * sqrt(2), 0) == pytest.approx(1, abs=1e-6)
    assert tasa_di(2, 0) == 0
    # umbral conocido de Acín et al. (2007): QBER = 7,1 % con ruido despolarizante
    assert tasa_di(2 * sqrt(2) * (1 - 2 * 0.070), 0.070) > 0
    assert tasa_di(2 * sqrt(2) * (1 - 2 * 0.072), 0.072) == 0


def test_bb84():
    assert ejecutar_bb84(N, semilla=1)["qber"] == 0
    assert abs(ejecutar_bb84(N, 1.0, semilla=1)["qber"] - 0.25) < 0.02


def test_otp():
    r = ejecutar_e91(2_000, semilla=5)
    assert cifrar_otp(cifrar_otp(b"hola", r.clave_alice), r.clave_bob) == b"hola"
    with pytest.raises(ValueError):
        cifrar_otp(b"x" * 10_000, r.clave_alice)


def test_hardware_en_backend_falso():
    from qiskit_ibm_runtime.fake_provider import FakeManilaV2

    from e91.hardware import analizar, lanzar

    d = analizar(lanzar(FakeManilaV2(), 1024, con_eva=True).result())
    assert 2 < abs(d["sin_eva"]["S"]) < 2 * sqrt(2)
    assert abs(d["con_eva"]["S"]) < 2
