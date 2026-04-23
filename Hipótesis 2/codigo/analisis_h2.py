from pathlib import Path
import sys

current = Path(__file__).resolve()
for candidate in [current.parent] + list(current.parents):
    pipeline_path = candidate / "pipeline.py"
    if pipeline_path.exists():
        if str(candidate) not in sys.path:
            sys.path.insert(0, str(candidate))
        break
else:
    raise FileNotFoundError("No se encontró pipeline.py en la carpeta del entregable.")

from pipeline import run_hypothesis_2

if __name__ == "__main__":
    resultado = run_hypothesis_2()
    print(resultado["summary"])
