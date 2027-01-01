"""Tunel, dziura w ziemi, woda, przekrój Ziemi, wieloryb i skafander do filmów-makiet. Wczytywać po wspolne.py i auto.py."""
def krople_V(): bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); return dane(bpy.context.object)
class Roj:
    """N małych brył ruszanych w każdej klatce: ustaw(P,skala)"""
    def __init__(z,N,kol,m=None,seed=1,VF=None):
        V,F=VF or krople_V(); z.V=np.array(V,float); z.N=N; z.o=rozsiej(V,F,np.zeros((N,3)),np.ones((N,3))*.01,np.zeros(N),kolory(kol,N,.08),m or matkol(.12,0,10,coat=1,var=.02)); z.rg=np.random.default_rng(seed)
    def ustaw(z,P,sk): sk=np.asarray(sk,float); sk=np.broadcast_to(sk if sk.size==1 else sk.reshape(z.N,-1),(z.N,3)); v=z.V[None]*sk[:,None]+np.asarray(P)[:,None]; z.o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); z.o.data.update()
class Tunel:
    """szyb wzdłuż Z; przesun(z) przewija go w pętli co OKR"""
    OKR=4.0
    def __init__(z,r=1.25,dol=-16,gora=12,kol=('#6b4a30','#7d5a3a','#5a3d28','#8a6a48'),zar=None,ile=230,seed=1,sila=2.0,tlo=None,wiel=(.10,.26)):
        z.r=pusty(); rg=np.random.default_rng(seed); O=z.OKR; n=int((gora-dol)/O)+2; z.dol=dol; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1); V,F=dane(bpy.context.object); V=np.array(V); V*=(1+.16*np.sin(V[:,0]*5+1)*np.cos(V[:,1]*6)+.12*np.sin(V[:,2]*7))[:,None]
        a=rg.uniform(0,6.283,ile); zz=rg.uniform(0,O,ile); sk=rg.uniform(*wiel,(ile,1))*rg.uniform(.7,1.3,(ile,3)); rr=r+rg.uniform(.0,.12,ile); gor=rg.random(ile)<(.22 if zar else 0)
        for maska,m in((~gor,matkol(.85,.9,14,var=.4)),(gor,mat(zar,.5,emit=sila) if zar else None)):
            if m is None or not maska.any(): continue
            k=int(maska.sum()); P_=np.concatenate([np.stack([rr[maska]*np.cos(a[maska]),rr[maska]*np.sin(a[maska]),zz[maska]+dol+O*i],1) for i in range(n)]); o=rozsiej(V,F,P_,np.tile(sk[maska],(n,1)),np.tile(a[maska],n),np.tile(kolory(kol,k,.15),(n,1)),m); o.parent=z.r
        w=lathe([(r+.16,dol),(r+.16,gora+2*O)],mat(tlo or kol[2],.95,bump=1,bscale=6,var=.3),par=z.r)
    def przesun(z,x): z.r.location.z=-(-x%z.OKR) if x<0 else x%z.OKR-z.OKR
def smugi(N,r,kol='#fff3d0',sila=1.6,seed=2,dl=.8):
    """kreski pędu w tunelu"""
    V,F=dane(box((0,0,0),(1,1,1),None,0)); return Roj(N,(kol,),mat(kol,.5,emit=sila),seed,(V,F))
def smug_ust(S,t,v,r,dl,z0=-9,z1=5,zn=1):
    rg=np.random.default_rng(7); a=rg.uniform(0,6.283,S.N); rr=rg.uniform(.72,.97,S.N)*r; f=rg.uniform(0,1,S.N); zz=z0+((f*(z1-z0)+zn*v*t)%(z1-z0)); S.ustaw(np.stack([rr*np.cos(a),rr*np.sin(a),zz],1),np.stack([np.full(S.N,.006)]*2+[np.full(S.N,dl)],1))
def skafander(l,z=None,szklo_=1):
    """pomarańczowy skafander: kula hełmu, kołnierz, butle, pasy; ludzik powinien mieć bluzę i spodnie w tym samym kolorze"""
    M=mat('#d9dee4',.25,metal=.6); C=mat('#2b2f36',.6); obrecz(.135,.030,M,l.bio,'z').location=(0,0,.285)
    h=ball((0,0,.165),.262,mat('#cfe8ff',.02,alpha=.09,coat=1),par=l.gl); h.visible_shadow=False; o=obrecz(.262,.012,M,l.gl,'y'); o.location=(-.02,0,.165); o.scale=(1,1,1); o.rotation_euler=(0,0,math.pi/2)
    l.butle=[]; n0=nazwy()
    for q in(1,-1): lathe([(0,-.13),(.05,-.12),(.06,-.08),(.06,.08),(.05,.12),(0,.13)],mat('#f4f4f0',.3,coat=.6),(-.155,q*.062,.12),par=l.bio); cyl((-.155,q*.062,.265),.018,.04,M,par=l.bio)
    for q in(1,-1): tube([(.10,q*.07,.02),(.108,q*.075,.12),(.06,q*.085,.24)],.012,C,par=l.bio)
    l.butle=[]
    for o in D.objects:
        if o.name not in n0 and o.location.x<-.1: l.butle.append(o)
    box((.115,0,.13),(.03,.085,.06),M,.008,par=l.bio); [ball((.132,-.022+.022*q,.135),.008,mat(k,.3,emit=2),par=l.bio) for q,k in enumerate(('#ff4a3a','#ffd23a','#4aff7a'))]; lz=ball((.03,0,.44),.030,mat('#fff4cf',.2,emit=5),par=l.gl)
    return h
def ziemia_z_dziura(R=.85,zas=16,kol=('#5f9440','#7fa845','#6b9a3c','#d9b84a'),trawa=7000,seed=3,wys=None,pola=1):
    """płaska okolica z okrągłą dziurą w (0,0); wysokość 0"""
    nr,nt=90,128; rr=R*(zas/R)**np.linspace(0,1,nr); th=np.linspace(0,2*math.pi,nt,endpoint=False); RR,TT=np.meshgrid(rr,th,indexing='ij'); X=RR*np.cos(TT); Y=RR*np.sin(TT); Z=.03*np.sin(X*2+Y)*np.clip((RR-R)/1.5,0,1)+.05*np.exp(-((RR-R-.12)/.12)**2)*(1+.5*np.sin(TT*9))
    pal=np.array([lin(h)[:3] for h in kol]); idx=((np.floor(X/2.6+.2)+2*np.floor(Y/3.1+.4))%len(kol)).astype(int); idx=np.where(RR<3.2,0,idx); C=pal[idx]; C=np.where((RR<R+.16)[...,None],np.array(lin('#6b4a30')[:3]),C); V=np.stack([X,Y,Z],-1).reshape(-1,3); F=[(i*nt+j,(i+1)*nt+j,(i+1)*nt+(j+1)%nt,i*nt+(j+1)%nt) for i in range(nr-1) for j in range(nt)]; me=D.meshes.new('z'); me.from_pydata(V.tolist(),[],F); a=me.attributes.new('kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([C.reshape(-1,3),np.ones((nr*nt,1))],1).astype(np.float32).ravel()); o=D.objects.new('z',me); bpy.context.collection.objects.link(o); fin(o,matkol(.9,.7,20,var=.3),True)
    rg=np.random.default_rng(seed); a=rg.uniform(0,6.283,trawa); q=R+.10+np.abs(rg.normal(0,1.0,trawa)); trawa3(np.stack([q*np.cos(a),q*np.sin(a),np.full(trawa,.01)],1),.14)
    V,F=krople_V(); n=150; a=rg.uniform(0,6.283,n); q=R+rg.uniform(-.06,.16,n); rozsiej(V,F,np.stack([q*np.cos(a),q*np.sin(a),rg.uniform(-.06,.05,n)],1),rg.uniform(.03,.10,(n,3)),a,kolory(('#6b4a30','#7d5a3a','#8a7a66'),n,.15),matkol(.9,.8,12,var=.3)); return o
def wiatrak(loc,sk=1,yaw=0):
    """wiatrak koźlak; zwraca (korpus, śmigła do kręcenia wokół X)"""
    n0=nazwy(); W=mat('#6b452a',.75,bump=.6,bscale=16,var=.3); DK=mat('#3f2a1c',.8,bump=.5,bscale=16,var=.2); P=mat('#efe6d2',.7); profil([(-.5,.55),(.5,.55),(.44,1.75),(0,2.35),(-.44,1.75)],-.45,.45,W,.01); [box((.0,0,.62+.14*i),(1.0-.008*i,.915,.012),DK,0) for i in range(8)]
    for q in(1,-1): box((0,q*.235,2.07),(1.12,.66,.05),DK,.01,rot=(-q*.92*0,0,0)) if 0 else None
    me=D.meshes.new('d'); me.from_pydata([(-.56,-.5,1.66),(-.56,.5,1.66),(0,-.5,2.42),(0,.5,2.42),(.56,-.5,1.66),(.56,.5,1.66)],[],[(0,1,3,2),(2,3,5,4)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,DK,False); q.modifiers.new('g','SOLIDIFY').thickness=.05
    for a in(.78,2.35,3.93,5.5): tube([(.55*math.cos(a),.55*math.sin(a),0),(.1*math.cos(a),.1*math.sin(a),.6)],.05,DK)
    box((.505,0,.95),(.02,.26,.5),DK,.01); [box((.49,y,1.45),(.03,.2,.2),P,.01) for y in(-.2,.2)]; S=pusty(None,(.60,0,1.72)); cyl((0,0,0),.07,.16,DK,rot=(0,math.pi/2,0),par=S)
    for i in range(4):
        e=pusty(S); e.rotation_euler=(i*math.pi/2+.4,0,0); box((.05,0,.72),(.035,.045,1.4),DK,.005,par=e); box((.045,.14,.85),(.012,.24,1.05),P,.004,par=e); [box((.056,.14,.38+.155*j),(.010,.25,.014),DK,0,par=e) for j in range(7)]; [box((.056,.03+.11*j,.85),(.010,.014,1.05),DK,0,par=e) for j in range(3)]
    e=pusty(None,loc); e.scale=(sk,)*3; e.rotation_euler=(0,0,yaw); grupa(n0,e); return e,S
def tablica(loc,t,yaw=0,pod=None,sk=1,w=.95):
    n0=nazwy(); cyl((0,0,.35),.022,.8,mat('#9aa3ad',.4,metal=.7)); h=.26 if not pod else .44; box((.03,0,.82),(.03,w,h),mat('#1f8a4c',.4,coat=.3),.03); box((.042,0,.82),(.012,w-.05,h-.05),mat('#ffffff',.5),.02); box((.046,0,.82),(.012,w-.08,h-.08),mat('#1f8a4c',.4),.02); napis(t,(.056,0,.82+(.09 if pod else 0)),.15,mat('#ffffff',.5,emit=.3),gl_=.002)
    if pod: napis(pod,(.056,0,.72),.13,mat('#ffe14a',.5,emit=.4),gl_=.002)
    e=pusty(None,loc); e.scale=(sk,)*3; e.rotation_euler=(0,0,yaw); grupa(n0,e); return e
def wieloryb(sk=1):
    """przód w +X"""
    e=pusty(); G=mat('#3f6f96',.3,coat=.7,bump=.15,bscale=20); B=mat('#e6eef2',.35,coat=.5)
    c=ball((0,0,0),.5,G,sc=(1.55,1,.92),par=e); ball((.06,0,-.075),.485,B,sc=(1.50,.985,.86),par=e); [tube([(.79-.05*abs(y)*8*abs(y),y,-.16-.02*abs(y)),(.35,y*1.15,-.43),(-.2,y,-.48)],.006,mat('#b9c8d2',.5),par=e) for y in(-.2,-.12,-.04,.04,.12,.2)]
    tube([(-.55,0,.03),(-.95,0,.12),(-1.2,0,.34)],.17,G,radii=[1.5,.8,.35],par=e)
    for q in(1,-1): ball((-1.27,q*.22,.40),.24,G,sc=(.55,1.1,.16),rot=(0,0,-q*.5),par=e); ball((.15,q*.55,-.22),.26,G,sc=(.6,1.2,.16),rot=(q*.5,0,-q*.5),par=e); ball((.58,q*.335,.06),.062,mat('#fffdf8',.15,coat=1),par=e); ball((.625,q*.365,.065),.034,mat('#14110f',.1,coat=1),par=e)
    tube([(.755,-.20,-.05),(.80,0,-.09),(.755,.20,-.05)],.010,mat('#22384a',.5),par=e); e.scale=(sk,)*3; return e
def ryba(kol='#ff8a2a',sk=.1):
    e=pusty(); M=mat(kol,.3,coat=.8); ball((0,0,0),1,M,sc=(1.3,.5,.85),par=e); ball((-1.45,0,0),.55,M,sc=(.7,.16,1.1),par=e); ball((0,0,.85),.4,M,sc=(1,.12,.6),par=e)
    for q in(1,-1): ball((.75,q*.36,.2),.2,mat('#fffdf8',.2,coat=1),par=e); ball((.84,q*.46,.2),.11,mat('#14110f',.1,coat=1),par=e)
    e.scale=(sk,)*3; return e
class Woda:
    """okrągła tafla (lub czoło wody), fale i piana liczone w każdej klatce: ustaw(fz), fz(X,Y)->(Z, piana 0..1)"""
    def __init__(z,r0,r1,nr=70,nt=120,kol='#1583c4',gl='#0b4f8f'):
        rr=np.linspace(r0,r1,nr); th=np.linspace(0,2*math.pi,nt,endpoint=False); RR,TT=np.meshgrid(rr,th,indexing='ij'); z.R,z.T=RR,TT; z.X=RR*np.cos(TT); z.Y=RR*np.sin(TT); F=[(i*nt+j,(i+1)*nt+j,(i+1)*nt+(j+1)%nt,i*nt+(j+1)%nt) for i in range(nr-1) for j in range(nt)]; me=D.meshes.new('w'); me.from_pydata(np.stack([z.X,z.Y,0*z.X],-1).reshape(-1,3).tolist(),[],F); me.attributes.new('kol','FLOAT_COLOR','POINT'); z.o=D.objects.new('w',me); bpy.context.collection.objects.link(z.o); fin(z.o,matkol(.14,.25,9,coat=.35,var=.12),True); z.a=np.array(lin(kol)[:3]); z.b=np.array(lin(gl)[:3]); z.p=np.array(lin('#f2fbff')[:3])
    def ustaw(z,fz):
        Z,p=fz(z.X,z.Y,z.R,z.T); p=np.clip(p,0,1)[...,None]; h=np.clip((Z-Z.min())/(np.ptp(Z)+1e-6),0,1)[...,None]; C=(z.b*(1-h)+z.a*h)*(1-p)+z.p*p; me=z.o.data; me.vertices.foreach_set('co',np.stack([z.X,z.Y,Z],-1).astype(np.float32).ravel()); me.attributes['kol'].data.foreach_set('color',np.concatenate([C,np.ones(C.shape[:2]+(1,))],-1).astype(np.float32).ravel()); me.update()
def globus(par=None):
    """Ziemia przecięta na pół (płaszczyzna cięcia x=0 w stronę +X), warstwy i szyb wzdłuż Z; promień 1. Zwraca (e, kulka skoczka)"""
    e=pusty(par); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=128,ring_count=96); o=bpy.context.object; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if math.hypot(v.co.x,v.co.y)>1e-4 and abs(math.atan2(v.co.y,v.co.x))<math.radians(59.8)],context='VERTS'); bm.to_mesh(o.data); bm.free(); rg=np.random.default_rng(6); V=np.array([v.co for v in o.data.vertices]); n=sum(a*np.sin(V@k+f) for a,k,f in [(1/(1+.35*i),rg.normal(0,2.2+.9*i,3),rg.uniform(0,6)) for i in range(7)]); l=(n+1.1*V[:,2]>.35)&(V[:,2]>-.55); C=np.where(l[:,None],np.array(lin('#5f9a45')[:3]),np.array(lin('#1f78c0')[:3])); C[V[:,2]>.93]=lin('#5f9a45')[:3]; V=V*(1+.018*l)[:,None]; o.data.vertices.foreach_set('co',V.ravel()); a=o.data.attributes.new('kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([C,np.ones((len(C),1))],1).astype(np.float32).ravel()); fin(o,matkol(.45,.3,8,coat=.4,var=.1),True,e)
    g=pusty(e); g.rotation_euler=(0,0,0)   # od tego miejsca +X = środek wycięcia
    for i,(r,k,em) in enumerate(((1.0,'#6b4a30',0),(.965,'#b5401f',.15),(.78,'#d9551a',.35),(.545,'#f08a1a',.6),(.19,'#ffe08a',1.6))):
        for q in(0,1):
            o_=.003+.006*i; n=72; A=[(r*math.cos(x),r*math.sin(x)) for x in np.linspace(-math.pi/2,math.pi/2,n)]; c_,s_=math.cos(math.radians(60)),math.sin(math.radians(60))*(1 if q else -1); V=[(a*c_+o_,a*s_,z) for a,z in A]; me=D.meshes.new('s'); me.from_pydata(V,[],[tuple(range(n))]); o=D.objects.new('s',me); bpy.context.collection.objects.link(o); fin(o,mat(k,.7,emit=em,bump=.5,bscale=14,var=.15),False,e)
    box((.05,0,0),(.03,.06,2.06),mat('#1a1210',.9),.006,par=g); [box((.06,q*.036,0),(.03,.013,2.06),mat('#fff1c4',.5,emit=1.0),.004,par=g) for q in(1,-1)]; k=ball((.12,0,1),.055,mat('#ff7a1f',.3,emit=.8,coat=1),par=g); z=pusty(par); e.parent=z; return z,k
def gwiazdy(N=500,seed=3):
    rg=np.random.default_rng(seed); d=rg.normal(0,1,(N,3)); d/=np.linalg.norm(d,axis=1)[:,None]; V,F=dane(box((0,0,0),(1,1,1),None,0)); return rozsiej(V,F,d*30,np.repeat(rg.uniform(.03,.09,(N,1)),3,1),np.zeros(N),kolory(('#ffffff',),N,.1),mat('#ffffff',.5,emit=3))
