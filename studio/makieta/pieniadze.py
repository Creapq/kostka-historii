"""Pokój w mieszkaniu i monety do filmów-makiet: Monety (ruszane), kopiec, moneta duża, kabriolet. Wczytywać po wspolne.py i auto.py."""
def pokoj(noc=0,sciana='#3a8a8c'):
    """mieszkanie: ściana za plecami na x=-2.2, okno po prawej"""
    for i in range(16): box((.3,-3+i*.40,-.03),(5.4,.385,.06),mat(['#9c6a3c','#8d5e34','#a87545','#94643a'][i%4],.42,bump=.25,bscale=9,var=.2,coat=.2),.008)
    S=mat(sciana,.85,bump=.08,bscale=60,var=.05); box((-2.25,0,1.6),(.1,7,3.2),S,0); box((-2.18,0,.09),(.05,7,.18),mat('#f3eee2',.5),.01)
    box((-2.17,1.15,1.65),(.06,1.25,1.5),mat('#f3eee2',.5),.02); box((-2.14,1.15,1.65),(.03,1.08,1.33),mat('#16264d' if noc else '#bfe3ff',.3,emit=.5 if noc else 2.4),0); box((-2.10,1.15,1.65),(.04,.04,1.33),mat('#f3eee2',.5),0); box((-2.10,1.15,1.75),(.04,1.08,.04),mat('#f3eee2',.5),0)
    for y in(.42,1.88): tube([(-2.0+.03*math.sin(q*2),y+.05*math.sin(q*5),2.62-q*.42) for q in range(7)],.13,mat('#e07a4a',.8,sheen=.5))
    box((-1.95,-1.35,.42),(.5,1.3,.84),mat('#5b3a22',.5,bump=.3,bscale=14,var=.2),.02)
    for q in(-1.68,-1.02): box((-1.69,q,.42),(.03,.58,.66),mat('#6d4729',.5,bump=.3,bscale=14),.02); ball((-1.66,q+(.2 if q<-1.3 else -.2),.5),.025,mat('#d8b25a',.3,metal=1))
    r=random.Random(4)
    for q in range(8): box((-1.95,-1.86+q*.065,.98+.02*(q%3)),(.24,.055,.28+.04*(q%3)),mat(['#c8452f','#e6b23c','#2d5f8a','#efe6d2','#5a8a4a'][q%5],.6),.006)
    lathe([(0,0),(.10,0),(.13,.12),(.10,.2),(.09,.2)],mat('#e9dcc3',.4,coat=.4),(-1.95,-.92,.84))
    for q in range(9): a=q*.7; tube([(-1.95,-.92,1.0),(-1.95+.10*math.cos(a),-.92+.10*math.sin(a),1.25+.05*(q%3)),(-1.95+.26*math.cos(a),-.92+.26*math.sin(a),1.32+.10*(q%3))],.022,mat('#3f7d3f',.5,sheen=.2),radii=[.4,1.6,.2])
    box((-2.17,-1.35,2.0),(.04,.72,.56),mat('#d8b25a',.4,metal=.6),.02); box((-2.145,-1.35,2.0),(.02,.62,.46),mat('#f1e3c0',.7),0); ball((-2.13,-1.2,2.06),.09,mat('#e4572e',.7),sc=(.1,1,1)); box((-2.13,-1.35,1.86),(.015,.62,.18),mat('#2b6f8f',.7),0); bok_pokoju(sciana)
def bok_pokoju(sciana):
    box((.3,2.65,1.6),(5.4,.1,3.2),mat(sciana,.85,bump=.08,bscale=60,var=.05),0); box((.3,2.58,.09),(5.4,.05,.18),mat('#f3eee2',.5),.01)
    for x,z_,w_,h_,k in((-.75,1.75,.62,.8,'#e6b23c'),(.15,1.95,.5,.5,'#c8452f'),(.95,1.7,.6,.78,'#4b8a4f')): box((x,2.57,z_),(w_,.05,h_),mat('#5b3a22',.4),.01); box((x,2.54,z_),(w_-.1,.02,h_-.1),mat('#f4ecd8',.7),0); ball((x-.03,2.525,z_+.02),min(w_,h_)*.24,mat(k,.7),sc=(1,.06,1)); box((x+.04,2.52,z_-h_*.22),(w_*.6,.012,h_*.14),mat('#2b6f8f',.7),0)
    box((-.1,2.25,.24),(1.7,.6,.30),mat('#c96a45',.9,bump=.3,bscale=80,sheen=.4),.08); box((-.1,2.47,.55),(1.7,.22,.55),mat('#c96a45',.9,bump=.3,bscale=80,sheen=.4),.09); [box((x,2.25,.38),(.22,.62,.40),mat('#b85d3b',.9,bump=.3,bscale=80,sheen=.4),.09) for x in(-.95,.75)]; [box((x,2.32,.52),(.36,.14,.34),mat(k,.9,bump=.3,bscale=60,sheen=.4),.06,rot=(-.25,.1,0)) for x,k in((-.6,'#e6b23c'),(.35,'#2f7d86'))]
def swiatlo_pokoj(e=1): light('AREA',(2.2,-2.2,2.9),(0,0,.4),'#ffdfb0',120*e,1.3); light('AREA',(-1.6,1.2,2.2),(.5,0,.3),'#9fd0ff',60*e,1.1); light('AREA',(1.0,2.6,2.0),(0,0,.5),'#ffc98f',45*e,1)

MIEDZ=('#d8a23c','#c98d2e','#e6b650','#b97c2a','#dca945')
def metal_kol(met=.55,rough=.3):
    m=matkol(rough,0,10,var=.06); next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=met; return m
def krazek(r=.03,g=.007,n=12):
    V=[(0,0,g*.3)];F=[]
    for rr,z in((.78,g*.3),(.84,g),(1,g*.8),(1,-g*.8),(.84,-g)): V+=[(r*rr*math.cos(2*math.pi*i/n),r*rr*math.sin(2*math.pi*i/n),z) for i in range(n)]
    for i in range(n):
        j=(i+1)%n; F.append((0,1+i,1+j)); [F.append((1+q*n+i,1+(q+1)*n+i,1+(q+1)*n+j,1+q*n+j)) for q in range(4)]
    F.append(tuple(1+4*n+i for i in range(n))[::-1]); return np.array(V),F
def obrocone(V,P,kier,th,rz):
    """wierzchołki N monet: obrót o rz wokół Z, przechył th wokół poziomej osi o kierunku kier, przesunięcie P"""
    N=len(P); c,s_=np.cos(rz)[:,None],np.sin(rz)[:,None]; X=V[None,:,0]*c-V[None,:,1]*s_; Y=V[None,:,0]*s_+V[None,:,1]*c; Z=np.repeat(V[None,:,2],N,0)
    a,b=np.cos(kier)[:,None],np.sin(kier)[:,None]; u=X*a+Y*b; v=-X*b+Y*a; ct,st=np.cos(th)[:,None],np.sin(th)[:,None]; v2=v*ct-Z*st; Z=v*st+Z*ct; return np.stack([u*a-v2*b,u*b+v2*a,Z],-1)+P[:,None,:]
class Monety:
    """N monet jako jedna siatka; ustaw(P,kier,th,rz) przesuwa je w każdej klatce"""
    def __init__(z,N,r=.03,m=None,seed=1,g=None,n=12):
        z.N=N; z.rg=np.random.default_rng(seed); z.V,F=krazek(r,g or r*.2,n); z.kier=z.rg.uniform(0,6.28,N); z.rz=z.rg.uniform(0,6.28,N); k=len(z.V); me=D.meshes.new('mo'); me.from_pydata(np.zeros((N*k,3)).tolist(),[],[tuple(q+i*k for q in f) for i in range(N) for f in F])
        a=me.attributes.new('kol','FLOAT_COLOR','POINT'); K=np.ones((N,k,4),np.float32); K[...,:3]=kolory(MIEDZ,N,.1)[:,None,:]; a.data.foreach_set('color',K.ravel()); z.o=D.objects.new('mo',me); bpy.context.collection.objects.link(z.o); fin(z.o,m or metal_kol(),False)
    def ustaw(z,P,th=None,kier=None,rz=None):
        v=obrocone(z.V,np.asarray(P,float),z.kier if kier is None else kier,np.zeros(z.N) if th is None else th,z.rz if rz is None else rz); z.o.data.vertices.foreach_set('co',v.astype(np.float32).ravel()); z.o.data.update()
def kopiec(zf,x,y,N,r=.03,seed=1,spod=70,tilt=.45,maska=None,n=12):
    """zastygła sterta: powierzchnia zf(X,Y) (wektorowo) przykryta monetami"""
    rg=np.random.default_rng(seed); P_=np.stack([rg.uniform(*x,N),rg.uniform(*y,N)],1); Z=zf(P_[:,0],P_[:,1]); ok=Z>-.038 if maska is None else maska(P_[:,0],P_[:,1]); P_=P_[ok]; Z=Z[ok]; N=len(P_); M=Monety(N,r,seed=seed,n=n); h=.02; gx=(zf(P_[:,0]+h,P_[:,1])-Z)/h; gy=(zf(P_[:,0],P_[:,1]+h)-Z)/h
    th=np.arctan(np.hypot(gx,gy))*.8; kier=np.arctan2(gx,-gy)+rg.normal(0,.5,N); th=th+rg.uniform(-tilt,tilt,N); M.ustaw(np.stack([P_[:,0],P_[:,1],Z+rg.uniform(0,r*.7,N)],1),th,kier)
    X=np.linspace(*x,spod); Y=np.linspace(*y,spod); XX,YY=np.meshgrid(X,Y); ZZ=zf(XX,YY)-r*.15; V=np.stack([XX,YY,ZZ],-1).reshape(-1,3); F=[(j*spod+i,j*spod+i+1,(j+1)*spod+i+1,(j+1)*spod+i) for j in range(spod-1) for i in range(spod-1)]; me=D.meshes.new('ko'); me.from_pydata(V.tolist(),[],F); o=D.objects.new('ko',me); bpy.context.collection.objects.link(o); fin(o,mat('#8a5d1e',.5,metal=.4,bump=1,bscale=60,var=.3)); e=pusty(); o.parent=e; M.o.parent=e; e['n']=N; return e,M
def deszcz(M,P,T,t,v=3.2,th=None,kon=.4):
    """monety M spadają na miejsca P, lądują w chwilach T"""
    d=np.clip(T-t,0,None); Q=np.array(P,float); Q[:,2]+=v*d+2.0*d*d; M.ustaw(Q,(th if th is not None else M.rg.uniform(0,0,M.N))+d*9,None,M.rz+d*3)
def moneta_duza(par=None,r=.3,licz='1'):
    e=pusty(par); g=r*.11; A=mat('#dba43a',.24,metal=.75,bump=.08,bscale=30); B=mat('#8a4f12',.38,metal=.6)
    o=lathe([(0,-g*.6),(r*.82,-g*.6),(r*.86,-g),(r*.97,-g),(r,-g*.8),(r,g*.8),(r*.97,g),(r*.86,g),(r*.82,g*.6),(0,g*.6)],A,par=e,seg=96); napis(licz,(0,r*.12,g*.6),r*1.35,B,rot=(0,0,0),gl_=g*.35,par=e); napis('GROSZ',(0,-r*.56,g*.6),r*.30,B,rot=(0,0,0),gl_=g*.3,par=e); return e
def kabriolet(loc=(0,0,0),yaw=0,kol='#d8382b'):
    a=Auto(loc,yaw,kol,0,0); bpy.context.view_layer.update()
    for o in list(a.b.children):
        if o.type in('MESH','CURVE') and max((o.matrix_basis@Vector(c)).z for c in o.bound_box)>1.1: D.objects.remove(o)
    tafla([(.45,-.47,.69),(.45,.47,.69),(.24,.43,1.02),(.24,-.43,1.02)],mat('#bcd6e4',.05,alpha=.10),a.b); tube([(.44,-.49,.68),(.24,-.45,1.02),(.24,0,1.04),(.24,.45,1.02),(.44,.49,.68)],.020,mat('#dfe4e8',.15,metal=1),par=a.b); box((-.86,0,.74),(.26,.86,.12),mat('#2b2018',.8,bump=.3),.05,par=a.b); return a
