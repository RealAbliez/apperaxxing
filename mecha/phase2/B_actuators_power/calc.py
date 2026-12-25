"""Package B: runs the eleven calculation parts for the 90 t machine and prints the figures in report.md. Foot loads after a computer fault come from package E's sf02b.py instead. Parts run one after another, each under 60 s of processor time. Figures: python make_figures.py"""
import subprocess,sys,pathlib; H=pathlib.Path(__file__).resolve().parent
for s in ("gait","feed","leg","hold","loss","arm_level","weight","system","hip26","slope_land","90t"):
    o=subprocess.run([sys.executable,str(H/f"calc_{s}.py")],stdout=subprocess.PIPE,text=True); print(f"\n######## calc_{s}.py\n{o.stdout}",end="",flush=True)
    if o.returncode: sys.exit(f"calc_{s}.py failed")
