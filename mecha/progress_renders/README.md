# Progress pictures, Phase 2
Computer pictures of the machine as the packages stood on 24 December 2026. They are not the Phase 5 renders and prove nothing about strength.

- **From the packages' own geometry:** legs and yaw brackets (G), cutting arm and its cylinders (H), roll frame members at the 5.3 t size (D). Leg poses come from the leg pose solver and stay inside the cylinder strokes. The walking picture has legs L2 and R3 in the air at 0.25 m lift, as in the gait.
- **Size only:** engine, cooler, tanks, cab shape, rake arm, cutter body, ballast, hip frame box. Cab glass, lamps, grilles and cutter picks are for looks only.
- **Not shown:** hoses except on the arm, cables, ladders, guards, fasteners.
- **Known mismatch:** ankle height above the ground, about 0.17 m, is being settled. The legs are drawn slightly bent so the frame keeps its stated height.
- **Person:** 1.80 m, for scale only. Nobody may stand this close to a working machine.

Make them: `python export_meshes.py OUT/legs.pkl legs` (also `arm`, `roll`), then `python scene.py OUT PICTURE.png walking 1440 20` with Blender's `bpy` 5.3.1, then `label.py`.
