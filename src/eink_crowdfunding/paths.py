"""Repository paths; input data are immutable and generated results are separate."""
import json
import os
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "raw" / "campaigns.csv"
OUTPUT_DIR = Path(os.environ.get("EINK_RESULTS_DIR", ROOT / "results" / "reproduced"))
RESULTS_PATH = OUTPUT_DIR / "results.json"
REFERENCE_PATH = ROOT / "results" / "reference" / "results.json"


def write_json(path: Path, value: Any) -> None:
    """Replace a JSON output atomically; reject non-finite numerical values."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temporary.replace(path)
