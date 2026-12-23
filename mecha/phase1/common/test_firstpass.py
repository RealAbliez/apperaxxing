"""Hand-checkable tests. Run: python -m pytest or python test_firstpass.py"""
import math, copy, firstpass as f
import numpy as np
W0={'name':'test hexapod','legs':[{'id':i,'foot':p} for i,p in zip(('L1','L2','L3','R1','R2','R3'),([3,2],[0,2],[-3,2],[3,-2],[0,-2],[-3,-2]))],
 'foot_area_m2':0.5,'leg_geometry':{'coxa_m':.5,'femur_m':1.6,'tibia_m':2.2,'nominal_reach_m':1.5,'femur_joint_height_m':1.8},
 'body_level_capability_deg':15,'gait':{'stride_m':0.6,'phases':[['L3'],['L2'],['L1'],['R3'],['R2'],['R1']]},
 'masses':[{'name':'all','kg':40000/1.15,'pos':[0,0,2.0],'basis':'test'}],
 'tool':{'type':'drum','model':'test','power_kW':160,'max_cutting_force_kN':100,'drum_diameter_m':0.72,'rpm':65,'ucs_limit_MPa':110,'cut_points':{'high':[5,0,6.0]}},
 'drive':{'speed_level_m_s':.25,'speed_slope_m_s':.1,'actuation_efficiency':.6,'tool_drive_efficiency':.8,'engine_to_drive_efficiency':.9,'aux_kW':20}}
def test_margin():
    sq=[[1,1],[-1,1],[-1,-1],[1,-1]]
    assert abs(f.margin(sq,np.array([0.25,0]))-0.75)<1e-9 and f.margin(sq,np.array([2.,0]))<0
def test_loads():
    assert np.allclose(f.loads([[1,1],[-1,1],[-1,-1],[1,-1]],np.array([0,0]),400),100)
    q=np.array([.5,0]); v=f.loads([[1,1],[-1,1],[-1,-1],[1,-1]],q,400); assert abs(v.sum()-400)<1e-6 and abs(v[0]+v[3]-300)<1e-6
def test_mass_growth(): assert abs(f.masses(W0,'walk')[0]-40000)<1e-6
def test_tipping_hand():
    """Flat ground, force pushing machine straight back (-X) with zero tangential: only face-normal part.
    Hand: worst case includes tangential; so check against brute hand value for rear edge x=-3, force = 125 kN back + 125 kN up at (5,0,6).
    overturn about rear edge = 125*6 + 125*(5+3) = 1750 kNm; restore = 40*9.81*3 = 1177.2 -> FoS 0.673"""
    c=copy.deepcopy(W0); s=f.S['slope_mine_deg']['value']; f.S['slope_mine_deg']['value']=0
    r=f.mining(c)['LC2_stall']; f.S['slope_mine_deg']['value']=s
    assert abs(r['tipping_fos']-0.67)<0.011, r
def test_working_force(): assert abs(f.working_force_kN(W0['tool'])-160/(math.pi*.72*65/60))<1e-9
def test_ik_closure():
    l=W0['leg_geometry']; k=f.ik(l,1.5,-1.8); assert abs(math.hypot(*k)-1.6)<1e-9 and abs(math.hypot(1.5-k[0],-1.8-k[1])-2.2)<1e-9
if __name__=='__main__':
    for n,t in list(globals().items()):
        if n.startswith('test_'): t(); print('pass',n)
    import json; print(json.dumps(f.run(W0),indent=0,default=str)[900:2400])
