"""Make ``pasc/lib`` and this directory importable for the tests."""
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
for p in (str(_HERE.parent / "lib"), str(_HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)
