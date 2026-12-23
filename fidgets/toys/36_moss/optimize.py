import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "kit"))
from optlib import search

def score(v):
    L, t, R = v["cell"], v["wall"], v["ball_r"]; rho = 3.09 * t * 1.13 / L; E = 26 * rho ** 2; d = 2 * (40 / (4 / 3 * E * math.sqrt(R))) ** (2 / 3); q = 100 * d / (2 * R); weight = 1.21e-3 * rho * 4.19 * R ** 3; strain = 100 * 3 * t * (q / 100 * L / 4) / (2 * (L / 4) ** 2) / 2
    return q, 2 * R / L >= 3.2 and L * .5 - t <= 7.4 and t >= 1.1 and q <= 45 and strain <= 25 and R <= 27, dict(squash_percent=q, density_percent=100 * rho, weight_g=weight, wall_strain_pct=strain, holes_mm=L * .5 - t)
search(__file__, "Squash under a 40 N squeeze, percent (maximise)", "%", "higher", "Open-lattice rule: stiffness is about 26 MPa times density squared, for a gyroid of density 3.09 wall / cell. That goes into the contact formula for a ball between two flat hands.",
 dict(cell=("Cell size", "moss.part", 12, 20, .5, "mm"), wall=("Wall", "moss.part", .8, 1.6, .1, "mm"), ball_r=("Ball radius", "moss.part", 22, 28, 1, "mm")), score,
 ["at least 3.2 cells across, so it feels even", "holes under 7.4 mm, too small for a fingertip", "walls at least 1.1 mm, so every edge can be rounded blunt", "wall strain at most 25 % (TPU)", "at most 54 mm across"], dict(what="common 12 mm lattice", cell=12, wall=1.0, ball_r=25), "The density rule can be out by a factor of two for real prints. Print a small cube first and change the wall if it feels wrong.")
