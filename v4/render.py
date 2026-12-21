import bpy, math, random, os
from mathutils import Vector
from math import sin, cos, pi
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
random.seed(73)
def material(name,c,rough=.5,noise=0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    n=m.node_tree.nodes; p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough
    if noise:
        t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=noise
        b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.22; b.inputs['Distance'].default_value=.045
        m.node_tree.links.new(t.outputs['Fac'],b.inputs['Height']); m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal'])
    return m
gold=material('Golden plumage',(.78,.34,.035),.65,90)
cream=material('Soft cream',(.95,.76,.37),.7,100)
brown=material('Wing feathers',(.43,.14,.025),.65,80)
orange=material('Beak and feet',(.85,.25,.035),.38)
white=material('Eye white',(.96,.94,.82),.22)
iris=material('Amber iris',(.17,.065,.018),.23)
black=material('Pupil',(.008,.005,.003),.13)
soil=material('Mossy earth',(.12,.22,.055),.95,18)
bark=material('Tree bark',(.16,.075,.028),.95,9)
greens=[material('Foliage '+str(i),c,.8,22) for i,c in enumerate([(.06,.19,.035),(.12,.32,.055),(.24,.42,.07)])]
def ball(name,loc,scale,mat,parent=None,segments=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=16,location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    if parent:o.parent=parent
    return o
def empty(name,loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None); s.collection.objects.link(o); o.location=loc
    if parent:o.parent=parent
    return o
def branch(a,b,r1,r2,mat):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=16,radius1=r1,radius2=r2,depth=d.length,location=(a+b)/2)
    o=bpy.context.object; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o
bird=empty('Bird root')
body=ball('Body',(0,0,.75),(.48,.40,.56),gold,bird)
ball('Breast',(0,-.28,.75),(.36,.19,.42),cream,bird)
head=empty('Head',(0,-.07,1.28),bird)
ball('Head shape',(0,0,0),(.43,.40,.40),gold,head)
for side in [-1,1]:
    x=side*.23
    ball('Eye white',(x,-.32,.06),(.145,.085,.17),white,head)
    ball('Iris',(x,-.391,.065),(.096,.038,.115),iris,head)
    ball('Pupil',(x,-.421,.065),(.057,.021,.078),black,head)
    ball('Catchlight',(x-.025,-.44,.10),(.022,.012,.025),white,head)
    ball('Cheek',(side*.28,-.30,-.12),(.11,.055,.065),cream,head)
ball('Upper beak',(0,-.405,-.095),(.14,.20,.085),orange,head)
jaw=ball('Lower beak',(0,-.405,-.16),(.12,.15,.045),orange,head)
for i in range(3):
    o=ball('Crest',(0,.06+i*.08,.34+i*.025),(.075,.15,.15),gold,head); o.rotation_euler.x=-.5
wings=[]
for side in [-1,1]:
    w=empty('Wing',(side*.38,0,.85),bird); wings.append(w)
    o=ball('Wing base',(side*.08,.02,-.08),(.17,.31,.35),brown,w); o.rotation_euler.x=.3
    for i in range(5):
        o=ball('Flight feather',(side*.13,.12+i*.045,-.15-i*.035),(.075,.17,.22),gold,w); o.rotation_euler.x=.5
    ball('Foot',(side*.18,-.06,.12),(.10,.12,.13),orange,bird)
    for j in range(3):ball('Toe',(side*.18+(j-1)*.06,-.15,.055),(.035,.13,.045),orange,bird)
tail=empty('Tail',(0,.34,.65),bird)
for i in range(3):
    o=ball('Tail feather',((i-1)*.10,.22,.07),(.09,.34,.075),brown,tail); o.rotation_euler.x=.35
# Fine layered plumage, using one combined mesh for efficient rendering.
def plumage(parent,center,radii,count,mat,front=False):
    vs=[]; fs=[]
    for i in range(count):
        z=random.uniform(-.94,.94); a=random.uniform(0,2*pi)
        q=Vector((cos(a)*math.sqrt(1-z*z),sin(a)*math.sqrt(1-z*z),z))
        if front and q.y<-.45:continue
        p=Vector(center)+Vector(tuple(q[j]*radii[j] for j in range(3)))
        u=q.cross(Vector((0,0,1))).normalized()
        v=q.cross(u).normalized()
        l=random.uniform(.045,.095); w=l*.26
        k=len(vs)
        vs.extend([p-v*l*.4,p-u*w,p+v*l,p+u*w,p+q*l*.19])
        fs.extend([(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)])
    mesh=bpy.data.meshes.new('Layered feather mesh'); mesh.from_pydata(vs,[],fs); mesh.update()
    o=bpy.data.objects.new('Layered plumage',mesh); s.collection.objects.link(o); o.parent=parent; o.data.materials.append(mat)
plumage(bird,(0,0,.75),(.48,.40,.56),1700,gold)
plumage(head,(0,0,0),(.43,.40,.40),1200,gold,True)
# sculpted terrain
verts=[]; faces=[]; N=65
for j in range(N):
    for i in range(N):
        x=(i-32)*.45; y=(j-32)*.45
        z=.10*sin(x*.8)*sin(y*.7)+.06*cos(x*1.7+y)
        z*=min(1,(x*x+y*y)/5)
        verts.append((x,y,z))
for j in range(N-1):
    for i in range(N-1):
        k=j*N+i; faces.append((k,k+1,k+N+1,k+N))
me=bpy.data.meshes.new('Terrain'); me.from_pydata(verts,[],faces); me.update()
o=bpy.data.objects.new('Terrain',me); s.collection.objects.link(o); o.data.materials.append(soil)
for p in me.polygons:p.use_smooth=True
# Ground color variation
nodes=soil.node_tree.nodes; links=soil.node_tree.links
tex=nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value=3.5
ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.22; ramp.color_ramp.elements[0].color=(.045,.028,.012,1); ramp.color_ramp.elements[1].position=.78; ramp.color_ramp.elements[1].color=(.19,.32,.065,1)
links.new(tex.outputs['Fac'],ramp.inputs[0]); links.new(ramp.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
for i in range(28):
    x=random.uniform(-12,12); y=random.uniform(2.5,14); h=random.uniform(3.5,7)
    branch((x,y,0),(x+.25,y,h),.28,.12,bark)
    for j in range(4):
        a=random.uniform(0,2*pi); end=(x+cos(a)*1.6,y+sin(a)*1.6,h-.5+random.random())
        branch((x,y,h*.65),end,.12,.035,bark)
        ball('Tree crown',end,(1.35,1.25,.85),random.choice(greens),segments=16)
# Dense fern fronds and grass blades, batched into a single mesh
vs=[]; fs=[]
for i in range(2600):
    x=random.uniform(-8,8); y=random.uniform(-4,11)
    if x*x+y*y<.8:continue
    h=random.uniform(.09,.42); a=random.uniform(0,2*pi); w=random.uniform(.012,.034)
    z=(.10*sin(x*.8)*sin(y*.7)+.06*cos(x*1.7+y))*min(1,(x*x+y*y)/5)
    k=len(vs); dx=cos(a); dy=sin(a)
    vs.extend([(x-dy*w,y+dx*w,z),(x+dy*w,y-dx*w,z),(x+dx*h*.25-dy*w*.65,y+dy*h*.25+dx*w*.65,z+h*.6),(x+dx*h*.25+dy*w*.65,y+dy*h*.25-dx*w*.65,z+h*.6),(x+dx*h*.65,y+dy*h*.65,z+h)])
    fs.extend([(k,k+1,k+3,k+2),(k+2,k+3,k+4)])
mesh=bpy.data.meshes.new('Grass blades'); mesh.from_pydata(vs,[],fs); mesh.update()
o=bpy.data.objects.new('Forest grass',mesh); s.collection.objects.link(o); o.data.materials.append(greens[1])
stone=material('Weathered stone',(.22,.20,.16),.9,14)
for i in range(45):
    x=random.uniform(-6,6); y=random.uniform(-2,8)
    if x*x+y*y<1:continue
    r=random.uniform(.08,.32)
    o=ball('Weathered pebble',(x,y,.04),(r,r*.7,r*.45),stone,segments=12); o.rotation_euler.z=random.uniform(0,pi)
for i in range(160):
    x=random.uniform(-7,7); y=random.uniform(-3,9)
    if x*x+y*y<1.1:continue
    h=random.uniform(.12,.5)
    o=ball('Forest undergrowth',(x,y,h*.45),(.07,.12,h),random.choice(greens),segments=12)
    o.rotation_euler.y=random.uniform(-.6,.6)
for f in range(1,91,3):
    t=(f-1)/30
    bird.location.z=.035*(1+sin(t*5)); bird.keyframe_insert('location',frame=f)
    head.rotation_euler=(.05*sin(t*3),.10*sin(t*2),.18*sin(t*2.4)); head.keyframe_insert('rotation_euler',frame=f)
    for side,w in zip([-1,1],wings):
        w.rotation_euler.y=side*(.08+.13*sin(t*6)); w.keyframe_insert('rotation_euler',frame=f)
    tail.rotation_euler.x=.1*sin(t*5); tail.keyframe_insert('rotation_euler',frame=f)
    body.scale.z=.56*(1+.025*sin(t*5)); body.keyframe_insert('scale',frame=f)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(2.7,-5,1.85)); cam=bpy.context.object; s.camera=cam; cam.data.lens=48
for f,loc in [(1,(2.7,-5,1.85)),(90,(1.6,-4.5,1.65))]:
    cam.location=loc; aim(cam,(0,0,.85)); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)
cam.data.dof.use_dof=True; cam.data.dof.focus_object=head; cam.data.dof.aperture_fstop=4
def light(loc,power,c,size):
    bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.data.energy=power; o.data.color=c; o.data.shape='DISK'; o.data.size=size; aim(o,(0,0,1))
light((-3,-4,6),1100,(1,.82,.57),4)
light((2,4,5),1800,(1,.72,.35),3)
light((4,-2,3),450,(.62,.8,1),4)
s.world=bpy.data.worlds.new('Sky'); s.world.use_nodes=True; s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.45,.6,1); s.world.node_tree.nodes['Background'].inputs[1].default_value=.35
s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=16; s.cycles.use_denoising=True
s.render.resolution_x=960; s.render.resolution_y=540; s.render.resolution_percentage=100; s.render.fps=30
s.frame_start=1; s.frame_end=90
os.makedirs('v4/output',exist_ok=True)
s.render.image_settings.file_format='PNG'; s.render.filepath=os.path.abspath('v4/output/frame_')
s.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('v4/output/scene.blend'))
s.render.use_persistent_data=True
if os.environ.get('PREVIEW_MODE','still') == 'still':
    s.render.filepath=os.path.abspath('v4/output/preview.png')
    bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
