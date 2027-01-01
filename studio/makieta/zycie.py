"""Ludzie i rzeczy codzienne do filmów-makiet: kobieta, broda, telefon, mikrofon, stół, drzwi, biuro, dentysta, wanna, przyciski, waga, tłum, zniknięcie.
Wczytywać po wspolne.py, auto.py, otchlan.py (Roj) i pieniadze.py."""
def okulary_(l,C=None):
    C=C or mat('#2a2d33',.3)
    for b in(1,-1): o=obrecz(.052,.006,C,l.gl,'x'); o.location=(.197,b*.066,.183)
    tube([(.196,-.022,.185),(.20,0,.19),(.196,.022,.185)],.005,C,par=l.gl)
def kobieta(bluza='#e0567f',spodnie='#3a3550',wlosy='#7a3a1c',siwa=0,okulary=0,dlugie=1,**k):
    K='#d8d5cf' if siwa else wlosy; l=Ludzik(bluza=bluza,spodnie=spodnie,wlosy=K,kaptur=False,**k); W=mat(K,.5,bump=.5,bscale=25)
    if dlugie:
        for b in(1,-1): tube([(-.03,b*.17,.24),(-.02,b*.205,.12),(-.01,b*.20,0),(.0,b*.175,-.10)],.06,W,radii=[.7,1.1,1.0,.35],par=l.gl)
        ball((-.11,0,.08),.15,W,sc=(.6,1.15,1.35),par=l.gl)
    else: ball((-.10,0,.40),.095,W,par=l.gl)
    if okulary: okulary_(l)
    return l
def babcia(): 
    l=kobieta('#7d5aa6','#4a3b52',siwa=1,okulary=1,dlugie=0); tube([(.02+.10*math.cos(a),.125*math.sin(a),.265+.012*math.cos(a)) for a in np.linspace(0,6.1,16)],.014,mat('#f6f1e6',.5,coat=.5),par=l.bio); [ball((.03,b*.19,.085),.015,mat('#d8b25a',.2,metal=1),par=l.gl) for b in(1,-1)]; return l
def garnitur(l,kraw='#c8232c'):
    box((.108,0,.19),(.02,.06,.14),mat('#f6f6f2',.6),.006,rot=(0,-.18,0),par=l.bio); box((.122,0,.17),(.012,.022,.13),mat(kraw,.5),.004,rot=(0,-.18,0),par=l.bio); return l
def agent(): return garnitur(Ludzik(bluza='#1b1e25',spodnie='#14161b',wlosy='#15120f',okulary=True,kaptur=False))
def broda(l,kol='#4a2c1a',dl=1.0):
    W=mat(kol,.6,bump=.9,bscale=28); g=pusty(l.gl); ball((.085,0,.005),.13,W,sc=(.80,1.16,.62),par=g); ball((.10,0,-.055*dl),.095,W,sc=(.75,1.0,1.25*dl),par=g)
    for b in(1,-1): ball((.055,b*.135,.065),.062,W,sc=(.75,.7,1.25),par=g); tube([(.182,b*.003,.112),(.178,b*.036,.104),(.160,b*.072,.072)],.015,W,radii=[1,.95,.5],par=g)
    for i in range(9): a=-1.1+i*.275; tube([(.085+.075*math.cos(a),.13*math.sin(a),.0),(.10+.07*math.cos(a),.11*math.sin(a),-.07*dl),(.11+.04*math.cos(a),.06*math.sin(a),-.15*dl)],.020,W,radii=[1,.9,.15],par=g)
    return g
def telefon(txt='MAMA',tlo='#1fae5a',sk=1,par=None):
    e=pusty(par); e.scale=(sk,)*3; box((0,0,0),(.022,.20,.40),mat('#15171c',.2,coat=1),.018,par=e); box((.0125,0,0),(.004,.182,.375),mat(tlo,.4,emit=1.1),.006,par=e); W=mat('#ffffff',.4,emit=1.6)
    napis(txt,(.018,0,.10),.055 if len(txt)<6 else .04,W,par=e,gl_=.001); cyl((.016,-.045,-.11),.026,.004,mat('#ff3b30',.4,emit=1.2),rot=(0,math.pi/2,0),par=e); cyl((.016,.045,-.11),.026,.004,mat('#4cff7a',.4,emit=1.2),rot=(0,math.pi/2,0),par=e); ball((.016,0,.015),.035,W,sc=(.1,1,1),par=e); return e
def mikrofon(loc=(0,0,0),h=.34,par=None):
    e=pusty(par,loc); C=mat('#22252c',.3,metal=.7); cyl((0,0,.012),.09,.024,C,par=e); tube([(0,0,.02),(0,0,h*.6),(-.03,0,h*.85),(-.06,0,h)],.010,C,par=e); ball((-.085,0,h+.035),.05,mat('#8e949c',.3,metal=.9,bump=1,bscale=90),sc=(1,1,1.1),par=e); cyl((-.065,0,h-.01),.036,.05,mat('#c8232c',.4,coat=.5),par=e); return e
def stol(kol='#7a4a28',obrus=None):
    box((.05,0,.40),(1.1,2.1,.08),mat(kol,.35,bump=.25,bscale=8,var=.25,coat=.4),.02); [box((x,y,.18),(.08,.08,.36),mat('#5d3216',.5),.01) for x in(-.40,.50) for y in(-.95,.95)]
    if obrus: box((.05,0,.445),(1.0,1.9,.012),mat(obrus,.85,bump=.3,bscale=90,sheen=.4),.005)
def serce(r,m,par=None,loc=(0,0,0)):
    V=[];F=[];n=40;q=12
    for i in range(q+1):
        f=math.pi*i/q
        for j in range(n): a=2*math.pi*j/n; x=16*math.sin(a)**3/17; y=(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17; V.append((r*.42*math.cos(f),r*x*math.sin(f),r*y*math.sin(f)))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(q) for j in range(n)]; me=D.meshes.new('se'); me.from_pydata(V,[],F); o=D.objects.new('se',me); bpy.context.collection.objects.link(o); fin(o,m,True,par); o.location=loc; return o
def drzwi(loc=(-2.19,-.18,0),w=.95,h=1.95,kol='#f1ece0'):
    """futryna na ścianie x=const, skrzydło na zawiasie z lewej (kąt: rotation_euler.z pusty)"""
    x,y,_=loc; R=mat('#d9cdb4',.5); [box((x+.02,y+q*(w/2+.05),h/2),(.09,.10,h+.1),R,.01) for q in(1,-1)]; box((x+.02,y,h+.05),(.09,w+.2,.10),R,.01); box((x+.0,y,h/2),(.02,w,h),mat('#2a2320',.9),0); e=pusty(None,(x+.05,y+w/2,0)); K=mat(kol,.45,bump=.1,coat=.2); box((0,-w/2,h/2),(.05,w-.02,h-.01),K,.012,par=e); [box((.028,-w/2,z_),(.012,w*.66,h_),mat('#dcd3c0',.5),.012,par=e) for z_,h_ in((h*.72,h*.38),(h*.27,h*.34))]; ball((.06,-w+.10,h*.48),.035,mat('#d8b25a',.25,metal=1),par=e); return e
def spij(l,t,v=7.5,**k):
    """usta liczącego: otwierają się w rytmie liczb"""
    d=dict(buzia=max(0,math.sin(t*v*2.1)*.5+.35*math.sin(t*v*3.7+1)),usmiech=0); d.update(k); l.poza(**d)
CZ_,NB_='#e8261c','#1b62f0'
class Guziki:
    """skrzynka z dwoma wielkimi guzikami; czerwony po y+, niebieski po y-; wcisk(c,n) 0..1"""
    def __init__(z,loc=(0,0,0),sk=1,yaw=0,par=None,dy=.27):
        z.r=pusty(par,loc); z.r.rotation_euler=(0,0,yaw); z.r.scale=(sk,)*3; box((0,0,.06),(.50,4*dy*.97,.12),mat('#2b2f38',.35,coat=.6,bump=.1),.03,par=z.r); [box((0,q*dy,.125),(.47,2*dy*.90,.012),mat('#f2c21a',.5,coat=.3),.01,par=z.r) for q in(1,-1)]; z.g=[]; z.m=[]
        for q,k in((1,CZ_),(-1,NB_)): cyl((0,q*dy,.14),.215,.04,mat('#c9ced6',.2,metal=1),bev=.01,seg=64,par=z.r); m=D.materials.new('gz'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); I=b.inputs; I['Base Color'].default_value=lin(k); I['Roughness'].default_value=.12; I['Coat Weight'].default_value=1; I['Emission Color'].default_value=lin(k); I['Emission Strength'].default_value=.35; z.m.append(I['Emission Strength']); o=lathe([(0,-.10),(.18,-.10),(.18,.045),(.172,.075),(.14,.10),(.08,.115),(0,.12)],m,(0,q*dy,.16),par=z.r,seg=64); z.g.append(o)
    def wcisk(z,c=0,n=0,sc=.35,sn=.35):
        for o,k,m,s_ in zip(z.g,(c,n),z.m,(sc,sn)): o.location.z=.16-.065*k; m.default_value=s_
class Waga:
    """waga szalkowa: czerwona szalka po y+, niebieska po y-; ustaw(k): k>0 = niebieska w dół"""
    def __init__(z,loc=(0,0,0),sk=1,N=60,h=1.5,r=.9):
        z.e=pusty(None,loc); z.e.scale=(sk,)*3; M=mat('#d8b25a',.22,metal=1); z.h,z.R=h,r; cyl((0,0,.05),.34,.10,mat('#5d3216',.4,coat=.5),par=z.e,seg=64); cyl((0,0,h/2),.035,h,M,par=z.e); ball((0,0,h+.05),.07,M,par=z.e); z.b=pusty(z.e,(0,0,h)); tube([(0,-r,0),(0,-r*.5,.05),(0,0,.0),(0,r*.5,.05),(0,r,0)],.026,M,par=z.b); box((.03,0,-.10),(.012,.03,.22),mat('#c8232c',.4),.004,par=z.b); z.sz=[]; rg=np.random.default_rng(4)
        for q,k in((1,(CZ_,'#ff4a3d','#c41a12')),(-1,(NB_,'#3f86ff','#1348c0'))):
            p=pusty(z.e); lathe([(0,0),(.20,.01),(.33,.06),(.38,.12),(.39,.12),(.34,.045),(.20,-.008),(0,-.015)],M,par=p,seg=64); [tube([(.36*math.cos(a),.36*math.sin(a),.11),(0,0,.62)],.006,M,par=p) for a in(.5,2.6,4.7)]; P_=[]
            for i in range(N): w=i//24; rr=(.27-.085*w)*math.sqrt(rg.uniform(.02,1)); a=i*2.4; P_.append((rr*math.cos(a),rr*math.sin(a),.085+.075*w+.02*rg.random()))
            b_=Roj(N,k,matkol(.15,0,10,coat=1,var=.05),seed=3); b_.ustaw(np.array(P_),.052); b_.o.parent=p; z.sz.append((p,q))
    def ustaw(z,k):
        a=.22*k; z.b.rotation_euler=(-a*-1,0,0)
        for p,q in z.sz: p.location=(0,q*z.R*math.cos(a),z.h+q*z.R*math.sin(a)-.62)
class Puf:
    """zniknięcie: postać zwęża się w słup i zostaje chmura kulek"""
    def __init__(z,N=130,kol=('#8fc0ff','#ffffff','#3f86ff'),seed=1): z.N=N; z.K=Roj(N,kol,matkol(.4,0,10)); rg=np.random.default_rng(seed); v=rg.normal(0,1,(N,3)); z.v=v/np.linalg.norm(v,axis=1)[:,None]*rg.uniform(.35,1,(N,1)); z.s=rg.uniform(.02,.06,N); z.h=rg.uniform(.1,.9,N)
    def ust(z,l,t,T,P,sk0=1):
        q=(t-T)/.16; k=max(0,min(1,q)); l.r.scale=(sk0*(1-k)+.0001,sk0*(1-k)+.0001,sk0*(1+.5*k)*(1 if k<1 else .0001)); d=t-T-.06
        if d<0: z.K.ustaw(np.full((z.N,3),-9.),.001); return
        g=1-math.exp(-5*d); z.K.ustaw(np.asarray(P)+np.array([0,0,1])*z.h[:,None]*sk0+z.v*g*.42*sk0+np.array([0,0,.35*d]),(z.s*sk0*max(.0001,1-d/.95)*(1.3)).reshape(-1,1))
class Konfetti:
    def __init__(z,N=260,x=(-1.5,1.5),y=(-1.6,1.6),h=2.6,r=.022,seed=2): rg=np.random.default_rng(seed); z.p=np.stack([rg.uniform(*x,N),rg.uniform(*y,N),rg.uniform(0,h,N)],1); z.h=h; z.f=rg.uniform(0,6,N); z.M=Monety(N,r,matkol(.5,0,10),seed,g=.002,n=6); C=np.repeat(kolory(('#ff4a3d','#ffd23a','#3f86ff','#4fd06a','#ff7ac0'),N,.02),len(z.M.V),0); K=np.ones((len(C),4),np.float32); K[:,:3]=C; z.M.o.data.attributes['kol'].data.foreach_set('color',K.ravel())
    def ust(z,t,v=.9): P=z.p.copy(); P[:,2]=(P[:,2]-v*t)%z.h; P[:,0]+=.06*np.sin(t*3+z.f); z.M.ustaw(P,t*6+z.f)
def wanna(loc):
    e=pusty(None,loc); o=lathe([(0,.06),(.40,.06),(.52,.14),(.60,.40),(.64,.50),(.70,.52),(.70,.49),(.655,.44),(.58,.10),(.44,.0),(0,0)],mat('#fbfbf8',.12,coat=1),par=e,seg=72); o.scale=(.62,1.05,1); w=cyl((0,0,.40),.585,.01,mat('#bfe6ee',.1,coat=1),bev=0,par=e,seg=64); w.scale=(.62,1.05,1); return e
def kaczka(par,loc,sk=1):
    e=pusty(par,loc); e.scale=(sk,)*3; Y=mat('#ffcf1f',.3,coat=.6); ball((0,0,.03),.06,Y,sc=(1.25,.95,.75),par=e); ball((.045,0,.10),.042,Y,par=e); ball((.092,0,.095),.02,mat('#f07a1a',.4),sc=(1.2,1,.5),par=e); [ball((.075,b*.022,.113),.007,mat('#111111',.2),par=e) for b in(1,-1)]; return e
