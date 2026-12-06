from __future__ import annotations
import os
from pathlib import Path

PROJECT_NAME = "址租脉"
DB_PATH = Path(os.environ.get("LEASEPULSE_DB", str(Path(__file__).resolve().parents[2] / "data" / "leasepulse.db")))
