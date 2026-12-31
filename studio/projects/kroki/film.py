"""Film „kroki”: ktoś idzie za tobą w nocy. Użycie: patrz makieta/wspolne.py"""
import os
BAZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../makieta'); PROJ='kroki'
exec(open(BAZA+'/wspolne.py').read()); exec(open(BAZA+'/auto.py').read())
LOOK='AgX - Punchy'; EKSP=1.0
KOL=[('ktos',0),('zatoba',at(0,4)-.06),('szybciej',at(1)-.12),('tez',at(1,1)-.10),('dom',at(2)-.14),('wie',at(3)-.12),('sprawdz',at(4)-.14),('przejdz',at(5)-.14),('przechodzi',at(6)-.12),('park',at(7)-.14),('swiatlo',at(8)-.14),('telefon',at(9)-.14),('buty',at(10)-.12),('wpada',at(11)-.12),('zamyka',at(11,3)-.08),('otwiera',at(12)-.12),('on',at(13)-.10),('reka',at(14)-.12),('wypadla',at(15)-.12),('ulga',at(16)-.12),('koniec',at(16,5)-.12)]
PRZES=dict(ktos=.02,telefon=.06,on=.05)
CZ_='#e5382c'; ZB=1.45; ZC=-1.45   # czerwień rękawiczki; chodniki po obu stronach
def rekaw(par=None,sk=1.0):
    e=pusty(par); W=mat(CZ_,.9,bump=.8,bscale=60,sheen=.7); K=mat('#f6ecd9',.95,bump=1,bscale=40,sheen=.8)
    ball((.055,0,0),.052,W,sc=(1.35,.95,.62),par=e); ball((.045,.052,0),.024,W,sc=(1.5,.9,.9),rot=(0,0,.7),par=e); lathe([(.036,-.045),(.050,-.04),(.052,-.012),(.040,-.006)],K,(-.008,0,0),rot=(0,math.pi/2,0),par=e); [box((.055+.02*q,0,.031),(.008,.045,.006),K,.002,par=e) for q in(-1,0,1)]
    e.scale=(sk,)*3; return e
def bohater(tel=0):
    l=Ludzik(bluza='#1fb5a6',spodnie='#39415c',wlosy='#6b3a1e',kaptur=False); ST_=set(o.name for o in l.gl.children); czapka(l); NO=[o for o in l.gl.children if o.name not in ST_]; [setattr(q.location,'z',q.location.z+.066) for q in NO]; PM=max(NO,key=lambda o:o.location.z); PM.location.z-=.05; G=mat(CZ_,.9,bump=.8,bscale=60,sheen=.7); [o.data.materials.__setitem__(0,G) for o in l.dlon[0].children]
    tube([(.09,-.05,.262),(.10,.03,.268),(.02,.11,.272),(-.08,.05,.27),(-.08,-.06,.27),(.02,-.11,.268)],.034,mat('#f2b705',.95,bump=.8,bscale=50,sheen=.6),par=l.bio,cyc=True)
    if tel: e=pusty(l.dlon[1],(.03,.030,.02)); e.rotation_euler=(0,.25,0); box((0,0,0),(.095,.022,.20),mat('#eef1f6',.2,coat=1),.010,par=e); box((0,.012,0),(.080,.002,.18),mat('#7fd0ff',.3,emit=4),0,par=e); [ball((.025,-.012,.075-.03*q),.010,mat('#14161b',.1,coat=1),par=e) for q in(0,1)]
    return l
def obcy(twarz=0):
    """wysoka ciemna postać w kapturze; twarz=1 pokazuje starszego pana z wąsem"""
    K=mat('#20242e',.85,bump=.4,bscale=60,sheen=.3); l=Ludzik(bluza='#20242e',spodnie='#171a21',siwy=True,kaptur=False); l.r.scale=(1.28,)*3
    BT=mat('#15171c',.5,coat=.3); [q.data.materials.__setitem__(0,BT) for b in l.but for q in b.children]
    if not twarz: [setattr(q,'hide_render',True) for q in l.gl.children_recursive]; [setattr(q.data.materials,'__x',0) if 0 else q.data.materials.__setitem__(0,mat('#23262e',.8,sheen=.3)) for b in l.dlon for q in b.children]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.245,segments=56,ring_count=36); h=bpy.context.object; bm=bmesh.new(); bm.from_mesh(h.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if (v.co.x>.10 and v.co.z<.165+.02*(v.co.x>.2)) or v.co.z<-.20],context='VERTS'); bm.to_mesh(h.data); bm.free(); h.location=(-.03,0,.155); h.scale=(1,.98,1.02); fin(h,K,True,l.gl); q=h.modifiers.new('g','SOLIDIFY'); q.thickness=.022; h.modifiers.new('s','SUBSURF').levels=1
    pl=lathe([(.0,-.14),(.165,-.14),(.160,-.04),(.140,.08),(.118,.20),(.09,.27),(0,.29)],K,par=l.bio); pl.scale=(.92,1.06,1); [ball((.135,0,-.05+.09*q),.011,mat('#c9a24a',.25,metal=1),par=l.bio) for q in range(3)]
    if not twarz: ball((.012,0,.155),.206,mat('#07080b',1),sc=(1,.94,.98),par=l.gl)
    return l
def krokuj(l,x,y,f,dl=.17,bieg=0,yaw=0,z=.05,**k):
    """krok w fazie f (rad); postać w punkcie (x,y)"""
    sx,cx=math.sin(f),math.cos(f); st=lambda s,c:(dl*s,0,max(0,c)*(.06+.10*bieg)); a,b=st(sx,cx),st(-sx,-cx); l.r.location=(x,y,z); l.r.rotation_euler=(0,0,yaw); up=.30+.13*bieg; w=.12+.05*bieg
    d=dict(stopaL=(a[0],.065,a[2]),stopaP=(b[0],-.065,b[2]),butL=.35*max(0,-sx)*(cx>0),butP=.35*max(0,sx)*(cx<0),biodra=(0,0,.295+.016*abs(cx)+.03*bieg*abs(cx)),pochyl=(.03*sx,.06+.18*bieg,.10*sx),L=(.05+.06*bieg-w*sx,.18,up),R=(.05+.06*bieg+w*sx,-.18,up)); d.update(k); l.poza(**d)
STR=dict(powieki=(-.05,-.05),brwi=(-.1,-.9),usmiech=-.6)
def noc(sn=700,x=(-4,14),y=(-3,3)):
    niebo('#0a1a4a','#33407a',.55,.25,5,'#4a5590'); slonce(2.2,.75,'#7f9cff',.55,.05); return kuleczki(sn,x,y,(0,7),(.008,.017),('#ffffff',),mat('#ffffff',.6,emit=.5))
def auto_stoi(x,y,kol,yaw=0): a=Auto((x,y,0),yaw,kol,1); a.ustaw(x,y,yaw); [setattr(o,'data',o.data) for o in ()]; return a
def ulica(x0=-9,x1=18,auta=((-3.2,.55,'#3d63b8'),(8.2,.55,'#c9a227')),pasy=5.0,park=None,gora=1,dolb=1,lampy=(-6,-1.5,3,7.5,12,16.5),E=90,slady=(),brm=1):
    """droga wzdłuż X, chodniki y=±1.45, bloki po obu stronach; park = x przerwy z parkiem po stronie -Y"""
    L=x1-x0+16; M=(x0+x1)/2; box((M,0,-.05),(L,2.0,.1),mat('#4a5262',.55,bump=.6,bscale=30,var=.35,coat=.12),0); rg=np.random.default_rng(4); r=random.Random(5)
    SN=mat('#e9f1fd',.62,bump=.7,bscale=7,sss=.12)
    for q in(1,-1):
        nx,ny=int(L*14),60; X=np.linspace(M-L/2,M+L/2,nx); Y=np.linspace(1.02,9,ny); XX,YY=np.meshgrid(X,Y); Z=.05+.012*np.sin(XX*5+YY*7)*np.sin(XX*3.1)+np.clip((YY-2.0)/.4,0,1)*(.07+.05*np.sin(XX*1.3+YY*2)+.03*np.sin(XX*3.7-YY))
        V=np.stack([XX,q*YY,Z],-1).reshape(-1,3); F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i)[::q] for j in range(ny-1) for i in range(nx-1)]; me=D.meshes.new('t'); me.from_pydata(V.tolist(),[],F); o=D.objects.new('t',me); bpy.context.collection.objects.link(o); fin(o,SN,True); box((M,q*1.0,.02),(L,.09,.09),mat('#8b93a3',.8,bump=.5,bscale=30),.01)
        n=int(L*7); V_,F_=dane(ball((0,0,0),1,None,seg=12)); rozsiej(V_,F_,np.stack([rg.uniform(M-L/2,M+L/2,n),q*rg.normal(.93,.05,n),np.full(n,.01)],1),np.stack([rg.uniform(.08,.2,n),rg.uniform(.06,.11,n),rg.uniform(.04,.09,n)],1),rg.uniform(-.4,.4,n),kolory(('#eaf1fc',),n,.02),matkol(.6,.5,12,var=.06))
    if len(slady):
        V_,F_=dane(ball((0,0,0),1,None,seg=16)); A=np.array([(x,y,.058) for x,y in slady]); n=len(A); rozsiej(V_,F_,A,np.repeat([(.082,.046,.010)],n,0),np.zeros(n),kolory(('#5f76a8',),n,.03),matkol(.9,.3,20,var=.05)); B=A.copy(); B[:,0]-=.095; rozsiej(V_,F_,B,np.repeat([(.038,.036,.010)],n,0),np.zeros(n),kolory(('#5f76a8',),n,.03),matkol(.9,.3,20,var=.05))
        r2=np.random.default_rng(6); C=np.repeat(A,5,0)+np.stack([r2.uniform(-.14,.10,5*n),r2.choice((-1,1),5*n)*r2.uniform(.05,.065,5*n),np.full(5*n,-.002)],1); rozsiej(V_,F_,C,np.repeat(r2.uniform(.012,.024,(5*n,1)),3,1),np.zeros(5*n),kolory(('#eef4fd',),5*n,.02),matkol(.6,.3,20,var=.03))
    if pasy is not None: [box((pasy,-.82+.273*i,.002),(.95,.15,.006),mat('#f4f4ee',.5,var=.08),0) for i in range(7)]
    for q,ok in((1,gora),(-1,dolb)):
        if not ok: continue
        n0=nazwy(); bl=[]; x=x0-5; i=0
        while x<x1+5:
            w=r.uniform(2.6,3.6)
            if not(q<0 and park is not None and x-w/2<park+2.6 and x+w/2>park-2.6): bl.append((-4.6-r.uniform(0,.5),x*q*-1 if q>0 else x*q*-1,w,1.4,r.uniform(3.0,5.2),PAL[i%5]))
            x+=w+r.uniform(.5,1.1); i+=1
        bl=[(a,(c if q>0 else -c)*1,w,d_,h,k) for a,c,w,d_,h,k in bl]; bloki(bl,1,seed=3+q); e=pusty(None); e.rotation_euler=(0,0,-math.pi/2 if q>0 else math.pi/2); grupa(n0,e)
    pts=[(x,q*r.uniform(2.7,3.4),.08) for q in(1,-1) for x in np.arange(x0-3,x1+4,1.9) if r.random()<.75 and not(q<0 and park is not None and abs(x-park)<3)]; drzewa(pts,np.array([r.uniform(.9,1.5) for _ in pts]),snieg=True)
    for i,x in enumerate(lampy): latarnia(x,2.05 if i%2==0 else -2.05,2.5,E,1)
    for x,y,k in auta: auto_stoi(x,y,k)
    if park is not None and brm: brama(park)
def brama(x):
    """wejście do ciemnego parku po stronie -Y"""
    rg=np.random.default_rng(8); C=mat('#7b5a48',.9,bump=.8,bscale=20,var=.2); I=mat('#14181f',.5,metal=.5)
    for q in(1,-1): box((x+q*.75,-2.15,.62),(.24,.24,1.25),C,.02); ball((x+q*.75,-2.15,1.27),.17,mat('#eef4fd',.6),sc=(1,1,.45)); [cyl((x+q*(1.0+.15*i),-2.15,.42),.014,.80,I) for i in range(12)]; [box((x+q*1.85,-2.15,z),(1.95,.025,.03),I,0) for z in(.2,.72)]
    pts=[(x+a,-b,.05) for a,b in rg.uniform((-3.4,2.7),(3.4,9),(70,2)) if abs(a)>.62+.05*b]; drzewa(pts,rg.uniform(1.5,2.6,len(pts)),kol=('#16261f','#1b2e24','#12201a'),snieg=False); cyl((x+.52,-4.2,.8),.02,1.6,I); ball((x+.52,-4.2,1.62),.07,mat('#30343c',.3,coat=1))
    box((x,-10.5,3),(12,.2,8),mat('#05070c',1),0)
def snieg(pl,t,v=.8): pl.location=(-.25*t,0,-v*t)
FAZA=9.0
def rek_leci(g,t,x,y,z0,T):
    """spadek rękawiczki: z kieszeni na śnieg"""
    z=max(.075,z0-2.1*t*t); k=min(1,t/T); g.location=(x+.10*min(t,T),y-.05*k,z); g.rotation_euler=(2.4*(1-k),1.6*(1-k)**1.2*math.cos(t*6),.6-1.0*k)
# ---------- ulica ----------
def u_ktos():
    pl=noc(); ulica(lampy=(-7.5,-3.0,1.5,6)); l=bohater(); o=obcy(); g=rekaw(sk=1.25); T=.46
    def f(t,u):
        x=-.55+.62*t; krokuj(l,x,ZB,t*7.5+.4,.15,**STR,patrz=(-.30*e3((t-.5)/.3),0),glowa=(0,0,-.30*e3((t-.5)/.4)),R=(.10,-.16,.24)); krokuj(o,-4.3+.75*t,ZB+.12,t*6.0,.17); rek_leci(g,t+.06,x*0-.30,ZB-.24,.42,T); snieg(pl,t)
        kam((1.55+.18*u,ZB-.62,.34),(-.75,ZB+.02,.62),50,2.0,4,drg=.003,t=t)
    return f
def u_zatoba():
    pl=noc(); ulica(lampy=(-7.5,-3.0,1.5,6)); l=bohater(); o=obcy()
    def f(t,u):
        krokuj(l,.55+.65*t,ZB,t*7.5,.15); krokuj(o,-2.0+.75*t,ZB+.10,t*6.2,.17); snieg(pl,t); kam((-3.0+.75*t,ZB-.42,1.12),(1.2,ZB-.10,.72),50,2.9,5,drg=.006*abs(math.sin(t*6.2)),t=t)
    return f
def u_szybciej():
    pl=noc(); ulica(lampy=(-3.0,1.5,6,10.5)); l=bohater()
    def f(t,u):
        x=1.6+1.25*t; krokuj(l,x,ZB,t*11,.19,.35,**STR,glowa=(0,-.02,-.35),patrz=(-.3,0),buzia=.45); snieg(pl,t); kam((x+1.35,ZB-.85,.80),(x-.02,ZB,.66),44,None,3,drg=.006,t=t)
    return f
def u_tez():
    pl=noc(); ulica(lampy=(-3.0,1.5,6,10.5)); o=obcy()
    def f(t,u):
        x=-.6+1.45*t; krokuj(o,x,ZB,t*9.5,.20,.3); snieg(pl,t); kam((x+1.75-.25*u,ZB-.75,.50),(x-.02,ZB,.84),46,None,3,drg=.010,t=t)
    return f
KLX=6.2
def klatka_(x):
    """wejście do bloku po stronie +Y"""
    n0=nazwy(); box((0,-.05,.62),(1.15,.14,1.25),mat('#c25a3c',.8,bump=.3,bscale=20),.02); box((0,-.13,.52),(.62,.05,1.0),mat('#fff0c4',.3,emit=2.2),.01); [box((q*.16,-.165,.52),(.03,.03,1.0),mat('#59626e',.4,metal=.6),0) for q in(-2,0,2)]; box((0,-.45,1.32),(1.35,.85,.07),mat('#aab2bf',.7),.02); ball((0,-.45,1.37),.6,mat('#eef4fd',.6),sc=(1.05,.68,.12)); box((0,-.17,1.16),(.50,.03,.17),mat('#1f4fae',.4),.01); napis('KLATKA 3',(0,-.19,1.16),.085,mat('#ffffff',.4,emit=1),rot=(math.pi/2,0,0)); light('AREA',(0,-.5,1.22),(0,-.6,0),'#ffdc9a',30,.4); box((0,-.75,.03),(.8,1.0,.06),mat('#97a0ad',.8),.01)
    e=pusty(None,(x,3.62,.06)); grupa(n0,e); return e
def u_dom():
    pl=noc(); ulica(lampy=(-3.0,1.5,9.5)); klatka_(KLX); l=bohater()
    def f(t,u):
        x=2.4+.45*t; q=e3((t-1.6)/.4); krokuj(l,x,ZB,t*8,.15*(1-q)+.001,**STR,glowa=(0,-.05,.55),pochyl=(0,.03,.15)); snieg(pl,t); kam((x-1.35,ZB-.20,1.12),(x+4,ZB+1.2,.92),50-3*u,4.6,6,drg=.004,t=t)
    return f
def u_wie():
    """on stoi pod blokiem i patrzy w twoje okno"""
    pl=noc(500); x,y=0,3.7; w=mat('#c9bfae',.85,bump=.2,bscale=20,var=.06); box((x,y+.75,2.6),(7.4,1.4,5.2),w,.02); C=mat('#101a30',.12,coat=1); R=mat('#e8e4da',.6); r=random.Random(2)
    for i in range(6):
        for j in range(-4,5):
            c=(j*.78,y+.03,.62+i*.80); box(c,(.48,.03,.46),R,.01); box((c[0],c[1]-.012,c[2]),(.42,.03,.40),C,0); box((c[0],c[1]-.03,c[2]),(.02,.02,.40),R,0)
            if j%3==0: box((c[0],y-.17,c[2]-.30),(.74,.40,.26),mat('#cf7a45' if i%2 else '#5b87a8',.8),.01); ball((c[0],y-.17,c[2]-.17),.36,mat('#eef4fd',.6),sc=(1,.5,.07))
    OX,OZ=.78,.62+3*.80; e=mat('#ffd98a',.4,emit=0); sw=box((OX,y-.0,OZ),(.42,.035,.40),e,0); box((OX,y-.03,OZ),(.02,.02,.40),R,0); lz=light('AREA',(OX,y-.25,OZ),(OX,y-3,.0),'#ffcf7a',0,.4); em,wz=emit('#ffc458',2.2); szy=box((OX,y-.012,OZ),(.42,.035,.40),em,0); K=mat('#3a2417',1); gl=ball((OX-.04,y-.035,OZ-.03),.085,K,sc=(1,.12,1.05)); tl=ball((OX-.04,y-.035,OZ-.19),.13,K,sc=(1,.09,.8)); box((OX,y-.02,OZ-.235),(.46,.05,.05),R,0)
    box((0,0,-.02),(24,9,.1),mat('#e9f1fd',.62,bump=.8,bscale=5),0); drzewa([(-2.3,2.6,0),(2.9,2.4,0),(-3.6,1.7,0)],np.array([1.5,1.7,1.6]),snieg=True); latarnia(-1.55,1.1,2.4,110,1); o=obcy(); o.r.location=(-.42,.35,.03); T=.55
    def f(t,u):
        on=t>T; szy.hide_render=gl.hide_render=tl.hide_render=not on; lz.data.energy=26 if on else 0; q=.05*math.sin(max(0,t-T)*2.4); gl.location.x=OX-.04+q; tl.location.x=OX-.04+q
        o.r.rotation_euler=(0,0,1.42); o.poza(glowa=(0,-.42*e3(t/.6),0),L=(.10,.14,.24),R=(.10,-.14,.24)); snieg(pl,t); kam((-.30,-2.25+.25*u,.50),(.16,2.6,1.80),64,3.2,8)
    return f
def u_sprawdz():
    pl=noc(); ulica(lampy=(-3.0,1.5,6)); l=bohater(); o=obcy()
    def f(t,u):
        x=3.2+.55*t; krokuj(l,x,ZB,t*8,.15,**{**STR,'usmiech':-.3},glowa=(0,0,-.25*math.sin(min(t*2.6,3.1))),patrz=(-.7*e3((t-.3)/.25)*(1-e3((t-1.3)/.2)),0)); krokuj(o,x-2.7+.1*t,ZB+.20,t*7,.17); snieg(pl,t); kam((x+1.25,ZB-.60,.90),(x-.05,ZB-.07,.79),44,None,3.2,drg=.004,t=t)
    return f
def slady_(x0,x1,y): return [(x,y+.065*(1 if i%2 else -1)) for i,x in enumerate(np.arange(x0,x1,.27))]
def u_przejdz():
    pl=noc(500,(1,9)); ulica(slady=slady_(-3,5.0,ZB),lampy=(3.2,7.2,-2)); l=bohater(); o=obcy()
    def f(t,u):
        k=min(1,t/1.75); y=lerp(1.25,-1.25,k); krokuj(l,5.0,y,t*9.5,.18,.15,yaw=-math.pi/2,z=.05*(abs(y)>.95),**STR,glowa=(0,0,.2)); krokuj(o,1.7+.75*t,ZB,t*6.5,.17); snieg(pl,t); kam((7.0-.2*u,-2.05,3.5),(4.35,.25,.15),52,None,7)
    return f
def u_przechodzi():
    pl=noc(500,(1,9)); ulica(slady=slady_(-3,5.0,ZB),lampy=(3.2,7.2,-2)); o=obcy(); l=bohater()
    def f(t,u):
        y=.95-.95*t; krokuj(o,5.0,y,t*7.2+.6,.20,.1,yaw=-math.pi/2,z=.004); krokuj(l,6.6+.9*t,ZC,t*9,.17); snieg(pl,t); kam((5.55,-1.55+.1*u,.20),(4.96,.4,.62),54,2.0,4,drg=.008*max(0,math.cos(t*14.4+1.2)),t=t)
    return f
PX=9.0
def u_park():
    pl=noc(500,(5,13),(-6,1)); ulica(auta=(),park=PX,lampy=(3.2,12.6),gora=0); l=bohater(); T=at(7,5)-UJ['park'][0]/FPS; light('AREA',(PX+1.6,.4,2.6),(PX,-1.8,.2),'#ffcf90',42,.6)
    def f(t,u):
        k=e3((t-T)/.45); y=lerp(-1.05,-1.32,e3(t/.8)); krokuj(l,PX-.12+1.0*max(0,t-T-.35)*k,y,t*8*(t<.8 or t>T+.3),.12 if (t<.8 or t>T+.3) else .0,yaw=lerp(-math.pi/2-.05,.05,k),**{**STR,'usmiech':-.4},glowa=(0,-.05,.25*math.sin(t*2)*(1-k))); snieg(pl,t); kam((PX-.95,.95-.25*u,1.0),(PX+.12,-3.0,.92),54,2.6,5)
    return f
SX=16.0
def sklep_z(x):
    """oświetlona witryna sklepu po stronie -Y, front w +Y"""
    n0=nazwy(); B=mat('#c9bfae',.85,bump=.2,bscale=20); box((0,-.8,1.9),(4.6,1.4,3.8),B,.02); box((0,-.06,.72),(3.9,.05,1.15),mat('#ffe9b8',.3,emit=2.4),0); r=random.Random(3)
    for i in range(3):
        for j in range(22):
            if abs(-1.85+.175*j)>.45: box((-1.85+.175*j,-.02,.30+.34*i),(.12,.05,r.uniform(.14,.24)),mat(('#d8452f','#2f7fc1','#f2b705','#4a9a4a','#e8e4da','#8a4fa0')[r.randrange(6)],.5),.01)
    [box((q,0,.72),(.05,.08,1.2),mat('#3a4250',.4,metal=.6),0) for q in(-1.95,-.5,0,.5,1.95)]; box((0,.05,1.52),(4.1,.16,.36),mat('#1d8a4c',.4,coat=.5),.03); napis('SKLEP 24H',(0,.14,1.52),.25,mat('#ffffff',.4,emit=3),rot=(math.pi/2,0,math.pi)); box((0,.30,1.36),(4.1,.55,.04),mat('#e8edf5',.6),.01); light('AREA',(0,.6,1.25),(0,1.5,0),'#ffe0a0',90,1.6)
    e=pusty(None,(x,-2.75,.06)); grupa(n0,e); return e
def u_swiatlo():
    pl=noc(500,(8,20)); ulica(auta=((13.0,.55,'#3d63b8'),),park=SX,brm=0,dolb=1,lampy=(11.5,14.4),x0=0,x1=22,pasy=None); [setattr(o,'hide_render',True) for o in D.objects if o.name.startswith('zz')]; sklep_z(SX+.4); l=bohater(); a=Ludzik(bluza='#b8488f',spodnie='#2a3040',wlosy='#2a1c14'); b=Ludzik(bluza='#e08a2c',spodnie='#34405a',wlosy='#caa15a',skala=.92); czapka(a)
    a.r.location=(SX-.2,-1.70,.06); a.r.rotation_euler=(0,0,2.9); b.r.location=(SX-.85,-1.50,.06); b.r.rotation_euler=(0,0,-.35)
    def f(t,u):
        x=11.7+1.5*t; krokuj(l,x,ZC+.02,t*11.5,.20,.5,glowa=(0,0,-.08)); a.poza(usmiech=.8,L=(.16,.16,.40+.03*math.sin(t*6)),R=(.12,-.14,.36)); b.poza(usmiech=1,buzia=.3+.3*math.sin(t*9),R=(.16,-.12,.42+.04*math.sin(t*7))); snieg(pl,t); kam((x-2.1,-.12,1.15),(SX-.3,-2.05,.98),54,4,7,drg=.005,t=t)
    return f
def u_telefon():
    pl=noc(500,(8,20)); ulica(auta=(),park=SX,brm=0,lampy=(9.0,12.2),x0=0,x1=22,pasy=None); l=bohater(1); o=obcy(); light('AREA',(16,-1.2,1.3),(12,-1.4,.7),'#ffdba0',55,.8)
    def f(t,u):
        x=12.2+1.0*t; q=.5+.5*math.sin(t*15); krokuj(l,x,ZC,t*10.5,.18,.25,**{**STR,'usmiech':-.2},buzia=.25+.65*q,glowa=(.10,-.02,.12*math.sin(t*2)),R=(.075,-.245,.745),lokP=(-.2,-1,-.5)); krokuj(o,x-3.2+.25*t,ZC+.28,t*8.5,.19,.2); snieg(pl,t); kam((x+1.12,ZC-.42,.86),(x-.02,ZC-.02,.78),44,None,3,drg=.005,t=t)
    return f
def u_buty():
    pl=noc(400,(8,20)); ulica(auta=(),lampy=(9.0,12.2,14),x0=0,x1=22,pasy=None,slady=slady_(4,18,ZC)); light('AREA',(13.5,-.6,1.6),(12,-1.5,.2),'#ffdca8',60,.6); o=obcy(); py=kuleczki(50,(-.10,.10),(-.08,.08),(0,.10),(.003,.008),('#ffffff',),mat('#ffffff',.6))
    def f(t,u):
        fz=t*(8+4.5*u); x=11.2+1.7*t+.35*t*t; krokuj(o,x,ZC,fz,.23,.6); snieg(pl,t); c=max(0,math.sin(2*fz)); py.location=(x-.05,ZC,.03+.10*c); py.scale=(1+1.5*c,)*3; kam((x+1.15,ZC+.55,.17),(x-.05,ZC,.34),50,None,3.2,drg=.012,t=t)
    return f
# ---------- sklep w środku ----------
class Sklep:
    """wnętrze: drzwi w ścianie x=0, w środku +X; drzwi(0..1) rozsuwa"""
    def __init__(z,p=None):
        s.view_settings.exposure=.45; niebo('#0a1a4a','#33407a',.6); plytki((2.6,0,-.015),5.6,5.2,'z',('#d9dde2','#c9ced6','#e6e9ec'),.4); W=mat('#f0e6d2',.8,bump=.1); AL=mat('#7e8896',.35,metal=.7); [box((0,q*1.75,1.3),(.12,2.0,2.6),W,.01) for q in(1,-1)]; box((0,0,2.05),(.12,1.6,1.1),W,.01); box((2.6,2.62,1.3),(5.4,.1,2.6),W,0); box((2.6,-2.62,1.3),(5.4,.1,2.6),W,0); box((.08,0,1.46),(.10,1.6,.10),AL,.01); [box((.07,q*.77,.72),(.10,.06,1.44),AL,.01) for q in(1,-1)]; box((.09,0,1.66),(.03,.72,.20),mat('#1d8a4c',.4),.01); napis('WYJŚCIE',(.115,0,1.66),.12,mat('#ffffff',.4,emit=2.5))
        z.d=[]; G=mat('#bcd6e4',.03,coat=1,alpha=.12)
        for q in(1,-1): e=pusty(None); box((.07,q*.37,.72),(.012,.70,1.40),G,0,par=e); [box((.07,q*.37+a*.345,.72),(.035,.035,1.42),AL,.004,par=e) for a in(1,-1)]; [box((.07,q*.37,b),(.035,.70,.04),AL,.004,par=e) for b in(.03,1.41)]; box((.10,q*.09,.72),(.03,.02,.30),mat('#d8342b',.4),.005,par=e); z.d.append(e)
        r=random.Random(6); PK=('#d8452f','#2f7fc1','#f2b705','#4a9a4a','#8a4fa0','#e8833a','#f2efe6'); RG=mat('#aeb6c2',.5)
        for q in(1,-1): # regały przy bocznych ścianach i przy ścianie z drzwiami
            for i in range(5):
                box((1.9,q*2.36,.18+.42*i),(3.2,.44,.035),RG,.004)
                for j in range(19):
                    if r.random()<.93: h=r.uniform(.17,.31); (box if r.random()<.6 else lambda c,s_,m,b:cyl(c,s_[0]/2,s_[2],m))((.40+.165*j,q*2.26,.20+.42*i+h/2),(.13,.14,h),mat(PK[r.randrange(7)],.4,coat=.3),.012)
            for i in range(4):
                box((.26,q*1.62,.18+.42*i),(.36,1.0,.035),RG,.004)
                for j in range(6): h=r.uniform(.16,.30); box((.34,q*(1.22+.165*j),.20+.42*i+h/2),(.12,.13,h),mat(PK[r.randrange(7)],.4,coat=.3),.012)
        box((-.12,0,-.012),(.5,1.6,.03),AL,0); box((.62,0,.004),(.8,1.2,.012),mat('#39414f',.95,bump=1,bscale=60),.004); [light('AREA',(x,y,2.5),(x,y,0),'#fff1d8',55,.9) for x,y in((1.2,.9),(1.2,-.9),(3.2,0))]
        # noc na zewnątrz
        box((-4,0,-.05),(8,10,.1),mat('#e9f1fd',.6,bump=.8,bscale=5),0); latarnia(-3.4,1.25,2.4,70,1); n0=nazwy(); bloki([(-7.5,-2.4,3.0,1.2,4.2,PAL[1]),(-7.8,1.2,3.0,1.2,4.8,PAL[3])],1); z.pl=kuleczki(350,(-4,-.3),(-2,2),(0,5),(.010,.02),('#ffffff',),mat('#ffffff',.6,emit=.6))
    def drzwi(z,k): z.d[0].location.y=.68*k; z.d[1].location.y=-.68*k
def para(n=6): m=mat('#ffffff',1,alpha=.05); return [ball((0,0,0),.05,m,seg=14) for _ in range(n)]
def dmuch(P,c,t,v=(.25,0,.05)):
    for i,o in enumerate(P): q=(t*.9+i/len(P))%1; o.location=Vector(c)+Vector(v)*q+Vector((0,.03*math.sin(i*2.1),.03*math.cos(i*3)))*q; o.scale=(.4+1.7*q,)*3; o.hide_render=q>.85
def u_wpada():
    z=Sklep(); l=bohater(); s_=Ludzik(bluza='#1d8a4c',spodnie='#2a3040',wlosy='#c98a3a')
    def f(t,u):
        z.drzwi(1); x=-1.1+2.2*t; krokuj(l,x,.0,t*13,.22,.8,z=0,**STR,buzia=.7,glowa=(0,0,.1*math.sin(t*9))); s_.r.hide_render=True; s_.r.location=(4.6,1.9,0); z.pl.location=(0,0,-.9*t); kam((2.75+.3*t,-.35,.80),(.1,.03,.66),50,None,4,drg=.010,t=t)
    return f
def u_zamyka():
    z=Sklep(); l=bohater()
    def f(t,u):
        z.drzwi(1-e3((t-.10)/.65)); k=e3(t/.5); x=1.2+.35*k; q=1-e3((t-.35)/.2); krokuj(l,x,-.24,t*10,.14*q,yaw=lerp(0,math.pi-.45,e3((t-.10)/.5)),z=0,**{**STR,'brwi':(.9,.7)},buzia=.35+.25*math.sin(t*11),pochyl=(0,.10+.05*math.sin(t*11),0)); z.pl.location=(0,0,-.9*t); kam((3.25-.15*u,.50,.95),(.15,-.22,.72),52,2.6,5)
    return f
def u_otwiera():
    z=Sklep(); o=obcy(); l=bohater(); T=at(12,1)-UJ['otwiera'][0]/FPS
    def f(t,u):
        k=e3((t-T)/.9); z.drzwi(k); o.r.location=(lerp(-.95,-.40,e3(t/1.6)),0,0); o.poza(L=(.06,.17,.27),R=(-.06,-.17,.27),pochyl=(0,.10+.02*math.sin(t*9),0),biodra=(0,0,.297+.006*math.sin(t*9))); l.r.location=(1.45,-.40,0); l.r.rotation_euler=(0,0,math.pi-.25); l.poza(L=(.10,.20,.34),R=(.10,-.18,.34)); z.pl.location=(0,0,-.9*t); kam((2.35-.35*e3(u),.16,.60),(.0,-.02,.72),50,2.5,5)
    return f
def twarz(t): return dict(powieki=(.38,.38),brwi=(.6,.5),usmiech=.1,buzia=.45+.35*math.sin(t*10))
def u_on():
    z=Sklep(); z.drzwi(1); o=obcy(1); light('AREA',(1.6,.5,1.7),(.2,0,1.0),'#ffeccc',30,.6)
    def f(t,u):
        T=at(13,4)-UJ['on'][0]/FPS; k=e3((t-T+.05)/.4); d=.05*math.sin(t*10); o.r.location=(.28,0,0); o.poza(**twarz(t),biodra=(-.05*k,0,.30-.015*k),pochyl=(0,.10+.38*k+d*k,0),glowa=(0,-.05-.38*k-.5*d*k,0),L=(.13,.10,lerp(.27,.205,k)),R=(-.02,-.19,.27)); z.pl.location=(0,0,-.9*t); kam((1.90-.35*e3(u),-.28,.98),(.30,0,.93-.03*k),44,None,3.5)
    return f
def u_reka():
    z=Sklep(); z.drzwi(1); o=obcy(1); g=rekaw(sk=1.15); light('AREA',(1.4,-.8,1.6),(.7,0,.7),'#ffeccc',26,.5); H=(.30,.05,.50)
    def f(t,u):
        k=e3((t-.10)/.55); c=lv((.12,-.16,.36),H,k); o.r.location=(.28,0,0); o.poza(**{**twarz(t),'usmiech':.5},pochyl=(0,.24,0),glowa=(0,-.18,0),R=c,L=(.10,.10,.24),lokP=(-.3,-1,-.6),biodra=(0,0,.295)); w=Vector((.28,0,0))+Vector(c)*1.28; g.location=w+Vector((.03,.0,-.05)); g.rotation_euler=(0,1.25+.12*math.sin(t*5),.35); kam((lerp(1.75,1.42,e3(u)),-.10,.80),(.55,.03,.80),50,None,3)
    return f
def u_wypadla():
    """powrót do pierwszej sekundy: rękawiczka spada, on ją podnosi"""
    pl=noc(); ulica(lampy=(-7.5,-3.0,1.5,6),slady=slady_(-6,3,ZB)); l=bohater(); o=obcy(1); g=rekaw(sk=1.25); T=UJ['wypadla']; dl=(T[1]-T[0])/FPS; S_=.62
    def f(t,u):
        krokuj(l,-.25+.55*t,ZB,t*6.5,.15); k=e3((t-S_-.05)/.55); krokuj(o,min(-.78,-1.71+1.05*t),ZB,t*8,.17*(1-k),**dict(powieki=(.3,.3),brwi=(.7,.1),usmiech=.2),pochyl=(0,.06+1.25*k-.75*e3((t-1.35)/.5),0),biodra=(-.12*k,0,.295-.095*k+.06*e3((t-1.35)/.5)),R=lv((.05,-.18,.30),lv((.26,-.14,.06),(.22,-.12,.34),e3((t-1.32)/.45)),k),glowa=(0,-.35*k,0)); q=e3((t-1.25)/.3)
        if q<=0: rek_leci(g,t*.75,-.50,ZB-.16,.42,.55)
        else: g.location=Vector((-.78,ZB,.05))+Vector(o.dlon[1].location)*1.28+Vector((.02,-.03,-.03)); g.rotation_euler=(-.5*q,.9*q,-.4+.9*q)
        snieg(pl,t); kam((.05,ZB-1.75,.40+.05*u),(-.42,ZB,.52),52,None,4)
    return f
def u_ulga():
    z=Sklep(); z.drzwi(0); l=bohater(); o=obcy(1); g=rekaw(sk=1.0)
    def f(t,u):
        o.r.location=(1.0,.34,0); o.r.rotation_euler=(0,0,-.75); l.r.location=(1.25,-.36,0); l.r.rotation_euler=(0,0,1.15); k=e3((t-.15)/.5); d=.03*math.sin(t*5)
        o.poza(powieki=(.35,.35),brwi=(.7,.1),usmiech=1.0,buzia=.2+.15*math.sin(t*7),glowa=(.05*math.sin(t*3),.05,0),L=(.08,.17,.27),R=(.12,-.15,.27)); l.poza(powieki=(.55-.3*k,)*2,brwi=(.9,.6*(1-k)),usmiech=lerp(-.2,.9,k),buzia=.35*(1-k),pochyl=(0,-.03+d,0),L=(.16,.05,.44+d),R=(.13,-.03,.42+d),glowa=(0,-.10+.12*k,.35*(1-k))); g.location=(1.34,-.18,.47+d); g.rotation_euler=(.3,-1.1,1.0); kam((3.55-.2*u,-.05,.92),(1.05,0,.68),55,None,4.5)
    return f
def u_koniec():
    """dwa rzędy śladów obok siebie: z góry wyglądają tak samo"""
    pl=noc(500,(8,20)); S1=slady_(6,15.4,ZC+.12); S2=[(x+.1,y) for x,y in slady_(6,15.4,ZC-.24)]; ulica(auta=(),park=SX,brm=0,lampy=(9.6,12.6),x0=0,x1=22,pasy=None,slady=S1+S2); sklep_z(SX+.4)
    def f(t,u): snieg(pl,t); kam((9.9+.6*u,ZC-.05,1.25),(SX-3.0,ZC-.18,.22),56,3.4,8)
    return f
if __name__=='__main__': uruchom()
