"""Style packs: one file per style with STYLE (the settings, as in STYLES of pbigen.py) and scene() (the drawn header, as in pbiart_scenes.py). The file name is the name of the style."""
import importlib
from pathlib import Path


def packs():
    return {f.stem: importlib.import_module(f"styles.{f.stem}") for f in sorted(Path(__file__).parent.glob("[a-z]*.py"))}
