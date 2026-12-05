import sys
from pathlib import Path

# lets the tests import the "app" folder when you just run `pytest`
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
