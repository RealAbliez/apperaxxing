"""Lead: what does the machine weigh if legs, bays and frame are sized for its real weight on 25 deg instead of being held at 373 kN?
Inputs: I_weight/report3.md (83.7 t likely, present layout, after tapers and small items) + 0.3 t for D-64 cylinders, power and thicker bay plates (estimate).
Foot loads per tonne on 25 deg, 0.30 m uphill, worst model of review E recheck 2: lost leg settled 390/80, peak 516/80; walking 3.25 (E lower_body_results).
Load-dependent mass: legs 22.3-1.5 (tapers), bays 7.4-0.9, rest of hip frame 9.0. Mass ~ load^p, p=1 careful, p=2/3 bending section with free depth. First estimate only, not a design."""
R=83.7+.3; S=(22.3-1.5)+(7.4-.9)+9.0
for p in (2/3,1.):
    for slope,k in (('25 deg, worst model on rock',390/80),('25 deg, static sum of review E',366/80)):
        m=R
        for _ in range(200): m=R-S+S*max(1,k*m/373)**p
        print(f'p={p:.2f} {slope:32s} machine {m:5.1f} t, settled {k*m:4.0f} kN, peak {516/80*m:4.0f}, walking {3.25*m:4.0f} (now 263), engine level {293*m/80:4.0f} kW of 345, yaw {298*m/80:4.0f} bar of 304 with present bores')
