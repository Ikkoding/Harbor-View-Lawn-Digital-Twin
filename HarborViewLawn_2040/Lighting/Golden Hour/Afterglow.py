"""Apply the Afterglow review cue to the shared level."""
import os
from pathlib import Path
import runpy

os.environ["HARBOR_LIGHTING_PRESET"] = "Golden Hour"
os.environ["HARBOR_SUNSET_PHASE"] = "Afterglow"
root = Path(__file__).resolve().parents[2]
runpy.run_path(str(root / "Scripts" / "configure_unreal_cinematics.py"))
