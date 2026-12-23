"""Shared Blender helpers: build the interior as mesh objects, cameras, render settings."""
import math
import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

ROOT = 'G:/BF2142WalkerCockpit'
os.chdir(ROOT)
sys.path.insert(0, ROOT + '/tools')
import model  # noqa: E402

MATS = ['armor', 'art', 'black', 'cable', 'dark', 'floor', 'lamp', 'leather', 'mesh', 'paint',
        'paintd', 'rubber', 'steel']


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def build():
    for n in MATS:
        bpy.data.materials.get(n) or bpy.data.materials.new(n)
    objs = {}
    for part in (0,):
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.new('art')
        for p, mat, vs, uv, smooth in model.polys:
            if p != part:
                continue
            f = bm.faces.new([bm.verts.new(Vector(v)) for v in vs])
            f.material_index = MATS.index(mat)
            f.smooth = True
            if uv:
                for l, t in zip(f.loops, uv):
                    l[uvl].uv = t
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
        bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
        bm.normal_update()
        for e in bm.edges:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(3) < math.radians(38) and \
                e.link_faces[0].material_index == e.link_faces[1].material_index
        me = bpy.data.meshes.new('part%d' % part)
        bm.to_mesh(me); bm.free()
        for n in MATS:
            me.materials.append(bpy.data.materials[n])
        o = bpy.data.objects.new('part%d' % part, me)
        bpy.context.scene.collection.objects.link(o)
        objs[part] = o
    return objs


def camera(name, loc, target=None, yaw=0, pitch=0, fov=80):
    c = bpy.data.cameras.new(name); c.angle = math.radians(fov); c.clip_start = .02
    o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    else:
        o.rotation_euler = (math.radians(90 + pitch), 0, math.radians(-yaw))
    return o


def nodes(mat):
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    return nt


E = (0, 0, 1.25)
VIEWS = {   # name: loc, yaw (clockwise from forward), pitch, fov
    'fwd': (E, 0, -6, 95), 'down': (E, 0, -42, 95), 'left': (E, -70, -14, 95), 'right': (E, 70, -14, 95),
    'back': ((0, .30, 1.30), 180, -8, 100), 'backl': (E, -140, -10, 95), 'up': (E, 0, 48, 95), 'third': ((.45, -.62, 1.52), -32, -20, 100),
    'over': ((-.45, -.62, 1.50), 34, -20, 100), 'hatch': ((.45, .55, 1.45), 200, -12, 85),
}
