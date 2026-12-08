# E91: distribución cuántica de claves en Qiskit

Protocolo E91 (Ekert, 1991): simulación ideal, ataque de interceptar y reenviar, ruido del canal, ejecución en IBM Quantum y comparación con BB84.

Autores: Ignacio Jiménez Martín y Carlos Schümmer Bengoa. Teoría y demostraciones en [docs/teoria.md](docs/teoria.md).

## Uso

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                          # 16 tests, unos 10 s
python experimentos/todo.py     # regenera resultados/, unos 30 s
```

| Guion | Script |
|---|---|
| 4.1 Simulador ideal | `experimentos/exp1_ideal.py` |
| 4.2 Interceptar y reenviar | `experimentos/exp2_espia.py` |
| 4.3 Ruido | `experimentos/exp3_ruido.py` |
| 4.4 Hardware real | `experimentos/exp4_hardware.py` |
| 3. Comparación con BB84 | `experimentos/exp5_bb84.py` |

### Hardware real

Token en [quantum.cloud.ibm.com](https://quantum.cloud.ibm.com):

```bash
export QISKIT_IBM_TOKEN=...     # PowerShell: $env:QISKIT_IBM_TOKEN="..."
python experimentos/exp4_hardware.py --eva
```

Guarda `resultados/exp4_hardware.json`. Son 18 circuitos de 2 qubits. Con `--fake` se ensaya en local. No subas el token al repo.

## Resultados

20 000 pares por punto.

**Ideal.** S = −2,830 ± 0,030 (teoría: −2,828), QBER 0, 4504 bits de clave.

**Espía.** Interceptándolo todo, |S| ≈ 1,4 = √2, sea cual sea su ángulo. Interceptando menos del 58,6 % se mantiene |S| > 2, así que además de CHSH se exige tasa de clave secreta positiva.

![Espía](resultados/exp2_espia.png)

**Ruido.** |S| cae a 2 con p = 0,29 (despolarizante), pero deja de haber clave segura ya en p = 0,14.

![Ruido](resultados/exp3_ruido.png)

**Espía frente a ruido.** Dan curvas parecidas, así que todo se atribuye al espía.

![Plano](resultados/exp3_espia_vs_ruido.png)

**BB84.** Saca más del doble de clave (9939 bits frente a 4302) y más errores delatan al espía, pero E91 además tiene CHSH.

![BB84](resultados/exp5_bb84.png)

**Hardware.** Pendiente de ejecutar en una QPU. `resultados/exp4_fake.json` es un **ensayo simulado** con el ruido de FakeManilaV2, no hardware real: S = −2,60 sin espía y −1,24 con espía.

## Limitaciones

- Las rondas con la misma configuración se agrupan en un circuito con varios shots; como son independientes, es equivalente.
- No incluye corrección de errores, amplificación de privacidad ni autenticación del canal clásico.
- La tasa de clave es asintótica: no descuenta efectos de clave finita.
