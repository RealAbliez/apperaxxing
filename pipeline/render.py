"""Render stills or animation. Usage:
render.py FILE.blend OUT_DIR [--cams 1,2] [--time afternoon] [--res 1920x1080] [--samples 128] [--anim 'Fly 01' --frames 1-720]"""
import argparse, sys, os, time
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from presets import set_time, CAMS, FLY
p = argparse.ArgumentParser(); p.add_argument('blend'); p.add_argument('out'); p.add_argument('--cams', default=''); p.add_argument('--time', default='afternoon'); p.add_argument('--res', default='1920x1080'); p.add_argument('--samples', type=int, default=128); p.add_argument('--anim'); p.add_argument('--frames', default='1-720'); p.add_argument('--wet', type=float, default=0.); a = p.parse_args()
t = time.time(); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend)); sc = bpy.context.scene; print('loaded', round(time.time() - t), 's', flush=True); set_time(sc, a.time); bpy.data.node_groups['CITY CONTROLS'].nodes['Wetness'].outputs[0].default_value = a.wet
from presets import CAMS as C
from mathutils import Vector
for k, (pos, tgt, lens) in C.items():   # presets.py wins over what is stored in the file
    o = bpy.data.objects.get(k)
    if o: o.location = pos; o.data.lens = lens; o.rotation_euler = (Vector(tgt) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
sc.render.compositor_device = 'CPU'
r = sc.render; r.resolution_x, r.resolution_y = map(int, a.res.split('x')); r.resolution_percentage = 100; sc.cycles.samples = a.samples; r.image_settings.file_format = 'PNG'; os.makedirs(a.out, exist_ok=True)
if a.anim: sc.camera = next(o for o in bpy.data.objects if o.type == 'CAMERA' and o.name.startswith(a.anim)); sc.frame_start, sc.frame_end = map(int, a.frames.split('-')); r.filepath = os.path.join(os.path.abspath(a.out), a.anim.replace(' ', '_') + '_'); bpy.ops.render.render(animation=True); sys.exit()
want = [int(x) for x in a.cams.split(',')] if a.cams else range(1, len(CAMS) + 1)
for k in CAMS:
    if int(k[4:6]) in want: t = time.time(); sc.camera = bpy.data.objects[k]; r.filepath = os.path.join(os.path.abspath(a.out), k[4:].replace(' ', '_').replace("'", '') + ('' if a.time == 'afternoon' else '_' + a.time) + '.png'); bpy.ops.render.render(write_still=True); print(k, round(time.time() - t), 's', flush=True)
