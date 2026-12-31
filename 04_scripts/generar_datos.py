"""Create the two raw CSVs of the project without downloading anything from Kaggle.

1. neobank_de_mmm_104w.csv: output of the dataset's own generator (neobank_de_dgp.py).
2. experimento_brand_off_2023.csv: the 8 go-dark weeks from the blind lab (DEC-013).

Existing files are kept. The generator is not edited: only its output folder changes, in memory.
It does not print true parameters, so it is safe to run before fitting a model.

Usage (from the project root):
    python 04_scripts/generar_datos.py
"""
import contextlib
import io
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "02_datos" / "01_Originales"
GENERATOR = RAW_DIR / "neobank_de_dgp.py"
LAB = ROOT / "99_otros" / "ground_truth_SELLADO" / "laboratorio" / "lab_brand_go_dark.py"
MAIN_CSV = RAW_DIR / "neobank_de_mmm_104w.csv"
EXPERIMENT_CSV = RAW_DIR / "experimento_brand_off_2023.csv"
ORIGINAL_OUT_DIR = "/home/claude/"  # folder hard-coded by the dataset author


def run_generator(out_dir: Path) -> dict:
    """Run the dataset generator, writing its files to out_dir. Returns its variables."""
    source = GENERATOR.read_text(encoding="utf-8")
    if ORIGINAL_OUT_DIR not in source:
        raise RuntimeError(f"{GENERATOR.name} changed: {ORIGINAL_OUT_DIR} not found")
    source = source.replace(ORIGINAL_OUT_DIR, f"{out_dir.as_posix()}/")
    variables: dict = {}
    with contextlib.redirect_stdout(io.StringIO()):  # its log shows the true ROAS
        exec(compile(source, str(GENERATOR), "exec"), variables)
    return variables


def run_lab() -> str:
    """Run the blind lab from the project root. Returns the line with its regeneration check."""
    log = io.StringIO()
    previous = Path.cwd()
    os.chdir(ROOT)
    try:
        with contextlib.redirect_stdout(log):
            exec(compile(LAB.read_text(encoding="utf-8"), str(LAB), "exec"), {})
    finally:
        os.chdir(previous)
    return log.getvalue().splitlines()[0]


def main() -> None:
    if MAIN_CSV.exists():
        print(f"kept:    {MAIN_CSV.name}")
    else:
        with tempfile.TemporaryDirectory() as tmp:
            run_generator(Path(tmp))
            MAIN_CSV.write_bytes((Path(tmp) / MAIN_CSV.name).read_bytes())
        print(f"created: {MAIN_CSV.name}")

    if EXPERIMENT_CSV.exists():
        print(f"kept:    {EXPERIMENT_CSV.name}")
    else:
        check = run_lab()
        if not check.endswith("yes"):
            EXPERIMENT_CSV.unlink(missing_ok=True)
            raise SystemExit(f"{MAIN_CSV.name} is not the expected dataset ({check})")
        print(f"created: {EXPERIMENT_CSV.name}")


if __name__ == "__main__":
    main()
