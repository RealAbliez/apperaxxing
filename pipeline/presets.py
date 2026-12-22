"""Camera positions, fly-through paths and time-of-day presets."""
import math
CAMS = {  # name: (position, target, focal length)
    'Cam 01 Harbour aerial': ((-420, -900, 190), (-40, -330, 5), 28),
    "Cam 02 Pero's Bridge": ((-46, -432, 11.2), (-62, -300, 13), 26),
    'Cam 03 The Centre': ((-8, -120, 11.5), (20, 120, 17), 26),
    'Cam 04 College Green': ((-165, -120, 19.5), (-300, -150, 26), 24),
    'Cam 05 Park Street to Wills Tower': ((-300, -8, 27.5), (-505, 280, 78), 38),
    'Cam 06 Queen Square': ((112, -404, 11.2), (185, -325, 13), 26),
    'Cam 07 M Shed cranes': ((-178, -628, 11), (-75, -640, 19), 26),
    'Cam 08 St Mary Redcliffe': ((395, -500, 24), (520, -582, 48), 28),
    'Cam 09 Castle Park': ((640, 120, 22), (520, 205, 27), 32),
    'Cam 10 Corn Street': ((300, 150, 18.6), (205, 85, 19), 26),
    'Cam 11 City overview': ((620, -1150, 420), (-60, -60, 0), 32),
    'Cam 12 Cabot Tower': ((-560, -60, 95), (-672, 60, 92), 40),
    'Cam 13 SS Great Britain': ((-650, -430, 22), (-782, -485, 18), 32),
}
FLY = {
    'Fly 01 Harbour to Centre': dict(lens=26, keys=[(1, (-700, -640, 90), (-300, -560, 15)), (180, (-330, -600, 45), (-60, -500, 14)), (330, (-52, -520, 24), (-55, -330, 14)), (480, (-48, -230, 30), (0, 0, 14)), (600, (0, 20, 45), (60, 220, 20)), (720, (120, -160, 170), (-300, 200, 45))]),
    'Fly 02 Landmarks orbit': dict(lens=32, keys=[(1, (-760, 420, 190), (-510, 285, 80)), (200, (-420, 60, 120), (-510, 285, 75)), (400, (-120, -330, 95), (-245, -210, 30)), (560, (260, -760, 110), (505, -580, 50)), (720, (720, -720, 90), (505, -580, 55))]),
}
TIMES = {  # sun elevation, azimuth (deg clockwise from north), sun strength, sky strength, colour, exposure, night
    'morning': (24, 118, 6.2, .115, (1, .86, .70), 0., 0.), 'afternoon': (38, 222, 7.0, .115, (1, .93, .83), .05, 0.), 'golden': (9, 262, 6.0, .13, (1, .62, .34), .35, .25), 'dusk': (-3, 285, 0., .30, (1, .6, .4), 1.4, .8), 'night': (-12, 300, .03, .012, (.55, .68, 1), 2.0, 1.)}


def set_time(sc, name):
    import bpy; el, az, st, sk, col, ex, night = TIMES[name]; so = bpy.data.objects['Sun']; so.data.energy = st; so.data.color = col; so.data.angle = math.radians(.6)
    so.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az)); n = sc.world.node_tree.nodes; s = n['Sky']; e = max(el, -4)
    if hasattr(s, 'sun_elevation'): s.sun_elevation = math.radians(e); s.sun_rotation = math.radians(az)
    else: a, b = math.radians(az), math.radians(max(e, 1)); s.sun_direction = (math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))
    n['Sky strength'].inputs[1].default_value = sk; g = bpy.data.node_groups.get('Atmosphere'); k = {'afternoon': (.52, .62, .74), 'morning': (.62, .62, .66), 'golden': (.72, .50, .36), 'dusk': (.12, .13, .20), 'night': (.004, .006, .012)}[name]; g and setattr(g.nodes['Haze colour'].outputs[0], 'default_value', (*k, 1)); sc.view_settings.exposure = ex; bpy.data.node_groups['CITY CONTROLS'].nodes['Night'].outputs[0].default_value = night
