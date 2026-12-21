import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def ball(name,loc,scale,color):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc)
    o=bpy.context.object
    o.name=name
    o.scale=scale
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    o.data.materials.append(m)
    for p in o.data.polygons:p.use_smooth=True
    return o
ball('Ground',(0,0,-.35),(12,12,.35),(.25,.55,.12))
for x,y in [(-3,2),(3,3),(0,5),(-5,4)]:
    ball('Trunk',(x,y,1),(.25,.25,1.4),(.35,.17,.07))
    ball('Canopy',(x,y,2.7),(1.3,1.2,1),(.12,.45,.1))
body=ball('Character',(0,0,1),(.42,.28,.55),(.1,.35,.8))
head=ball('Head',(0,0,1.85),(.35,.32,.38),(.8,.48,.25))
legs=[ball('Leg',(x,0,.4),(.14,.14,.4),(.1,.15,.3)) for x in [-.2,.2]]
eyes=[ball('Eye',(x,-.29,1.9),(.06,.035,.08),(.02,.02,.02)) for x in [-.12,.12]]
parts=[body,head,*legs,*eyes]
orig=[o.location.copy() for o in parts]
for f in range(1,151,3):
    t=(f-1)/149
    for o,p in zip(parts,orig):
        o.location=p+Vector((-2+4*t,0,.04*math.sin(t*math.tau*8)))
        o.keyframe_insert(data_path='location',frame=f)
    for i,o in enumerate(legs):
        o.rotation_euler.x=.5*math.sin(t*math.tau*4+i*math.pi)
        o.keyframe_insert(data_path='rotation_euler',frame=f)
bpy.ops.object.camera_add(location=(5,-10,4))
cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler()
s=bpy.context.scene
s.camera=cam
bpy.ops.object.light_add(type='AREA',location=(0,-4,7))
bpy.context.object.data.energy=1200
bpy.context.object.data.shape='DISK'
bpy.context.object.data.size=6
s.world.color=(.3,.3,.3)
s.render.engine='CYCLES'
s.cycles.device='CPU'
s.cycles.samples=4
s.cycles.use_denoising=False
s.render.resolution_x=854
s.render.resolution_y=480
s.render.resolution_percentage=100
s.render.fps=30
s.frame_start=1
s.frame_end=150
s.render.image_settings.file_format='PNG'
s.render.filepath='//frames/frame_'
bpy.ops.render.render(animation=True)
