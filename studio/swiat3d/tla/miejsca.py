"""Tła do filmów swiat3d: Blender Cycles liczy obraz i głębię jednego miejsca.
usage: python studio/swiat3d/tla/miejsca.py <projekt> <nazwa> [procent=100] [próbki=18]
Nazwa to funkcja z tego pliku albo z projects/<projekt>/miejsca.py; końcówka _day, _night, _dusk, _empty zmienia porę lub wersję.
Zapisuje /tmp/swiat3d/<projekt>/pl/<nazwa>.png, .z i .json."""
import os,sys
TU=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,TU); from lib import *
import json,numpy as np
from mathutils import noise
proj,name=sys.argv[1:3]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 100; spp=int(sys.argv[4]) if len(sys.argv)>4 else 18
s=reset(W=1242,H=2208,pct=pct,spp=spp); random.seed(7); T=f'/tmp/swiat3d/{proj}/tex/'
FAR=40  # najdalsza głębia w metrach; na dworze ustawia ją lights_out(), w swoim miejscu można wpisać: global FAR; FAR=150
s.cycles.max_bounces=5
def grid(fn,nu,nv,m):
    v=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)]; w=nu+1
    f=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(nv) for i in range(nu)]
    me=D.meshes.new('g'); me.from_pydata(v,[],f); o=D.objects.new('g',me); bpy.context.collection.objects.link(o); return fin(o,m,True)
def skycard(n,e,y=400,h=520,z=-60):
    m=imgmat(T+n+'.png',emit=e); b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); 
    for l in list(m.node_tree.links):
        if l.to_socket==b.inputs['Base Color']: m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value=(0,0,0,1); card(T+n+'.png',(0,y,z),h,m)
def inst(proto,loc,rot=0,sc=1):
    for q in proto:
        o=q.copy(); bpy.context.collection.objects.link(o); M=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((sc,sc,sc,1)); o.matrix_world=M@q.matrix_world
def capture(fn):
    a=set(D.objects); fn(); bpy.context.view_layer.update(); return [o for o in D.objects if o not in a]
def hide(p):
    for o in p: o.hide_render=True
def unhide_copy(proto):
    for o in proto: o.hide_render=False
NIGHT=name.endswith('night'); DUSK=name.endswith('dusk'); LIT=1 if (NIGHT or DUSK) else 0
win=mat('#ffcf73',.3,emit=5.5 if NIGHT else 3.5,emitc='#ffb84a') if LIT else mat('#8fc4e0',.05,coat=1)
wht=mat('#f3efe4',.5); wood=mat('#8a5a36',.5,var=.3,bscale=6); st=mat('#cfd6db',.2,1); brass=mat('#d8a648',.25,1)
SID=['#d9a05b','#7fae9b','#e6dcc0','#b8664b','#8fa9c9','#c9b45e']
def house(c,detail=True):
    side=mat(c,.75); roof=mat('#5d4038',.9,bump=.4,bscale=30)
    box((0,0,1.45),(7.4,5.4,2.9),side,.03)
    if detail:
        for k in range(13): box((0,-2.72,.2+k*.215),(7.42,.03,.03),mat(c,.9,var=.12,bscale=3),0)
    box((0,0,.16),(7.5,5.5,.32),mat('#9a938c',.9),.02)
    for sx in(-1,1):   # low gable roof
        o=box((sx*2.02,0,3.42),(4.35,6.4,.16),roof,.02,(0,sx*math.radians(17),0))
    v=[(-3.7,-2.7,2.9),(3.7,-2.7,2.9),(0,-2.7,4.03),(-3.7,2.7,2.9),(3.7,2.7,2.9),(0,2.7,4.03)]
    me=D.meshes.new('ga'); me.from_pydata(v,[],[(0,1,2),(4,3,5)]); o=D.objects.new('ga',me); bpy.context.collection.objects.link(o); fin(o,side,False)
    box((-1.9,-2.76,1.75),(2.3,.06,1.25),win,0); box((2.35,-2.76,1.85),(1.5,.06,1.0),win,0)
    for x,w,z,h in((-1.9,2.3,1.75,1.25),(2.35,1.5,1.85,1.0)):
        for q in(-.5,0,.5): box((x+q*w,-2.80,z),(.08,.06,h+.1),wht,.01)
        for q in(-.5,.5): box((x,-2.80,z+q*h),(w+.14,.07,.08),wht,.01)
        if detail: box((x,-2.9,z-h*.5-.14),(w+.1,.24,.2),mat('#7a4a2c',.8),.02); [ball((x-w*.45+k*w*.9/7,-2.94,z-h*.5+.03),.1,mat(random.choice(['#e2483d','#f5b82e','#e77fb0','#4f9a3b']),.7),seg=10) for k in range(8)]
    box((.55,-2.77,1.25),(1.0,.08,2.1),mat('#8c2f2a',.4,coat=.5),.02); ball((.9,-2.85,1.2),.05,brass,seg=12)
    box((.55,-3.25,.12),(1.7,1.0,.24),mat('#b3aca4',.9),.02); box((.55,-3.9,.05),(1.7,.5,.12),mat('#b3aca4',.9),.02)
    ball((1.25,-2.86,2.05),.1,mat('#ffe2a0',.3,emit=14 if LIT else .3),seg=16)
    box((-2.7,1.2,4.0),(.6,.6,1.2),mat('#9a5a44',.9),.02)
def maple(c1='#3f8f3a'):
    cyl((0,0,1.1),.13,2.2,mat('#6b4630',.9),r2=.09,seg=14,bev=0)
    for i in range(16):
        a=i*2.4; r=.95*math.sqrt(i/16); ball((r*math.cos(a),r*math.sin(a),2.6+.9*(1-r)+.35*math.sin(i*1.7)),.62,mat(c1 if i%3 else '#5fae48',.8,bump=.6,bscale=9),seg=18)
def fir():
    cyl((0,0,.4),.16,.8,mat('#4a3527',.9),seg=10,bev=0)
    for k in range(6): cyl((0,0,1.0+k*.95),1.45-k*.21,1.5,mat('#1f4f3f' if k%2 else '#28604a',.9),r2=.04,seg=13,bev=0)
def lamp():
    cyl((0,0,2.4),.055,4.8,mat('#3a4048',.4,.6),seg=12,bev=0); tube([(0,0,4.7),(.25,0,5.1),(.95,0,5.1)],.04,mat('#3a4048',.4,.6)); ball((1.0,0,5.02),.17,mat('#ffe3a8',.3,emit=40 if NIGHT else 14 if DUSK else .4),(1.4,1,.5),seg=16)
def mount(y,x0,x1,h,c,seed,snow=.55,base=-2,rough=1,n=170):
    snowm=D.materials.new('mt'); snowm.use_nodes=True; nt=snowm.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.95
    geo=nt.nodes.new('ShaderNodeNewGeometry'); sep=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'],sep.inputs[0]); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=.12; nz.inputs['Detail'].default_value=8
    ma=nt.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; nt.links.new(nz.outputs[0],ma.inputs[0]); nt.links.new(geo.outputs['Position'],nz.inputs['Vector']); ma.inputs[1].default_value=h*.75; nt.links.new(sep.outputs[2],ma.inputs[2])
    mr=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(ma.outputs[0],mr.inputs[0]); mr.inputs[1].default_value=h*(snow+.32); mr.inputs[2].default_value=h*(snow+.40)
    cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=lin(c); cr.color_ramp.elements[1].color=lin('#eef4ff'); nt.links.new(mr.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Base Color'])
    def fn(u,t):
        x=x0+(x1-x0)*u; q=Vector((x/ (h*1.1)+seed,t*1.3,seed)); r=1-abs(noise.fractal(q,1,2,6)*1.1); e=math.sin(math.pi*min(1,t*1.0))**.8
        return (x,y+t*h*1.6,base+h*max(0,(r*1.05-.12))*e)
    grid(fn,n,70,snowm)
def lights_out():
    global FAR; FAR=150
    if NIGHT: world('#2a3f86',.55); light('SUN',(-30,-20,40),(0,20,0),'#8fa8ff',1.1,.05)
    elif DUSK: world('#c98a9a',.7); light('SUN',(-60,30,16),(0,10,0),'#ffa766',3.0,.03)
    else: world('#a8d4f5',.95); light('SUN',(-30,-25,38),(0,20,0),'#fff0d2',4.0,.02)
def lawn(x0,x1,y0,y1,z=.03):
    n=int((y1-y0)/1.1)
    for i in range(n): box(((x0+x1)/2,y0+(i+.5)*1.1,z),(abs(x1-x0),1.1,.06),mat('#4f9a3c' if i%2 else '#6dbb4c',.95,bump=.8,bscale=26,var=.12),0)
def street():
    lights_out(); skycard('sky_night' if NIGHT else 'sky_dusk' if DUSK else 'sky_day',1.0)
    box((0,40,-.03),(6.2,130,.06),mat('#3f4350',.85,bump=.3,bscale=20,var=.1),0)
    for i in range(24): box((0,-8+i*3.6,.005),(.16,1.7,.012),mat('#f2d25a',.7),0)
    for sx in(-1,1):
        box((sx*3.25,40,.05),(.3,130,.2),mat('#b9b4ac',.9),.03); box((sx*4.15,40,.05),(1.5,130,.16),mat('#a49f98',.9),0)
        lawn(sx*4.9,sx*30,-12,70)
    hs=[capture(lambda c=c:house(c)) for c in SID[:4]]; [hide(h) for h in hs]
    k=0
    for i in range(7):
        for sx in(-1,1):
            h=hs[k%4]; k+=1; y=3.5+i*10.2+(2.2 if sx>0 else 0)
            for o in h: o.hide_render=False
            inst(h,(sx*9.6,y,0),-sx*math.pi/2,1)
            for o in h: o.hide_render=True
            box((sx*6.4,y+.55*sx,.07),(3.2,1.3,.08),mat('#b3aca4',.9),0)
            if LIT: light('POINT',(sx*6.9,y,1.8),None,'#ffb85a',26 if NIGHT else 10,.3)
    m=capture(maple); f=capture(fir); l=capture(lamp)
    for i in range(7):
        for sx in(-1,1): inst(m,(sx*6.6,8.6+i*20.4+(2.2 if sx>0 else 0),0),i*1.3,1.0)
    for i in range(6):
        sx=1 if i%2 else -1; inst(l,(sx*3.75,2+i*8.5,0),0 if sx<0 else math.pi)
        if LIT: light('SPOT',(sx*2.75,2+i*8.5,4.9),(sx*2.7,2+i*8.5+.01,0),'#ffd08a',420 if NIGHT else 90,.2)
    for i in range(70): inst(f,(random.choice([-1,1])*random.uniform(17,44),random.uniform(16,95),0),random.random()*6,random.uniform(1.2,2.4))
    for i in range(46): inst(f,(random.uniform(-42,42),random.uniform(80,104),0),random.random()*6,random.uniform(1.4,2.5))
    for p in(m,f,l): hide(p)
    mount(130,-190,190,72,'#2f4a5c' if not DUSK else '#5b4058',3.1); mount(105,-170,170,34,'#24463f',8.4,snow=2)
    for sx in(-1,): 
        for i in range(5): cyl((sx*5.2-.0,6+i*14,3.6),.09,7.2,mat('#5a4334',.9),seg=10,bev=0); box((sx*5.2,6+i*14,6.6),(1.6,.1,.12),mat('#5a4334',.9),0)
        for q in(-.7,0,.7): tube([(sx*5.2+q,-8+j*7,6.7-(.5 if j%2 else 0)) for j in range(12)],.015,mat('#15151c',.6))
    s.view_settings.exposure=.75 if NIGHT else .5 if DUSK else .25; cam((0,-7.5,2.3),(0,12,2.7),54)
def front():
    lights_out(); skycard('sky_night' if NIGHT else 'sky_day',1.0); house('#7fae9b'); lawn(-24,24,-15,-3.6)
    lawn(-24,-3.8,-3.6,20); lawn(3.8,24,-3.6,20)
    box((0,-3.3,-.03),(60,1.6,.06),mat('#4f8a3c',.95),0); box((0,0,-.4),(80,60,.1),mat('#3f7a34',.95),0)
    box((.55,-8.6,.09),(1.5,9.6,.08),mat('#b3aca4',.9),.02)
    h=capture(lambda:house('#d9a05b')); [setattr(o,'location',o.location) for o in h]
    for dx in(-12.5,12.5): inst(h,(dx,1.5,0),0,1)
    hide(h); m=capture(maple); inst(m,(-5.4,-3.6,0),0,1.25); inst(m,(6.2,-4.4,0),2,1.1); hide(m)
    f=capture(fir); [inst(f,(random.uniform(-34,34),random.uniform(9,30),0),i,random.uniform(1.3,2.4)) for i in range(46)]; hide(f)
    mount(90,-140,140,58,'#2f4a5c',3.1)
    for x in range(-12,13): 
        if abs(x-.55)>1: box((x,-14.2,.4),(.12,.05,.8),wht,.01)
    if NIGHT:
        light('AREA',(-1.9,-3.1,1.7),(-2.2,-9,0),'#ffb95e',300,2.2,1.2); light('AREA',(2.35,-3.1,1.8),(2.6,-9,0),'#ffb95e',150,1.4,1); light('POINT',(1.25,-3.2,2.2),None,'#ffc879',90,.12); light('AREA',(-6,-13,6),(0,-6,1),'#9fb4ff',420,3)
    s.view_settings.exposure=.6 if NIGHT else .2; cam((0,-15.6,2.0),(0,0,2.15),50)
def aerial():
    global win,FAR
    lights_out(); FAR=400; empty=name=='aerial_empty'
    skycard('sky_night' if NIGHT else 'sky_day',1.0,y=700,h=700,z=-160)
    def gr(u,t):
        x=-150+300*u; y=-60+230*t; d=max(0,abs(x*.9+8)-34+max(0,(y-70)*.25)); e=0 if d<=0 else min(1,d/50)**1.3*46*(1.05-abs(noise.fractal(Vector((x*.02,y*.02,4)),1,2,6))*.9); return (x,y,e-.05)
    grid(gr,150,120,mat('#3d7a40' if not NIGHT else '#3a7048',.97,var=.25,bscale=.08))
    box((-6,150,-.0),(400,120,.3),mat('#2f7fa8',.06,coat=1,bump=.12,bscale=.6),0)
    f=capture(fir)
    for i in range(1500):
        x=random.uniform(-110,100); y=random.uniform(-40,92); d=abs(x*.9+8)-34+max(0,(y-70)*.25)
        if d<1 and not(y<-6) and not(y>74): continue
        z=gr((x+150)/300,(y+60)/230)[2]; inst(f,(x,y,z-.2),i,random.uniform(.9,1.7))
    mount(215,-330,330,120,'#31506a',5.2); mount(180,-300,300,52,'#23483f',9.1,snow=2)
    road=mat('#4a4e5a',.9)
    if empty:
        for i in range(130): 
            x=random.uniform(-38,24); y=random.uniform(-4,72); inst(f,(x,y,0),i,random.uniform(.8,1.4))
        box((-8,34,.02),(56,2.4,.05),mat('#8a6a4a',.95),0)
        hide(f)
    else:
        hide(f)
        for k in range(6): box((-8,2+k*13,.03),(62,3.0,.06),road,0)
        for x in(-37,-8,21): box((x,34,.035),(3,70,.06),road,0)
        hs=[capture(lambda c=c:house(c,False)) for c in SID]; mp=capture(maple); k=0
        for r in range(6):
            for sgn in(-1,1):
                for i in range(8):
                    x=-33+i*7.0+(0 if i<4 else 1.0); y=2+r*13+sgn*4.4
                    if abs(x+8)<3.4: continue
                    if r==3 and 2<=i<=5: continue
                    h=hs[(k*5+r)%6]; k+=1; inst(h,(x,y,0),0 if sgn>0 else math.pi,.72)
                    if i%2==0: inst(mp,(x+3.3,y-sgn*1.3,0),k,.8)
        for h in hs: hide(h)
        hide(mp)
        for (x,y,w,d,h,c) in((-15,41,14,6.5,4.5,'#d9c9a8'),(-1,41,9,6.5,5.5,'#c98a5a'),(9,41,8,6,4,'#8fb3b8')):
            box((x,y,h/2),(w,d,h),mat(c,.7),.05); box((x,y,h+.1),(w+.4,d+.4,.3),mat('#6b5a50',.9),.05)
            for q in range(int(w/2)): box((x-w/2+1+q*2,y-d/2-.03,h*.5),(1.2,.06,h*.45),win,0)
        if NIGHT:
            for r in range(6):
                for i in range(5): light('POINT',(-34+i*13,2+r*13,3.2),None,'#ffb95e',150,.4)
    s.view_settings.exposure=1.0 if NIGHT else .35; cam((-8,-34,33),(-8,34,3.5),50)
def store():
    world('#dfe8ee',.35); fl=[mat('#e9e2d2',.25,coat=.3),mat('#d2a06a',.25,coat=.3)]
    for i in range(-7,8):
        for j in range(-3,26): box((i*.7,j*.7,-.02),(.69,.69,.04),fl[(i+j)%2],0)
    box((0,16,1.7),(12,.2,3.6),mat('#d8a35a',.8),0); [box((sx*5.2,7,1.7),(.2,22,3.6),mat('#e6d8b8',.8),0) for sx in(-1,1)]; box((0,7,3.5),(11,22,.1),mat('#f2efe6',.9),0)
    for sx in(-1,1):
        for j in range(5): box((sx*1.6,1+j*3.1,3.42),(.5,2.2,.06),mat('#ffffff',1,emit=6),0)
    for x in(-3.7,-2.0,2.0,3.7):
        box((x,8.2,1.05),(.08,9.5,2.1),mat('#c9ced2',.5),.01)
        for z in(.25,.75,1.25,1.75): box((x,8.2,z),(.95,9.5,.05),mat('#eef1f2',.35,coat=.4),.01); [box((x+q*.475,8.2,z),(.02,9.5,.09),mat('#d5452f',.5),0) for q in(-1,1)]
    for q in((-1.75,4.2,.80,'#e2483d'),(2.1,5.6,1.30,'#3f8f86')): cyl((q[0],q[1],q[2]+.09),.07,.18,mat(q[3],.3,coat=.8))
    card(T+'s_shop.png',(0,15.8,2.35),.75,emit=.5)
    def cart():
        w=mat('#c5cdd4',.2,1)
        for z,k in((.95,1),(.72,.95),(.5,.9)):
            a,b=.28*k,.45*k; tube([(-a,-b,z),(a,-b,z),(a,b,z),(-a,b,z),(-a,-b,z)],.012,w)
        for i in range(7):
            q=-1+i/3; tube([(q*.28,-.45,.95),(q*.25,-.4,.5)],.007,w); tube([(q*.28,.45,.95),(q*.25,.4,.5)],.007,w)
        for i in range(9):
            q=-1+i/4; [tube([(sx*.28,q*.45,.95),(sx*.25,q*.4,.5)],.007,w) for sx in(-1,1)]; tube([(-.25,q*.4,.5),(.25,q*.4,.5)],.007,w)
        tube([(-.28,-.45,.95),(-.28,-.6,1.05),(.28,-.6,1.05),(.28,-.45,.95)],.018,mat('#d5452f',.4)); 
        for sx in(-1,1): tube([(sx*.25,.35,.5),(sx*.24,.42,.2)],.014,w); tube([(sx*.25,-.4,.5),(sx*.24,-.42,.2)],.014,w); [cyl((sx*.24,y,.07),.07,.035,mat('#22242a',.6),(0,math.pi/2,0),seg=18) for y in(-.42,.42)]; tube([(sx*.24,-.42,.17),(sx*.24,.42,.17)],.014,w)
    c=capture(cart)
    for i in range(6): inst(c,(1.05,3.2+i*.34,0),math.radians(8))
    inst(c,(-.85,2.2,0),math.radians(-35)); inst(c,(-.45,7.5,0),math.radians(160)); hide(c)
    for j in range(3): light('AREA',(0,1+j*5,3.35),(0,1+j*5,0),'#fff4dc',110,2.5)
    cam((0,-3.4,1.6),(0,7,1.35),56)
def shelfbooks(x,y,z0,w,rows,rot,h=.42):
    P=D.objects.new('sb',None); bpy.context.collection.objects.link(P); P.location=(x,y,0); P.rotation_euler=(0,0,rot)
    box((0,.18,z0+rows*h/2),(w+.1,.04,rows*h+.1),wood,.01,par=P)
    for sx in(-1,1): box((sx*(w/2+.03),0,z0+rows*h/2),(.06,.36,rows*h+.1),wood,.01,par=P)
    for r in range(rows+1): box((0,0,z0+r*h),(w,.36,.04),wood,.008,par=P)
    for r in range(rows):
        q=-w/2+.03
        while q<w/2-.08:
            t=random.uniform(.03,.065); hh=random.uniform(.24,.34)
            if random.random()<.94: box((q+t/2,-.03,z0+r*h+.02+hh/2),(t*.94,.24,hh),mat(random.choice(['#a83a32','#2f5f7a','#d9a441','#3f6b4a','#6b3f6b','#e6d8b8','#c4713a','#24415e']),.6),.004,(0,random.choice([0,0,0,.09]),0),par=P)
            q+=t
def library():
    world('#3a3048',.4); box((0,5,-.02),(9,18,.04),mat('#7a3038',.98,bump=.6,bscale=60,var=.12),0); box((0,8.3,1.7),(9,.2,3.6),mat('#c9b48a',.85),0); box((0,5,3.4),(9,18,.1),mat('#e6dcc6',.9),0)
    for sx in(-1,1): box((sx*3.4,5,1.7),(.2,18,3.6),mat('#c9b48a',.85),0)
    for j in range(4): shelfbooks(-2.95,-.2+j*2.05,.08,1.9,6,math.pi/2); shelfbooks(2.95,-.2+j*2.05,.08,1.9,6,-math.pi/2)
    for x in(-1.9,1.9): shelfbooks(x,8.0,.08,1.9,6,0)
    shelfbooks(0,8.0,.08,1.6,4,0); card(T+'s_bib.png',(0,7.7,2.3),.5,emit=.35)
    cyl((0,3.9,.74),.95,.06,wood,seg=64); cyl((0,3.9,.37),.09,.72,wood)
    for a,c in((.2,'#a83a32'),(2.3,'#2f5f7a')): box((.5*math.cos(a),3.75+.4*math.sin(a),.80),(.3,.22,.05),mat(c,.6),.01,(0,0,a))
    for sx in(-1,1): box((sx*.125-.05,3.45,.785+.01),(.25,.32,.02),mat('#fbf3dc',.8),.006,(0,sx*-.10,0))
    cyl((.35,4.2,.8),.09,.05,brass); cyl((.35,4.2,1.0),.015,.4,brass); lathe([(.17,0),(.09,.16)],mat('#3f8f5a',.3,coat=.8,emit=.6),(.35,4.2,1.14)); light('POINT',(.35,4.15,1.12),None,'#ffc979',36,.06)
    for sx in(-1.35,1.35): lathe([(.02,.2),(.2,0)],mat('#d9a441',.4),(sx,3.6,2.75)); ball((sx,3.6,2.76),.07,mat('#ffe2a8',1,emit=22),seg=16); light('POINT',(sx,3.6,2.6),None,'#ffc27a',85,.1)
    light('AREA',(0,-2,2.6),(0,4,1),'#9fb0ff',35,2); light('AREA',(0,2.5,3.3),(0,3.5,0),'#ffe9cc',190,3); s.view_settings.exposure=.7; cam((0,-1.7,1.6),(0,6,1.38),56)
def living():
    world('#2c2540',.45); pan=mat('#8f5a34',.55,var=.3,bscale=4)
    box((0,2,-.02),(8,12,.04),mat('#7d1f33',.99,bump=.9,bscale=70,var=.14),0)
    for i in range(6): box((-2.5+i*1.0,2,.003),(.5,12,.004),mat('#8f2840',.99,bump=.9,bscale=70),0)
    box((0,2,2.85),(8,12,.1),mat('#efe6d2',.9),0)
    for i in range(16):
        x=-3.05+i*.41
        if .55<x<1.75: continue
        box((x,5.0,1.4),(.40,.08,2.8),pan,.012)
    box((1.15,5.03,2.6),(1.9,.08,.8),pan,0)
    for x in(.5,1.8): box((x,4.94,1.12),(.1,.12,2.26),wht,.01)
    box((1.15,4.925,2.26),(1.46,.13,.12),wht,.01)
    # hall behind the door
    box((1.15,7.2,1.4),(2.4,.1,2.9),mat('#d9a441',.85),0); box((.0,6.1,1.4),(.1,2.3,2.9),mat('#d9a441',.85),0); box((2.3,6.1,1.4),(.1,2.3,2.9),mat('#d9a441',.85),0); light('POINT',(1.15,6.3,2.4),None,'#ffc879',95,.12)
    for sx in(-1,1): 
        box((sx*3.1,2,1.4),(.1,12,2.8),mat('#d9b98a',.85),0)
        for k in range(28): box((sx*3.04,-3+k*.4,1.4),(.01,.12,2.8),mat('#c9803f',.85),0)
    # window with night
    box((-3.03,2.6,1.6),(.04,1.9,1.2),mat('#2a4180',.1,emit=.5,coat=1),0)
    for q in(-1,0,1): box((-2.99,2.6+q*.95,1.6),(.08,.08,1.3),wht,.01)
    for z in(1.0,2.2): box((-2.99,2.6,z),(.08,2.0,.08),wht,.01)
    for y in(1.45,3.75): [cyl((-2.92,y+k*.09,1.5),.05,1.75,mat('#e08a2f',.95,sheen=.4),seg=14,bev=0) for k in(-2,-1,0,1,2)]
    # sofa
    so=mat('#d98a2f',.95,sheen=.6,bump=.5,bscale=80)
    box((-1.25,4.15,.32),(2.5,.95,.36),so,.08); box((-1.25,4.6,.72),(2.5,.28,.75),so,.1)
    for x in(-2.55,.05): box((x,4.15,.45),(.26,1.0,.62),so,.09)
    for x in(-1.85,-.65): box((x,4.05,.55),(1.15,.8,.18),mat('#e6a044',.95,sheen=.6,bump=.5,bscale=80),.07)
    box((-1.9,4.3,.82),(.45,.16,.42),mat('#7f9a4a',.9,sheen=.4),.07,(math.radians(-15),0,.1))
    # sunburst clock, picture
    cyl((-1.3,4.94,1.95),.17,.04,mat('#f3ead2',.5),(math.pi/2,0,0)); 
    for k in range(16): a=k*math.pi/8; box((-1.3+.32*math.cos(a),4.94,1.95+.32*math.sin(a)),(.24 if k%2 else .32,.02,.03),brass,.004,(0,-a,0))
    # tv
    box((-2.5,1.4,.45),(.6,1.1,.75),wood,.04); box((-2.19,1.32,.5),(.03,.75,.5),mat('#22302f',.08,coat=1),.02)
    # floor lamp
    cyl((2.55,4.4,.02),.17,.04,brass); cyl((2.55,4.4,.8),.018,1.55,brass); lathe([(.27,0),(.17,.36)],mat('#f5dfae',.7,emit=1.8,emitc='#ffbf66'),(2.55,4.4,1.5)); light('POINT',(2.55,4.35,1.62),None,'#ffb45e',70,.12)
    # plant
    cyl((2.5,2.2,.2),.2,.4,mat('#c9703f',.6),r2=.25)
    for i in range(22): a=i*2.4; tube([(2.5,2.2,.35),(2.5+.22*math.cos(a),2.2+.22*math.sin(a),.9),(2.5+.48*math.cos(a),2.2+.45*math.sin(a),.72+.35*random.random())],.03,mat('#3f8a45',.5,coat=.3),[.6,1.6,.2])
    light('AREA',(-.5,-2.2,2.5),(0,3,1),'#fff0e0',150,2.2); light('AREA',(0,2.5,2.75),(0,3,0),'#ffeeda',130,3); s.view_settings.exposure=.6; cam((0,-1.9,1.55),(0,5,1.22),56)
def mapdesk():
    world('#5a4a5a',.35); 
    for i in range(9): box((-3.2+i*.8,0,-.05),(.79,9,.1),mat('#6b4028',.45,var=.3,bscale=5,coat=.2),.01)
    me=D.meshes.new('m'); N=40; v=[((i/N-.5)*3.4,(j/N-.5)*3.4,.012+.02*noise.noise(Vector((i*.14,j*.14,3)))+.035*max(0,abs(i/N-.5)*2-.86)) for j in range(N+1) for i in range(N+1)]
    f=[(j*(N+1)+i,j*(N+1)+i+1,(j+1)*(N+1)+i+1,(j+1)*(N+1)+i) for j in range(N) for i in range(N)]; me.from_pydata(v,[],f); uv=me.uv_layers.new()
    for l in me.loops: q=v[l.vertex_index]; uv.data[l.index].uv=(q[0]/3.4+.5,q[1]/3.4+.5)
    o=D.objects.new('m',me); bpy.context.collection.objects.link(o); fin(o,imgmat(T+'map.png',rough=.9,bump=.4,bscale=12)); 
    box((1.5,1.95,.09),(.9,.6,.16),mat('#7a2f38',.6),.03,(0,0,.3)); box((1.48,1.95,.21),(.8,.55,.1),mat('#2f5f5a',.6),.02,(0,0,.1))
    cyl((-1.75,1.9,.2),.2,.4,mat('#e6d8b8',.3,coat=.8)); [cyl((-1.75+.07*math.cos(a),1.9+.07*math.sin(a),.5),.018,.6,mat(c,.5),(.15*math.sin(a),.15*math.cos(a),0),seg=8) for a,c in((0,'#d5452f'),(1.6,'#2f7fa8'),(3.2,'#f2b63d'),(4.6,'#4f9a3b'))]
    lathe([(.0,0),(.13,.0),(.13,.03),(.05,.05),(.05,.1),(.0,.1)],brass,(1.75,-1.2,0)); light('AREA',(-2.2,1.6,3.0),(.1,0,0),'#ffd9a0',150,.5); light('AREA',(2.5,-2.5,2.5),(0,0,0),'#cfd6ff',60,1.5); s.view_settings.exposure=.45; cam((0,-3.35,3.3),(0,.12,0),44)
def pool():
    world('#bfe6f5',.6); tl=mat('#eaf4f4',.2,coat=.6)
    box((0,6,-.75),(4.6,13,.1),mat('#58c4d6',.3),0); box((0,6,-.14),(4.6,13,.02),mat('#3fb8d0',.03,coat=1,bump=.5,bscale=1.6,alpha=.72),0)
    for sx in(-1,1): box((sx*3.4,6,-.05),(2.2,16,.1),tl,0); [box((sx*3.4,-1+k*1.0,.005),(2.2,.03,.01),mat('#8fc4c9',.5),0) for k in range(15)]; box((sx*2.33,6,-.02),(.1,13.2,.14),mat('#2f6f9a',.4),.02)
    box((0,12.9,-.05),(9,1,.1),tl,0); box((0,-1.2,-.05),(9,1.6,.1),tl,0)
    for q in(-1.1,0,1.1): tube([(q,0+k*.5,-.09) for k in range(25)],.045,mat('#e2483d',.4)); 
    box((0,13.4,2),(9,.2,4.2),mat('#f2c069',.8),0); box((0,6,4.1),(9,16,.1),mat('#e6dcc8',.9),0)
    for sx in(-1,1):
        box((sx*4.4,6,.4),(.1,16,.9),mat('#e98a4a',.8),0); [box((sx*4.4,-1.6+k*2.6,2.3),(.14,.2,3.2),wht,.01) for k in range(7)]
    skycard('sky_day',1.0,y=60,h=60,z=-20); [box((sx*4.9,6,2.3),(.05,16,3.2),mat('#bfe6ff',1,emit=1.6),0) for sx in(-1,1)]
    for k in range(3): 
        box((-1.4+k*1.4,12.4,.25),(.5,.5,.5),wht,.03); cyl((-1.4+k*1.4,13.28,2.6),.32,.05,mat(['#e2483d','#f2b63d','#2f7fa8'][k],.5),(math.pi/2,0,0))
    for j in range(3): box((0,2+j*4,4.0),(3,.35,.05),mat('#fff',1,emit=5),0) if False else box((0,2+j*4,4.0),(3,.35,.05),mat('#ffffff',1,emit=5),0)
    light('AREA',(0,4,3.9),(0,5,0),'#fff6e0',160,3); cam((0,-2.6,1.75),(0,7,.95),56)
def hospital():
    world('#cfe0e6',.5)
    for i in range(-6,7):
        for j in range(-4,14): box((i*.6,j*.6,-.02),(.59,.59,.04),mat('#cfe0da' if (i+j)%2 else '#a9c9c4',.2,coat=.5),0)
    box((0,6,1.6),(8,.1,3.4),mat('#dfe8dc',.8),0); box((0,5.94,.55),(8,.04,1.1),mat('#6fae9f',.6),0); [box((sx*3,2,1.6),(.1,10,3.4),mat('#dfe8dc',.8),0) for sx in(-1,1)]; box((0,2,3.2),(8,10,.1),mat('#f5f5f0',.9),0)
    for x in(-1.45,1.45):
        box((x,4.3,.55),(1.0,2.1,.12),st,.02); box((x,4.3,.70),(.95,2.0,.18),mat('#ffffff',.9,sheen=.3),.06); box((x,4.0,.78),(.98,1.3,.08),mat('#7fb8c9',.9,sheen=.3),.03); box((x,5.1,.84),(.6,.35,.13),mat('#ffffff',.9),.05); tube([(x-.5,5.35,.3),(x-.5,5.35,1.15),(x+.5,5.35,1.15),(x+.5,5.35,.3)],.025,st)
        [cyl((x+a,4.3+b,.24),.025,.5,st) for a in(-.42,.42) for b in(-.95,.95)]
    for k in range(10): cyl((0+.05*(k%2),3.2+k*.27,1.75),.07,2.1,mat('#8fd0c4',.95,sheen=.4),seg=14,bev=0)
    tube([(0,2.9,2.82),(0,5.9,2.82)],.02,st); cyl((.55,3.6,1.0),.015,2.0,st); box((.55,3.6,1.85),(.16,.06,.26),mat('#d5f0ff',.1,alpha=.7,coat=1),.03)
    box((0,5.9,2.45),(.55,.05,.55),wht,.03); box((0,5.86,2.45),(.42,.03,.13),mat('#e2483d',.5),0); box((0,5.86,2.45),(.13,.03,.42),mat('#e2483d',.5),0)
    for x in(-1.3,1.3): box((x,2.5,3.13),(.4,3,.05),mat('#ffffff',1,emit=5),0)
    light('AREA',(0,2,3.0),(0,3,0),'#f5fbff',120,2.5); cam((0,-2.2,1.65),(0,5,1.15),56)
def mall():
    world('#d8b48a',.35)
    for i in range(-8,9):
        for j in range(-4,30): box((i*.55,j*.55,-.02),(.54,.54,.04),mat('#7a4a30' if (i+j)%2 else '#8a5a3c',.22,coat=.6),0)
    box((0,7,3.1),(10,22,.1),mat('#e9dcc2',.9),0); box((0,15.5,1.6),(10,.2,3.4),mat('#c98a4a',.8),0); card(T+'s_mall.png',(0,15.2,1.95),.85,emit=.7)
    for sx in(-1,1):
        for k,(n,c) in enumerate((('s_kino','#8c2f2a'),('s_bank','#2f5f8a'),('s_buty','#c98a2f'))):
            y=1.2+k*4.4; box((sx*3.3,y,2.65),(.3,4.2,.8),mat(c,.6),.03); box((sx*3.5,y,1.1),(.06,3.6,2.2),mat('#ffe2ac',.4,emit=1.1,emitc='#ffd28a'),0)
            [box((sx*3.3,y+q*2.1,1.35),(.34,.22,2.7),mat('#d9b98a',.7),.02) for q in(-1,1)]; [box((sx*3.42,y+q*.9,1.1),(.05,.06,2.2),brass,0) for q in(-1,0,1)]
            card(T+n+'.png',(sx*3.1,y,2.4),.5,emit=.8,yaw=math.radians(-90 if sx>0 else 90))
    for j in range(4):
        y=3+j*3.4; box((0,y,.22),(1.4,.9,.44),mat('#a5643c',.7),.04)
        for i in range(12): a=i*2.4; tube([(0,y,.4),(.25*math.cos(a),y+.25*math.sin(a),1.0),(.55*math.cos(a),y+.45*math.sin(a),.85+.4*random.random())],.03,mat('#3f8a45',.5,coat=.3),[.6,1.7,.2])
    for j in range(6):
        for x in(-1.7,1.7): cyl((x,1+j*2.4,3.03),.2,.05,mat('#fff2d0',1,emit=9),bev=0)
    for j in range(3): light('AREA',(0,1.5+j*5,2.95),(0,1.5+j*5,0),'#fff0dc',150,2.2)
    s.view_settings.exposure=.35
    cam((0,-3.2,1.6),(0,7,1.4),56)
def mine():
    lights_out(); skycard('sky_day',1.0)
    def gr(u,t):
        x=-70+140*u; y=-10+110*t; q=max(0,y-14); st_=math.floor(q/7)*4.6; e=min(1,(q%7)/2.2)*4.6 if q>0 else 0; b=(st_+e)*min(1,abs(1)) ; return (x,y,(b if q>0 else 0)+.35*noise.fractal(Vector((x*.25,y*.25,1)),1,2,4))
    grid(gr,170,260,mat('#a8876a',.95,var=.3,bscale=.5,bump=.6))
    w=mat('#b5563c',.7,var=.12,bscale=3); m=mat('#8f979e',.5,.4)
    box((-4.2,13,2.6),(5.5,5,5.2),w,.05); box((-4.2,13,5.4),(6,5.5,.4),mat('#5d6670',.6,.4),.05); [box((-6+i*1.2,10.46,3.6),(.7,.06,.9),mat('#ffd98a',.3,emit=1),0) for i in range(4)]
    box((-4.2,10.45,1.2),(2.2,.1,2.4),mat('#22242a',.8),0)
    for x in(3.0,6.0):
        for y in(12,15): tube([(x+(.5 if x<4 else -.5)*-1,y,0),(4.5+(x-4.5)*.3,13.5+(y-13.5)*.3,10)],.14,m)
    for k in range(5): z=1+k*2; r=1.5*(1-z/14)+.35; [box((4.5,13.5+sy*r,z),(2*r,.12,.12),m,0) for sy in(-1,1)]; [box((4.5+sx*r,13.5,z),(.12,2*r,.12),m,0) for sx in(-1,1)]
    cyl((4.5,13.5,10.3),1.1,.25,mat('#d5452f',.5),(math.pi/2,0,0)); tube([(4.5,12.9,11.3),(0,12.5,6)],.05,mat('#22242a',.6))
    o=box((-.2,12.6,3.6),(6.8,1.0,.5),m,.03,(0,math.radians(-35),0))
    for c in((1.6,7.5,.9),(-1.6,8.4,.8)): 
        for i in range(26): ball((c[0]+random.gauss(0,.55),c[1]+random.gauss(0,.4),abs(random.gauss(.2,.3))),random.uniform(.16,.34),mat(random.choice(['#6d7480','#8a93a3','#575d69']),.4,.5,bump=.5,bscale=5),seg=8)
    f=capture(fir)
    for i in range(90): x=random.uniform(-50,50); y=random.uniform(30,95); inst(f,(x,y,gr((x+70)/140,(y+10)/110)[2]-.2),i,random.uniform(.8,1.5))
    hide(f); mount(120,-170,170,66,'#3d5a70',2.2); s.view_settings.exposure=.2; cam((0,-7.5,2.0),(0,12,4.2),56)
def gabinet():
    """Stałe otwarcie serii: biurko w ciepłym gabinecie, na którym stoi globus (rysuje go seria.js)."""
    world('#3a2c48',.5); box((0,3.3,2.0),(9,.2,5),mat('#3f5a56',.9,var=.1,bscale=3),0); box((0,1,-.05),(9,8,.1),mat('#5b3a26',.5,var=.3,bscale=4),0)
    for sx in(-1,1): shelfbooks(sx*.98,2.95,.9,1.75,6,0)
    box((0,.85,.74),(3.4,1.5,.07),wood,.02); box((0,.16,.36),(3.3,.05,.70),mat('#7a4c2e',.5,var=.25,bscale=6),.01)
    for x in(-.62,0,.62): box((x,.13,.42),(.54,.04,.44),mat('#8a5a36',.5,var=.25,bscale=6),.02); ball((x,.09,.42),.025,brass,seg=16)
    box((-.56,1.0,.81),(.34,.25,.07),mat('#a83a32',.6),.012,(0,0,.25)); box((-.55,1.0,.875),(.31,.23,.055),mat('#2f7fa8',.6),.012,(0,0,-.1)); box((-.57,.99,.93),(.28,.21,.05),mat('#d9a441',.6),.012,(0,0,.3))
    cyl((.60,1.05,.79),.10,.03,brass); cyl((.60,1.05,1.0),.012,.42,brass); lathe([(.19,0),(.10,.17)],mat('#3f8f5a',.3,coat=.8,emit=.9),(.60,1.05,1.16)); ball((.60,1.05,1.17),.05,mat('#ffe2a8',1,emit=18),seg=16); light('POINT',(.60,.98,1.13),None,'#ffc979',26,.05)
    light('AREA',(-1.4,-1.4,2.8),(0,1.4,.9),'#ffe2b8',110,1.4); light('AREA',(0,1.6,3.2),(0,3,1.6),'#ffd9a0',85,1.8); light('AREA',(2.0,-1.0,2.0),(0,2.5,1.2),'#9fb0ff',35,1.4); s.view_settings.exposure=.7; cam((0,-2.3,1.42),(0,2,1.12),50)
exec(compile(open(TU+'/detal.py').read(),'detal.py','exec'))
wlasne=f'{TU}/../../projects/{proj}/miejsca.py'
if os.path.exists(wlasne): exec(compile(open(wlasne).read(),wlasne,'exec'))
f=globals().get(name) or globals().get(name.rsplit('_',1)[0])
if not callable(f): sys.exit(f'nie ma miejsca {name}: dopisz def {name}() w projects/{proj}/miejsca.py')
f()
os.makedirs(f'/tmp/swiat3d/{proj}/pl',exist_ok=True); out=f'/tmp/swiat3d/{proj}/pl/{name}'
go(out+'.png')
# depth pass: every surface emits its distance along the view axis
c=s.camera; json.dump(dict(far=FAR,fov=math.degrees(c.data.angle),loc=list(c.location),rot=[list(r) for r in c.matrix_world.to_3x3()]),open(out+'.json','w'))
m=D.materials.new('z'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); cd=nt.nodes.new('ShaderNodeCameraData'); em=nt.nodes.new('ShaderNodeEmission'); ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(cd.outputs['View Z Depth'],em.inputs['Strength']); nt.links.new(em.outputs[0],ou.inputs[0])
s.view_layers[0].material_override=m; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.use_adaptive_sampling=False; s.cycles.sample_clamp_direct=0; s.cycles.sample_clamp_indirect=0; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01
s.render.resolution_x=621; s.render.resolution_y=1104; s.render.resolution_percentage=100; s.render.image_settings.file_format='OPEN_EXR'; s.render.image_settings.color_depth='32'
s.render.filepath=out+'_z.exr'; bpy.ops.render.render(write_still=True)
im=D.images.load(out+'_z.exr'); a=np.array(im.pixels[:],dtype=np.float32).reshape(1104,621,-1)[::-1,:,0]; print('Z',a.min(),np.median(a),a.max()); a.astype('<f4').tofile(out+'.z')
if MGLA:   # mgiełka: im dalej, tym bardziej kolor powietrza (niebo zostaje)
    c,d0,d1,ile=MGLA; P=D.images.load(out+'.png'); w,h=P.size; q=np.array(P.pixels[:],dtype=np.float32).reshape(h,w,-1)
    yi=np.minimum((np.arange(h)*1104/h).astype(int),1103); xi=np.minimum((np.arange(w)*621/w).astype(int),620); Z=a[::-1][yi][:,xi]; Z=(Z+np.roll(Z,1,0)+np.roll(Z,1,1))/3
    Zm=np.minimum.reduce([np.roll(np.roll(Z,i,0),j,1) for i in(-4,0,4) for j in(-4,0,4)]); Z=np.where(Z>=330,Zm,Z)   # czubki drzew na tle nieba też dostają mgiełkę (bez ciemnych kropek)
    k=np.clip((Z-d0)/(d1-d0),0,1)**.8*ile*(Z<330); H_=[int(c[i:i+2],16)/255 for i in(1,3,5)]
    q[...,:3]=q[...,:3]*(1-k[...,None])+np.array(H_,dtype=np.float32)*k[...,None]; P.pixels.foreach_set(q.ravel()); P.filepath_raw=out+'.png'; P.file_format='PNG'; P.save()
