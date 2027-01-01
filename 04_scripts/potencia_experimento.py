"""Power of three designs to measure Brand (part 2 of 06_resultados/evaluacion/preregistro.md).

Usage (from the project root, about a minute):
    python 04_scripts/potencia_experimento.py
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, "src")

import numpy as np
import pandas as pd

from mmm_neobank.experimento import go_dark_power, on_off_power, regions_power, summarize_power

REPETITIONS = 2_000
DURATIONS = [8, 16, 24, 52]
SEED = 2026
OUT = Path("06_resultados/evaluacion/potencia.csv")


def main() -> None:
    designs = {
        "apagado continuo": lambda weeks, rng: go_dark_power(weeks, REPETITIONS, rng),
        "encendido y apagado": lambda weeks, rng: on_off_power(weeks, REPETITIONS, rng),
    }
    for share in (0.0, 0.5, 0.9):
        designs[f"regiones, {share:.0%} de ruido comun"] = (
            lambda weeks, rng, share=share: regions_power(weeks, REPETITIONS, rng, share))
    rows = []
    for i, (name, run) in enumerate(designs.items()):
        for weeks in DURATIONS:
            results, true_effect = run(weeks, np.random.default_rng([SEED, i, weeks]))
            rows.append({"design": name, "weeks": weeks, **summarize_power(results, true_effect)})
    table = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT, index=False)
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
