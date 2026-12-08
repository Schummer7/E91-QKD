"""4.4 Ejecución en hardware real de IBM.

  python experimentos/exp4_hardware.py --fake              # ensayo local, sin cuenta
  python experimentos/exp4_hardware.py --eva               # QPU real menos ocupada
  python experimentos/exp4_hardware.py --backend ibm_xxx   # QPU concreta
  python experimentos/exp4_hardware.py --job ID            # recuperar un job

Credenciales: variable QISKIT_IBM_TOKEN (y opcional QISKIT_IBM_INSTANCE), o una
cuenta guardada con QiskitRuntimeService.save_account().
"""
import argparse
import os

from e91.hardware import analizar, lanzar
from e91.util import guardar_json

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
ap.add_argument("--fake", action="store_true", help="simula el ruido de una QPU en local")
ap.add_argument("--eva", action="store_true", help="añade los 9 circuitos con espía")
ap.add_argument("--backend")
ap.add_argument("--job")
ap.add_argument("--shots", type=int, default=2048)
args = ap.parse_args()

if args.fake:
    from qiskit_ibm_runtime.fake_provider import FakeManilaV2

    backend = FakeManilaV2()
    job = lanzar(backend, args.shots, args.eva)
    nombre, origen = "exp4_fake", {"backend": backend.name, "hardware_real": False}
else:
    from qiskit_ibm_runtime import QiskitRuntimeService

    token = os.environ.get("QISKIT_IBM_TOKEN")
    if token:
        instancia = os.environ.get("QISKIT_IBM_INSTANCE")
        servicio = QiskitRuntimeService(
            channel="ibm_quantum_platform", token=token,
            **({"instance": instancia} if instancia else {}),
        )
    else:
        servicio = QiskitRuntimeService()
    if args.job:
        job = servicio.job(args.job)
    else:
        backend = (
            servicio.backend(args.backend) if args.backend
            else servicio.least_busy(operational=True, simulator=False)
        )
        job = lanzar(backend, args.shots, args.eva)
        print(f"Job {job.job_id()} en {backend.name}. Si cortas, recupéralo con --job {job.job_id()}")
    nombre = "exp4_hardware"
    origen = {"backend": job.backend().name, "job_id": job.job_id(), "hardware_real": True}

datos = origen | analizar(job.result())
guardar_json(nombre, datos)
for escenario in ("sin_eva", "con_eva"):
    if escenario in datos:
        d = datos[escenario]
        print(f"{escenario}: S = {d['S']:+.3f} ± {d['sigma_S']:.3f}  QBER = {d['QBER']:.3f}  "
              f"tasa DI = {d['tasa_DI']:.3f}")
