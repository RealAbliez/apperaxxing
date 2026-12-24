# Director's notes, round 1 (integrated city, all real modules on, blockout off)
Look at `out/dir/a2.png` (shot 2, t = 9) and `out/dir/a5.png` (shot 5, t = 29.5) first. They already read as film. Keep what works: the umbrella figure against the boat stall, the lens, the Motel blade, the whale, HOLD THE SEA on the Wall, the glitter on the ocean, the Tether's S.
The two approval stills are **shot 2 at t = 9.0** and **shot 5 at t = 29.5**. Only those two matter now. BLOCKOUT is all off except `ground`; do not turn it back on.

## Shot 2
1. **Depth (4).** It reads as a courtyard, not a canyon 40 storeys deep. The gap right of the stall must open onto a street that recedes at least 120 m: overlapping stalls, lamps getting smaller, walkways one behind another, haze, a sliver of night. Above the stalls we must sense floors stacking up out of frame.
2. **Wet street (5, with film thickness from 4).** The deck is nearly matte. This is a street under permanent drizzle: long broken vertical reflections of the stall, lanterns and coral sign all the way to the camera, crisp in puddles, smeared on thin film, dry-ish islands rare. This is the biggest missing cue of photographic quality.
3. **Colour (6).** It is one brown. Shadows, sky slot, far haze and unlit metal must go to ink blue and sea green so the tungsten has something to fight. Keep the stall warm, sodium for a few far lamps, coral once. The bare lamp beside the steam clips to a white blob: tame it.
4. **Steam (8).** Right now a hard-edged vertical pillar with vertical striping, like a waterfall. It should come from pots and a grate, curl, shear, thin out and fray, brightest where the lamp is behind it, and let the street be seen through it.
5. **Rain (8).** None visible. Fine lit drizzle in front of dark areas and around lamps, drips off the awning edge, splashes on the deck.
6. **Banding (4/5).** The boat hull's stripes shimmer at low passes: soften them, worn paint, fewer and wider.

## Shot 5
1. **Light in clumps (3).** Thousands of equal dots spread evenly read as noise. Group windows and lamps: bright knots at markets, junctions and along two or three avenues, long dark areas between, brightness differing by 20:1. Far fewer lamps on the Wall.
2. **The Crown (3, 6).** It reads as thin masts. It must read as a separate rich district: fewer, broader, elegant towers in pale stone with moonlit edges and warm gold interiors standing clear of the mist, one clear tallest.
3. **The Wall (3, 6).** Too flat and close. Moonlight raking the ribs and gates, tone shifts between pours, long damp stains, haze gathering at its foot, so it looks a kilometre high and three kilometres away.
4. **Waterfalls (8).** Not visible. Three to five clear white threads of different size down the Wall ending in glowing spray, plus one broad fall at a gate.
5. **Feathers (8).** The curved white plumes among the towers near the Tether look like feathers. Remove them or turn them into real drifting mist banks.
6. **Mist layers (6, 8).** Streets need lit fog with shaped tops so districts separate in depth; the lower third is a dark jumble.
7. **Whale light (6, 7).** Its turquoise should pool on the roofs and mist beneath it.

Rules: 960 px, 8-12 passes while working; use `--crop` for detail; one render at a time, under about a minute each. Report in under 150 words. Usage is limited, so be economical: no more than about 6 render-and-look rounds, then report.

# Animatic, round 1

Judged at 640 px, 4 passes, every 4th frame: composition and pacing only, not colour (few passes show false colour).

## Shot 1: works
Boat enters left, leads the eye along the water to the glowing canal mouth, camera cranes up to the towers. Keep. Later: the far glow is a flat brown block; it needs separate depth layers and one cold note.

## Shot 3: must change
1. **Blank wall.** From t = 15.5 the left tower turns a huge, bare, unlit end wall to the camera and fills a third of the frame by 17.0. It is a plain box. Give every end wall and roof edge that this camera sees pipes, party-wall scars, a painted ghost sign, vents, water stains, a few bathroom windows, tanks and rails on the skyline.
2. **Tether underside.** Smooth swelling brown shapes read as pottery. It must read as braided cable: parallel strands, bands, broken wires, homes hung from it.
3. **First two seconds** are too dark to tell what is close and what is far. One lit thing per depth plane, haze between them, and the canyon floor's glow below.

## Shot 4: works
The whale slides out from behind the dark tower and crosses the towers; its light reaches the roofs. Pacing is right: head at 17.7 s, whole body by 21 s. Later: (1) the dark tower on the left is a flat black slab with two windows: ledges, pipes, a fire stair, wet edges that catch turquoise as the whale passes; (2) glass towers should mirror the whale; (3) keep the coral trail to one accent.

## Shot 2: works
The passer-by wipes the frame open, then a slow push past the canopy towards the umbrella; stall warm, canyon cold. Pacing right.

## Shot 5: works
Backs away and rises, the sea comes up behind the Wall, title in by 27.6 with 2.4 s to hold. A ghost whale showed at the bottom right in the first frame only: the shutter reached back over the cut. Fixed in the renderer (shutter time stays inside its shot).

# Critic, shot 5, round 1: 6/10
Stipple in lit haze, pasted ships, clean even ribs, stiff falls with a yellow block, near-identical Crown towers, title's last letter on the Spindle's foot, whale's fluke a white bar. Keep: sea higher than the city, splintered Spindle crown, whale as the only cool light.

# Critic, shot 5, round 2: 7.5/10 (round 1 loses the comparison)
Major: falls start as hard white sticks and read short. Minor: blown lamp (895,495), nibbled ribs, confetti windows, Tether openings without interiors, winch wheel, black blob (1693,541), pale dashes (1865,558). Keep: hazy moonlit sea with ships, whale and title in clear space, smoky amber depth.
The pair was not truly blind: the critic had seen round 1. From round 3 a fresh judge compares.

# Critic, shot 2, round 1: 7/10
Rain chains, clay-doll coats, stair-stepped fine metal, floating gold railing, flat lilac haze; the forty storeys do not register. Keep: figure against amber steam, boat hull as bar, wet reflections right.

# After the usage limit (24 Dec)
Shot 5 round 3 waits only for the Tether interiors (src/arch-low/wound.ts). Falls, ribs, floor-lit towers, winch houses and the blown lamp are in.
Shot 2 round 2 frame: out/critic/s2_r2.png. A fresh judge compares it blind with round 1; the critic only critiques.

# Blind judge (fresh, saw neither before), shot 2 round 1 against round 2: round 2 wins, "clear"
Bring back from round 1: cooler, bluer gap for warm/cold separation (slate blue, still not turquoise); umbrella rim clear of the lantern at (1010,270); pointed awning fringe at (1700,285), the new one looks like hanging gloves.
Also: far windows verge on confetti (1270,200); menu faint on the right; HIGH WATER cut off and ghosted.

# Critic, shot 2, round 2: 8/10 ("passes as a film frame at normal viewing size")
Major: canyon height, windows float in fog like confetti. Minor: shell-like awning trims, pointed elbows, drawn-on umbrella specks and seams, jagged table and bowls, floating glitter lines (1025,155), stray post (818,400), scrap (430,400), dry manhole and grating. Keep: silhouette against amber steam, rain, lanterns, wet reflections.

# Check frames after the lighting, falls and tower work (960 px, 16 passes; t = 3, 14.5, 20)
Shot 1: whole, moody, silhouette reads. Fine speckle in the glow of the canyon mouth (640,100 at 960). A little too dark in the middle distance.
Shot 3: whole, but still too brown overall and the headlight at the bottom burns out. Needs the cold half of the palette and one clear focal point.
Shot 4: strongest of the three; whale, floor-lit towers and Wall read at once. Dark tower at the left edge is still plain.
To do after the approval.

# Blind judge (fresh), shot 5 round 2 against round 3: round 3 wins, "slight, leaning clear"
Better: falls that read as water, no blown lamp, lit gatehouses, winch wheels, floor bands. Bring back: the glowing Tether openings, now too dark (815,500), (1150,705), (1570,745): between round 2 and round 3. Hero fall (1040,390) a little quieter against the whale. Gate numbers 8 and 6 faint. The amber glow under HOLD THE SEA ends in a hard lower edge (880,378).

# Critic, shot 5, round 3: 8.5/10 ("holds as a big-budget film frame at normal viewing size", only minor problems)
Orange ball with a hard rim (1582,497) first; plank-like left ribs; falls start from blank wall; gates 8 and 6 alike; neon-like whale tail; speckle over SEA; drone blob (1693,520). Keep: large fall, moonlit sea with ships, Tether interior.
Critic and judge differ on the Tether openings (restrained / too dark): three largest +30 %. Round 3 = state of commit aedd416.

# To do in shot 4 (step 5)
The nearer drone carries an unlit black crate, about (1690,215) at t = 20.5: give it a lamp or a readable shape. Re-check the falls and the whale's new edges at full size.

# Blind judge (fresh), shot 5 round 3 against round 4: round 3 wins, "slight"
Lost on the whale: fins clump into one shaggy mass, tail frays. Won on the Wall: soft falloff under HOLD THE SEA, visible outlet of the main fall, one heavier fall at gate 6. Next: round 3's fins and flukes (dissolving only at the tips) on round 4's city. Both: right-hand towers (1290,450) look most like CG, clean faces, uniform window glow.
Shot 2: the veil over the canyon was measured layer by layer; one plume (seed 7) beside the figure caused all of it. Measure before changing.

# Critic, shot 5, round 4: 8.5/10, only minor problems
Ragged teal patches in the mist under the title (345,675) and rings round the lamp beside the final E (645,665): both from 8 fixed glow points per lamp, going to 24. Merged flippers (same as the judge). Pale rib blade (155,310), striped pole (1626,400), faint pipe ring (1027,270), orange spot cut by the right edge (1917,500). Keep: dissolving body, falls, moonlit sea.

# Blind judge (fresh), shot 2 round 2 against round 3: round 3 wins, "slight, leaning clear"
Better: a real tower with height, clear air between hat and canopy, ink blue and wet black held on the right. Bring back: round 2's clean grating (1145,735) and manhole (1405,740), brighter blue reflections (1270,640), a little mist round the background crowd (1230,420), softer awning edge (fringe now like icicles). Tower windows slightly too grid-like (1260,230).

# Critic, shot 2, round 3: 8.5/10 (was 8), only minor problems
1 drain grating chopped, 2 stool legs flat bright blue, 3 manhole flecked red, 4 umbrella cloth like satin with inked seams, 5 sleeves tubular. Tower reads as fifteen storeys, smaller windows higher up; its lit stair looks like a road marking. Loose sparks (1055,255), (1120,293), (1350,30). Jagged: fish trays, awning line, fringe, tassels. Keep: silhouette on amber steam, umbrella crowd in blue haze, rain, lanterns, wet ground.
Cause of 1 and 3: the rebuilt iron had lost flag 1 (sheltered, dry). Thin wet metal breaks into mirror patches at this size.
Test render: with dry iron the bars are straight and even over dark slots, the manhole has no red flecks (cleaner than rounds 2 and 3). Rule for the rest of the film: small iron at street level gets flag 1.

# Shots 1 and 3 with the new towers (960 px, 8 passes): intact, nothing broken
After approval. Shot 1: oarsman's arms sit too high, elbows up beside the head (415,150 at 960 px), check the new elbow code; middle distance still too dark. Shot 3: still all brown, no clear focal point, lamps at the edges burn out.
Shot 5, round 5: small checkered mark (518,672) and ragged teal mist share one dither grain, a fault in the fog integral; must be cured before clips, it would flicker.

# Fog integral cured (commit 3671967), lighting retuned to it
Ragged teal mist, checkered mark and speckle in shot 5 came from one density sample per march cell; averaged over up to 8 now. Frame to frame, blurred: mean 0.115, max 1.0 of 255 beside the title. The truer density dimmed distant glows; Agent 6 brought the amber back in shot 5 (red share beside the title 12.4 % in round 4, 5.0 after the fix, 10.5 now). Shots 1 to 4 hold.

# Blind judge (fresh), shot 5 round 3 against round 5: round 5 wins, "slight, confident of the direction"
Better: soft slogan glow, towers broken up by finer structure, visible outlet of the main fall, calmer haze. Bring back: darker ground behind the title (330,600), a little warm haze at right (1650,480), slightly cleaner flipper and tail tips. Faults: red ring of the pipe (1028,268) looks stuck on; both: orange mist at gate 6 (1850,530) ends in an abrupt flat lower edge.

# Critic, shot 5, round 5: 8.5/10, only minor problems, none near the focal point
1 flat lower edge of the orange mist at gate 6 (1860,525), 2 red ring of the burst pipe like a lifebuoy (1027,268), 3 tower lights too dense, 4 plain black slabs (832,620), (1755,780), 5 whale rims a touch too even. Also pale cut-out building (905,560), red streak (1800,592), empty plain lower right. Keep: separate flippers, smoky amber and teal city behind the title, falls, moonlit sea.
Five full-size rounds done; one polish pass, then the final still.

# Blind judge (fresh), shot 2 round 3 against round 4: round 4 wins, "only slightly"
Better: crowd as clean silhouettes in blue haze, haze carried into the wet ground, dark stools, clean grating, cloth awning. Bring back from round 3: calm umbrella panels with rain beads (round 4's chalky blue-white streaks are its worst flaw, right on the focal point), clearer tower windows (now vague streaks), dark top-left awning (45,110). Both: hard straight edges between wet and lit paving (650,730). Beige figure (1668,430) checked enlarged: seen from behind, no face.

# Critic, shot 2, round 4: 8.5/10, only minor problems
1 ruled lines across the wet ground (cause: straight edges of the rectangular repair patches in the street shader, puddles stopped at them), 2 umbrella arm like a mannequin (935,445), 3 grating, planks, manhole look dry, 4 stepped edges on the right stall, 5 umbrella streaks like brushed metal. Tower nearer twenty storeys than forty. Rain over the red jacket like scratches, chalkboard W reads as V, milk cans too clean, sparks (1530,718), (993,173). Keep: figure on steam, umbrella crowd, lanterns, amber to blue split.

# Ruled lines on the wet street: cured (commit 8dfe57f)
Cause: vAux was a flat varying, so the street's wetness was one value per triangle of a 0.3 m grid. My first guess (rectangular repair patches) was wrong; the roughness view showed the triangles at once. `--view rough|albedo|normal|light|reflect|fog` at 4 passes takes about 5 s per view: use it before guessing.

# Blind judge (fresh), shot 5 round 5 against the polished frame (s5_r6, 64 passes): polished frame wins, "slight"
Better: paler ragged spray at gate 6, outlet as broken pipework, small lit windows on the near slabs. Both: one featureless black tower (1438,660).
Render time: 770 s for 64 passes at 1920x804 with another render beside it.

# Critic, shot 5, polished frame (s5_r6): 8.5/10, only minor problems, ACCEPTED as the final still
Last small jobs before the final render: straight left edge of the fall under the whale (207,440), pale ships (795,185), (1467,160), drawn rims on flipper and tail, even lamp spacing (1200,500), (870,400), (1610,725), featureless slabs (1438,660), (1680,785), (880,650). Left for later: crown tubes smooth like reeds, wheel houses near twins, flat wall panels (1720,280).

# Blind judge (fresh), shot 2 round 4 against round 5 (s2_r5, 64 passes): round 5 wins, "slight, leaning clear"
Better: umbrella glows amber instead of grey with streaks, no pale distractions beside the bar, floor reflection falls off smoothly. "No obvious rendering fault." Bring back if cheap: visible floors in the far canyon (1270,60-250), a little more visible rain (620,560). Render time 1158 s for 64 passes with other renders beside it.

# The page showed other pictures than the stills: sign atlas over the texture limit
With all five shots built the sign texture grew to 2048 x 16384; the limit here (and on many chips) is 8192, so it uploaded as nothing and the noodle bar's sign was blank in the export. Now 4096 wide, at most 8192 tall, grows by 1024. `tools/render.mjs --whole` builds all five shots together, as the page and the export do. Compare whole against single before every release.

# Critic, shot 2, round 5 (s2_r5): 9/10, only minor problems, ACCEPTED as the final still
Last small jobs: drain reads as a wooden ladder (judge says so too), manhole like clay, umbrella arm without cuff, sparkling edges on lantern (1607,200) and hood (1825,330), sandy boot shadow (975,750), bright strip by the pole (1570,338). Later: bar stools near twins, yellow bucket too clean, rain on the red jacket like threads.
Checked after the fix (960 px, 4 passes, whole against single): signs match; shot 3 the same (max 7 of 255); shots 2 and 5 a few dozen pixels; shots 1 and 4 light other windows on some far buildings, because the pattern depends on build order. Harmless, but final stills and clips are rendered with --whole from now on, so that they are the film.
Critic on lamps: fixed in test (cable lamps uneven); Crown traffic now in convoys.

# Final stills for the approval stop (whole film loaded, 1920x804, 128 passes)
Shot 2 at 9.0 s: 2260 s. Shot 5 at 29.5 s: 1433 s (two renders at once, no graphics card). Files: public/stills. Visitor test of the built page: all passed.
