import os
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parent


@pytest.fixture(scope="session")
def artifact_dirs():
    paths = {
        "reports": ROOT / "reports",
        "screenshots": ROOT / "screenshots",
        "logs": ROOT / "logs",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def require_env(*names):
    missing = [name for name in names if not os.getenv(name)]
    if missing:
        pytest.skip("Bloqueada: faltan variables reales: " + ", ".join(missing))
