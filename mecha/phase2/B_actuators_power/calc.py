"""Package B: runs the three calculation parts and prints every figure in report.md (about 40 s). Figures: python make_figures.py"""
import subprocess,sys,pathlib; H=pathlib.Path(__file__).resolve().parent
for s in ("calc_gait.py","calc_hold.py","calc_system.py"): subprocess.run([sys.executable,str(H/s)],check=True)
