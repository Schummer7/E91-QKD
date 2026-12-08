"""Ejecuta todos los experimentos locales y regenera resultados/."""
import subprocess
import sys
from pathlib import Path

aqui = Path(__file__).parent
for script, *args in (["exp1_ideal.py"], ["exp2_espia.py"], ["exp3_ruido.py"],
                      ["exp4_hardware.py", "--fake", "--eva"], ["exp5_bb84.py"]):
    print(f"\n=== {script} ===", flush=True)
    subprocess.run([sys.executable, aqui / script, *args], check=True)
