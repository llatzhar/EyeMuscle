"""Build an eight-second stereo music box scene from the original rig (Blender 5)."""
import bpy
import os
import random
from pathlib import Path
from math import pi, sin, cos, tau
from mathutils import Vector

root = Path(__file__).resolve().parent
exec((root / 'render.py').read_text(encoding='utf-8'))
scene.cycles.samples = 12
scene.cycles.max_bounces = 4
scene.frame_end = 192
scene.objects['Studio floor'].hide_render = True
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
anim = arm.animation_data
action = anim.action
anim.action = None
strip = anim.nla_tracks.new().strips.new('Two turns', 1, action)
strip.repeat = 2
scene.world.node_tree.nodes['Background'].inputs[0].default_value = (.12,.18,.38,1)
scene.objects['Wrap rim'].data.color = (.38,.72,1)
scene.objects['Wrap rim'].data.energy = 860
scene.objects['Rear soft fill'].data.color = (1,.42,.22)
scene.objects['Rear soft fill'].data.energy = 360
camera.lens = 72
camera.stereo.interocular_distance = .30

def paint(name, color, glow=0, metal=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = mat.node_tree.nodes['Principled BSDF'].inputs
    p['Base Color'].default_value = (*color,1)
    p['Metallic'].default_value = metal
    p['Roughness'].default_value = .38
    p['Emission Color'].default_value = (*color,1)
    p['Emission Strength'].default_value = glow
    return mat

gold = paint('Brass', (.92,.46,.10), .10,.7)
honey = paint('Lantern', (1,.52,.075), .85,.23)
ivory = paint('Starlight', (1,.75,.34), 3)
teal = paint('Enamel', (.02,.27,.32), .05,.24)
blue = paint('Lapis', (.015,.055,.14), .08,.18)
ink = paint('Ink', (.035,.012,.009))
pink = paint('Rose', (1,.12,.08),.2)
sky = paint('Twilight', (.006,.019,.078), .35)
mist = paint('Distant cloud', (.10,.20,.43), .16)
foam = paint('Near cloud', (.22,.43,.60), .12)

def finish(mat, bevel=0):
    o = bpy.context.object
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new('Round edges','BEVEL')
        b.width = bevel
        b.segments = 4
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o

def ball(pos, size, mat, parent=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, location=pos)
    o = finish(mat)
    o.scale = size
    o.parent = parent
    for f in o.data.polygons:
        f.use_smooth = True
    return o

def disk(radius,z,depth,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=radius,depth=depth,location=(0,0,z))
    return finish(mat,min(.035,depth*.32))

def shape(name, coords, depth, mat, bevel):
    mesh = bpy.data.meshes.new(name)
    n = len(coords)
    verts = [(x,y,z) for y in (-depth,depth) for x,z in coords]
    faces = [list(range(n)),list(reversed(range(n,2*n)))]
    faces += [(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]
    mesh.from_pydata(verts,[],faces)
    o = bpy.data.objects.new(name,mesh)
    scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    return finish(mat,bevel)

def star(n,r,mat):
    coords = []
    for i in range(n*2):
        a = pi/2+i*pi/n
        d = r*(.54 if i%2 else 1)
        coords.append((cos(a)*d,sin(a)*d))
    return shape('Star',coords,r*.24,mat,r*.135)

# Layered lacquer turntable.
disk(1.62,-.23,.32,blue)
disk(1.64,-.26,.05,gold)
disk(1.65,-.10,.075,gold)
disk(1.59,-.04,.08,teal)
for r in (1.31,1.49):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.012,major_segments=96,minor_segments=8)
    finish(gold)
for i in range(32):
    a = tau*i/32
    ball((1.405*sin(a),1.405*cos(a),.002),(.024,.024,.009),ivory)
    ball((1.62*sin(a),1.62*cos(a),-.18),(.025,.025,.025),honey)

# Night sky and staggered banks of toy clouds.
bpy.ops.mesh.primitive_plane_add(size=24,location=(0,4.6,1),rotation=(pi/2,0,0))
sky.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
finish(sky)
rng = random.Random(64)
for i in range(105):
    x,y,z = rng.uniform(-4.3,4.3),rng.uniform(2.5,4.1),rng.uniform(-.6,4.4)
    r = rng.uniform(.009,.026)
    if i%6 == 0:
        o = star(4,r*4,ivory)
        o.location = x,y,z
        o.scale.x = .65
    else:
        ball((x,y,z),(r,r,r),ivory)
for j,mat in enumerate((mist,foam)):
    y = 2.4-j*1.25
    for i in range(19):
        x = (i-9)*.42
        r = rng.uniform(.42,.74)
        ball((x,y+rng.uniform(-.16,.16),-.35-j*.54+.18*cos(x*3)),(r,.42,r),mat)
# Crescent cut from two circular arcs meeting at the tips.
arc = [(cos(a),sin(a)) for a in [pi/3 + 4*pi*i/96 for i in range(33)]]
arc += [(.5-.866*sin(i*pi/32),-.866*cos(i*pi/32)) for i in range(1,32)]
moon = shape('Moon',arc,.11,ivory,.04)
moon.location = (-1.65,2.2,2.71)
moon.scale = (.36,)*3
moon.rotation_euler.y = -.38
for x,y,z,r in [(1.63,1.6,2.84,.21),(2.13,2.1,2.36,.14),(-2.14,2.2,1.91,.11)]:
    o = star(5,r,honey)
    o.location = x,y,z
    bpy.ops.mesh.primitive_cylinder_add(radius=.006,depth=3,location=(x,y,z+1.5))
    finish(gold)

friends = []
for side in (-1,1):
    o = star(5,.205,honey)
    friends.append(o)
    for k in (-1,1):
        ball((k*.055,-.061,.008),(.013,.016,.025),ink,o)
        ball((k*.074,-.061,-.023),(.019,.014,.011),pink,o)

cam = scene.camera
for frame in range(1,194):
    t = tau*(frame-1)/192
    az = .10+.29*sin(t)
    dist = 8.55+.55*cos(t)
    target = Vector((0,0,1.22))
    cam.location = target + Vector((dist*sin(az),-dist*cos(az),1.68+.45*sin(t)))
    cam.rotation_euler = (target-cam.location).to_track_quat('-Z','Y').to_euler()
    camera.stereo.convergence_distance = (target-cam.location).length-.25
    camera.stereo.keyframe_insert('convergence_distance',frame=frame)
    cam.keyframe_insert('location',frame=frame)
    cam.keyframe_insert('rotation_euler',frame=frame)
    for side,o in zip((-1,1),friends):
        a = t + side*pi/2
        depth = -.42+1.0*sin(a)
        x = side*(1.23+.125*sin(a))
        o.location = (x*cos(az)-depth*sin(az), x*sin(az)+depth*cos(az),1.22+.45*cos(a)+.085*sin(8*t))
        o.rotation_euler = (0,.26*sin(4*t+side),az+.35*cos(a))
        o.keyframe_insert('location',frame=frame)
        o.keyframe_insert('rotation_euler',frame=frame)
scene.frame_set(1)

render.filepath = '//frames/night-####'
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'night.blend'), copy=True, compress=True)
render.filepath = str(Path(os.environ.get('STEREO_OUTPUT', root)) / 'night' / 'frame-####')

