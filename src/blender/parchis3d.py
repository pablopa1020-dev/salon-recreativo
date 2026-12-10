import bpy,bmesh,math,sys,os
from mathutils import Vector
OUT=sys.argv[sys.argv.index('--')+1]
COLS=['#ff3d68','#2e86ff','#ffc61a','#1fd17a','#a855f7','#ff8a1f']
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4 for x in c]+[1]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=96;s.cycles.use_denoising=True
    s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.view_settings.look='None'
    w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True
    bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(1,.92,1,1);bg.inputs[1].default_value=.22
    return s
def mat(name,col,rough=.22,coat=1.0,emis=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=lin(col) if isinstance(col,str) else col
    b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.05
    return m
def piece(col,loc=(0,0,0),scale=1.0):
    # lathe profile (r,z)
    prof=[(0,.62),(.55,.62),(.66,.66),(.78,.72),(.86,.68),(.92,.56),(.96,.3),(.97,.08),(.93,0),(0,0)]
    bm=bmesh.new();vs=[bm.verts.new((r,0,z)) for r,z in prof]
    for a,b in zip(vs,vs[1:]):bm.edges.new((a,b))
    bmesh.ops.spin(bm,geom=bm.verts[:]+bm.edges[:],axis=(0,0,1),cent=(0,0,0),steps=64,angle=math.tau)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4)
    me=bpy.data.meshes.new('pc');bm.to_mesh(me);o=bpy.data.objects.new('pc',me);bpy.context.collection.objects.link(o)
    for p in me.polygons:p.use_smooth=True
    o.modifiers.new('ws','WEIGHTED_NORMAL') if False else None
    o.data.materials.append(mat('p'+col,col));o.location=loc;o.scale=(scale,)*3
    return o
def lights(s,target=(0,0,0)):
    def L(loc,e,size,col=(1,1,1)):
        bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=e;l.data.size=size;l.data.color=col
        d=Vector(target)-l.location;l.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    L((-3,-4,6),650,4);L((5,-1,3),200,3,(1,.8,.95));L((0,5,4),160,4,(.8,.9,1))
def cam(s,loc,target,ortho=None,lens=50):
    bpy.ops.object.camera_add(location=loc);c=bpy.context.object;s.camera=c
    d=Vector(target)-c.location;c.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    if ortho:c.data.type='ORTHO';c.data.ortho_scale=ortho
    else:c.data.lens=lens
def shadowcatcher(size=20):
    bpy.ops.mesh.primitive_plane_add(size=size);p=bpy.context.object;p.is_shadow_catcher=True;return p
def die(loc,rot,size=1.2,col='#ffffff',pip='#22123d'):
    bpy.ops.mesh.primitive_cube_add(size=size,location=loc);c=bpy.context.object
    b=c.modifiers.new('b','BEVEL');b.width=size*.16;b.segments=8
    c.data.materials.append(mat('dice',col,.18));bpy.ops.object.shade_smooth()
    pm=mat('pip',pip,.3,.5);h=size/2;q=size*.26
    faces={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
    axes={1:((0,0,1),0,1),6:((0,0,-1),0,1),2:((0,-1,0),0,2),5:((0,1,0),0,2),3:((1,0,0),1,2),4:((-1,0,0),1,2)}
    for n,pts in faces.items():
        nv,i,j=axes[n]
        for u,v in pts:
            p=[nv[0]*h,nv[1]*h,nv[2]*h];p[i]+=u*q;p[j]+=v*q
            bpy.ops.mesh.primitive_uv_sphere_add(radius=size*.085,location=[x*1 for x in p]);s=bpy.context.object
            s.scale=(1,1,1);s.data.materials.append(pm);bpy.ops.object.shade_smooth();s.parent=c
            s.location=Vector(p)-Vector(nv)*size*.035
    c.location=loc;c.rotation_euler=rot;return c
def render(s,path,w,h):
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=path;bpy.ops.render.render(write_still=True)

# 1) board sprites: one per colour, top-down with slight tilt
for i,c in enumerate(COLS):
    s=reset();piece(c);lights(s,(0,0,.3))
    cam(s,(0,-1.6,9),(0,0,.25),ortho=2.6)
    s.cycles.samples=64;render(s,os.path.join(OUT,'pc%d.png'%i),160,160)

# 2) hero: pieces + dice
s=reset();shadowcatcher(40)
P=[(-2.6,.2,0,0),(-.9,-.6,0,1),(.9,.5,0,2),(2.7,-.3,0,3),(-1.7,1.7,0,4),(1.9,1.9,0,5)]
for x,y,z,k in P:piece(COLS[k],(x,y,z))
die((0,-2.1,.6),(math.radians(12),math.radians(-8),math.radians(30)))
die((-3.6,-2.3,.6),(math.radians(90),math.radians(5),math.radians(-20)),col='#ffd23f')
die((3.7,-2.4,.6),(math.radians(-90),math.radians(0),math.radians(25)),col='#ff4f9a',pip='#ffffff')
lights(s,(0,0,0));cam(s,(0,-11,8.5),(0,-.2,0),lens=40)
render(s,os.path.join(OUT,'hero.png'),960,540)
# 3) icon
s=reset();shadowcatcher(40)
piece(COLS[0],(-1.25,.9,0));piece(COLS[1],(1.25,.9,0));piece(COLS[2],(-1.25,-1.2,0));piece(COLS[3],(1.25,-1.2,0))
die((0,-.15,1.15),(math.radians(25),math.radians(-15),math.radians(35)),size=1.6)
lights(s,(0,0,0));cam(s,(0,-7.5,8.5),(0,-.1,.35),lens=63)
render(s,os.path.join(OUT,'icon.png'),512,512)
