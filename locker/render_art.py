"""Compatibility entry point for current boot art; old SVG artwork is archival."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[1]/'boot/generate_theme.py'),run_name='__main__')
