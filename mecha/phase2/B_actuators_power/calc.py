"""Package B: runs the eleven calculation parts and prints the figures in report.md. Foot loads after a computer fault come from package E's sf02b.py instead, run as a scratch copy. Parts run side by side where they do not depend on each other (each under 60 s). Figures: python make_figures.py"""
import subprocess,sys,pathlib; H=pathlib.Path(__file__).resolve().parent
start=lambda s:(s,subprocess.Popen([sys.executable,str(H/s)],stdout=subprocess.PIPE,text=True))
def end(x):
    o,_=x[1].communicate(); print(f"\n######## {x[0]}\n{o}",end="",flush=True)
    if x[1].returncode: sys.exit(f"{x[0]} failed")
end(start("calc_gait.py")); end(start("calc_feed.py")); end(start("calc_leg.py")); c,d=start("calc_hold.py"),start("calc_loss.py"); end(c); end(d); end(start("calc_arm_level.py")); end(start("calc_weight.py")); end(start("calc_system.py")); end(start("calc_80t.py")); end(start("calc_hip26.py")); end(start("calc_slope_land.py"))
