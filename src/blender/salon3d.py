import bpy,math,sys,os
from mathutils import Vector
H=os.path.dirname(__file__);src=open(os.path.join(H,'parchis3d.py')).read().split('# 1)')[0]
sys.argv=[sys.argv[0],'--',sys.argv[-1]];exec(src)
s=reset();shadowcatcher(60);R=math.radians
def box(loc,dim,col,bev=.05,rough=.3,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot);o=bpy.context.object;o.scale=[x/2 for x in dim]
    bpy.ops.object.transform_apply(scale=True);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=5
    o.data.materials.append(mat('m'+col,col,rough));bpy.ops.object.shade_smooth();return o
def cyl(loc,r,h,col,rough=.3,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=loc,rotation=rot,vertices=64);o=bpy.context.object
    b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;b.limit_method='ANGLE'
    o.data.materials.append(mat('c'+col,col,rough));bpy.ops.object.shade_smooth();return o
def text(t,loc,size,col,depth=.04,rot=(0,0,0)):
    bpy.ops.object.text_add(location=loc,rotation=rot);o=bpy.context.object;o.data.body=t;o.data.size=size
    o.data.extrude=depth;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.materials.append(mat('t'+col,col,.4,.3));return o
# Farol: chips + card
cols=['#ff4f9a','#19c3d6','#f4f0ff','#ffd23f']
for k in range(7):cyl((-7.2+.03*math.sin(k*2),.3,.08+k*.17),.62,.15,cols[k%4],.25)
for k in range(4):cyl((-5.9,-.6,.08+k*.17),.62,.15,cols[(k+2)%4],.25)
c=box((-6.2,1.2,1.15),(1.5,2.1,.04),'#ffffff',.03,.3,(R(72),0,R(14)))
m=bpy.data.materials.new('card');m.use_nodes=True;nt=m.node_tree;tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.join(sys.argv[-1],'card.png'))
tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');mp.vector_type='POINT'
mp.inputs['Scale'].default_value=(1,1,1);mp.inputs['Location'].default_value=(0,0,0)
nt.links.new(tc.outputs['Generated'],mp.inputs['Vector']);nt.links.new(mp.outputs[0],tex.inputs[0])
nt.links.new(tex.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.35
c.data.materials[0]=m
# Críptico: tiles
for i,(ch,col) in enumerate([('C','#fff6e0'),('R','#fff6e0'),('I','#ffd23f')]):
    x=-3.4+i*1.15;box((x,-.2+i*.15,.45),(1,1,.9),col,.12,.35,(0,0,R(-6+i*5)))
    text(ch,(x,-.2+i*.15,.91),.75,'#22123d',.03,(0,0,R(-6+i*5)))
# Trámite: stamp + paper
box((0.6,.6,.02),(2.2,1.6,.03),'#f3ead2',.01,.6,(0,0,R(-8)))
text('CRUZA',(0.55,.25,.05),.42,'#d2232a',.005,(0,0,R(-8)))
box((1.2,1.2,.28),(1,.7,.36),'#d2232a',.06,.5,(0,0,R(12)))
box((1.2,1.2,.55),(1.08,.78,.18),'#7a4a2a',.05,.45,(0,0,R(12)))
cyl((1.2,1.2,1.05),.16,.8,'#8a5530',.35)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.38,location=(1.2,1.2,1.6));o=bpy.context.object;o.scale=(1,1,.8)
o.data.materials.append(mat('knob','#8a5530',.35));bpy.ops.object.shade_smooth()
# Parchísimo: pieces + die
for (x,y,k) in [(3.9,.9,0),(5.3,1.0,1),(4.5,-.5,2),(5.9,-.4,3),(6.8,.9,4)]:piece(COLS[k],(x,y,0),.62)
die((6.9,-1.5,.5),(R(20),R(-10),R(30)),size=1.0)
lights(s,(0,0,0));cam(s,(0,-14,9),(-.1,.1,.4),lens=36)
s.cycles.samples=96;render(s,os.path.join(sys.argv[-1],'salon.png'),1400,560)
