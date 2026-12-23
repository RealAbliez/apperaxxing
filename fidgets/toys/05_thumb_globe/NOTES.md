# Thumb globe, notes (finished; all gates pass)
Parts: pod (teal), crown (cream bayonet collar), dots (coral half), ridges (teal half), key (inside the ball, 4 snap legs).
All parts are drawn round the ball's centre. Ball 33, 61.7 x 48.9 x 34 mm, about 36 g printed.
## Decisions
- optimize.py: mean clean stroke over pad friction .2/.3/.4. Winner = CAD: ball 33, tip 7.5, dip 1.5, 6 pads at 56 deg: 23.4 mm. Baseline (3 pads at 45, plain collar) 8.6; best with 3 pads 14.6. Averaging friction moved the pads from 64 to 56 deg.
- Catch: 3 free-standing leaves outside the crown's neck, so nothing prints over air. 28 deg clockwise to lock. out/twist.py proves it: drops in clear at 28, only the bumps rub on the way, hard stop just past 0, can't lift out at 0.
- Leaf: t 1.25, L 9.5, bends 0.45 -> 0.94 % strain (1.35 % on a tight print), about 1.7 N each, 200 N mm to open. Key legs 1.63 %.
- Film: 6 rolls of 74 deg, start 18 deg before the top, all within the clean stroke for their heading; thumb clears the crown (out/clear.py).
## Known limits
- Friction is assumed, not measured. Ball can lift about 1 mm off its pads if shaken, so it rattles in a pocket.
- Six rigid pads: a real print rests on three at a time.
