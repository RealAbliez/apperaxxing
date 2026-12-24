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
    r=f.mining(c)['LC2_stall']['any']; f.S['slope_mine_deg']['value']=s
    assert abs(r['tipping_fos']-0.67)<0.011, r
def test_working_force(): assert abs(f.working_force_kN(W0['tool'])-160/(math.pi*.72*65/60))<1e-9
def test_loads_nonneg_leastnorm():
    p=[[3,2],[0,2],[-3,2],[3,-2],[0,-2],[-3,-2]]; q=np.array([2.2,.5]); v=f.loads(p,q,400.)
    assert (v>=-1e-9).all() and abs(v.sum()-400)<.1 and np.allclose(np.array(p).T@v/400,q,atol=1e-3)
    # brute-force check: no random feasible perturbation has smaller norm
    from scipy.linalg import null_space
    Z=null_space(np.vstack([np.ones(6),np.array(p).T])); r=np.random.default_rng(0)
    for _ in range(4000):
        w=v+Z@r.normal(0,5,Z.shape[1])
        if (w>=0).all(): assert w@w>=v@v-1.0
def test_slide_translation_and_yaw():
    sq=np.array([[1,1],[-1,1],[-1,-1],[1,-1]],float); cap=np.full(4,10.)
    assert abs(f.slide_fos(sq,cap,np.array([20.,0]),0)-2)<.05          # 40 kN capacity / 20 kN
    assert abs(f.slide_fos(sq,cap,np.array([0.,0]),28.284)-2)<.05      # pure yaw: 4*10*sqrt2 / 28.28
    assert f.slide_fos(sq,cap,np.array([20.,0]),28.284)<1.6            # together worse than either
def test_cop_sign():
    # push of 10 kN in -X at height 6 on 100 kN machine at origin moves the centre of pressure to x=-0.6
    cg=np.array([0,0,2.]);g=np.array([0,0,-100.]);F=np.array([-10.,0,0]);p=np.array([5,0,6.]);Mo=np.cross(cg,g)+np.cross(p,F);N=100.
    assert np.allclose(np.array([Mo[1],-Mo[0]])/N,[-.6,0])
def test_heading():
    # axis at (1,0), arm offset -0.3: straight ahead point must give psi=0, and reviewer A's C4 points 24.8 and 35.1 deg
    c={'slew':{'axis':[1.0,0.0],'arm_offset_y':-0.3}}
    assert abs(f.heading(c,[5.7,-0.3,6]))<1e-9
    assert abs(math.degrees(f.heading(c,[5.4,1.7,6]))-24.8)<.1 and abs(math.degrees(f.heading(c,[5.5,2.8,3]))-35.1)<.1
def test_capped_rating():
    t={'ucs_limit_MPa':140,'max_cutting_force_kN':147.5}; assert f.capped_rating(t)==(140,140)
    lo,hi=f.capped_rating({**t,'force_cap_kN':99}); assert abs(lo-93.97)<.05 and abs(hi-114.3)<.2
def test_any_direction_covers_sphere():
    o=f.tool_forces({'type':'chain'},np.array([-1.,0,0]),1.0,1.0,'any'); u=np.array([F for _,F in o])
    assert np.allclose(np.linalg.norm(u,axis=1),math.sqrt(2)); r=np.random.default_rng(0).normal(size=(500,3)); r/=np.linalg.norm(r,axis=1)[:,None]
    assert np.degrees(np.arccos(np.clip((r@u.T/math.sqrt(2)).max(1),-1,1))).max()<11
def test_minmax_load():
    assert abs(f.minmax_load([[1,1],[-1,1],[-1,-1],[1,-1]],np.array([0,0]),400)-100)<1e-6
def test_ik_closure():
    l=W0['leg_geometry']; k=f.ik(l,1.5,-1.8); assert abs(math.hypot(*k)-1.6)<1e-9 and abs(math.hypot(1.5-k[0],-1.8-k[1])-2.2)<1e-9
if __name__=='__main__':
    for n,t in list(globals().items()):
        if n.startswith('test_'): t(); print('pass',n)
    import json; print(json.dumps(f.run(W0),indent=0,default=str)[900:3200])
