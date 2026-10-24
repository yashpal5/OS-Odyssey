import os
import sys
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))


@pytest.fixture(autouse=True)
def isolated_data_dir(tmp_path, monkeypatch):
    """Keep activity logs written during tests out of the real data folder."""
    monkeypatch.setenv("ODYSSEY_DATA_DIR", str(tmp_path / "data"))
    from app.services.history import store

    store.clear()
    yield tmp_path / "data"


REPO_ROOT = BACKEND.parent
SAMPLES = REPO_ROOT / "data" / "sample-workloads"
os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
