import bpy, math, random, sys
from mathutils import Vector, Matrix
D=bpy.data
def lin(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def reset(W=1080,H=1920,pct=100,spp=96):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.02
    s.cycles.max_bounces=6; s.cycles.transparent_max_bounces=24; s.cycles.sample_clamp_indirect=4; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False
    s.render.resolution_x=W; s.render.resolution_y=H; s.render.resolution_percentage=pct
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    return s
def world(c,st):
    w=D.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
    b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=lin(c); b.inputs[1].default_value=st
_m={}
def mat(c,rough=.5,metal=0,emit=0,coat=0,sss=0,bump=0,bscale=40,trans=0,alpha=1,sssr=(1,.3,.15),emitc=None,sheen=0,var=0):
    k=(str(c),rough,metal,emit,coat,sss,bump,bscale,trans,alpha,emitc,sheen,var)
    if k in _m: return _m[k]
    m=D.materials.new('m'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    I=b.inputs; I['Base Color'].default_value=lin(c); I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    I['Coat Weight'].default_value=coat; I['Coat Roughness'].default_value=.08; I['Transmission Weight'].default_value=trans; I['Alpha'].default_value=alpha
    I['Subsurface Weight'].default_value=sss; I['Subsurface Scale'].default_value=.06; I['Subsurface Radius'].default_value=sssr; I['Sheen Weight'].default_value=sheen
    if emit: I['Emission Color'].default_value=lin(emitc or c); I['Emission Strength'].default_value=emit
    if bump or var:
        t=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=6
        nt.links.new(t.outputs['Object'],n.inputs['Vector'])
        if bump:
            p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.01
            nt.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0],p.inputs['Height']); nt.links.new(p.outputs[0],I['Normal'])
        if var:
            r=nt.nodes.new('ShaderNodeValToRGB'); a=lin(c); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
            r.color_ramp.elements[0].color=[x*(1-var) for x in a[:3]]+[1]; r.color_ramp.elements[1].color=[min(1,x*(1+var)) for x in a[:3]]+[1]
            nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],I['Base Color'])
    _m[k]=m; return m
def fin(o,m,smooth=True,par=None):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    if par: o.parent=par
    return o
def box(c,s,m,bev=.012,rot=(0,0,0),par=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(s)*.45); b.segments=3; b.limit_method='ANGLE'
        o.modifiers.new('wn','WEIGHTED_NORMAL')
    return fin(o,m,True,par)
def cyl(c,r,h,m,rot=(0,0,0),r2=None,seg=48,bev=.006,par=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=h,location=c,rotation=rot,vertices=seg)
    else: bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r2,depth=h,location=c,rotation=rot,vertices=seg)
    o=bpy.context.object
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; b.limit_method='ANGLE'; o.modifiers.new('wn','WEIGHTED_NORMAL')
    return fin(o,m,True,par)
def ball(c,r,m,sc=(1,1,1),rot=(0,0,0),par=None,seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=c,rotation=rot,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=sc
    return fin(o,m,True,par)
def tube(pts,r,m,radii=None,par=None,res=12,cyc=False):
    c=D.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True
    s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=min(4,len(pts)); s.resolution_u=res; s.use_cyclic_u=cyc
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=radii[i] if radii else 1
    o=D.objects.new('c',c); bpy.context.collection.objects.link(o); c.materials.append(m)
    for q in c.splines: q.use_smooth=True
    if par: o.parent=par
    return o
def lathe(prof,m,c=(0,0,0),seg=64,par=None,rot=(0,0,0)):
    v=[];f=[];n=len(prof)
    for i in range(seg):
        a=2*math.pi*i/seg
        for r,z in prof: v.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(seg):
        for j in range(n-1):
            a,b=i*n+j,((i+1)%seg)*n+j; f.append((a,b,b+1,a+1))
    me=D.meshes.new('l'); me.from_pydata(v,[],f); me.update(); o=D.objects.new('l',me); bpy.context.collection.objects.link(o); o.location=c; o.rotation_euler=rot
    return fin(o,m,True,par)
def light(kind,loc,to,c,e,size=1,sy=None,spread=None):
    l=D.lights.new('l',kind); l.color=lin(c)[:3]; l.energy=e
    if kind=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
        if spread: l.spread=spread
    elif kind=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=D.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc
    if to: o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def cam(loc,to,fov,focus=None,f=2.8,roll=0):
    c=D.cameras.new('c'); o=D.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc
    q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); o.rotation_euler=(q@Matrix.Rotation(roll,3,'Z').to_quaternion()).to_euler()
    c.sensor_fit='VERTICAL'; c.angle=math.radians(fov)
    if focus: c.dof.use_dof=True; c.dof.focus_distance=focus; c.dof.aperture_fstop=f
    bpy.context.scene.camera=o; return o
def imgmat(path,emit=0,rough=.7,bump=0,bscale=60,rim=0):
    m=D.materials.new('i'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=D.images.load(path); t.extension='CLIP'
    nt.links.new(t.outputs[0],b.inputs['Base Color']); nt.links.new(t.outputs[1],b.inputs['Alpha']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.1
    if emit: nt.links.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if bump:
        tc=nt.nodes.new('ShaderNodeTexCoord'); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=8
        p=nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value=bump; p.inputs['Distance'].default_value=.01
        nt.links.new(tc.outputs['Object'],n.inputs['Vector']); nt.links.new(n.outputs[0],p.inputs['Height']); nt.links.new(p.outputs[0],b.inputs['Normal'])
    return m
def card(path,c,h,m=None,yaw=0,pitch=0,roll=0,**k):
    im=D.images.load(path); w=h*im.size[0]/im.size[1]
    me=D.meshes.new('p'); me.from_pydata([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],[],[(0,1,2,3)]); uv=me.uv_layers.new()
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=q
    o=D.objects.new('p',me); bpy.context.collection.objects.link(o); o.location=c; o.rotation_euler=(pitch,roll,yaw); me.materials.append(m or imgmat(path,**k)); return o
def go(path):
    s=bpy.context.scene; s.render.filepath=path; import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',round(time.time()-t),'s')
