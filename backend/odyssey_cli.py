"""Launcher used by scripts/os-odyssey so the CLI works from any directory."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
