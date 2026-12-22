"""Assemble the .blend. Usage: blend.py DATA_DIR OUT_DIR TEXTURE_DIR [--no-context]"""
import sys, os, pickle, math, time, re, colorsys
import bpy, numpy as np
from geom import MATS, MB, MI
from textures import SIZE
T0 = time.time(); log = lambda *a: print(f'[{time.time() - T0:5.0f}s]', *a, flush=True)


# ------------------------------------------------------------------ materials
class N:
    """tiny node-tree helper"""
    def __init__(s, tree): s.t = tree; s.x = 0
    def __call__(s, kind, _in=None, **props):
        n = s.t.nodes.new(kind); s.x += 40; n.location = (s.x, -(s.x * 7) % 600)
        for k, v in props.items(): setattr(n, k, v)
        for k, v in (_in or {}).items(): s.set(n, k, v)
        return n
    def set(s, n, k, v):
        i = n.inputs[k]
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
        else: i.default_value = v
    def math(s, op, a, b=0., c=None, clamp=False):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp; s.set(n, 0, a); s.set(n, 1, b)
        if c is not None: s.set(n, 2, c)
        return n.outputs[0]
    def mix(s, a, b, f, mode='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; i = [k for k in n.inputs if k.enabled]; f_, a_, b_ = i[0], i[1], i[2]
        for so, v in ((f_, f), (a_, a), (b_, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, so)
            else: so.default_value = v if so is f_ or len(v) == 4 else (*v, 1)
        return [o for o in n.outputs if o.enabled][0]


def scene_driver(sock, prop, index=-1):
    """tie a node value to a custom property of the active scene, so linked libraries follow the file they are used in"""
    d = sock.driver_add('default_value', index) if index >= 0 else sock.driver_add('default_value'); d = d.driver; d.type = 'AVERAGE'; v = d.variables.new(); v.type = 'CONTEXT_PROP'; v.targets[0].context_property = 'ACTIVE_SCENE'; v.targets[0].data_path = f'["{prop}"]' + (f'[{index}]' if index >= 0 else '')


def scene_props(sc):
    for k, v, hi, tip in (('Night', 0., 1., 'Window, street and shop lighting'), ('Wetness', 0., 1., 'Rain-wet ground'), ('Grime', 1., 2., 'Weathering, stains and road-paint wear'), ('Haze density', 8.5e-5, .01, 'Aerial haze per metre')):
        sc[k] = v; sc.id_properties_ui(k).update(min=0., max=hi, soft_min=0., soft_max=hi, description=tip, precision=6 if hi < .1 else 2)
    sc['Haze colour'] = [.34, .44, .58]; sc.id_properties_ui('Haze colour').update(subtype='COLOR', min=0., max=1.)


def controls():
    """one shared group: change (or keyframe) a value here and the whole city follows"""
    g = bpy.data.node_groups.new('CITY CONTROLS', 'ShaderNodeTree'); o = g.nodes.new('NodeGroupOutput')
    for i, (k, v) in enumerate((('Night', 0.), ('Wetness', 0.), ('Grime', 1.))):
        g.interface.new_socket(k, in_out='OUTPUT', socket_type='NodeSocketFloat'); n = g.nodes.new('ShaderNodeValue'); n.name = n.label = k; n.outputs[0].default_value = v; n.location = (-300, -120 * i); scene_driver(n.outputs[0], k); g.links.new(n.outputs[0], o.inputs[i])
    return g


def materials(tex):
    ctl = controls(); M = {}
    def new(name):
        m = bpy.data.materials.new(name); t = m.node_tree; t.nodes.clear(); n = N(t); out = t.nodes.new('ShaderNodeOutputMaterial'); out.location = (1400, 0); b = t.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (1100, 0); t.links.new(b.outputs[0], out.inputs[0]); c = t.nodes.new('ShaderNodeGroup'); c.node_tree = ctl; M[name] = m; return m, n, b, c.outputs, out
    def img(n, f, colour):
        p = os.path.join(tex, f); i = bpy.data.images.load(p, check_existing=True); i.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'; return i
    ground = {'asphalt', 'paving', 'setts', 'gravel', 'grass', 'mud', 'quay'}
    for name in SIZE:
        m, n, b, c, _ = new(name); uv = n('ShaderNodeUVMap'); su, sv = SIZE[name]; mp = n('ShaderNodeMapping', {'Vector': uv.outputs[0]}); mp.inputs['Scale'].default_value = (1 / su, 1 / sv, 1)
        a, nr, r = [n('ShaderNodeTexImage', {'Vector': mp.outputs[0]}, image=img(n, f'{name}_{k}.jpg', k == 'albedo')) for k in ('albedo', 'normal', 'rough')]
        col = n.mix(a.outputs[0], n('ShaderNodeAttribute', attribute_name='tint').outputs[0], 1., 'MULTIPLY'); pos = n('ShaderNodeNewGeometry').outputs['Position']
        big = n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': .09 if name in ground else .22, 'Detail': 5.}); sc = n('ShaderNodeMapping', {'Vector': pos}); sc.inputs['Scale'].default_value = (1.3, 1.3, .12); stk = n('ShaderNodeTexNoise', {'Vector': sc.outputs[0], 'Scale': 1., 'Detail': 4.})
        g = n.math('MULTIPLY_ADD', big.outputs[0], 1.1, .45, True) if name in ground else n.math('MULTIPLY', n.math('MULTIPLY_ADD', big.outputs[0], .8, .6, True), n.math('MULTIPLY_ADD', stk.outputs[0], 1.1, .50, True))
        g = n.math('ADD', 1., n.math('MULTIPLY', n.math('SUBTRACT', g, 1.), c['Grime'])); gc = n('ShaderNodeCombineColor', {0: g, 1: n.math('POWER', g, 1.06), 2: n.math('POWER', g, 1.15)}); col = n.mix(col, gc.outputs[0], 1., 'MULTIPLY')
        if name in ground: col = n.mix(col, n.mix(col, (.45, .45, .47), 1., 'MULTIPLY'), c['Wetness']); pud = n.math('MULTIPLY', c['Wetness'], n.math('MULTIPLY_ADD', big.outputs[0], 2.4, -.5, True)); n.set(b, 'Roughness', n.math('MULTIPLY', r.outputs[0], n.math('SUBTRACT', 1., n.math('MULTIPLY', pud, .93))))
        else: n.set(b, 'Roughness', r.outputs[0])
        n.set(b, 'Base Color', col); n.set(b, 'Normal', n('ShaderNodeNormalMap', {'Color': nr.outputs[0], 'Strength': 1.}).outputs[0]); n.set(b, 'Metallic', .55 if name == 'seam' else 0.); n.set(b, 'Specular IOR Level', .35)
    def simple(name, col, rough, metal=0., tint=False, inst=False, objcol=False, coat=0., glow=None):
        m, n, b, c, _ = new(name); C = (*col, 1)
        if tint: C = n.mix(C, n('ShaderNodeAttribute', attribute_name='tint').outputs[0], 1., 'MULTIPLY')
        if inst: C = n.mix(C, n('ShaderNodeAttribute', attribute_name='utint', attribute_type='INSTANCER').outputs[0], 1., 'MULTIPLY')
        if objcol: C = n('ShaderNodeObjectInfo').outputs['Color']
        n.set(b, 'Base Color', C); n.set(b, 'Roughness', rough); n.set(b, 'Metallic', metal); n.set(b, 'Coat Weight', coat)
        if glow: n.set(b, 'Emission Color', C); n.set(b, 'Emission Strength', n.math('MULTIPLY_ADD', c['Night'], glow[1], glow[0]))
        return m, n, b, c
    simple('frame', (.86, .86, .84), .45, inst=True); simple('upaint', (1, 1, 1), .38, inst=True, coat=.2); simple('paint', (1, 1, 1), .4, tint=True, coat=.15); 
    for nm, col_ in (('white_paint', (.70, .70, .67)), ('yellow_paint', (.62, .42, .04))):      # worn road paint
        m, n, b, c, _ = new(nm); pos = n('ShaderNodeNewGeometry').outputs['Position']; w1 = n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': 9., 'Detail': 8., 'Roughness': .7}).outputs[0]; w2 = n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': .35, 'Detail': 2.}).outputs[0]
        gone = n.math('MULTIPLY', n.math('MULTIPLY', n.math('ADD', n.math('SUBTRACT', w1, .60), n.math('MULTIPLY', n.math('SUBTRACT', w2, .5), .55)), 9., None, True), c['Grime']); n.set(b, 'Base Color', n.mix(col_, (.075, .075, .076), gone)); n.set(b, 'Roughness', .7)
    simple('metal_dark', (.035, .037, .04), .42, .4, tint=True); simple('metal', (.62, .63, .64), .32, .9, tint=True); simple('gold', (1., .72, .22), .22, 1.); simple('bronze', (.13, .15, .115), .48, .75); simple('mirror', (.92, .93, .95), .03, 1.); simple('rubber', (.018, .018, .02), .7); simple('sign', (1, 1, 1), .4, tint=True, glow=(0., 1.6)); simple('curtain', (.8, .78, .7), .9); simple('red_glow', (.5, .01, .008), .3, glow=(.05, 6.)); simple('lamp', (1, 1, 1), .4, tint=True, glow=(.15, 22.)); simple('carpaint', (1, 1, 1), .28, .25, objcol=True, coat=1.); simple('person', (.3, .3, .3), .8, objcol=True)
    m, n, b, c = simple('solar', (.012, .018, .05), .12); 
    # opaque reflective glazing with blinds, lit rooms at night, and slightly wavy old glass
    m, n, b, c, _ = new('glass'); oi = n('ShaderNodeObjectInfo').outputs['Random']; uv = n('ShaderNodeSeparateXYZ', {0: n('ShaderNodeUVMap').outputs[0]}); r2 = n.math('FRACT', n.math('MULTIPLY', oi, 57.31)); r3 = n.math('FRACT', n.math('MULTIPLY', oi, 131.7)); r4 = n.math('FRACT', n.math('MULTIPLY', oi, 311.9))
    blind = n.math('MULTIPLY', n.math('GREATER_THAN', uv.outputs[1], n.math('MULTIPLY_ADD', r2, .8, .25)), n.math('LESS_THAN', oi, .5)); side = n.math('MULTIPLY', n.math('GREATER_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', uv.outputs[0], .5)), n.math('MULTIPLY_ADD', r2, .2, .28)), n.math('GREATER_THAN', oi, .62)); cover = n.math('MAXIMUM', blind, side)
    room = n.mix((.010, .013, .016), (.055, .05, .042), r3); cur = n.mix((.42, .40, .36), (.22, .20, .19), r4); col = n.mix(room, cur, n.math('MULTIPLY', cover, .75)); n.set(b, 'Base Color', col); n.set(b, 'Roughness', .025); n.set(b, 'IOR', 1.52); n.set(b, 'Specular IOR Level', .9)
    w = n('ShaderNodeTexNoise', {'Vector': n('ShaderNodeNewGeometry').outputs['Position'], 'Scale': .9, 'Detail': 1.}); n.set(b, 'Normal', n('ShaderNodeBump', {'Height': w.outputs[0], 'Strength': .05, 'Distance': .08}).outputs[0])
    warm = n.mix((1., .62, .28), (.95, .88, .72), r4); lit = n.math('MULTIPLY', n.math('MULTIPLY', n.math('LESS_THAN', r3, .30), n.math('MULTIPLY_ADD', r2, 1.3, .25)), c['Night']); n.set(b, 'Emission Color', n.mix(warm, n.mix(warm, cur, 1., 'MULTIPLY'), cover)); n.set(b, 'Emission Strength', lit)
    for name, tint_, ro in (('shopglass', (.97, .99, .98), .01), ('roofglass', (.80, .90, .88), .02)):    # clear architectural glass (no caustic noise)
        m, n, b, c, out = new(name); t = n('ShaderNodeBsdfTransparent', {'Color': (*tint_, 1)}); g = n('ShaderNodeBsdfGlossy', {'Roughness': ro}); f = n('ShaderNodeFresnel', {'IOR': 1.5}); mx = n('ShaderNodeMixShader', {0: n.math('MULTIPLY_ADD', f.outputs[0], 1., .03, True), 1: t.outputs[0], 2: g.outputs[0]}); m.node_tree.nodes.remove(b); m.node_tree.links.new(mx.outputs[0], out.inputs[0])
    # shop / lobby interiors: plain wall with shelved goods between knee and head height, a different colourway per unit
    m, n, b, c, _ = new('interior'); m.cycles.emission_sampling = 'NONE'; oi = n('ShaderNodeObjectInfo').outputs['Random']; p = n('ShaderNodeTexCoord').outputs['Object']; sp = n('ShaderNodeSeparateXYZ', {0: p}).outputs; r2 = n.math('FRACT', n.math('MULTIPLY', oi, 91.7)); r3 = n.math('FRACT', n.math('MULTIPLY', oi, 37.3)); u = n.math('ADD', sp[0], sp[1])
    cell = n('ShaderNodeCombineXYZ', {0: n.math('FLOOR', n.math('MULTIPLY', u, 2.2)), 1: n.math('FLOOR', n.math('MULTIPLY', sp[2], 2.1)), 2: n.math('MULTIPLY', oi, 50.)}).outputs[0]; wn = n('ShaderNodeTexWhiteNoise', {'Vector': cell}); goods = n('ShaderNodeHueSaturation', {'Saturation': .38, 'Value': .42, 'Color': wn.outputs['Color']}).outputs[0]
    shelf = n.math('LESS_THAN', n.math('FRACT', n.math('MULTIPLY', sp[2], 2.1)), .12); goods = n.mix(goods, (.09, .08, .075), shelf); wall = n.mix((.34, .31, .27), (.12, .13, .15), r2); zone = n.math('MULTIPLY', n.math('MULTIPLY', n.math('GREATER_THAN', sp[2], .45), n.math('LESS_THAN', sp[2], 2.1)), n.math('GREATER_THAN', r3, .35)); col = n.mix(wall, goods, zone)
    n.set(b, 'Base Color', col); n.set(b, 'Roughness', .8); n.set(b, 'Emission Color', n.mix(col, (1, .82, .6), .5, 'MULTIPLY')); n.set(b, 'Emission Strength', n.math('MULTIPLY_ADD', c['Night'], 1.5, .55))
    # distant buildings: windows drawn by the shader, some lit after dark
    m, n, b, c, _ = new('farwall'); m.cycles.emission_sampling = 'NONE'; uv = n('ShaderNodeSeparateXYZ', {0: n('ShaderNodeUVMap').outputs[0]}).outputs; us, vs = n.math('DIVIDE', uv[0], 2.7), n.math('DIVIDE', uv[1], 2.9); fu, fv = n.math('FRACT', us), n.math('FRACT', vs)
    win = n.math('MULTIPLY', n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', fu, .5)), .21), n.math('MULTIPLY', n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', fv, .56)), .26), n.math('GREATER_THAN', uv[1], .3))); edge = n.math('MULTIPLY', n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', fu, .5)), .25), n.math('LESS_THAN', n.math('ABSOLUTE', n.math('SUBTRACT', fv, .56)), .30))
    ob = n('ShaderNodeNewGeometry').outputs['Position']; wn = n('ShaderNodeTexWhiteNoise', {'Vector': n('ShaderNodeCombineXYZ', {0: n.math('FLOOR', us), 1: n.math('FLOOR', vs), 2: n('ShaderNodeSeparateColor', {0: n('ShaderNodeAttribute', attribute_name='tint').outputs[0]}).outputs[0]}).outputs[0]}).outputs[0]; dirt = n('ShaderNodeTexNoise', {'Vector': ob, 'Scale': .12, 'Detail': 4.}).outputs[0]
    base = n.mix(n('ShaderNodeAttribute', attribute_name='tint').outputs[0], (.62, .60, .56), n.math('MULTIPLY', dirt, .35)); col = n.mix(n.mix(base, (.75, .73, .68), n.math('MULTIPLY', edge, .55)), n.mix((.02, .025, .03), (.16, .17, .17), wn), win); n.set(b, 'Base Color', col); n.set(b, 'Roughness', n.math('SUBTRACT', .85, n.math('MULTIPLY', win, .75)))
    n.set(b, 'Emission Color', (1, .68, .36, 1)); n.set(b, 'Emission Strength', n.math('MULTIPLY', n.math('MULTIPLY', win, n.math('GREATER_THAN', wn, .80)), n.math('MULTIPLY', c['Night'], .7)))
    # distant land: field pattern with hedges and woods outside the city, gardens and trees inside it
    m, n, b, c, _ = new('farland'); pos = n('ShaderNodeNewGeometry').outputs['Position']; urban = n('ShaderNodeSeparateColor', {0: n('ShaderNodeAttribute', attribute_name='tint').outputs[0]}).outputs[0]; wob = n('ShaderNodeVectorMath', {0: pos, 1: n('ShaderNodeVectorMath', {0: n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': .006}).outputs[1], 1: (60., 60., 0.)}, operation='MULTIPLY').outputs[0]}).outputs[0]
    flat = n('ShaderNodeVectorMath', {0: wob, 1: (1., 1., 0.)}, operation='MULTIPLY').outputs[0]; vo = n('ShaderNodeTexVoronoi', {'Vector': flat, 'Scale': .0055}); hed = n('ShaderNodeTexVoronoi', {'Vector': flat, 'Scale': .0055}, feature='DISTANCE_TO_EDGE').outputs[0]; h1 = n('ShaderNodeSeparateColor', {0: vo.outputs['Color']}).outputs; field = n.mix(n.mix((.070, .105, .030), (.13, .15, .055), h1[0]), (.20, .165, .085), n.math('GREATER_THAN', h1[1], .80))
    wood = n('ShaderNodeTexNoise', {'Vector': flat, 'Scale': .0016, 'Detail': 6.}).outputs[0]; tree = n('ShaderNodeTexNoise', {'Vector': flat, 'Scale': .07, 'Detail': 5.}).outputs[0]; dark = n.mix((.018, .032, .012), (.045, .065, .022), tree); land = n.mix(field, dark, n.math('MAXIMUM', n.math('LESS_THAN', hed, .035), n.math('MULTIPLY', n.math('SUBTRACT', wood, .53), 14., None, True))); town = n.mix((.095, .115, .055), n.mix(dark, (.17, .165, .15), n.math('MULTIPLY', n.math('SUBTRACT', tree, .5), 6., None, True)), .7); n.set(b, 'Base Color', n.mix(land, town, urban)); n.set(b, 'Roughness', .95)
    # animated harbour water
    m, n, b, c, _ = new('water'); pos = n('ShaderNodeNewGeometry').outputs['Position']; hts = []
    for sc, wt, sp in ((.35, .55, 40.), (1.5, .32, 26.), (6., .10, 14.)):
        t = n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': sc, 'Detail': 3., 'Roughness': .55}, noise_dimensions='4D'); d = t.inputs['W'].driver_add('default_value').driver; d.expression = f'frame/{sp}'; hts.append(n.math('MULTIPLY', t.outputs[0], wt))
    h = n.math('ADD', n.math('ADD', hts[0], hts[1]), hts[2]); murk = n('ShaderNodeTexNoise', {'Vector': pos, 'Scale': .02, 'Detail': 3.}); n.set(b, 'Base Color', n.mix(n.mix((.016, .028, .022), (.040, .045, .028), murk.outputs[0]), n('ShaderNodeAttribute', attribute_name='tint').outputs[0], 1., 'MULTIPLY')); n.set(b, 'Roughness', .035); n.set(b, 'IOR', 1.333); n.set(b, 'Normal', n('ShaderNodeBump', {'Height': h, 'Strength': .55, 'Distance': .16}).outputs[0])
    # foliage with light passing through the leaves
    m, n, b, c, out = new('leaf'); oi = n('ShaderNodeObjectInfo').outputs['Random']; col = n.mix(n.mix((.050, .095, .018), (.105, .135, .028), oi), n('ShaderNodeAttribute', attribute_name='tint').outputs[0], 1., 'MULTIPLY'); n.set(b, 'Base Color', col); n.set(b, 'Roughness', .5); tr = n('ShaderNodeBsdfTranslucent', {'Color': n.mix(col, (1.9, 2.1, .7), 1., 'MULTIPLY')}); mx = n('ShaderNodeMixShader', {0: .38, 1: b.outputs[0], 2: tr.outputs[0]}); m.node_tree.links.new(mx.outputs[0], out.inputs[0])
    miss = [k for k in MATS if k not in M]; assert not miss, miss
    return M, ctl


# ------------------------------------------------------------------ meshes
def mesh(name, d, M, weld=True):
    v, loops = d['v'], d['loops']
    if not len(d['sizes']): return None
    if weld and len(v) > 8:
        k = np.round(v * 2000).astype(np.int64); key = (k[:, 0] + 2 ** 20) * 2 ** 42 + (k[:, 1] + 2 ** 20) * 2 ** 21 + (k[:, 2] + 2 ** 19) if np.abs(k[:, :2]).max() < 2 ** 20 and np.abs(k[:, 2]).max() < 2 ** 19 else None
        if key is None: _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
        else: _, i, inv = np.unique(key, return_index=True, return_inverse=True)
        v = v[i]; loops = inv.ravel()[loops].astype(np.int32)
    me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); n = len(d['sizes']); me.polygons.add(n); st = np.concatenate([[0], np.cumsum(d['sizes'])[:-1]]).astype(np.int32); me.polygons.foreach_set('loop_start', st)
    used = np.unique(d['mat']); lut = np.zeros(len(MATS), np.int32); lut[used] = np.arange(len(used)); [me.materials.append(M[MATS[u]]) for u in used]; me.polygons.foreach_set('material_index', lut[d['mat']])
    sm = me.attributes.new('sharp_face', 'BOOLEAN', 'FACE') if 'sharp_face' not in me.attributes else me.attributes['sharp_face']; sm.data.foreach_set('value', ~d['smooth'])
    uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', d['uv'].ravel()); a = me.attributes.new('tint', 'BYTE_COLOR' if False else 'FLOAT_COLOR', 'FACE') if False else me.attributes.new('tint', 'FLOAT_VECTOR', 'FACE'); a.data.foreach_set('vector', d['tint'].ravel()); me.update(calc_edges=True); return me


COL = {}
def coll(path):
    if path in COL: return COL[path]
    par = coll(path.rsplit('/', 1)[0]) if '/' in path else bpy.context.scene.collection; c = bpy.data.collections.new(path.rsplit('/', 1)[-1]); par.children.link(c); COL[path] = c; return c


def obj(name, me, where, loc=(0, 0, 0), rot=0., scale=1.):
    o = bpy.data.objects.new(name, me); o.location = loc; o.rotation_euler = (0, 0, rot); o.scale = (scale,) * 3; coll(where).objects.link(o); return o


def instancer(units):
    g = bpy.data.node_groups.new('Place facade units', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); g.is_modifier = True; nd, lk = g.nodes, g.links
    i, o, c, p, r = nd.new('NodeGroupInput'), nd.new('NodeGroupOutput'), nd.new('GeometryNodeCollectionInfo'), nd.new('GeometryNodeInstanceOnPoints'), nd.new('ShaderNodeCombineXYZ'); c.inputs['Collection'].default_value = units; c.inputs['Separate Children'].default_value = True; c.inputs['Reset Children'].default_value = True
    at = {}
    for k, t in (('utype', 'INT'), ('urot', 'FLOAT'), ('uscale', 'FLOAT_VECTOR')): a = nd.new('GeometryNodeInputNamedAttribute'); a.data_type = t; a.inputs[0].default_value = k; at[k] = a.outputs[0]
    lk.new(i.outputs[0], p.inputs['Points']); lk.new(c.outputs[0], p.inputs['Instance']); p.inputs['Pick Instance'].default_value = True; lk.new(at['utype'], p.inputs['Instance Index']); lk.new(at['urot'], r.inputs[2]); lk.new(r.outputs[0], p.inputs['Rotation']); lk.new(at['uscale'], p.inputs['Scale']); lk.new(p.outputs[0], o.inputs[0]); return g


def points(name, W, gn, parent, where):
    me = bpy.data.meshes.new(name); me.vertices.add(len(W)); me.vertices.foreach_set('co', W[:, :3].ravel()); f = lambda k, t, dom, key, a: me.attributes.new(k, t, 'POINT').data.foreach_set(key, a)
    f('utype', 'INT', 0, 'value', W[:, 6].astype(np.int32)); f('urot', 'FLOAT', 0, 'value', W[:, 3]); f('uscale', 'FLOAT_VECTOR', 0, 'vector', np.column_stack([W[:, 4], np.ones(len(W), np.float32), W[:, 5]]).astype(np.float32).ravel()); f('utint', 'FLOAT_COLOR', 0, 'color', np.column_stack([W[:, 7:10], np.ones(len(W), np.float32)]).astype(np.float32).ravel())
    o = obj(name, me, where); o.parent = parent; m = o.modifiers.new('Facade units', 'NODES'); m.node_group = gn; return o


# ------------------------------------------------------------------ shop signs
def signs(L, M):
    fonts = [p for p in ('/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf', '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf') if os.path.exists(p)]
    F = [bpy.data.fonts.load(p) for p in fonts]; cache = {}; acc = {}
    cu = bpy.data.curves.new('tmp', 'FONT'); cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = 1; cu.extrude = .035; cu.resolution_u = 2; to = bpy.data.objects.new('tmp', cu); bpy.context.scene.collection.objects.link(to)
    for (x, y, z), rot, w, h, text, dark, zone in L:
        text = re.sub(r'[^\x20-\u017f]', '', text).strip(); k = sum(map(ord, text)); fi = k % len(F)
        if not text: continue
        if (text, fi) not in cache:
            cu.body = text.upper() if k % 3 == 0 else text; cu.font = F[fi]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = to.evaluated_get(dg).to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); lo = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lo); sz = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', sz); cache[text, fi] = (v.reshape(-1, 3), lo, sz); to.evaluated_get(dg).to_mesh_clear()
        v, lo, sz = cache[text, fi]
        if not len(v): continue
        wd = np.ptp(v[:, 0]) + 1e-6; s = min(h * 1.05, w / wd); c, q = math.cos(rot), math.sin(rot); a = acc.setdefault(zone, dict(v=[], loops=[], sizes=[], tint=[], n=0)); X, Z, Y = v[:, 0] * s, v[:, 1] * s, -v[:, 2] * .5
        a['v'].append(np.column_stack([x + X * c - Y * q, y + X * q + Y * c, z + Z])); a['loops'].append(lo + a['n']); a['n'] += len(v); a['sizes'].append(sz); col = ((.93, .92, .88), (.95, .78, .35), (.95, .95, .95))[k % 3] if dark else (.03, .03, .035); a['tint'].append(np.tile(col, (len(sz), 1)))
    bpy.data.objects.remove(to); bpy.data.curves.remove(cu); [bpy.data.fonts.remove(f) for f in F]
    for zone, a in acc.items(): n = sum(map(len, a['sizes'])); lo = np.concatenate(a['loops']); me = mesh('Shop signs ' + zone, dict(v=np.concatenate(a['v']).astype(np.float32), loops=lo.astype(np.int32), sizes=np.concatenate(a['sizes']), mat=np.full(n, MI['sign'], np.int16), uv=np.zeros((len(lo), 2), np.float32), tint=np.concatenate(a['tint']).astype(np.float32), smooth=np.zeros(n, bool)), M, weld=False); obj('Shop signs ' + zone, me, 'Shop signs')


CARC = [(.02, .02, .022), (.55, .56, .57), (.80, .80, .78), (.10, .11, .12), (.03, .06, .16), (.28, .02, .02), (.33, .34, .35), (.05, .10, .09), (.62, .62, .60), (.01, .04, .10)]
BOATC = [(.02, .08, .05), (.16, .02, .02), (.02, .05, .16), (.03, .03, .03), (.10, .14, .12), (.35, .20, .04)]


def haze(M):
    """aerial perspective inside every material (camera rays only): exact at edges, through glass and in animation, no compositing needed"""
    g = bpy.data.node_groups.new('ATMOSPHERE', 'ShaderNodeTree'); g.interface.new_socket('Surface', in_out='INPUT', socket_type='NodeSocketShader'); g.interface.new_socket('Surface', in_out='OUTPUT', socket_type='NodeSocketShader'); n = N(g); i = g.nodes.new('NodeGroupInput'); o = g.nodes.new('NodeGroupOutput')
    dn = n('ShaderNodeValue'); dn.name = dn.label = 'Haze density'; dn.outputs[0].default_value = 8.5e-5; scene_driver(dn.outputs[0], 'Haze density'); c = n('ShaderNodeRGB'); c.name = c.label = 'Haze colour'; c.outputs[0].default_value = (.34, .44, .58, 1); [scene_driver(c.outputs[0], 'Haze colour', j) for j in range(3)]
    d = n('ShaderNodeCameraData').outputs['View Distance']; f = n.math('SUBTRACT', 1., n.math('EXPONENT', n.math('MULTIPLY', n.math('MULTIPLY', d, dn.outputs[0]), -1.))); f = n.math('MULTIPLY', n.math('MULTIPLY', f, .88), n('ShaderNodeLightPath').outputs['Is Camera Ray']); e = n('ShaderNodeEmission', {'Color': c.outputs[0], 'Strength': 1.}); mx = n('ShaderNodeMixShader', {0: f, 1: i.outputs[0], 2: e.outputs[0]}); g.links.new(mx.outputs[0], o.inputs[0])
    for k, m in M.items():
        if k in ('shopglass', 'roofglass'): continue
        t = m.node_tree; out = next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'); src = out.inputs[0].links[0].from_socket; h = t.nodes.new('ShaderNodeGroup'); h.node_tree = g; h.location = (1250, -200); t.links.new(src, h.inputs[0]); t.links.new(h.outputs[0], out.inputs[0])
        if k not in ('lamp', 'sign', 'glass'): m.cycles.emission_sampling = 'NONE'


def look(cam, target):
    from mathutils import Vector; cam.rotation_euler = (Vector(target) - cam.location).to_track_quat('-Z', 'Y').to_euler()


def write(path, ids, **k):
    for im in bpy.data.images:
        if im.filepath and im.library is None: im.filepath = bpy.path.abspath(im.filepath)
    bpy.data.libraries.write(path, ids, path_remap='RELATIVE', compress=True, **k); log(os.path.basename(path), round(os.path.getsize(path) / 2 ** 20, 1), 'MB')


def main(d, out, tex, ctx=True):
    """writes OUT/bristol_city_centre.blend (cameras, sun, sky, controls) linking OUT/parts/*.blend"""
    out = os.path.abspath(out); parts = out + '/parts'; os.makedirs(parts, exist_ok=True); L = lambda f: pickle.load(open(f'{d}/{f}.pkl', 'rb'))
    # ---- kit: materials, facade parts and repeated props, shared by every other file
    bpy.ops.wm.read_factory_settings(use_empty=True); scene_props(bpy.context.scene); M, ctl = materials(os.path.abspath(tex)); haze(M); U = L('units'); lib = bpy.data.collections.new('Facade units (instanced)')
    for i, (k, m) in enumerate(U['win'].items()): lib.objects.link(bpy.data.objects.new(f'U{i:02d} {k}', mesh('unit ' + k, m, M)))
    gn = instancer(lib); P = {k: mesh('prop ' + k, m, M) for k, m in U['props'].items()}; kit = parts + '/kit.blend'; write(kit, set(M.values()) | set(P.values()) | {gn, lib}, fake_user=True); mk, pk_ = list(M), list(P)
    bpy.ops.wm.read_factory_settings(use_empty=True); COL.clear(); sc = bpy.context.scene; scene_props(sc)
    with bpy.data.libraries.load(kit, link=True) as (a, b): b.materials = list(mk); b.meshes = ['prop ' + k for k in pk_]; b.node_groups = ['Place facade units']
    M = dict(zip(mk, b.materials)); P = dict(zip(pk_, b.meshes)); gn = b.node_groups[0]; assert all(M.values()) and all(P.values()) and gn
    NM = dict(southville='Southville', queensq='Queen Square', broadmead='Broadmead', cabotcircus='Cabot Circus', harbourside="Harbourside (Canon's Marsh)", spike='Spike Island', wapping='Wapping Wharf', templequay='Temple Quay', redcliffe='Redcliffe', cliftonwood='Cliftonwood and Hotwells', parkst='Park Street and College Green', kingsdown='Kingsdown and University', stpauls='St Pauls', oldcity='Old City', centre='The Centre', landmark='Landmarks'); BL = L('buildings') + L('landmarks')
    SG = [(*s, NM[b['zone']]) for b in BL for s in b['signs']]; signs(SG, M); log('signs', len(SG))   # first: text evaluation is slow once the scene is full
    for b in BL:
        w = 'Landmarks' if b['zone'] == 'landmark' else 'Buildings/' + NM[b['zone']]; me = mesh(b['name'], b['mesh'], M)
        if me is None: continue
        o = obj(b['name'], me, w, (*b['origin'], 0)); o['style'] = b['style']
        if len(b['win']): points(b['name'] + ' · units', b['win'], gn, o, w)
    log('buildings', len(bpy.data.objects)); g = L('ground')
    for k, m in g['meshes'].items():
        me = mesh(k, m, M)
        if me: obj(k, me, 'Bridges' if k.startswith('Bridge') else 'Ground')
    rng = np.random.default_rng(5); W = {'bench': 'Street furniture/Benches', 'bin': 'Street furniture/Bins', 'bollard': 'Street furniture/Bollards', 'lamp': 'Street furniture/Lamp columns', 'signal': 'Street furniture/Traffic signals', 'shelter': 'Street furniture/Bus shelters', 'bikes': 'Street furniture/Cycle stands', 'postbox': 'Street furniture/Post boxes', 'infoboard': 'Street furniture/Information boards'}
    for k, I in g['inst'].items():
        w = W.get(k) or ('Trees' if k[:4] == 'tree' or k == 'shrub' else 'Boats')
        if k in ('car0', 'car1', 'car2', 'van', 'bus', 'taxi'): continue     # streets are left clear of vehicles
        for i, (x, y, z, r, s_) in enumerate(I):
            o = obj(k, P[k], w, (x, y, z), r, s_)
            if w == 'Boats': o.color = (*BOATC[int(rng.integers(0, 6))], 1)
    # street lighting: one shared light, power follows the scene's Night value
    ld = bpy.data.lights.new('Street lamp light', 'SPOT'); ld.color = (1, .76, .50); ld.spot_size = math.radians(158); ld.spot_blend = .8; ld.shadow_soft_size = .18; dr = ld.driver_add('energy').driver; dr.type = 'SCRIPTED'; dr.expression = 'max(n - .3, 0) * 2200'; v = dr.variables.new(); v.name = 'n'; v.type = 'CONTEXT_PROP'; v.targets[0].context_property = 'ACTIVE_SCENE'; v.targets[0].data_path = '["Night"]'
    for x, y, z, r, s_ in g['inst'].get('lamp', []):
        o = bpy.data.objects.new('Street lamp light', ld); o.location = (x + 1.4 * s_ * math.cos(r), y + 1.4 * s_ * math.sin(r), z + 7.96 * s_); coll('Street furniture/Lamp lights').objects.link(o)
    log('ground + props', len(bpy.data.objects))
    if ctx:
        c = L('context')
        for k, m in c['meshes'].items(): me = mesh(k, m, M); obj(k, me, 'Context (surrounding city)')
        for x, y, z, r, s_ in c['trees']: obj('context tree', P['tree2' if s_ < .8 else 'tree1'], 'Context (surrounding city)', (x, y, z), r, s_)
    # ---- one library per district / theme
    files = {}; tops = {c.name: c for c in sc.collection.children}
    for n, c in tops.items():
        for q in (list(c.children) if n == 'Buildings' else [c]): f = f"{parts}/{q.name.lower().split(' (')[0].replace(' ', '_')}.blend"; write(f, {q}); files[f] = (q.name, n == 'Buildings')
    # ---- main file
    bpy.ops.wm.read_factory_settings(use_empty=True); COL.clear(); sc = bpy.context.scene; sc.name = 'Bristol City Centre'; sc.unit_settings.system = 'METRIC'; scene_props(sc); out = out + '/bristol_city_centre.blend'; bpy.ops.wm.save_as_mainfile(filepath=out)
    for f, (n, dist) in files.items():
        with bpy.data.libraries.load(f, link=True, relative=True) as (a, b): b.collections = [n]
        (coll('Buildings') if dist else sc.collection).children.link(b.collections[0])
    # lighting
    w = bpy.data.worlds.new('Bristol sky'); sc.world = w; w.use_nodes = True; n = w.node_tree; n.nodes.clear(); sky = n.nodes.new('ShaderNodeTexSky'); types = [e.identifier for e in sky.bl_rna.properties['sky_type'].enum_items]; sky.sky_type = next(t for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING', 'HOSEK_WILKIE') if t in types); sky.name = 'Sky'
    if hasattr(sky, 'sun_disc'): sky.sun_disc = False
    bg = n.nodes.new('ShaderNodeBackground'); bg.name = 'Sky strength'; bg.inputs[1].default_value = .16; oo = n.nodes.new('ShaderNodeOutputWorld')
    tc, mp = n.nodes.new('ShaderNodeTexCoord'), n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); ns = n.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 2.1; ns.inputs['Detail'].default_value = 9; ns.inputs['Roughness'].default_value = .58; ns.name = 'Clouds'; ra = n.nodes.new('ShaderNodeValToRGB'); ra.name = 'Cloud cover'; ra.color_ramp.elements[0].position = .50; ra.color_ramp.elements[1].position = .72; mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'Cloud mix'; i = [k for k in mx.inputs if k.enabled]; hsv = n.nodes.new('ShaderNodeHueSaturation'); hsv.inputs['Saturation'].default_value = .12; hsv.inputs['Value'].default_value = 1.7; l = n.links; l.new(tc.outputs['Generated'], mp.inputs[0]); l.new(mp.outputs[0], ns.inputs['Vector']); l.new(ns.outputs[0], ra.inputs[0]); l.new(ra.outputs[0], i[0]); l.new(sky.outputs[0], i[1]); l.new(sky.outputs[0], hsv.inputs['Color']); l.new(hsv.outputs[0], i[2]); l.new([k for k in mx.outputs if k.enabled][0], bg.inputs[0]); l.new(bg.outputs[0], oo.inputs[0])
    sl = bpy.data.lights.new('Sun', 'SUN'); so = bpy.data.objects.new('Sun', sl); coll('Lighting').objects.link(so)
    # cameras
    from presets import CAMS, FLY, set_time
    set_time(sc, 'afternoon')
    for k, (p, t, lens) in CAMS.items():
        c = bpy.data.cameras.new(k); c.lens = lens; c.clip_start = .1; c.clip_end = 80000; o = bpy.data.objects.new(k, c); o.location = p; coll('Cameras').objects.link(o); look(o, t)
    for k, keys in FLY.items():
        c = bpy.data.cameras.new(k); c.lens = keys['lens']; c.clip_end = 80000; o = bpy.data.objects.new(k, c); coll('Cameras').objects.link(o); e = bpy.data.objects.new(k + ' target', None); coll('Cameras').objects.link(e); tr = o.constraints.new('TRACK_TO'); tr.target = e; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
        for f, p, t in keys['keys']: o.location = p; o.keyframe_insert('location', frame=f); e.location = t; e.keyframe_insert('location', frame=f)
    sc.camera = bpy.data.objects[next(iter(CAMS))]; sc.frame_start, sc.frame_end = 1, 720; sc.render.fps = 24
    import addon_utils; addon_utils.enable('cycles'); r = sc.render;  r.use_compositing = False; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1920, 1080; r.use_persistent_data = True; cy = sc.cycles; cy.samples = 192; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 8; cy.transparent_max_bounces = 12; cy.caustics_reflective = cy.caustics_refractive = False; cy.sample_clamp_indirect = 6; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    log('saving'); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out), compress=True); log('saved', os.path.getsize(out) // 2 ** 20, 'MB', len(bpy.data.objects), 'objects')


if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3], '--no-context' not in sys.argv)
