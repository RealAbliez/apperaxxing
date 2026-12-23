# CAELHOLD: Style Guide

*A floating royal kingdom, and the city that lives in its shadow.*

Every agent reads this file and `docs/CONTRACT.md` before starting. The lead (art director) owns both files.
If something here is wrong or impossible, say so in your report; do not quietly do something else.

**Renderer:** `WebGLRenderer` (three.js r188, GLSL), because its pipeline can be run and checked in every browser
and in our own test container, and this scene is limited by art and fill rate, not by compute.

---

## 1. The idea in one paragraph

Two worlds, one vertical picture. **Caelhold** floats in warm evening light: pale stone, gold trim, teal roofs,
green growing out of every crack. Three hundred metres below, in its permanent shadow, is **the Lees**: a crooked,
lantern-lit slum packed into the ribs of a ruined cathedral-city. Between them hang chains, roots and falling water.
At the end of the undercity's main street a colossal stone hand, the **Bearer**, still reaches up towards the island
it once held. Every image should show one world and hint at the other.

**Feeling:** Caelhold is *serene, proud, a little overgrown*. The Lees are *cramped, inventive, warm in the dark*.
Neither is grim. The undercity is poor, not ugly.

**Originality:** the target is a painterly, hand-brushed 3D look in the spirit of Arcane. Nothing may copy that show's
characters, logos, locations, signage or props. No hextech-style blue gems, no twin-city bridge, no recognisable
buildings. If a design reminds you of something specific, change it.

---

## 2. Palette (sRGB hex)

Colours are *painted albedo targets*, before lighting. Pick from these lists. Mixing neighbours is fine; inventing new hues is not.

### 2.1 Upper world: Caelhold

| Role | Light | Base | Shade | Crevice / accent |
|---|---|---|---|---|
| Ivory stone (walls) | `#F3E4C6` | `#DCCBA8` | `#BFA582` | `#6A5C6E` violet-brown |
| Ivory trim (carved) | `#FBF0D8` | `#E8D8B6` | `#C9B190` | `#7A6877` |
| Stone cool shade strokes | `#C9C3C4` | `#A79FA8` | `#8A8396` | mix 15-25 % into walls |
| Aged gold | `#F6D27A` | `#C9973F` | `#8A5E2B` | `#5F9A88` verdigris |
| Teal slate roof | `#7FBDB2` | `#3F8283` | `#24545C` | `#4A4F77` violet slate |
| Paving | `#E3D3B2` | `#BFAE8F` | `#93836F` | `#5B5560` |
| Foliage | `#B9C94F` | `#5F8D3B` | `#2F5C3D` | `#1F4745` teal-green |
| Moss | `#A8B34A` | `#6F8438` | `#415A34` | |
| Bark | `#A98B6C` | `#73594A` | `#46363A` | `#7F8A5A` lichen |
| Island rock | `#CDB899` | `#9C8674` | `#6A5A5F` | `#41394B` |
| Royal cloth | `#3F8C90` | `#1F5F68` | `#143C47` | gold `#D9AC52`, ivory `#EFE2C4` |
| Accent (max 3 % of frame) | `#E58A6B` coral | `#B5484B` madder | `#A58BC9` lilac | flowers, pennants only |

**Upper light and air**

| Role | Hex |
|---|---|
| Sun (golden hour) | `#FFD49A` |
| Sky zenith / mid / horizon | `#4C8CA0` / `#A8CBC2` / `#FBD8A0` |
| Sun glow | `#FFE9B8` |
| Cloud light / mid / shadow / deep | `#FFF0D6` / `#EBC1A2` / `#A894B6` / `#6C7DA0` |
| Shadow tint (what "shade" turns into) | `#6D6C9A` violet-blue |
| Bounce from stone | `#D9B98C` |

### 2.2 Lower world: the Lees

| Role | Light | Base | Shade | Crevice / accent |
|---|---|---|---|---|
| Old-kingdom stone | `#8E9A95` | `#566268` | `#343D45` | `#1E2530` |
| Timber | `#A07C58` | `#64493A` | `#3A2B2A` | `#211A1F` |
| Rusted metal | `#D08748` | `#8C4A2A` | `#55302B` | `#2FA08C` verdigris |
| Dark iron / pipe | `#6F7C80` | `#3B454C` | `#232A32` | rust `#8C4A2A` |
| Grimy plaster | `#B9A88A` | `#85786A` | `#544C50` | `#343141` |
| Street cobble / mud | `#6D7674` | `#424A4F` | `#2A3038` | wet highlight |
| Cloth, faded | `#C98A5A` `#7E9C93` `#A5667A` `#C9B27C` `#5F6F95` | | | |
| Fungus / moss | `#7FA05A` | `#476B4C` | `#274340` | |

**Lower light and air**

| Role | Core | Falloff |
|---|---|---|
| Lantern amber (about 70 % of all lights) | `#FFD08A` | `#FF8E32` |
| Neon green, alchemy (about 15 %) | `#C6FF8A` | `#35D06A` |
| Magenta, signs and dens (about 10 %) | `#FF9AD0` | `#D52C8C` |
| Violet, rare accent (about 5 %) | `#C9A6FF` | `#6B3FD0` |
| Ambient from above | `#5E9EA0` | |
| Haze near / far | `#17383E` / `#2C5A5C` | violet in the low corners `#2E2549` |
| Sun shaft | `#FFE1A6` | |

### 2.3 Value rules (these matter more than hue)

* **Upper = high key.** Most of the frame sits between 45 % and 85 % brightness. Darkest accents never below 12 %.
* **Lower = low key.** Most of the frame sits between 6 % and 35 %. Light pools reach 85 %. Nothing is below 3 % (`#080C10`): **shadows stay readable, never pure black**.
* **Shadows are colours.** Upper shade shifts to violet-blue, lower shade to deep teal. Never multiply by grey or black.
* **Warm against cool, always.** Warm light with cool shade above; cool ambient with warm pools below.
* **One focal point per view** gets the strongest contrast *and* the highest saturation. Everything else is quieter.

---

## 3. Scale (1 unit = 1 metre)

| Thing | Size |
|---|---|
| Person / eye height | 1.75 m / 1.65 m |
| Caelhold courtyard level | **y = 300** |
| Undercity street level | **y = 0** |
| Cloud sea surface | y = 175-200, with an opening of about 120 m radius over the Lees |
| Hero island | about 185 m across, tapering to a point at about y = 120 |
| Hero castle | tallest spire tip at about y = 445 (145 m above the courtyard) |
| Castle door (grand / side) | 3.4 x 2.0 m / 2.6 x 1.3 m |
| Gate arch | 7-8 m wide, 11-12 m high |
| Castle storey | 5-6 m |
| Curtain wall | 13-15 m high, 3-4 m thick |
| Main bridge / minor bridge | 6 m / 3.5 m clear width; parapet 1.1 m high, 0.6 m thick |
| Bridge gap you can jump | up to 3.0 m |
| Stepping stone | 1.6-2.8 m across, gaps up to 2.4 m |
| Shack storey / door | 2.6-2.9 m / 2.05 x 0.95 m |
| Main street / alley | 7-8 m / 2.8-4.5 m wide |
| Stair riser x tread | 0.20 x 0.34 m (chunky) |
| Lantern | 0.45-0.65 m tall |
| Giant chain link | about 5.5 x 3.4 m, bar 0.9 m thick |
| The Bearer (stone hand) | about 26 m tall |

Put a 1.75 m figure in at least one of your own review renders.

---

## 4. Shape rules

### Everywhere
1. **Chunky.** Exaggerate thickness by 1.3-1.6x compared with reality. Trims, sills, frames, beams and chain links are fat enough to read at 60 m.
2. **Nothing perfectly straight, level or repeated.** Any edge longer than 3 m bows or wanders by 1-3 cm per metre. Copies differ in rotation, scale (+/-6 %) and wear.
3. **Bevel every hard edge.** Stone 4-10 cm, wood 1.5-3 cm, metal 0.8-2 cm. Bevels carry the painted edge highlight. A razor edge is a bug.
4. **Big, medium, small** in about 60 / 30 / 10 proportion. 60 % of every surface is calm. Put the 10 % of dense detail at focal points: doors, windows, crowns of towers, joints, corners.
5. **Silhouette first.** Judge the model as a flat black shape. If it isn't recognisable, fix the shape before adding detail.
6. **Parts sit in or on each other.** Everything touches, overlaps or is held up by something visible. No floating props (except the floating rocks), no coplanar faces (leave 1 cm or more, or overlap by 5 cm or more).

### Caelhold
* **Towers taper.** Base is 1.25-1.4x the shaft width, with a slight inward curve, then the crown flares out again to 1.15-1.3x on corbels. Roofs are tall concave "witch hats" with a kicked-out eave and a tip that leans 1-4 degrees.
* **Pointed arches**, a little fat at the shoulder. Tracery is thick (12-18 cm bars).
* **Lines rise.** Buttresses, ribs and window groups lead the eye up. Horizontal bands are gold or carved, few, and never full width without a break.
* **Asymmetry.** Tower heights step up towards one off-centre peak. No mirrored facades.
* **Noble damage.** Chipped corners, a missing merlon, a cracked step. Age, never squalor.
* **Emblem:** a simple open crown over a rising sun arc: three points, one arc. Use it on banners, keystones and finials. No letters.

### Islands
* Rock is **carved, not noisy**: large tilted planes with softened edges, in 3-4 layered shelves that step inward, then taper into 1-3 leaning points. Secondary shards hang under the shelves.
* Top edge: a grass lip that overhangs by 0.5-2 m, with roots showing under it.

### The Lees
* **Top-heavy and leaning.** Each floor overhangs the one below by 0.3-1.0 m. Stacks lean 2-7 degrees and are visibly propped.
* **Trapezoids, not boxes.** Walls splay, roofs sag, doors are not square.
* **Made from the old kingdom.** At least one old-kingdom element (column, arch, statue piece, carved block) shows in every cluster of shacks. It is monumental: twice the scale of Caelhold's architecture, rounder and heavier.
* **Three layers of clutter,** always overlapping: *structure* (props, beams, stairs), *services* (pipes, tanks, ropes), *life* (laundry, plants in tins, stalls, signs with pictures only: no readable text in any language).

---

## 5. Painting rules (textures and shader)

We paint in the texture, then light the painting. Both have visible brushwork.

1. **Visible strokes.** Base strokes are 6-14 cm wide and 25-60 cm long on walls (at 256 px/m that is 15-36 px wide). Strokes follow form: along a block's long side, down a trunk, across a plank's end grain.
2. **Three passes in every texture:** *wash* (large, loose, hue-varied), *form* (medium strokes that turn each block, plank or tile from light to shade), *accents* (few, small, confident: edge lights, crack darks, colour flecks).
3. **Painted edge highlights.** Upper and left edges of blocks, tiles and planks get a broken, lighter, slightly warmer stroke. It skips and varies in width. It is never a continuous outline.
4. **Painted crevice shadow.** Joints and undersides get a darker, *more saturated* stroke in the crevice colour of the palette.
5. **Hue variation inside every surface.** Every square metre contains at least three hues within its family (ivory: butter, rose, cool lavender-grey). Flat colour is a bug.
6. **No photo textures, no fine noise, no speckle, no procedural-looking Perlin clouds.** If a detail is smaller than 2 cm, leave it out.
7. **No baked directional sun** in textures. A gentle "lighter towards the top of each block" is allowed.
8. **Albedo range:** sRGB luminance 0.16-0.86. Gold and glow may go outside.
9. **Shader:** light turns to shadow in **three soft steps** (light, half-tone, shade). The border between steps and the edges of cast shadows are broken up by brush marks. A thin, more saturated band sits on the light/shade border. Subtle rim light on silhouettes. **Not** hard-edged cel shading, no black outlines.
10. **Strokes at every distance.** Close up you see texture strokes; far away you see big strokes. The shared shader blends brush scales by distance.

---

## 6. Light rules

* **Upper key:** low golden sun from the **west-south-west**, about 17-20 degrees high. South-facing walls get raking light, west faces full light, east faces cool shade. Shadows are long and soft.
* **Lower key:** weak cool light falling from the gap above; everything else comes from lanterns, windows and chemicals. Two or three shafts of real sunlight.
* Every light has a visible source. Glow falls off softly and tints the haze around it.
* Small lights are fakes: emissive paint, glow sprites and baked light volume. Real-time lights: 6 at most.
* Clusters, not carpets: light pools are separated by real darkness.

---

## 7. Plants

* Plants **grow from somewhere**: cracks, ledges, wall feet, corners, gutters, the shaded side of steps, under drips. If you cannot say why a plant is there, delete it.
* Size falls with distance from the crack: big fern in the corner, small grass around it, moss furthest out.
* Ivy starts from one or two thick stems at the foot, branches upwards, avoids windows and sunlit bare faces, spills over the top of parapets and hangs 0.5-2 m. Leaf density is highest near stems, with clear bare wall in between.
* Trees are oversized, twisted, wide-rooted, with **three to five clear canopy masses** and sky holes between them. Light top, dark underside.

---

## 8. Triangle budgets (LOD0, before instancing)

| Asset | Triangles |
|---|---|
| **Whole visible frame, High** | **3.0 M or less, 350 draw calls or less** |
| Hero castle, complete | 450 k |
| Large tower | 30-45 k |
| Gatehouse | 45 k |
| Curtain wall module (8 m) | 5-9 k |
| Main bridge span (10-12 m) | 10-14 k |
| Smaller castle, complete | 60-90 k |
| Hero island / small island | 60 k / 12-25 k |
| Floating rock | 150-900 |
| Hero tree (trunk + leaf cards) | 45-60 k |
| Shack module (one storey) | 3-6 k |
| Market stall with goods | 4-6 k |
| Prop (lantern, crate, barrel, pot) | 200-1 200 |
| The Bearer | 40 k |
| Chain link | 500 |
| Grass clump / ivy leaf / fern | 24-60 / 2-6 / 40-120 |

LOD1 is about 35 % and LOD2 about 10 % of LOD0. Textures: 1024 x 1024 per surface layer, 256 px/m.

---

## 9. Naming

* **Objects:** `<AREA>_<Thing>_<Variant>[_LOD0..2]`, for example `CAS_TowerCorner_A`, `BRG_SpanArch_B`, `ISL_Hero`, `FLO_TreeTwisted_A`, `UND_ShackFront_C`, `UND_Lantern_A`.
  Areas: `CAS` castles, `BRG` bridges, `ISL` islands, `FLO` flora, `UND` undercity.
* **Collision:** `COL_<Thing>`: simple, closed, invisible.
* **Sockets** (Blender empties, exported as nodes): `SKT_<kind>_<detail>_<nn>`, for example `SKT_light_amber_03`, `SKT_banner_large_01`, `SKT_steam_pipe_02`, `SKT_drip_01`, `SKT_sound_hammer_01`. Full list in the contract.
* **Materials:** only the ids listed in the contract (`stone_ivory`, `slate_teal`, `metal_rust`, ...). The material name *is* the link to the painted texture.
* **Files:** `public/assets/<area>/<name>.glb`, lower-case with underscores. Blender sources in `blender/<agent>/`.

---

## 10. Definition of done (check every item before you report)

- [ ] Looks right in **our** engine and shader, not just in a Blender preview.
- [ ] Reads as a clear silhouette in flat black.
- [ ] Has calm areas and one place of dense detail.
- [ ] No razor edges, stretched or mirrored texture, seams, z-fighting, gaps, flipped faces or floating parts.
- [ ] Repeated parts do not look repeated.
- [ ] Within triangle budget. Sockets and collision included.
- [ ] No console errors or warnings.
