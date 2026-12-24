"""Review E, Recheck 1: failure rates with every part of the chain counted (controllers 100 years and 99 % ASSUMED by package E), own Markov model of check_pl.py."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from check_pl import *
def go(tag,b=.02,**y):
    old=dict(Y); Y.update(dict(ct=100,**{})); Y.update(y); print(tag)
    for n,A,B,k in (('SF01, 16 pressures in set A, 28 in set B',dict(press=16,so=1,vB=1,ct=1),dict(press=28,so=1,vB=1,ct=1),44),('SF02b, one leg, both halves',dict(ang=3,press=4,so=1,vB=7,ct=1),dict(ang=3,press=4,so=1,vB=7,ct=1),16),('SF12, three feet',dict(ang=9,incl=1,so=1,vB=7,ct=1),dict(ang=9,incl=1,so=1,vB=7,ct=1),22),('SF23, three feet and key',dict(ang=9,incl=1,so=1,vB=7,ct=1,key=1),dict(ang=9,incl=1,so=1,vB=7,ct=1,key=1),22)): row(n,A,B,k,beta=b)
    Y.clear(); Y.update(old)
go('as filed: controllers 100 years'); go('controllers 300, angles 726, pressure 2 090 years',ct=300,ang=726,press=2090); go('the same, shared cause 5 %',b=.05,ct=300,ang=726,press=2090)
