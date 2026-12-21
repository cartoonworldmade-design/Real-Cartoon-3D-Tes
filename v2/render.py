import bpy, math, random, os, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
random.seed(42)
def mat(name,c):
    m=bpy.data.materials.new(name); m.diffuse_color=(*c,1); return m
def mesh(name,loc,scale,m,kind='sphere'):
    if kind=='cone': bpy.ops.mesh.primitive_cone_add(vertices=12,location=loc)
    else: bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
grass=mat('Moss',(0.16,0.29,0.07)); bark=mat('Bark',(0.18,0.09,0.04))
leaves=[mat('Canopy'+str(i),c) for i,c in enumerate([(0.08,0.24,0.09),(0.16,0.36,0.08),(0.32,0.43,0.12)])]
mesh('Forest floor',(0,0,-0.5),(35,35,0.5),grass)
for i in range(65):
    x=random.uniform(-16,16); y=random.uniform(-2,20)
    if abs(x)<3 and y<6: continue
    h=random.uniform(3,7)
    mesh('Trunk',(x,y,h/2),(0.24,0.24,h/2),bark,'cone')
    for j in range(3):
        mesh('Canopy',(x+random.uniform(-0.8,0.8),y,h+j*.6),(1.5,1.4,1.2),random.choice(leaves))
bpy.ops.import_scene.gltf(filepath=os.path.abspath('v2/Fox.glb'))
objs=list(bpy.context.selected_objects)
roots=[o for o in objs if o.parent is None]
points=[o.matrix_world@Vector(v) for o in objs if o.type=='MESH' for v in o.bound_box]
if not points: raise RuntimeError('No imported mesh')
lo=Vector(tuple(min(p[i] for p in points) for i in range(3)))
hi=Vector(tuple(max(p[i] for p in points) for i in range(3)))
factor=1.6/max(hi-lo)
bpy.ops.object.empty_add(location=(0,0,0)); pivot=bpy.context.object
for o in roots: o.parent=pivot
pivot.scale=(factor,)*3
pivot.location=(-(lo.x+hi.x)*factor/2,-(lo.y+hi.y)*factor/2,-lo.z*factor)
for o in objs:
    if o.animation_data:
        tracks=o.animation_data.nla_tracks
        if len(tracks):
            chosen=next((t for t in tracks if 'walk' in t.name.lower()),tracks[0])
            for t in tracks: t.mute=t!=chosen
            for strip in chosen.strips: strip.repeat=10
def aim(o,p): o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(4,-7,2.4)); cam=bpy.context.object; s.camera=cam; cam.data.lens=48
aim(cam,(0,0,0.7)); cam.keyframe_insert('location',frame=1); cam.keyframe_insert('rotation_euler',frame=1)
cam.location=(3,-6,2); aim(cam,(0,0,0.7)); cam.keyframe_insert('location',frame=90); cam.keyframe_insert('rotation_euler',frame=90)
def light(loc,power,color,size):
    bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.color=color; o.data.shape='DISK'; o.data.size=size; aim(o,(0,0,0))
light((-3,-4,7),1800,(1,.78,.48),5)
light((4,3,5),2200,(.65,.8,1),4)
s.world=bpy.data.worlds.new('Forest sky'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.45,.65,1)
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=16; s.cycles.use_denoising=False
s.render.resolution_x=960; s.render.resolution_y=540; s.render.resolution_percentage=100; s.render.fps=30
s.frame_start=1; s.frame_end=90
os.makedirs('v2/output',exist_ok=True)
s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.abspath('v2/output/frame_')
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('v2/output/scene.blend'))
bpy.ops.render.render(animation=True)
