# Agent 6: lighting, sky and post-processing

You make the mood: a serene golden evening above, a warm-lit darkness below, and a smooth fall from one to the other.
Own: `src/modules/atmosphere/`, `tools/atmosphere/`, `public/assets/atmosphere/`. Read `STYLE_GUIDE.md` sections 2, 6 and 5.9.

## What exists (all yours now, all first versions)
* `sky.ts`: procedural dome and a faceted cloud sea with an opening over the undercity. **Replace both.**
* `glsl.ts`: `kKeyShadow`, `kAmbient`, `kVolume`, `kShaft`, `kLowHaze`, `kFog`. Keep names and signatures; other shaders call them.
* `shadows.ts`: own cascaded shadow maps (3 cascades, cached, sampler2DShadow). `index.ts`: blend between worlds. `lightvolume.ts`: run-time light volume without occlusion.
* `post.ts`: HDR target with MSAA and depth, half-res ambient occlusion, bloom, one composite pass (tone map, grade, vignette, sRGB, dither), FXAA.
* `src/core/uniforms.ts` holds the default colours (shared file: you may override the values from your module at start-up; do not edit the file).

## Deliver
1. **Painted sky.** It fills a third of every upper view, so it must look like a painting: broad visible strokes, big warm-lit cumulus banks with lilac shade and soft teal gaps, a calmer area behind the hero castle (around azimuth north, as seen from the south), a radiant area near the sun (`layout.sun.toSun`, west-south-west, about 18 degrees high). Paint it offline with brush strokes (write your own stroke painter in `tools/atmosphere/`, or import `tools/paint/engine.py` once agent 5 has written it) into a panorama texture, at least 4096 wide for the visible band, compressed. Two or three layers (far sky, mid clouds, near wisps) that drift very slowly at different speeds. No visible seam, no stretched pole, no banding.
2. **Cloud sea.** Rolling, soft, sculpted clouds with golden tops and violet-blue valleys to the horizon, lapping around the islands' lower rock. It must have real parallax and must not look like a flat plane, a height field with facets, or stacked cards. Suggestion: a smooth displaced surface with painted normals plus a few hundred large, soft, painted cloud puffs (instanced billboards, sorted or dithered, fading near the camera and against geometry using scene depth or height). The opening over the undercity (`levels.cloudHole`) has torn, curling edges with light on them. Seen from **below** the same clouds are a dark teal ceiling with a glowing ragged gap, through which the sky and the hero island's underside are seen.
3. **Light.** Tune sun, ambient, bounce, shade colours, so ivory stone in sun reads as warm ivory (about sRGB 235, 215, 180), not orange, and in shade as lilac-grey (about 150, 135, 150). Keep three clear values: lit, half-tone, shade. Undercity: cool dim teal light from the gap above, everything else from lanterns. **Shadows readable, never black, never grey.**
4. **Shadows.** Stable, soft, no acne, no peter-panning, no visible cascade borders. Check at the bridge, the courtyard and in the alley. Foliage casters move with the wind (option `wind`): update them at a lower rate or per cascade.
5. **Baked light volume with occlusion** for the undercity: `tools/atmosphere/bake_lights.py` reads all `.build/undercity/*.glb` (raw, uncompressed, anchor (0,0,0); also accept a list of files), takes every `SKT_light_*` empty (colour names and falloff colours in `src/core/lights.ts`; extras `radius`, `intensity`), ray-traces direct light with soft occlusion plus one coloured bounce (embreex + numba), and writes two compact 3D textures: colour (sqrt-encoded, alpha = visibility of the sky gap) and main direction. Voxels 0.5 m near the ground, or a box fitted to the lights. One command, under a minute for the sample alley. The module loads the file when it exists and falls back to the run-time version. Until agent 4 has geometry, test with a scene you make yourself in `.build/atmosphere/`.
6. **Air.** Height fog with warm and cool sides above; layered haze below that catches lantern colour. Soft **light shafts**: above, from the sun between towers and through the gate; below, 2-3 shafts of sun through the gap (`layout.shafts`), with drifting dust. On High and Medium march through the light volume and shadow map at half or quarter resolution with a depth-aware upscale; on Low use cheap mesh shafts. Haze must have depth: near things clear, far things simpler and closer to the haze colour.
7. **Post.** Ambient occlusion that adds soft coloured contact, no halos; restrained bloom (glow around lanterns and the sun, never a milky image); grade per world; light vignette; clean edges (check thin spires, rails and leaves). The grade should support the palette: compare numbers with the style guide's value rules (section 2.3).
8. **The transition.** Fog, exposure, grade, key light and clouds blend smoothly while the camera falls from y = 320 to y = 5. Check a strip of about 10 frames along the fall for jumps, white-outs or black frames. Passing through the cloud layer should feel like passing through a cloud.
9. **Quality levels.** Low, Medium and High must all look intended. Say what each costs in passes and texture reads.

## From the critic's review of the blockout (fix these with your sky, clouds and light)
* Lit castle walls (86 % brightness) vanish into the horizon sky (84 %). **Behind the castle the sky must be clearly darker and cooler than sunlit stone**: a shadowed lilac-blue cloud bank (`#A894B6` family) rising behind the hero castle up to about keep-roof height, seen from the south and south-west. Lit stone needs at least 15-20 % more brightness than whatever is directly behind it.
* The cloud horizon is ruler-straight and reads as sea. Break it with three or four big cloud banks of different height, with calm gaps.
* From above, the undercity sinks into even fog: about half the fog when looking down, clear dark centre, warm lights that read, lit cloud rims framing the hole.
* From below, the gap must show **golden** light and a hint of the kingdom, not flat lilac. One warm shaft should land on the Bearer's fingertips (`undercity.bearer`), one crosses Tallow Row.
* Light pools need 6-10 m of real darkness between them. One lantern must never flood a whole wall.

## How to check yourself
* `--blockout all --shots hero,bridge,courtyard,down,street,up,s_hero,s_bridge,s_court,s_down,s_alley,s_up` in small sizes. Judge the sky with `--at "0,330,300,0,380,-200,70"` and other directions (north, west into the sun, east, straight along the horizon).
* Agent 5 replaces flat colours with painted textures while you work; that is expected. Coordinate through the numbers in the style guide, not by editing their files.
* Read your own pictures as a painter: is there one focal point, are there three values, is the sky calmer than the castle?

## Notes from the lead (added while you work)
* First sky band (12:02): beautiful, exactly the right painter's hand. Keep the big warm cumulus and the swirl of strokes around the sun. Watch out for: small detached dashes along the horizon near the sun (they read as birds or dirt), and the straight lower edge of the cloud banks (hide it in the cloud sea).
