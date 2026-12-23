# Fifty fidget toys

Fifty printable fidget toys, each built on a different mechanism, with CAD, an animated 3D model, a short film and print files for every one.

- [See all fifty moving](https://claude.ai/artifact/HZ7s7bLkzGEe4mYcT4skZM) (private page: only you can open it until you share it)
- [Open the CAD collection](https://claude.ai/artifact/5FmetttPefXXVdN3P6U5U4) (also private)

**Nothing here has been printed or tried by people yet.** All 50 toys pass the computer checks below. Those are calculations, so read them as estimates. Have someone qualified check a design before anyone relies on it, above all for a child. Small parts can choke a child under three.

## What's in each toy's folder

| File | What it is |
| --- | --- |
| `project/` | The CAD, in Partdown (plain text). Sizes are named at the top of each part |
| `out/model.glb` | The 3D model with its animation. Opens in Blender, Windows 3D Viewer and most web viewers |
| `out/film.mp4` | The same animation as a film |
| `out/print/` | STL files laid the way up they print, and a 3MF plate with everything arranged on one bed (one plate for each plastic) |
| `toy.json` | How to use it, how to put it together, materials |
| `optimize.py`, `optimum.json` | The search that chose its sizes, and what it found |
| `out/report.json` | Results of every check |

## The toys

“Best” is what the search found for the number that matters most to that toy. “Before” is the same number for ordinary proportions.

### Spin & roll

| | Toy | What it does | What was optimised | Best | Before | Size, mm |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="toys/01_stillspin/out/still.webp" width="110" alt=""> | **1. Stillspin**<br>[film](toys/01_stillspin/out/film.mp4) · [files](toys/01_stillspin) | A spinner that looks still while it spins | Glide after one flick | 3.41 s | 2.83 s | 59 × 59 × 20 |
| <img src="toys/02_planet_pebble/out/still.webp" width="110" alt=""> | **2. Planet pebble**<br>[film](toys/02_planet_pebble/out/film.mp4) · [files](toys/02_planet_pebble) | Turn the button and four gears roll round it | Average number of teeth carrying the load | 2.18 teeth | 1.31 teeth | 62 × 55 × 19 |
| <img src="toys/03_halo/out/still.webp" width="110" alt=""> | **3. Halo**<br>[film](toys/03_halo/out/film.mp4) · [files](toys/03_halo) | Four soft squares tumbling inside each other | Pivot still held in its cup on a loose print | 1.7 mm | 0.75 mm | 60 × 60 × 9 |
| <img src="toys/04_orbit_band/out/still.webp" width="110" alt=""> | **4. Orbit band**<br>[film](toys/04_orbit_band/out/film.mp4) · [files](toys/04_orbit_band) | A finger ring whose outer band turns | Thickness on the finger | 4.55 mm | 5.9 mm | 28 × 28 × 9 |
| <img src="toys/05_thumb_globe/out/still.webp" width="110" alt=""> | **5. Thumb globe**<br>[film](toys/05_thumb_globe/out/film.mp4) · [files](toys/05_thumb_globe) | A trackball for no computer | Clean stroke: ball rolled in one thumb sweep before it lifts, slips or hits the crown | 23.4 mm | 8.6 mm | 62 × 49 × 34 |
| <img src="toys/06_endless_tread/out/still.webp" width="110" alt=""> | **6. Endless tread**<br>[film](toys/06_endless_tread/out/film.mp4) · [files](toys/06_endless_tread) | A pocket conveyor your thumb can run for ever | Rise and fall felt by the thumb | 0.791 mm | 1.65 mm | 62 × 23 × 36 |
| <img src="toys/07_smoke_ring/out/still.webp" width="110" alt=""> | **7. Smoke ring**<br>[film](toys/07_smoke_ring/out/film.mp4) · [files](toys/07_smoke_ring) | A ring that rolls through its own hole | Gap between beads round the outside | 7.49 mm | 16 mm | 73 × 74 × 22 |
| <img src="toys/08_tworoller/out/still.webp" width="110" alt=""> | **8. Two-circle roller**<br>[film](toys/08_tworoller/out/film.mp4) · [files](toys/08_tworoller) | A pebble that snakes along and never tips over | Rise and fall of the centre while it rolls | 0.001 mm | 0.856 mm | 70 × 45 × 45 |
| <img src="toys/09_comeback/out/still.webp" width="110" alt=""> | **9. Comeback**<br>[film](toys/09_comeback/out/film.mp4) · [files](toys/09_comeback) | Tip it over and it swings back up | Righting torque per radian of tilt | 8.14 N·mm | 0.495 N·mm | 56 × 56 × 55 |

### Click & snap

| | Toy | What it does | What was optimised | Best | Before | Size, mm |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="toys/10_oneway/out/still.webp" width="110" alt=""> | **10. One way**<br>[film](toys/10_oneway/out/film.mp4) · [files](toys/10_oneway) | A wheel that ticks forward and never back | Ticks in one turn | 99 ticks | 24 ticks | 51 × 51 × 14 |
| <img src="toys/11_stepper/out/still.webp" width="110" alt=""> | **11. Stepper**<br>[film](toys/11_stepper/out/film.mp4) · [files](toys/11_stepper) | Circle your thumb; the star waits, then steps | Thumb force lost within 1 mm of thumb travel as the star clicks over, on the worst of a loose, usual and tight printer | 0.61 N | 0.17 N | 60 × 81 × 17 |
| <img src="toys/12_code_barrel/out/still.webp" width="110" alt=""> | **12. Code barrel**<br>[film](toys/12_code_barrel/out/film.mp4) · [files](toys/12_code_barrel) | Four rings, four different counts | Strain in a spring at each click | 0.33 % | 0.576 % | 34 × 34 × 36 |
| <img src="toys/13_dome_field/out/still.webp" width="110" alt=""> | **13. Dome field**<br>[film](toys/13_dome_field/out/film.mp4) · [files](toys/13_dome_field) | Pop seven domes, turn it over, pop them back | Dome height over thickness | 6.5 x | 4 x | 68 × 61 × 8 |
| <img src="toys/14_flip_beam/out/still.webp" width="110" alt=""> | **14. Flip beam**<br>[film](toys/14_flip_beam/out/film.mp4) · [files](toys/14_flip_beam) | Push it halfway and it jumps the rest | Jump between the two resting places | 4.6 mm | 3 mm | 86 × 44 × 10 |
| <img src="toys/15_click_core/out/still.webp" width="110" alt=""> | **15. Click core**<br>[film](toys/15_click_core/out/film.mp4) · [files](toys/15_click_core) | Press to lock, press again to let go | Force left over to turn the ring | 0.557 N | 0.015 N | 57 × 57 × 35 |
| <img src="toys/16_ticktock/out/still.webp" width="110" alt=""> | **16. Ticktock**<br>[film](toys/16_ticktock/out/film.mp4) · [files](toys/16_ticktock) | Whirl the wheel and it goes tick, tock | Swing of the tick bar each way, degrees | 5.25 deg | 0 deg | 39 × 62 × 14 |
| <img src="toys/17_quarter_lock/out/still.webp" width="110" alt=""> | **17. Quarter lock**<br>[film](toys/17_quarter_lock/out/film.mp4) · [files](toys/17_quarter_lock) | Press, twist, and feel it drop home | Depth the key sits in its pocket | 3.2 mm | 1.2 mm | 50 × 38 × 20 |
| <img src="toys/18_four_keys/out/still.webp" width="110" alt=""> | **18. Four keys**<br>[film](toys/18_four_keys/out/film.mp4) · [files](toys/18_four_keys) | Four keys, each firmer than the last | Step in push from one key to the next | 1.69 x | 1 x | 76 × 58 × 12 |

### Pulse & mesh

| | Toy | What it does | What was optimised | Best | Before | Size, mm |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="toys/19_two_beat/out/still.webp" width="110" alt=""> | **19. Two beat**<br>[film](toys/19_two_beat/out/film.mp4) · [files](toys/19_two_beat) | Two pads that nudge your fingers in turn | Travel of the pads | 3.7 mm | 2 mm | 66 × 42 × 17 |
| <img src="toys/20_ripple/out/still.webp" width="110" alt=""> | **20. Ripple**<br>[film](toys/20_ripple/out/film.mp4) · [files](toys/20_ripple) | A wave that runs round and round your palm | Biggest height difference between neighbouring pins | 0.932 mm | 1.8 mm | 53 × 54 × 23 |
| <img src="toys/21_lub_dub/out/still.webp" width="110" alt=""> | **21. Lub dub**<br>[film](toys/21_lub_dub/out/film.mp4) · [files](toys/21_lub_dub) | A pad that beats twice, then rests | Strong beat | 4.4 mm | 2.6 mm | 42 × 54 × 13 |
| <img src="toys/22_surge/out/still.webp" width="110" alt=""> | **22. Surge**<br>[film](toys/22_surge/out/film.mp4) · [files](toys/22_surge) | Turn one steadily and the other surges | Fastest over slowest speed of the driven gear | 5.99 x | 2.25 x | 62 × 36 × 14 |
| <img src="toys/23_slow_lobe/out/still.webp" width="110" alt=""> | **23. Slow lobe**<br>[film](toys/23_slow_lobe/out/film.mp4) · [files](toys/23_slow_lobe) | Whirl the middle and the lid creeps | Wobble of the disc, mm each way | 1.3 mm | 0.6 mm | 50 × 50 × 17 |
| <img src="toys/24_straight_line/out/still.webp" width="110" alt=""> | **24. Straight line**<br>[film](toys/24_straight_line/out/film.mp4) · [files](toys/24_straight_line) | Circle the wheel and the button runs dead straight | Straight stroke of the button | 44 mm | 32.4 mm | 58 × 58 × 23 |
| <img src="toys/25_sum_of_two/out/still.webp" width="110" alt=""> | **25. Sum of two**<br>[film](toys/25_sum_of_two/out/film.mp4) · [files](toys/25_sum_of_two) | Two wheels, and a middle that adds them up | Load a tooth can carry at the rim | 30.7 N | 10.8 N | 43 × 43 × 40 |

### Slide & trace

| | Toy | What it does | What was optimised | Best | Before | Size, mm |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="toys/26_slow_fall/out/still.webp" width="110" alt=""> | **26. Whirl down**<br>[film](toys/26_slow_fall/out/film.mp4) · [files](toys/26_slow_fall) | Turn it over and the ring spins itself down | Time to spin down at middling friction | 0.258 s | 0.161 s | 48 × 48 × 61 |
| <img src="toys/27_burrow/out/still.webp" width="110" alt=""> | **27. Burrow**<br>[film](toys/27_burrow/out/film.mp4) · [files](toys/27_burrow) | Push through your hand and rings cascade out | How far it opens | 36.6 mm | 23.8 mm | 62 × 62 × 12 |
| <img src="toys/28_thumb_maze/out/still.webp" width="110" alt=""> | **28. Thumb maze**<br>[film](toys/28_thumb_maze/out/film.mp4) · [files](toys/28_thumb_maze) | One long path in, and the same path out | Length of the path | 280 mm | 233 mm | 66 × 66 × 11 |
| <img src="toys/29_ellipse_maker/out/still.webp" width="110" alt=""> | **29. Ellipse maker**<br>[film](toys/29_ellipse_maker/out/film.mp4) · [files](toys/29_ellipse_maker) | A crank that draws an ellipse in the air | Tilt of a slider in its slot, degrees | 2.15 deg | 3.43 deg | 76 × 56 × 12 |
| <img src="toys/30_shuffle/out/still.webp" width="110" alt=""> | **30. Shuffle**<br>[film](toys/30_shuffle/out/film.mp4) · [files](toys/30_shuffle) | Eight tiles to push about, and nothing to solve | Grip left on a loose print | 0.8 mm | 0.15 mm | 57 × 57 × 11 |
| <img src="toys/31_seesaw_racks/out/still.webp" width="110" alt=""> | **31. Push and return**<br>[film](toys/31_seesaw_racks/out/film.mp4) · [files](toys/31_seesaw_racks) | Push one in and the other comes out to meet you | Travel of each pad | 18.4 mm | 16 mm | 70 × 28 × 13 |
| <img src="toys/32_carousel/out/still.webp" width="110" alt=""> | **32. Carousel**<br>[film](toys/32_carousel/out/film.mp4) · [files](toys/32_carousel) | Push one bead and the whole train goes round | Slack in the whole train at its tightest | 1.24 mm | 8.77 mm | 61 × 45 × 15 |
| <img src="toys/33_snap_slide/out/still.webp" width="110" alt=""> | **33. Snap slide**<br>[film](toys/33_snap_slide/out/film.mp4) · [files](toys/33_snap_slide) | It glides, then drops into the next stop | Strain in the leaves, percent | 0.476 % | 0.889 % | 54 × 35 × 12 |
| <img src="toys/34_iris/out/still.webp" width="110" alt=""> | **34. Iris**<br>[film](toys/34_iris/out/film.mp4) · [files](toys/34_iris) | Twist the rim and it opens like an eye | Width of the opening | 24.7 mm | 17.6 mm | 66 × 66 × 12 |
| <img src="toys/35_four_grounds/out/still.webp" width="110" alt=""> | **35. Four grounds**<br>[film](toys/35_four_grounds/out/film.mp4) · [files](toys/35_four_grounds) | Four textures and a smooth dish in one stone | Skin movement each second at a 30 mm/s stroke | 7.01 mm/s | 3.08 mm/s | 60 × 46 × 20 |

### Squeeze & flex

| | Toy | What it does | What was optimised | Best | Before | Size, mm |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="toys/36_moss/out/still.webp" width="110" alt=""> | **36. Moss**<br>[film](toys/36_moss/out/film.mp4) · [files](toys/36_moss) | Squeeze it and it fills your hand again | Squash under a 40 N squeeze, percent | 9.77 % | 7.8 % | 47 × 47 × 44 |
| <img src="toys/37_slow_breath/out/still.webp" width="110" alt=""> | **37. Slow breath**<br>[film](toys/37_slow_breath/out/film.mp4) · [files](toys/37_slow_breath) | Press it flat and breathe in as it rises | Worst miss from a 5 s refill | 1.23 s | 4.82 s | 64 × 64 × 46 |
| <img src="toys/38_twistfold/out/still.webp" width="110" alt=""> | **38. Twistfold**<br>[film](toys/38_twistfold/out/film.mp4) · [files](toys/38_twistfold) | Press it and it corkscrews flat | Twist of the top on the way down, degrees | 39.8 deg | 35.9 deg | 51 × 51 × 40 |
| <img src="toys/39_push_through/out/still.webp" width="110" alt=""> | **39. Push through**<br>[film](toys/39_push_through/out/film.mp4) · [files](toys/39_push_through) | Push the middle right through, from either side | Strain in the arms at 12 mm, percent | 0.662 % | 5.07 % | 64 × 64 × 6 |
| <img src="toys/40_grip_ladder/out/still.webp" width="110" alt=""> | **40. Grip ladder**<br>[film](toys/40_grip_ladder/out/film.mp4) · [files](toys/40_grip_ladder) | Squeeze through three steps | Smallest jump in firmness from one step to the next | 5.24 x | 1.54 x | 62 × 56 × 11 |
| <img src="toys/41_meadow/out/still.webp" width="110" alt=""> | **41. Meadow**<br>[film](toys/41_meadow/out/film.mp4) · [files](toys/41_meadow) | Stroke it and the field ripples | Force to stroke the field | 0.698 N | 7.82 N | 64 × 51 × 19 |
| <img src="toys/42_rocker_flex/out/still.webp" width="110" alt=""> | **42. Stillwave**<br>[film](toys/42_rocker_flex/out/film.mp4) · [files](toys/42_rocker_flex) | A thumb pad that rocks on bending strips | Peak strain in the leaves at a full 18 degree rock | 0.657 % | 0.97 % | 57 × 20 × 42 |
| <img src="toys/43_drift/out/still.webp" width="110" alt=""> | **43. Drift**<br>[film](toys/43_drift/out/film.mp4) · [files](toys/43_drift) | Push it anywhere and it comes home | Strain in the spring at 20 degrees of lean, percent | 1.2 % | 5.1 % | 56 × 56 × 30 |

### Fold & link

| | Toy | What it does | What was optimised | Best | Before | Size, mm |
| --- | --- | --- | --- | --- | --- | --- |
| <img src="toys/44_endless_cube/out/still.webp" width="110" alt=""> | **44. Endless cube**<br>[film](toys/44_endless_cube/out/film.mp4) · [files](toys/44_endless_cube) | Fold it open, over and closed, for ever | Pull needed to unclip a hinge | 46.7 N | 14.8 N | 46 × 49 × 49 |
| <img src="toys/45_everturn/out/still.webp" width="110" alt=""> | **45. Everturn**<br>[film](toys/45_everturn/out/film.mp4) · [files](toys/45_everturn) | A ring that keeps turning through its own middle | Hole left in the middle at the tightest moment of the turn, % of the ring's width | 4.87 % of width | 15.7 % of width | 74 × 70 × 32 |
| <img src="toys/46_breathing_ring/out/still.webp" width="110" alt=""> | **46. Breathing ring**<br>[film](toys/46_breathing_ring/out/film.mp4) · [files](toys/46_breathing_ring) | Pull it wide, push it closed, and breathe with it | How many times wider the hole gets | 5.77 x | 3.61 x | 90 × 93 × 8 |
| <img src="toys/47_meander/out/still.webp" width="110" alt=""> | **47. Meander**<br>[film](toys/47_meander/out/film.mp4) · [files](toys/47_meander) | Twist it and the whole loop writhes | Pull to take a joint apart | 70.6 N | 6.43 N | 74 × 72 × 33 |
| <img src="toys/48_open_weave/out/still.webp" width="110" alt=""> | **48. Open weave**<br>[film](toys/48_open_weave/out/film.mp4) · [files](toys/48_open_weave) | Pull two sides and it grows both ways | Growth in area, percent | 36.6 % | 23.2 % | 84 × 84 × 8 |
| <img src="toys/49_backbone/out/still.webp" width="110" alt=""> | **49. Backbone**<br>[film](toys/49_backbone/out/film.mp4) · [files](toys/49_backbone) | Bend it into any shape and it stays there | Grip of each joint | 28.9 N mm | 13.4 N mm | 106 × 26 × 12 |
| <img src="toys/50_swatch/out/still.webp" width="110" alt=""> | **50. Swatch**<br>[film](toys/50_swatch/out/film.mp4) · [files](toys/50_swatch) | A small cloth that drapes, folds and pours | How far each seam folds, degrees | 23.2 deg | 12.7 deg | 77 × 77 × 8 |

## Printing

- **Printer:** any filament printer with a 0.4 mm nozzle and a bed of about 200 mm. Use 0.2 mm layers unless the toy's notes say otherwise.
- **Plastic:** PETG for most. It survives clips and springs that PLA would crack. Five toys use soft TPU 95A for some or all of their parts. `toy.json` says which.
- **Way up:** leave the STL files as they are. They're already turned to print with little or no support.
- **Fits:** moving parts have roughly 0.2 to 0.5 mm of air. Print one toy first. If its parts stick, run your slicer's first-layer (elephant's foot) and flow calibration before changing the CAD.
- **Clips:** press them home once and slowly. They're worked out for a single assembly, not for being taken apart again and again.
- **Before use:** move every part through its whole range, pull on anything that clips, and bin it if something cracks, pinches or comes loose.

## How they were checked

Every toy had to pass all of these:

- walls at least 0.8 mm thick, except listed springs and, on toys 2, 13, 19, 24, 30, 31, 36 and 45, thin spots at tooth tips, peg tips and tapering edges. The checker flags those and I accepted them, so look at them first on a test print
- no two parts passing through each other at any sampled moment of the animation, beyond 0.1 mm or so where they touch
- no part able to slide out in any of 26 directions, unless a clip holds it
- bending strain within the plastic's limit (2.5 % for PETG, 25 % for TPU)
- a way up that prints with little support
- at most 110 mm long
- an animation that loops cleanly

Not checked: wear, drops, how a real printer's surface feels, sound, and whether anyone likes them.

## Do fidget toys help with ADHD?

The evidence is thin, and none of it is about these toys.

- Adults with ADHD fidgeted more on trials they got right, in a [study of 70 people](https://pubmed.ncbi.nlm.nih.gov/39011341/). It had no control group, so it doesn't show that fidgeting was the cause.
- [Fidget spinners went with poorer attention](https://pubmed.ncbi.nlm.nih.gov/29676193/) in young children with ADHD.

So these are designed to be used by feel, without looking, and to stay quiet. They aren't a treatment.

## Rebuilding

The scripts in `kit/` made everything here. `kit/designs/` writes each toy's CAD, `kit/try.sh -f 12` rebuilds toy 12 with its film and print files, and `kit/fk.py check` runs the checks. They need the 3D Builds command-line tool as `cad` on your path, plus Python with numpy, trimesh and manifold3d, and Node with Playwright.
