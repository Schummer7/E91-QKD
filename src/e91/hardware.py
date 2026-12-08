"""E91 en IBM Quantum.

En hardware se lanza cada combinación de bases con el mismo número de shots en
vez de sortearlas ronda a ronda: estima las mismas E(a, b) con 9 circuitos.
"""
from math import pi

from qiskit.transpiler import generate_preset_pass_manager

from .analisis import chsh_desde_correlaciones, tasa_di
from .circuitos import ANGULOS_ALICE, ANGULOS_BOB, PARES_CLAVE, circuito_e91

COMBINACIONES = [(i, j) for i in range(3) for j in range(3)]
ANGULO_EVA = 3 * pi / 8  # entre las dos direcciones de clave: su mejor ataque


def circuitos(con_eva=False):
    """9 circuitos sin espía y, si con_eva, otros 9 con Eva interceptando todo."""
    escenarios = [None, ANGULO_EVA] if con_eva else [None]
    return [
        circuito_e91(ANGULOS_ALICE[i], ANGULOS_BOB[j], eva)
        for eva in escenarios
        for i, j in COMBINACIONES
    ]


def lanzar(backend, shots=2048, con_eva=False):
    """Transpila y envía. Devuelve el job sin esperar."""
    from qiskit_ibm_runtime import SamplerV2

    pm = generate_preset_pass_manager(optimization_level=3, backend=backend, seed_transpiler=7)
    sampler = SamplerV2(mode=backend)
    sampler.options.default_shots = shots
    return sampler.run(pm.run(circuitos(con_eva)))


def analizar(resultado):
    """Resultado del Sampler -> {"sin_eva": {...}, "con_eva": {...}}."""
    salida = {}
    nombres = ["sin_eva", "con_eva"][: len(resultado) // 9]
    for k, nombre in enumerate(nombres):
        datos = {}
        for par, pub in zip(COMBINACIONES, list(resultado)[9 * k : 9 * k + 9]):
            c = pub.data.ab.get_counts()
            n = sum(c.values())
            iguales = c.get("00", 0) + c.get("11", 0)
            datos[par] = ((2 * iguales - n) / n, n)
        s, sigma = chsh_desde_correlaciones(datos)
        # QBER: resultados iguales en bases iguales (E = -1 sería perfecto)
        qber = sum((1 + datos[p][0]) / 2 for p in PARES_CLAVE) / len(PARES_CLAVE)
        salida[nombre] = {
            "S": round(s, 4),
            "sigma_S": round(sigma, 4),
            "QBER": round(qber, 4),
            "tasa_DI": round(tasa_di(s, qber), 4),
            "E": {f"a{i+1}b{j+1}": round(e, 4) for (i, j), (e, _) in datos.items()},
        }
    return salida
