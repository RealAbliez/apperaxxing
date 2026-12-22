"""Camera positions, fly-through paths and time-of-day presets."""
import math
CAMS = {  # name: (position, target, focal length)
    'Cam 01 Harbour aerial': ((-420, -900, 190), (-40, -330, 5), 28),
    "Cam 02 Pero's Bridge": ((-46, -432, 11.2), (-62, -300, 13), 26),
    'Cam 03 The Centre': ((-27, -84, 11.4), (22, 120, 20), 24),
    'Cam 04 College Green': ((-219, -150, 19.3), (-330, -112, 26), 22),
    'Cam 05 Park Street to Wills Tower': ((-300, -8, 27.5), (-505, 280, 78), 38),
    'Cam 06 Queen Square': ((130, -379, 11.9), (184, -326, 14.5), 24),
    'Cam 07 M Shed cranes': ((-178, -628, 11), (-75, -640, 19), 26),
    'Cam 08 St Mary Redcliffe': ((395, -500, 24), (520, -582, 48), 28),
    'Cam 09 Castle Park': ((640, 120, 22), (520, 205, 27), 32),
    'Cam 10 Corn Street': ((237, 116, 18.0), (140, 57, 21), 24),
    'Cam 11 City overview': ((620, -1150, 420), (-60, -60, 0), 32),
    'Cam 12 Cabot Tower': ((-560, -60, 95), (-672, 60, 92), 40),
    'Cam 13 SS Great Britain': ((-672, -424, 56), (-785, -488, 14), 32),
}
FLY = {
    'Fly 01 Harbour to Centre': dict(lens=26, keys=[(1, (-700, -640, 90), (-300, -560, 15)), (180, (-330, -600, 45), (-60, -500, 14)), (330, (-52, -520, 24), (-55, -330, 14)), (480, (-48, -230, 30), (0, 0, 14)), (600, (0, 20, 45), (60, 220, 20)), (720, (120, -160, 170), (-300, 200, 45))]),
    'Fly 02 Landmarks orbit': dict(lens=32, keys=[(1, (-760, 420, 190), (-510, 285, 80)), (200, (-420, 60, 120), (-510, 285, 75)), (400, (-120, -330, 95), (-245, -210, 30)), (560, (260, -760, 110), (505, -580, 50)), (720, (720, -720, 90), (505, -580, 55))]),
    'Fly 03 Up Park Street': dict(lens=24, keys=[(1, (-263.9, -45.6, 20.6), (-330, 40, 27)), (120, (-296, -5.4, 20.6), (-370, 90, 34)), (240, (-328, 35, 24.0), (-420, 155, 45)), (360, (-361, 76, 28.4), (-475, 230, 62)), (480, (-394, 118, 33.5), (-512, 280, 78)), (600, (-427, 159, 38.7), (-514, 286, 84)), (720, (-459, 199.3, 43.4), (-514, 286, 92))]),
    'Fly 04 Harbour by boat': dict(lens=26, keys=[(1, (25, -564, 9.4), (-60, -590, 13)), (150, (-60, -565, 9.6), (-110, -640, 17)), (300, (-160, -622, 9.8), (-260, -650, 11)), (450, (-300, -668, 10), (-450, -615, 12)), (580, (-440, -622, 10.5), (-640, -530, 13)), (720, (-590, -530, 13), (-775, -480, 20))]),
}
TIMES = {  # sun elevation, azimuth (deg clockwise from north), sun strength, sky strength, colour, exposure, night
    'morning': (24, 118, 6.2, .115, (1, .86, .70), 0., 0.), 'afternoon': (38, 222, 6.4, .085, (1, .93, .83), -.1, 0.), 'golden': (9, 262, 6.0, .13, (1, .62, .34), .35, .25), 'dusk': (-2, 285, 0., .30, (1, .6, .4), 1.2, .8), 'night': (-12, 300, .05, .11, (.55, .68, 1), 1.2, 1.)}


def set_time(sc, name):
    import bpy; el, az, st, sk, col, ex, night = TIMES[name]; so = bpy.data.objects['Sun']; so.data.energy = st; so.data.color = col; so.data.angle = math.radians(.6)
    so.rotation_euler = (math.radians(90 - (el if el > 0 else 42)), 0, math.radians(180 - az)); n = sc.world.node_tree.nodes; s = n['Sky']; e = max(el, -4)
    if hasattr(s, 'sun_elevation'): s.sun_elevation = math.radians(e); s.sun_rotation = math.radians(az)
    else: a, b = math.radians(az), math.radians(max(e, 1)); s.sun_direction = (math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), math.sin(b))
    n['Sky strength'].inputs[1].default_value = sk; k = {'afternoon': (.34, .44, .58), 'morning': (.44, .46, .52), 'golden': (.72, .50, .36), 'dusk': (.10, .10, .14), 'night': (.020, .018, .022)}[name]; sc['Haze colour'] = list(k); sc['Night'] = float(night); sc.view_settings.exposure = ex; sc.update_tag()
