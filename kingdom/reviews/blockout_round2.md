# Blockout review: round 2

**Not approved yet, but close.** Modelling can start on islands, bridges and castle towers. Hold the stone hand, street arches and courtyard stair until fixed.

|View|Silhouette|Composition|Scale|Sightline|Depth|
|---|---|---|---|---|---|
|Hero|7|5|8|5|7|
|Bridge|8|8|7|7|7|
|Courtyard|5|5|8|4|7|
|Down|5|4|3|3|6|
|Street|6|7|8|5|8|
|Up|5|6|4|6|7|

## What still fails

- **Hero:** four of eight neighbours hide or merge; tower and horizon both sit mid-frame.
- **Bridge:** the top edge cuts the crown's tip. The near figure floats 1.1 m; set its y to 300.4.
- **Courtyard:** the top edge cuts every tall tower, and the fountain hides the stair.
- **Down:** the hand lies 70 pixels below the frame, so the city has no landmark.
- **Street:** houses hide the little finger and part of the thumb. A blank wall fills a quarter of the frame: cut that shack (west, z 151 to 157) to two storeys.
- **Up:** the island's point almost touches a finger, and no figure shows the hand's size.

## Three worst problems

1. **The stone hand does not read as a hand (Street, Up, Down).**
   - Palm 13.5 m wide, 6 m thick (now 19.5 and 12). Thumb tip 11 m from the wrist's axis (now 15). Turn 10° (now 28°). Move to x -2 (now -4).
   - Remove three shacks per side (west z 135 to 151, east z 136 to 156) and the rope bridge at z 136.
   - Stand the z 142 arch in that gap, piers 6.2 m from the street's centre line (now 11.5). It frames the hand.
   - Put a figure on the thumb tip.
2. **Hero hides its neighbours.** The Twins stand behind the keep, Last Light behind the Orrery; The Wick overlaps High Crown. The new camera separates them, so no island moves.
   - Lower the `west` tower from 32 to 22 m; it mirrors `se`.
   - All 15 hanging roots start 9 to 37 m outside the rock. Pull their tops inside.
3. **The courtyard stair is hidden and ends at a blank wall.**
   - Move the fountain from (-7, 49) to (-21.5, 42).
   - Move the upper flight 4 m south (z 25 to 11) for a landing. Add a portal 5 m wide, 8 m high at (0, 316, 7).

## Cameras to move

|View|Position|Look at|Field of view|
|---|---|---|---|
|Hero|40,360,440|52,298,-10|45|
|Bridge|same|-17.5,318,70|62|
|Courtyard|same|2,322,6|76|
|Down|13.4,295.4,140.4|4,215.5,81|66|
|Up|-0.6,1.6,148|-3.5,70,66|60|

Bridge is calculated; the others are test-rendered. Hand, arch and fountain were only mocked up, so re-render afterwards.

## Do not change any more

Island and bridge positions, all other towers, gate, gate tree and ledge, arcade, chains, street line and width, hand height (42 m).

Correct the style guide: the hand is 42 m (not 26), the spire tip y 458 (not 445).
