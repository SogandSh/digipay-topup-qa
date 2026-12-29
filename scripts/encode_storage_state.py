"""Print a base64 session blob for the STORAGE_STATE_B64 GitHub secret."""

from __future__ import annotations

import base64
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
STORAGE_STATE = PROJECT_ROOT / "storage_state.json"


def main() -> int:
    if not STORAGE_STATE.exists():
        print(f"Missing {STORAGE_STATE.name}. Log in locally first.", file=sys.stderr)
        return 1

    encoded = base64.b64encode(STORAGE_STATE.read_bytes()).decode("ascii")
    print(encoded)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
