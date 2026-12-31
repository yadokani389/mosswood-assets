from pathlib import Path
from os import environ

ROOT = Path(__file__).resolve().parent.parent
MATERIALS = Path(environ.get("MOSSWOOD_MATERIALS", ROOT / "assets/polyhaven"))
OUTPUT = ROOT / "output"
