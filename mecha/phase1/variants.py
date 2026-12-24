"""C4b extra cases: no spades; chain slowed to its full 80 kN under LC1 rules. Run: variants.py <case>"""
import sys,yaml,pathlib; H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H/'common')); import firstpass as f
c=yaml.safe_load(open(H/'concepts/C4b_octopod_ek160/concept.yaml')); k=sys.argv[1]
if 'nospade' in k: c['stabilisers']=[]
if 'removed' in k: c['masses']=[i for i in c['masses'] if 'spades' not in i['name']]
if 'full80' in k: c['tool']['force_cap_kN']=80
if 'mu-20' in k: f.S['mu_mine']['value']*=.8
m=f.mining(c); w,_=f.walking(c) if 'removed' in k else ({},0); g=lambda x,d:(m[x][d]['tipping_fos'],m[x][d]['sliding_fos'])
print(k,'| LC1 locked axis',g('LC1_working','axis_horizontal'),'any',g('LC1_working','any'),'| LC2 locked axis',g('LC2_stall','axis_horizontal'),'any',g('LC2_stall','any'),m['mass_t'],w.get('slope25'))
