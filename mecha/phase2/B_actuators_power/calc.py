"""Package B: runs the six calculation parts and prints every figure in report.md. Parts run side by side where they do not depend on each other (each under 60 s). Figures: python make_figures.py"""
import subprocess,sys,pathlib; H=pathlib.Path(__file__).resolve().parent
start=lambda s:(s,subprocess.Popen([sys.executable,str(H/s)],stdout=subprocess.PIPE,text=True))
def end(x):
    o,_=x[1].communicate(); print(f"\n######## {x[0]}\n{o}",end="",flush=True)
    if x[1].returncode: sys.exit(f"{x[0]} failed")
a,b=start("calc_gait.py"),start("calc_feed.py"); end(a); end(start("calc_leg.py")); c,d=start("calc_hold.py"),start("calc_loss.py"); end(c); end(d); end(b); end(start("calc_system.py"))
