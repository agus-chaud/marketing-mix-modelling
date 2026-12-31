"""True channel curves, taken from the blind lab script (DEC-013).

Only for grading a model that is already fitted: looking earlier biases the priors.
"""
import contextlib
import io
import tempfile
from pathlib import Path

import numpy as np

LAB = Path("99_otros/ground_truth_SELLADO/laboratorio/lab_brand_go_dark.py")
_OUT_LINE = 'OUT = os.path.join(ROOT, "02_datos", "01_Originales", "experimento_brand_off_2023.csv")'
_BRAND_LINE = 'media_new["google_brand_spend"] = np.zeros(NEW)'


def run_lab() -> tuple[dict, str]:
    """Run the lab script in memory. Returns (its variables, its regeneration check).

    Two lines change, only in memory: the output goes to a temporary file, and BRAND_ON keeps
    the spend that Brand would have had without the go-dark.
    """
    source = LAB.read_text(encoding="utf-8")
    for line in (_OUT_LINE, _BRAND_LINE):
        if line not in source:
            raise RuntimeError(f"lab script changed: {line}")
    source = source.replace(_BRAND_LINE, f'BRAND_ON = media_new["google_brand_spend"].copy(); {_BRAND_LINE}')
    log = io.StringIO()
    lab: dict = {}
    with tempfile.TemporaryDirectory() as tmp:
        source = source.replace(_OUT_LINE, f"OUT = {str(Path(tmp) / 'experiment_copy.csv')!r}")
        with contextlib.redirect_stdout(log):
            exec(compile(source, str(LAB), "exec"), lab)
    return lab, log.getvalue().splitlines()[0]


def _hill(z, ec: float, slope: float):
    return z ** slope / (z ** slope + ec ** slope)


def true_contribution(lab: dict, channel: str, spend: np.ndarray) -> np.ndarray:
    """True KYC per week for a weekly spend series: normalized adstock + Hill saturation."""
    alpha, ec, slope, mean_adstock, beta = lab["S"]["norm"][channel]
    return beta * _hill(lab["adstock_full"](spend, alpha) / mean_adstock, ec, slope)


def true_steady_kyc(lab: dict, channel: str, weekly_spend):
    """True KYC per week if weekly_spend (a number or an array of options) is kept constant."""
    _, ec, slope, mean_adstock, beta = lab["S"]["norm"][channel]
    return beta * _hill(weekly_spend / mean_adstock, ec, slope)
