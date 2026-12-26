import os
import sys
import tempfile
from pathlib import Path

# A throwaway SQLite database, so tests need neither Docker nor PostgreSQL.
# This must be set before the app is imported.
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
