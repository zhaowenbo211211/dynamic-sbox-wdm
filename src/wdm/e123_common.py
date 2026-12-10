"""Shared helpers for the WDM Phase-2 experiments E1-E3.

All experiment scripts (``e1_reversibility.py``, ``e2_isolation.py``,
``e3_metrics.py``) import this module; it centralizes

* ``sys.path`` setup for the parent demo code stack (read-only import);
* payload loading (reuses ``run_wdm.load_payloads`` unchanged);
* domain-separated deterministic seed derivation from
  ``wdm_config.PARAMS["global_seed"]`` -- the ONLY seed source allowed;
* environment-version capture and SHA256 helpers;
* deterministic JSON/CSV writers (no wall-clock fields, sorted keys), so two
  consecutive runs of any script produce byte-identical outputs.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WDM_DIR = Path(__file__).resolve().parent
DEMO_DIR = WDM_DIR.parent
for _d in (str(WDM_DIR), str(DEMO_DIR)):
    if _d not in sys.path:
        sys.path.insert(0, _d)

import wdm_config  # noqa: E402
from chaos_map import default_prime  # noqa: E402

PARAMS = wdm_config.PARAMS
DATA_DIR = WDM_DIR / "data"
TABLES_DIR = WDM_DIR / "tables"


def derive_seed(purpose: str) -> int:
    """Domain-separated deterministic seed from PARAMS['global_seed'].

    seed = int(SHA-256(f"{global_seed}:{purpose}")[0:8]); each experiment
    sub-purpose gets an independent stream without touching any other seed.
    """
    tag = f"{PARAMS['global_seed']}:{purpose}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(tag).digest()[:8], "big")


def env_info() -> dict[str, str]:
    """Environment versions recorded alongside results."""
    return {
        "python": platform.python_version(),
        "numpy": np.__version__,
        "PIL": Image.__version__,
        "platform": platform.platform(),
    }


def params_record() -> dict:
    """PARAMS plus the derived Algorithm-1 primes (same convention as run_wdm)."""
    params = dict(PARAMS)
    params["q_main"] = default_prime(PARAMS["p_main"])
    params["q_control"] = default_prime(PARAMS["p_control"])
    return params


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_array(arr: np.ndarray) -> str:
    return sha256_bytes(np.ascontiguousarray(arr).tobytes())


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def round_floats(obj, ndigits: int = 6):
    """Recursively round floats for stable, readable JSON output."""
    if isinstance(obj, float):
        return round(obj, ndigits)
    if isinstance(obj, dict):
        return {k: round_floats(v, ndigits) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [round_floats(v, ndigits) for v in obj]
    return obj


def write_json(path: Path, payload: dict) -> str:
    """Write deterministic JSON (sorted keys, LF terminator); return SHA256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(round_floats(payload), indent=2, sort_keys=True) + "\n"
    path.write_text(text, encoding="utf-8", newline="\n")
    return sha256_bytes(text.encode("utf-8"))


def write_text(path: Path, text: str) -> str:
    """Write deterministic UTF-8/LF text file; return SHA256."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return sha256_bytes(text.encode("utf-8"))


def bit_errors(a: np.ndarray, b: np.ndarray) -> tuple[int, int]:
    """Return (pixel mismatches, bit errors) between two equal-shape images."""
    xor = np.bitwise_xor(a, b)
    return int(np.count_nonzero(xor)), int(np.bitwise_count(xor).sum())
