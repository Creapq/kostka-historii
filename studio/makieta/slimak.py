"""Ślimak 3D z żywą mimiką (Blender). Slimak(par) buduje model długości ok. 1.0; poza(...) ustawia go w danej chwili.
Oś X = kierunek jazdy, Z = góra, spód stopy na z=0."""
import numpy as np
exec(open(__import__('os').path.join(BAZA,'../swiat3d/tla/lib.py')).read())

def _wezel(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def rampa(nt,wej,punkty):
    r=_wezel(nt,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(punkty): e.new(.5)
    for q,(p,c) in zip(e,punkty): q.position=p; q.color=lin(c)
    nt.links.new(wej,r.inputs[0]); return r.outputs[0]
def skora():
    m=D.materials.new('skora'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); L=nt.links.new
    at=_wezel(nt,'ShaderNodeAttribute',attribute_name='rest'); mp=_wezel(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.75,1,1); L(at.outputs['Vector'],mp.inputs[0])
    v=_wezel(nt,'ShaderNodeTexVoronoi',feature='SMOOTH_F1'); v.inputs['Scale'].default_value=34; v.inputs['Smoothness'].default_value=.35; L(mp.outputs[0],v.inputs['Vector'])
    n=_wezel(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=5; L(at.outputs['Vector'],n.inputs['Vector'])
    k=rampa(nt,v.outputs[0],[(.12,'#ffffff'),(.42,'#e2cdb4'),(.62,'#96755b')])
    se=_wezel(nt,'ShaderNodeSeparateXYZ'); L(at.outputs['Vector'],se.inputs[0]); ad=_wezel(nt,'ShaderNodeMath',operation='MULTIPLY_ADD'); L(n.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.12; L(se.outputs[2],ad.inputs[2])
    g=rampa(nt,ad.outputs[0],[(.04,'#f3dcba'),(.12,'#e6c69f'),(.24,'#c9a27d'),(.40,'#a8825f')])
    mx=_wezel(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.85; c=[i for i in mx.inputs if i.type=='RGBA']; L(g,c[0]); L(k,c[1]); L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    bu=_wezel(nt,'ShaderNodeBump',invert=True); bu.inputs['Strength'].default_value=.7; bu.inputs['Distance'].default_value=.02; L(v.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    I=b.inputs; I['Roughness'].default_value=.4; I['Coat Weight'].default_value=.65; I['Coat Roughness'].default_value=.14; I['Subsurface Weight'].default_value=.3; I['Subsurface Scale'].default_value=.03; I['Subsurface Radius'].default_value=(1,.45,.25)
    return m
def muszla_mat():
    m=D.materials.new('muszla'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); L=nt.links.new
    uv=_wezel(nt,'ShaderNodeUVMap'); s=_wezel(nt,'ShaderNodeSeparateXYZ'); L(uv.outputs[0],s.inputs[0])
    mp=_wezel(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(60,1.2,1); L(uv.outputs[0],mp.inputs[0])
    n=_wezel(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=5; L(mp.outputs[0],n.inputs['Vector'])
    pas=rampa(nt,s.outputs[1],[(0,'#e3ad68'),(.05,'#6e3414'),(.12,'#6e3414'),(.16,'#efc88d'),(.62,'#f0cd98'),(.70,'#7d3f1c'),(.76,'#7d3f1c'),(.80,'#eec287'),(.86,'#6a3012'),(.94,'#6a3012'),(.98,'#e3ad68')])
    pr=rampa(nt,n.outputs[0],[(.3,'#a88a70'),(.55,'#ffffff'),(.75,'#fff6e4')])
    mx=_wezel(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=.8; c=[i for i in mx.inputs if i.type=='RGBA']; L(pas,c[0]); L(pr,c[1]); L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    bu=_wezel(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.012; L(n.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    I=b.inputs; I['Roughness'].default_value=.3; I['Coat Weight'].default_value=.6; I['Coat Roughness'].default_value=.1; I['Subsurface Weight'].default_value=.12; I['Subsurface Scale'].default_value=.03
    return m

def siatka(nu,nv,zamk_v=True):
    f=[(i*nv+j,i*nv+(j+1)%nv,(i+1)*nv+(j+1)%nv,(i+1)*nv+j) for i in range(nu-1) for j in range(nv if zamk_v else nv-1)]
    uv=[]
    for i in range(nu-1):
        for j in range(nv if zamk_v else nv-1): uv+=[(i/(nu-1),j/nv),(i/(nu-1),(j+1)/nv),((i+1)/(nu-1),(j+1)/nv),((i+1)/(nu-1),j/nv)]
    return f,uv
def obiekt(v,f,uv,m,par):
    me=D.meshes.new('s'); me.from_pydata(v.tolist(),[],f); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(uv,np.float32).ravel()); me.update()
    o=D.objects.new('s',me); bpy.context.collection.objects.link(o); fin(o,m,True,par); return o
gl=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))

class Slimak:
    NU,NV=110,56
    def __init__(z,loc=(0,0,0),yaw=0,skala=1):
        z.r=D.objects.new('slimak',None); bpy.context.collection.objects.link(z.r)
        z.r.location=loc; z.r.rotation_euler=(0,0,yaw); z.r.scale=(skala,)*3
        z.sk=skora(); f,uv=siatka(z.NU,z.NV); v0=z._cialo(0,0,0,1); z.cialo=obiekt(v0,f,uv,z.sk,z.r); at=z.cialo.data.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',v0.astype(np.float32).ravel())
        # muszla: spirala logarytmiczna
        z.mus=D.objects.new('mus',None); bpy.context.collection.objects.link(z.mus); z.mus.parent=z.r
        nu,nv=260,40; th=np.linspace(0,2*np.pi*4.2,nu); g=np.exp(.108*(th-th[-1])); R=.178*g; tr=.142*g
        ph=np.linspace(0,2*np.pi,nv,endpoint=False); V=np.zeros((nu,nv,3))
        ax=-(1-g)*.135   # skręt wysuwa się w bok
        for i in range(nu):
            rr=R[i]+tr[i]*1.0*np.cos(ph); y=ax[i]+tr[i]*1.18*np.sin(ph); a=-th[i]+th[-1]-.95
            V[i]=np.stack([rr*np.cos(a),y,rr*np.sin(a)],1)
        f,uv=siatka(nu,nv); z.shell=obiekt(V.reshape(-1,3),f,uv,muszla_mat(),z.mus)
        sol=z.shell.modifiers.new('g','SOLIDIFY'); sol.thickness=.012; sol.offset=0
        # wałek płaszcza przy wylocie muszli
        a=-.95; c=np.array([R[-1]*np.cos(a),0,R[-1]*np.sin(a)]); pts=[]
        for p in ph[::3]: pts.append(tuple(c+np.array([np.cos(a)*np.cos(p)*tr[-1],np.sin(p)*tr[-1]*1.18,np.sin(a)*np.cos(p)*tr[-1]])))
        tube(pts,.020,mat('#c49a72',.35,coat=.6,sss=.3,bump=.4,bscale=60),par=z.mus,cyc=True)
        z.mus.location=(-.13,.0,.33); z.mus.rotation_euler=(-.20,.0,.10)
        # czułki i oczy
        z.st=[tube([(0,0,i*.1) for i in range(6)],.021,mat('#b08d6d',.4,coat=.6,sss=.35,bump=.5,bscale=90),radii=[1.35,1.05,.85,.75,.75,.8],par=z.r) for _ in(0,1)]
        z.male=[tube([(0,0,i*.1) for i in range(4)],.016,mat('#b08d6d',.4,coat=.6,sss=.35,bump=.5,bscale=90),radii=[1.25,1,.85,.5],par=z.r) for _ in(0,1)]
        z.oko=[];z.pow=[];z.dol=[]
        for _ in(0,1):
            e=D.objects.new('oko',None); bpy.context.collection.objects.link(e); e.parent=z.r
            ball((0,0,0),.052,mat('#fffaf0',.12,coat=1),par=e); ball((.034,0,0),.0275,mat('#17120f',.08,coat=1),sc=(.75,1,1),par=e); ball((.0525,-.011,.013),.0062,mat('#ffffff',.2,emit=1.5),par=e)
            hs=[]
            for zn in(1,-1):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=.0565,segments=40,ring_count=24); h=bpy.context.object
                import bmesh; bm=bmesh.new(); bm.from_mesh(h.data); bmesh.ops.delete(bm,geom=[q for q in bm.verts if q.co.z<-.001],context='VERTS'); bm.to_mesh(h.data); bm.free()
                fin(h,mat('#a07d5f',.4,coat=.5,sss=.3,bump=.4,bscale=90),True,e); h.modifiers.new('g','SOLIDIFY').thickness=.006; hs.append(h)
            z.oko.append(e); z.pow.append(hs[0]); z.dol.append(hs[1])
        # usta
        z.usta=tube([(0,-.03,0),(0,0,0),(0,.03,0)],.0055,mat('#4a2f22',.5),par=z.r)
        z.poza()
    def _os(z,s,faza,skret,szyja):
        """oś ciała: s 0 ogon..1 głowa"""
        x=-.62+1.20*s; fal=.012*np.sin(2*np.pi*(s*2.2-faza)); x=x+fal
        y=skret*gl(.55,1,s)*.22
        sz=gl(.70,.97,s)*.20*szyja
        return x,y,sz
    def _cialo(z,faza,skret,szyja_d,szyja,sciag=0):
        s=np.linspace(0,1,z.NU); ph=np.linspace(0,2*np.pi,z.NV,endpoint=False)-np.pi/2
        x,y,podn=z._os(s,faza,skret,szyja); x=x+(-.05-x)*sciag*.55
        w=.150*np.sqrt(gl(-.02,.42,s))*(1-.36*gl(.62,.95,s)); h=.150*gl(-.05,.40,s)*(1-.10*gl(.6,1,s))+.012
        kon=np.sqrt(np.clip(1-((s-.90)/.10)**2,0,1)); k=np.where(s>.90,kon,1); w=w*np.maximum(k,.02); h2=h*np.maximum(k,.02)
        V=np.zeros((z.NU,z.NV,3)); c=np.cos(ph); d=np.sin(ph)
        for i in range(z.NU):
            stopa=1-gl(.70,.86,s[i]); prof=np.where(d<0,d*(.10*stopa+.62*(1-stopa)),d)
            sze=np.sign(c)*np.abs(c)**(.8)*(1+.24*stopa*np.exp(-((d+.25)/.35)**2))
            baza=.012*stopa+.085*(1-stopa); fr=.006*stopa*np.sin(s[i]*95+np.sign(c)*1.3)*np.exp(-((d+.2)/.2)**2)
            V[i,:,0]=x[i]; V[i,:,1]=y[i]+(w[i]+fr)*sze; V[i,:,2]=podn[i]+baza+h2[i]*prof*(1 if stopa>.5 else .92)
            V[i,:,2]=np.maximum(V[i,:,2],0)
        return V.reshape(-1,3)
    def poza(z,faza=0,skret=0,szyja=1,patrz=(0,0),powieki=(.42,.42),dolne=.0,dlug=1,rozst=1,kiw=0,usta=0,wsun=0,sciag=0,oczy_do=None):
        """patrz=(w bok,w górę) rad; powieki 0 otwarte..1 zamknięte (lewa, prawa); dlug długość czułków; kiw kołysanie; usta -1 smutne..1 uśmiech; wsun 0..1 chowa się"""
        v=z._cialo(faza,skret,0,szyja,sciag); z.cialo.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); z.cialo.data.update()
        gx,gy,gz=z._os(np.array([.93]),faza,skret,szyja); gx=float(gx[0]);gy=float(gy[0]);gz=float(gz[0])+.205-.0; gx+=(-.05-gx)*sciag*.55
        ob=skret*.75
        z.mus.location=(-.13+.006*math.sin(2*math.pi*faza),.0,.33+.004*math.sin(4*math.pi*faza)-.03*sciag); z.mus.rotation_euler=(-.20+.012*math.sin(2*math.pi*faza),0,.10)
        for q,b in enumerate((1,-1)):
            l=.30*dlug*(1-.85*wsun); k=kiw+.05*math.sin(2*math.pi*faza+q*1.7)
            kier=Vector((.42,b*.40*rozst,1)).normalized(); P0=Vector((gx-.02,gy+b*.045,gz-.045)); pts=[]
            for i in range(6):
                t=i/5; p=P0+kier*l*t+Vector((.10*t*t*l+k*.10*t*t,b*.02*math.sin(t*3),-.10*t*t*l)); pts.append(p)
            rot=Matrix.Rotation(ob,3,'Z'); cen=Vector((gx-.05,gy,0)); pts=[rot@(p-cen)+cen for p in pts]
            sp=z.st[q].data.splines[0]
            for i,p in enumerate(pts): sp.points[i].co=(*p,1)
            e=z.oko[q]; e.location=pts[-1]
            if oczy_do is not None:
                d=(z.r.matrix_basis.inverted()@Vector(oczy_do))-pts[-1]; yw=math.atan2(d.y,d.x); pt=math.atan2(d.z,math.hypot(d.x,d.y)); e.rotation_euler=(0,-pt,yw)
            else: e.rotation_euler=(0,-patrz[1],ob+patrz[0])
            e.scale=(1-.35*wsun,)*3
            z.pow[q].rotation_euler=(0,-math.radians(80-118*powieki[q]) ,0) if False else (0,math.radians(-62+97*powieki[q]),0)
            z.dol[q].rotation_euler=(0,math.radians(180+62-97*dolne),0)
            pm=Vector((gx+.045,gy+b*.045,gz-.115)); mk=[pm+Vector((.024*i,b*.010*i,-.007*i*i))*(1-.6*wsun) for i in range(4)]; mk=[rot@(p-cen)+cen for p in mk]
            sm=z.male[q].data.splines[0]
            for i,p in enumerate(mk): sm.points[i].co=(*p,1)
        us=z.usta.data.splines[0]
        for i,b in enumerate((-1,0,1)):
            p=Vector((gx+.079-.012*abs(b),gy+b*.036,gz-.088+usta*.012*(abs(b)*2-1))); p=rot@(p-cen)+cen; us.points[i].co=(*p,1)
