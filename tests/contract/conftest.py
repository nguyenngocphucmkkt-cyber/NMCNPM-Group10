import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "services/backend"))
sys.path.insert(0, str(Path(__file__).parent))
pytest_plugins = ["group10_db_fixtures"]
