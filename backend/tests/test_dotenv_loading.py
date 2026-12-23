"""backend/.env must be loaded before the API routers read their settings.

The routers read WIKI_DATA_DIR at import time. When main.py called load_dotenv()
after importing them, a WIKI_DATA_DIR set in backend/.env (the README's way to
open the demo corpus) was silently ignored and the app showed an empty wiki.
"""
import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]

# Fakes load_dotenv() so the test doesn't depend on a real backend/.env file:
# "loading .env" sets WIKI_DATA_DIR, exactly as a line in the file would.
SCRIPT = """
import os, dotenv
os.environ.pop("WIKI_DATA_DIR", None)
def fake_load_dotenv(*args, **kwargs):
    os.environ["WIKI_DATA_DIR"] = "wiki_data/from-dotenv"
    return True
dotenv.load_dotenv = fake_load_dotenv
import main
import api.wiki, api.retrieval, api.lint, api.metrics, api.crawl
dirs = {m.__name__: str(m._WIKI_DATA_DIR) for m in (api.wiki, api.retrieval, api.lint, api.metrics, api.crawl)}
print(dirs)
assert all(d == "wiki_data/from-dotenv" for d in dirs.values()), dirs
"""


def test_wiki_data_dir_from_dotenv_reaches_routers():
    result = subprocess.run(
        [sys.executable, "-c", SCRIPT],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
