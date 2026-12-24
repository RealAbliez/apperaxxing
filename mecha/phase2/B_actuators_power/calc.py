"""Package B: runs the three calculation parts and prints every figure in report.md (under 60 s). Figures: python make_figures.py"""
import subprocess,sys,pathlib; H=pathlib.Path(__file__).resolve().parent
run=lambda s:subprocess.run([sys.executable,str(H/s)],check=True,capture_output=True,text=True).stdout
for s in ("calc_gait.py","calc_hold.py","calc_system.py"): print(run(s),end="",flush=True)
