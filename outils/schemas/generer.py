"""Régénère tous les schémas : python3 outils/schemas/generer.py (depuis la racine du dépôt)."""
import importlib
import sys
from pathlib import Path

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI))
SORTIE = ICI.parent.parent / "static" / "img" / "schemas"

for f in sorted(ICI.glob("*.py")):
    if f.stem in ("schemas", "generer", "c4", "verifier_c4"):
        continue
    module = importlib.import_module(f.stem)
    nom = f.stem.replace("_", "-")
    module.d.save(SORTIE / f"{nom}.drawio.svg")
    print("ok", nom)
