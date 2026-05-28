import argparse
import subprocess
import sys
from pathlib import Path


def run(command: list[str]) -> None:
    print("\n>>> Ejecutando:", " ".join(command), flush=True)
    result = subprocess.run(command)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ejecuta el pipeline completo RetailX DataOps Lakehouse")
    parser.add_argument("--rows", type=int, default=1_000_000, help="Cantidad de registros a generar")
    args = parser.parse_args()

    Path("data").mkdir(exist_ok=True)
    Path("delta").mkdir(exist_ok=True)
    Path("output").mkdir(exist_ok=True)

    run([sys.executable, "jobs/01_generate_dataset.py", "--rows", str(args.rows)])
    run([sys.executable, "-m", "jobs.02_bronze"])
    run([sys.executable, "-m", "jobs.03_silver"])
    run([sys.executable, "-m", "jobs.04_gold"])
    run([sys.executable, "-m", "jobs.05_queries"])

    print("\nPipeline finalizado correctamente.")
    print("Revisa las carpetas delta/ y output/ para evidencias.")


if __name__ == "__main__":
    main()
