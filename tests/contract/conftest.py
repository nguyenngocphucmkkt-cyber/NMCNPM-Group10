import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for directory in (ROOT, ROOT / "services/backend", ROOT / "tests/contract"):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))
pytest_plugins = ["group10_db_fixtures"]
