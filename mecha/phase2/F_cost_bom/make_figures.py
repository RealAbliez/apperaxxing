"""Figures for report.md from cost_results.json: fig_budget.png and fig_schedule.png."""
import json, pathlib, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = pathlib.Path(__file__).resolve().parent; R = json.load(open(H/'cost_results.json')); m = R['mc']; M = 1e6
INK, SUB, GRID, BLUE, ORANGE, RED = '#191919', '#666666', '#e4e4e4', '#257de0', '#f47230', '#ec4647'
plt.rcParams.update({'font.size': 9, 'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': SUB, 'xtick.color': SUB, 'ytick.color': SUB, 'axes.edgecolor': GRID, 'axes.spines.top': False, 'axes.spines.right': False})
f, (a, b) = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw=dict(width_ratios=[1, 1.35]))
c = np.array(R['cdf']); a.plot(c[:, 1], c[:, 0], color=BLUE, lw=2); a.axvline(50, color=RED, lw=1.2, ls='--'); a.text(49.4, 97, 'client reference 50', color=INK, ha='right', va='top'); a.set_axisbelow(True); a.grid(color=GRID, lw=.6)
for p, l in ((m['p_in']*100, None), (50, 'P50'), (80, 'P80')):
    x = 50 if l is None else m[l]/M; a.plot(x, p, 'o', ms=8, color=BLUE, mec='white', mew=2); a.annotate(f'{p:.0f} % chance within 50' if l is None else f'{l}: {x:.0f}', (x, p), xytext=(9, -11), textcoords='offset points', color=INK)
a.set(xlabel='Total cost, GBP million, money of the day, excl. VAT', ylabel='Chance of finishing at or below, %', ylim=(0, 100), xlim=(25, 115)); a.set_title('Chance of finishing within a given budget', loc='left', fontsize=10, color=INK)
q = R['quarters']; t = np.array(R['cash_total'])/M; k = np.array(R['cash_p80'])/M; n = max(i for i, v in enumerate(t) if v > .005)+1; x = np.arange(n)
b.bar(x, t[:n], .72, color=BLUE, label='Base estimate'); b.bar(x, (k-t)[:n], .72, bottom=t[:n]+.03, color=ORANGE, label='Extra needed to reach P80'); b.set_xticks(x[::2], [q[i] for i in range(0, n, 2)], rotation=45, ha='right', fontsize=8); b.set_axisbelow(True); b.grid(axis='y', color=GRID, lw=.6)
for g in R['gates'][:-1]: xx = g['month']/3-.5; b.axvline(xx, color=SUB, lw=.8, ls=':'); b.text(xx+.1, b.get_ylim()[1]*1.02, g['gate'], ha='center', color=INK, fontsize=8)
b.set(ylabel='GBP million a quarter'); b.set_title('Cash flow by quarter, base schedule', loc='left', fontsize=10, color=INK, pad=16); b.legend(frameon=False, loc='upper left', ncols=2, fontsize=8); b.set_ylim(0, max(k)*1.22)
for g, tx in zip(R['gates'][:-1], b.texts): tx.set_y(b.get_ylim()[1]*1.005)
f.tight_layout(); f.savefig(H/'fig_budget.png', dpi=140); plt.close(f)
S = R['schedule']; f, a = plt.subplots(figsize=(11, 6.6)); K = list(S)
for i, z in enumerate(K):
    s = S[z]; y = len(K)-i
    if s['gate']: a.plot(s['end'], y, 'D', ms=8, color=INK); lab = s['end']
    else: a.barh(y, s['end']-s['start'], .55, left=s['start'], color=ORANGE if s['critical'] else BLUE); lab = s['end']
    a.text(lab+(1.4 if s['gate'] else .9), y, f"{s['start']:.0f}-{s['end']:.0f}" if not s['gate'] else f"month {s['end']:.0f}", va='center', color=SUB, fontsize=8)
a.set_yticks(range(len(K), 0, -1), [f"{z}  {S[z]['name']}" for z in K], fontsize=8.5, color=INK); a.set_axisbelow(True); a.grid(axis='x', color=GRID, lw=.6); a.set_xlabel('Months from funding (assumed 1 April 2027), most likely durations, no risk events'); a.set_xlim(0, max(s['end'] for s in S.values())+6)
from matplotlib.patches import Patch; from matplotlib.lines import Line2D
a.legend(handles=[Patch(color=ORANGE, label='Critical path'), Patch(color=BLUE, label='Has float'), Line2D([], [], marker='D', ls='', color=INK, label='Gate')], frameon=False, loc='lower left', fontsize=8.5)
f.tight_layout(); f.savefig(H/'fig_schedule.png', dpi=130)
