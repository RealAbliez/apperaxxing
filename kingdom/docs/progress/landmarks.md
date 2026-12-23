# landmarks (4b): the Bearer, the old nave, the city

Files: `blender/undercity/land_*.py` -> `public/assets/undercity/land_*`, code `src/modules/undercity/landmarks.ts`, pictures in `shots/tmp/landmarks/`.

## State
- 12:35 read all documents, baseline pictures in `shots/tmp/landmarks/base/`.

## Next
1. rough hand in the engine  2. rough city plan, ground, houses  3. rough nave  4. lights and sprites  5. refine each, hand first

- hand + plinth + life in engine (land_bearer.glb). Rebuild: `/opt/kingdom/venv/bin/python blender/undercity/land_bearer.py 0.12 40000`. Next: city (land_city.py), nave.

- city v1 in engine: land_plan.py (plan), land_city.py [houses|ground|street|data] -> land_houses/ground/street.glb + land_city.json; landmarks.ts draws it. Next: tune lights, nave (land_nave.py), fallen spire, refine.
- nave in engine: land_nave.py -> land_nave.glb. Next: fallen spire (land_spire.py), green water shader for the palm, brighter far glitter, smoke sockets, close-up checks, qa.
- spire, palm water, far glitter in engine. All items of the brief exist. Now refining: s_down balance, qa, hand close-up, street rows, triangles.
- refined: far amber vein, lamp cages, closed street row, canal water, bridge masonry, lane heights, posts. qa run on all models, console and types clean. Rebuild order: land_bearer.py 0.12 40000; land_nave.py; land_spire.py; land_city.py houses ground street data. Next: houses at bridge ends, kerb across the canal junction, triangle counts of H03 H05 H09 H10 H11 H13.
