import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def run_from_project_root(monkeypatch):
    """Paths in the project are relative to its root."""
    monkeypatch.chdir(ROOT)


@pytest.fixture(scope="session")
def lab():
    from mmm_neobank.verdad import run_lab

    previous = Path.cwd()
    os.chdir(ROOT)
    try:
        variables, check = run_lab()
    finally:
        os.chdir(previous)
    assert check == "Regeneration matches original CSV: yes"
    return variables
