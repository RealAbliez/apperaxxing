"""Runs the whole chain: python run_all.py  (about 20 s). Rerun after any change in a package bom.yaml, then read WARNINGS and 'changed since review'."""
import subprocess, sys, pathlib
H = pathlib.Path(__file__).resolve().parent
for s in ('build_bom.py', 'cost_model.py', 'make_figures.py', 'make_report.py'): print('=====', s, flush=True); subprocess.run([sys.executable, str(H/s)], check=True, cwd=H)
