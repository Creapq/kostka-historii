"""Film „wzrok”: poślizg i jedno drzewo na całym polu (fiksacja na celu). Użycie: patrz makieta/wspolne.py"""
import os
BAZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../makieta'); PROJ='wzrok'
exec(open(BAZA+'/wspolne.py').read()); exec(open(BAZA+'/auto.py').read())
KOL=[('slizg',0),('drzewo',at(0,3)-.10),('trafisz',at(1)-.12),('lod',at(2)-.14),('oczy',at(2,4)-.10),('rece',at(3)-.12),('rower',at(4)-.14),('dziura',at(4,8)-.05),('bum',at(5,2)-.05),('samolot',at(6)-.14),('wlatuje',at(6,7)-.10),('cel',at(7)-.12),('masz',at(8)-.14),('krzyczy',at(9)-.12),('slyszy',at(10)-.12),('zrob',at(11)-.14),('przestan',at(11,6)-.12),('droga',at(12)-.12),('gaz',at(13)-.12),('spokoj',at(13,3)-.08),('prostuje',at(14)-.12),('mija',at(14,4)-.10),('dumny',at(15)-.12),('widzisz',at(16)-.12),('koniec',at(16,3)-.05)]
PRZES=dict(slizg=.02,drzewo=.02,trafisz=.08,lod=.03,oczy=.10,rece=.04,rower=.04,dziura=.04,bum=.02,samolot=.0,wlatuje=.02,cel=.06,masz=.02,krzyczy=.08,slyszy=.03,zrob=.08,przestan=.05,droga=.03,gaz=.06,spokoj=.06,prostuje=.03,mija=.03,dumny=.08,widzisz=.03,koniec=.05)
TX,TY=16.0,-2.75   # jedyne drzewo
JA=dict(bluza='#f2b705',spodnie='#2f4a73',wlosy='#4a2c1a'); ZOL,BLE='#ffb000','#0aa0ff'; LOOK='AgX - Punchy'; EKSP=.85
def drzewo(x=TX,y=TY,sk=1.0):
    n0=nazwy(); K=mat('#5b4232',.9,bump=1,bscale=14,var=.35); SN=mat('#f6faff',.6,bump=.4,bscale=8,sss=.3); r=random.Random(12)
    tube([(0,0,-.1),(.03,.02,.7),(-.04,0,1.5),(.02,.03,2.2)],.21,K,radii=[1.35,1,.86,.72]); [tube([(.12*math.cos(a),.12*math.sin(a),.22),(.30*math.cos(a),.30*math.sin(a),.05),(.44*math.cos(a),.44*math.sin(a),-.06)],.09,K,radii=[1,.7,.3]) for a in(.3,1.7,2.9,4.1,5.4)]
    lathe([(.232,.62),(.236,.66),(.222,.98),(.216,1.02)],mat('#f4f2ea',.8,bump=.4,bscale=30),(.012,.008,0))
    def gal(p,k,dl,gr,poz):
        q=p+k*dl*.5+Vector((r.uniform(-.1,.1),r.uniform(-.1,.1),.05))*dl; e=p+k*dl; tube([tuple(p),tuple(q),tuple(e)],gr,K,radii=[1,.8,.55],res=6)
        if poz<3 and k.z<.93: g=q+Vector((0,0,gr*.95)); tube([tuple(p.lerp(q,.3)+Vector((0,0,gr*.9))),tuple(g),tuple(e+Vector((0,0,gr*.55)))],gr*.62,SN,radii=[.4,1.1,.5],res=6)
        if poz>=3: return
        for i in range(3 if poz<2 else 2):
            az=i*2.2+r.uniform(-.5,.5)+poz; v=(k*1.1+Vector((math.cos(az),math.sin(az),.45+r.uniform(-.2,.3)))*.75).normalized(); gal(q.lerp(e,.35+.65*(i%2)),v,dl*r.uniform(.60,.78),gr*.56,poz+1)
    for i in range(5): a=i*1.257+.4; gal(Vector((.01,.02,1.75+.12*i)),Vector((math.cos(a)*.75,math.sin(a)*.75,.75)).normalized(),1.15-.06*i,.105,0)
    gal(Vector((.02,.03,2.15)),Vector((0,0,1)),1.2,.13,0); ball((0,0,.02),.75,SN,sc=(1,1,.14)); e=pusty(None,(x,y,0)); e.scale=(sk,)*3; grupa(n0,e); return e
def zimowe(snieg=900,dr=1,x0=-16,x1=46,pada=(0,8),bez=None):
    niebo('#1f5fc0','#ffb878',.85,.22,3); slonce(-.95,.36,'#ffd3a0',4.4,.02); rg=np.random.default_rng(3)
    nx,ny=230,170; X=np.linspace(-26,72,nx); Y=np.concatenate([np.linspace(-46,-6,40),np.linspace(-5.8,5.8,90),np.linspace(6,46,40)]); XX,YY=np.meshgrid(X,Y); d=np.clip((np.abs(YY)-1.75)/3,0,1); Z=d*(.16*np.sin(XX*.55+YY*.4)+.10*np.sin(XX*1.3-YY*.9)+.06*np.sin(XX*2.9+YY*2.1))+.10*np.clip((np.abs(YY)-1.55)/.4,0,1)-.03*0+1.6*np.clip((np.abs(YY)-22)/24,0,1)**2*(1+.6*np.sin(XX*.13))
    Z=np.where(np.abs(YY)<1.45,-.6,Z); V=np.stack([XX,YY,Z],-1).reshape(-1,3); F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]; me=D.meshes.new('t'); me.from_pydata(V.tolist(),[],F); o=D.objects.new('t',me); bpy.context.collection.objects.link(o); fin(o,mat('#eef4fc',.62,bump=.7,bscale=6,sss=.12),True)
    box((23,0,-.05),(98,3.2,.08),mat('#6f7d8d',.22,bump=.25,bscale=5,var=.22,coat=.7),0)   # oblodzony asfalt
    [box((x,0,-.008),(.9,.07,.006),mat('#f7f7f2',.5),0) for x in np.arange(-24,60,1.9)]; [box((23,q*1.42,-.008),(98,.06,.006),mat('#f7f7f2',.5),0) for q in(1,-1)]
    for q in(1,-1): V_,F_=dane(ball((0,0,0),1,None,seg=14)); n=260; P_=np.stack([rg.uniform(-22,60,n),q*rg.normal(1.78,.10,n),np.full(n,.02)],1); rozsiej(V_,F_,P_,np.stack([rg.uniform(.15,.42,n),rg.uniform(.12,.22,n),rg.uniform(.08,.17,n)],1),rg.uniform(-.3,.3,n),kolory(('#f4f8fe',),n,.02),matkol(.6,.5,12,var=.06))
    n=700; P_=np.stack([rg.uniform(-14,40,n),rg.choice((-1,1),n)*rg.uniform(2.1,9,n),np.full(n,.0)],1); trawa3(P_,.20,kol=('#b99a5a','#a3854a','#c9ae72'))
    for x in np.arange(-12.3,60,4.6):
        for q in(1,-1):
          if bez and q<0 and abs(x-bez)<1: continue
          box((x,q*1.95,.38),(.05,.13,.80),mat('#f4f4f0',.5),.015); box((x,q*1.95,.62),(.056,.134,.16),mat('#17181b',.5),0,rot=(.25*q,0,0)); box((x-.03,q*1.95,.62),(.012,.05,.10),mat('#ff3b24',.25,emit=1.2,coat=1),.004)
    if dr: drzewo()
    pl=kuleczki(snieg,(x0,x0+20),(-6,6),pada,(.008,.018),('#ffffff',),mat('#ffffff',.6,emit=.6)) if snieg else None
    return pl
def auto(snieg=1,**k):
    a=Auto((0,0,.0),0,'#d8382b',snieg,**k); l=Ludzik(**JA); a.kierowca(l); return a,l
STR=dict(powieki=(-.02,-.02),brwi=(-.1,-.9),usmiech=-.7)
def podsufitka(a):
    """widok oczami kierowcy: głowa niewidoczna, jasna podsufitka, światło w kabinie"""
    [setattr(o,'hide_render',True) for o in a.l.gl.children_recursive]; box((-.36,0,1.165),(.94,.84,.03),mat('#8a7c6a',.95,bump=.3,bscale=80),.01,par=a.b); o=light('AREA',(-.35,-.05,1.12),None,'#ffe2c0',3.0,.4); o.parent=a.b; o.rotation_euler=(0,-.9,0); o.visible_camera=False
def wkabinie(a,cel,fov,roll=0,lok=(-.17,.22,1.01),t=0,drg=0):
    bpy.context.view_layer.update(); kam(a.b.matrix_world@Vector(lok),cel,fov,None,11,roll=roll,t=t,drg=drg)
def zkier(a): bpy.context.view_layer.update(); return a.b.matrix_world@Vector((.30,.10,.90))
def jazda(a,l,**k): l.poza(**{**Auto.SIAD,**a.rece(),**k})
def u_slizg():
    pl=zimowe(); a,l=auto(); kr=kuleczki(260,(-.2,.2),(-.6,.6),(0,.5),(.012,.045),('#ffffff',),mat('#ffffff',.6),seed=4)
    def f(t,u):
        x=1.0+3.4*t; yw=.25+.95*e3(t/1.1)+.12*math.sin(t*6); a.ustaw(x,-.45-.12*math.sin(t*3),yw,-.45,t*4,.05*math.sin(t*9),kier=1.2*math.sin(t*7)); jazda(a,l,**STR,buzia=.8,glowa=(.12*math.sin(t*8),-.05,-.5)); kr.location=(x-.8,-.6,.05); kr.scale=(1+2.5*t,1+t,1+.5*math.sin(t*3)); pl.location=(-2*t,0,-1.0*t); kam((x+3.1-.5*u,-1.0,.85),(x+.05,-.35,.62),46,None,4,roll=.05*math.sin(t*4+1),drg=.012,t=t)
    return f
def u_drzewo():
    pl=zimowe(); a,l=auto()
    def f(t,u):
        x=3.0+2.6*t; a.ustaw(x,-.62-.10*t,-.42+.15*math.sin(t*3),.4,t*6,.03*math.sin(t*8),kier=.6*math.sin(t*5)); jazda(a,l,**STR,glowa=(0,0,.2)); pl.location=(-3*t,0,-1.0*t); kam((x-3.4+.2*u,.55,1.75-.10*u),(x+6.5,-1.70,1.30),48,6,6,roll=-.02,drg=.006,t=t)
    return f
def u_trafisz():
    pl=zimowe(400); a,l=auto()
    def f(t,u): x=5+2*t; a.ustaw(x,-.7,-.05+.06*math.sin(t*4),0,t*6,.02*math.sin(t*9),kier=.5*math.sin(t*6)); jazda(a,l,**STR,buzia=.35+.25*math.sin(t*9),glowa=(.05*math.sin(t*7),-.04,-.10),patrz=(-.1,.05)); kam((x+1.55-.42*e3(u),-.52,1.02),(x-.05,-.47,.94),36,None,3.2,drg=.006,t=t)
    return f
def u_lod():
    pl=zimowe(300,dr=0,pada=(0,3)); a,l=auto(); LD=mat('#dfeaf5',.35,coat=.8); [box((0,0,0),(1,1,1),LD,0) for _ in()]; S=[tube([(9+.1*i*1.2-(1.0),-.1+q*.40+.25*math.sin(i*.35+q),-.004) for i in range(-24,1)],.05,mat('#eef5fc',.5),res=4) for q in(1,-1)]; [setattr(o,'scale',(1,1,.05)) for o in S]
    def f(t,u): x=6.6+1.3*t; yw=.2-4.6*e3(t/1.7); a.ustaw(x,-.15,yw,-.4,t*3,.04*math.sin(t*8),kier=2*t); jazda(a,l,**STR,buzia=.6); kam((x-1.1,-1.5,6.0-.5*u),(x+.1,-.12,.35),44,None,6,roll=.10*u)
    return f
def u_oczy():
    zimowe(300); a,l=auto(); w=Wzrok(ZOL,.013,.16)
    def f(t,u):
        x=8.0; a.ustaw(x,-.7,0,0,0,kier=.2*math.sin(t*4)); k=e3((t-.45)/.35); jazda(a,l,**{**STR,'powieki':(lerp(.35,-.03,k),)*2},glowa=(0,-.02,-.12),patrz=(-.10,.02)); o=Wzrok.oczy(l); w.ustaw(o,(TX,TY,1.0),t,k,k>.02); kam((x+1.05-.22*u,-.60,1.00),(x+.03,-.48,1.00),31,None,2.6)
    return f
def u_rece():
    zimowe(200,pada=(1,8)); a,l=auto(snieg=0); podsufitka(a); w=Wzrok(ZOL,.016,.40)
    def f(t,u):
        x=6.2+2.0*t; k=e3((t-.55)/.9); a.ustaw(x,-.62-.12*k,-.02-.16*k,-.35*k,t*6,kier=-1.05*k); jazda(a,l,glowa=(0,0,-.22-.05*k),patrz=(-.05,0),powieki=(.0,.0)); o=zkier(a); w.ustaw(o,(TX,TY,1.0),t,1); wkabinie(a,(x+3.2,-.60-.30*k,.62),76,-.05*k)
    return f
# ---------- lato: rower ----------
def dol(x,y,r=.40,z=.0):
    """dziura w asfalcie: ciemne dno, popękany brzeg, trochę wody"""
    r_=random.Random(7); pr=[(r*(1+.13*math.sin(a*3+1)+.08*math.sin(a*7)),a) for a in np.linspace(0,2*math.pi,29)[:-1]]; V=[(x,y,z-.20)];F=[]; n=len(pr)
    for k,zz in((.55,-.18),(.86,-.10),(1.0,.022),(1.16,.030),(1.30,.012)): V+=[(x+rr*k*math.cos(a),y+rr*k*math.sin(a)*.86,z+zz+(r_.uniform(-.008,.012) if k>=1 else 0)) for rr,a in pr]
    F=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n) for j in range(4) for i in range(n)]
    me=D.meshes.new('dz'); me.from_pydata(V,[],F); o=D.objects.new('dz',me); bpy.context.collection.objects.link(o); fin(o,mat('#23262b',.8,bump=.8,bscale=26,var=.3),False); [ball((x+rr*1.4*math.cos(a+.1),y+rr*1.3*math.sin(a+.1),z+.02),r_.uniform(.02,.05),mat('#4b5057',.8,bump=.6),sc=(1,1,.6),seg=10) for rr,a in pr[::3]]
def tarcza(x,y,z,r): pass
DX=2.2
def plasko(*O):
    for o in O:
        o.data.polygons.foreach_set('use_smooth',[False]*len(o.data.polygons)); [o.modifiers.remove(m) for m in list(o.modifiers) if m.type in('WEIGHTED_NORMAL','SUBSURF')]
def asfalt_z_dziura(x0,x1,W,dx,dy,r,m):
    """płyta drogi z prawdziwym otworem"""
    o=box(((x0+x1)/2,0,-.06),(x1-x0,2*W,.16),m,0); c=cyl((dx,dy,0),r*.93,.6,None,seg=40,bev=0); c.scale=(1,.86,1); q=o.modifiers.new('d','BOOLEAN'); q.operation='DIFFERENCE'; q.object=c; q.solver='EXACT'; c.hide_render=True; c.hide_viewport=False; plasko(o,c); return o
def lato():
    niebo('#3f8fe0','#cfe8fb',.8,.6,4); slonce(-.6,.72,'#ffe6b8',4.4); zf=teren_pole(); [setattr(v.co,'z',-.6) for v in D.objects['t'].data.vertices if abs(v.co.y)<.62]; rg=np.random.default_rng(5); asfalt_z_dziura(-9,9,.75,DX,0,.36,mat('#5b6068',.8,bump=.6,bscale=50,var=.18)); dol(DX,0,.34)
    [box((0,y,-.0),(18,.14,.07),mat('#8f7d5f',.9,bump=.8,bscale=30,var=.3),0) for y in(-.82,.82)]; pts=[]
    while len(pts)<46:
        x,y=rg.uniform(-8,8),rg.uniform(2.0,13)
        if all((x-a)**2+(y-b)**2>.7 for a,b,_ in pts): pts.append((x,y,zf(x,y)-.02))
    drzewa(pts[:18],rg.uniform(1.0,1.8,18)); drzewa(pts[18:],rg.uniform(1.0,1.7,28),kol=('#5c9a3c','#79ad48','#4a8a3a'),iglaste=False)
    for zn in(1,-1): G=np.stack([rg.uniform(-4,5.5,4200),zn*rg.uniform(.90,2.6,4200),np.zeros(4200)],1); G[:,2]=[zf(a,b)-.01 for a,b in G[:,:2]]; trawa3(G,.13)
def rowerzysta(): r=Rower(); l=Ludzik(**JA); l.r.parent=r.r; return r,l
def u_rower():
    lato(); r,l=rowerzysta(); w=Wzrok(ZOL,.012,.16); Tw=at(4,4)-UJ['rower'][0]/FPS
    def f(t,u):
        x=-3.3+1.15*t; r.r.location=(x,.02*math.sin(t*4),.03); r.r.rotation_euler=(.03*math.sin(t*4),0,0); k=e3((t-Tw)/.3); q=r.jedz(t*5); q['glowa']=(0,lerp(-.25,.02,k),.05*math.sin(t*3)*(1-k)); l.poza(**q,usmiech=lerp(1.1,-.3,k),powieki=(lerp(.3,-.02,k),)*2,brwi=(lerp(.4,1.1,k),.6*k),patrz=(0,-.15*k)); o=Wzrok.oczy(l); w.ustaw(o,(DX,0,.03),t,k,k>.02); kam((x+2.3-.2*u,-1.75,.95),(x+.35,.0,.62),50,None,5)
    return f
def u_dziura():
    lato(); r,l=rowerzysta(); w=Wzrok(ZOL,.014,.26)
    def f(t,u):
        x=-1.5+1.25*t; r.r.location=(x,0,.03); q=r.jedz(3+t*5); q['glowa']=(0,.12,0); l.poza(**q,usmiech=-.4,powieki=(-.02,-.02),brwi=(1.1,.7),patrz=(0,-.2)); o=Wzrok.oczy(l); w.ustaw(o,(DX,0,.03),t,1); kam((DX+1.75-.15*u,-.42,.34),(DX-1.1,0,.46),50,3.0,5,drg=.004,t=t)
    return f
def u_bum():
    lato(); r,l=rowerzysta(); od=kuleczki(70,(-.15,.15),(-.2,.2),(0,.25),(.006,.018),('#4b5057','#6b7078'),None,seed=9); T=at(5,3)-UJ['bum'][0]/FPS+.12
    def f(t,u):
        k=max(0,t-T); x=min(DX-.40,DX-.40+1.3*(t-T)); p=e3(k/.22); r.r.location=(x,0,.03-.16*p+.10*math.sin(min(math.pi,k*9))*(k>0)); r.r.rotation_euler=(.10*p,.62*p-.12*math.sin(min(math.pi,k*5)),0); q=r.jedz(6+min(t,T)*5); od.location=(DX,0,.0+1.6*k-3.2*k*k) if k>0 else (0,0,-3); od.scale=(1+3*k,)*3
        if k<=0: l.r.parent=r.r; l.r.location=(0,0,0); l.poza(**{**q,'glowa':(0,.1,0)},**STR,buzia=.6)
        else:   # przelot nad kierownicą i lądowanie na brzuchu
            g=e3(k/.55); bz=max(.135,.625+1.35*k-4.3*k*k); bx=-.14+1.75*min(k,.55)+.22*(1-math.exp(-5*max(0,k-.55))); l.r.parent=None; l.r.location=(DX-.40,0,.03); v=.05*math.sin(k*40)*(k<.6); W=max(0,k-.62)
            l.poza(biodra=(bx,0,bz),pochyl=(0,lerp(.30,1.42,g),0),glowa=(0,lerp(0,-1.05,g),.12*math.sin(W*9)*(W>0)),L=(bx+lerp(.35,.62,g),.24,bz+lerp(.10,-.05,g)),R=(bx+lerp(.35,.62,g),-.24,bz+lerp(.10,-.05,g)),stopaL=(bx-lerp(.05,.33,g),.10,bz+v+lerp(-.33,.02,g)),stopaP=(bx-lerp(.05,.33,g),-.10,bz-v+lerp(-.33,.02,g)),**{**STR,'powieki':(lerp(-.03,.35,e3(W*3)),)*2},buzia=1-.8*e3(W*4))
        kam((DX+.75,-3.1,.80),(DX+.18+.25*e3(k/.6),0,.50),56,None,6,drg=.03*max(0,1-k/.35)*(k>0),t=t)
    return f
# ---------- samolot ----------
CX=26
def niebo_lotu():
    niebo('#3b78c2','#ffd9ae',.85,.75,6); slonce(-.7,.5,'#ffe0ae',4.6); n=60; X=np.linspace(-70,100,n); XX,YY=np.meshgrid(X,X); V=np.stack([XX,YY,-20+1.0*np.sin(XX*.12)*np.cos(YY*.1)],-1).reshape(-1,3); pal=['#7fa845','#d9b84a','#5f9440','#c9a04a','#4c8038']; kk=np.array([lin(h)[:3]+[1] for h in pal],np.float32); C=kk[((np.floor(XX/7+YY*.02)+2*np.floor(YY/5))%5).astype(int)].reshape(-1,4)
    me=D.meshes.new('t'); me.from_pydata(V.tolist(),[],[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]); a=me.attributes.new('kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',C.ravel()); o=D.objects.new('t',me); bpy.context.collection.objects.link(o); fin(o,matkol(.9,.2,3,var=.2),True)
    rg=np.random.default_rng(2); pts=[(x,y,-20+1.0*math.sin(x*.12)*math.cos(y*.1)) for x,y in rg.uniform((-40,-45),(70,45),(420,2)) if (x-CX)**2+y*y>60]; drzewa(pts,rg.uniform(1.6,2.8,len(pts)),kol=('#4a8a3a','#3f7a35'),iglaste=False)
def tarcza_na_ziemi(x,y,z,r):
    for i,k in enumerate(('#f4f1ea','#d8342b','#f4f1ea','#d8342b','#f4f1ea','#d8342b')): cyl((x,y,z+.02*i),r*(1-i*.17),.03,mat(k,.8,bump=.1),seg=64,bev=0)
def u_samolot():
    niebo_lotu(); tarcza_na_ziemi(CX,0,-19,5.2); p=Samolot(); w=Wzrok(ZOL,.022,.9); pt=mat('#ffffff',.9,sss=.3)
    for x,y,z_,r in((7,-7,-6,1.6),(15,8,-9,2.0),(-4,9,-5,1.8),(20,-12,-12,2.4)): [ball((x+q*r*.7,y+.3*q,z_-.15*abs(q)*r),r*(1-.22*abs(q)),pt,sc=(1.1,1,.62),seg=24) for q in(-1,0,1)]
    def f(t,u):
        d=.62; x=.9*t; p.r.location=(x,0,-.65*t); p.r.rotation_euler=(.10*math.sin(t*2),lerp(.18,d,e3(t/1.3)),0); p.krec(t); p.l.poza(L=(.20,.10,.42),R=(.20,-.10,.42),powieki=(-.02,-.02),brwi=(1,.6),usmiech=-.3,glowa=(0,.12,0)); o=Wzrok.oczy(p.l); w.ustaw(o,(CX,0,-18.7),t,1); kam((x-3.6+.3*u,-1.75,1.25-.55*t),(x+3.0,.55,-1.75-.7*t),54,4.2,7,roll=.06*math.sin(t*1.5),drg=.010,t=t)
    return f
def u_wlatuje():
    niebo_lotu(); tarcza_na_ziemi(CX,0,-19,5.2); p=Samolot(); w=Wzrok(ZOL,.022,.7); T=UJ['wlatuje']; dl=(T[1]-T[0])/FPS
    def f(t,u):
        k=min(1,t/dl)**1.25; q=Vector((CX-15,0,-7.6)).lerp(Vector((CX-1.5,0,-17.9)),k); p.r.location=q; p.r.rotation_euler=(.05*math.sin(t*4),.655,0); p.krec(t); p.l.poza(L=(.20,.10,.42),R=(.20,-.10,.42),powieki=(-.04,-.04),brwi=(1.2,1),buzia=.9*k,usmiech=-.6,glowa=(0,-.05,0)); o=Wzrok.oczy(p.l); w.ustaw(o,(CX,0,-18.7),t,1); kam((CX+3.4,-2.6,-17.5),(CX-2.2-3.0*(1-k),0,-16.4+1.8*(1-k)),52,None,6,drg=.03*k*k,t=t)
    return f
def u_cel():
    """samolot wbity w środek tarczy, pilot siedzi obok i widzi gwiazdki"""
    niebo_lotu(); tarcza_na_ziemi(CX,0,-19,5.2); p=Samolot(); p.r.location=(CX,.2,-18.05); p.r.rotation_euler=(.12,1.38,.0); l=p.l; l.r.parent=None; l.r.location=(CX+.95,-1.25,-18.86); l.r.rotation_euler=(0,0,-.95); g=[ball((0,0,0),.045,mat('#ffc400',.3,emit=1.3),sc=(1,1,.5),seg=8) for _ in range(5)]
    DY=[ball((0,0,0),.2,mat('#8b9098',.9,alpha=.55),seg=16) for _ in range(9)]; [ball((CX+.9*math.cos(a),.2+.9*math.sin(a),-18.85),.16,mat('#6b4a30',.9,bump=1,bscale=20),sc=(1.2,1.2,.7),seg=12) for a in np.linspace(0,6.28,15)]
    SI=dict(biodra=(0,0,.115),stopaL=(.36,.13,0),stopaP=(.36,-.12,0),kolL=(.2,.25,1),kolP=(.2,-.2,1))
    def f(t,u):
        p.smig.rotation_euler=(2.2*math.exp(-t*2)*3,0,0); l.poza(**SI,L=(.14,.24,.06),R=(.14,-.24,.06),powieki=(.45,.25),brwi=(.8,.8),usmiech=-.2,glowa=(.16*math.sin(t*5),.05,.12*math.cos(t*5)),patrz=(.35*math.sin(t*7),.3*math.cos(t*7))); H=l.r.matrix_basis@Vector((0,0,.98))
        for i,o in enumerate(g): a=t*4.5+i*1.257; o.location=H+Vector((.30*math.cos(a),.30*math.sin(a),.04*math.sin(a*2)))
        for i,o in enumerate(DY): q=(t*.55+i/9)%1; o.location=(CX+.15*math.sin(i*2+q*5),.35+.1*math.cos(i),-18.3+3.0*q); o.scale=(.5+1.9*q,)*3
        kam((CX+4.0-.3*u,-2.75,-17.95),(CX+.28,-.55,-17.95),42,None,6)
    return f
# ---------- z powrotem w aucie ----------
def u_masz():
    pl=zimowe(500,bez=15.3); a,l=auto(); w=Wzrok(ZOL,.018,.22)
    def f(t,u): x=8.4+2.2*t; a.ustaw(x,-.9-.25*t,-.20,-.25,t*8,.03*math.sin(t*8),kier=-.7); jazda(a,l,**STR,glowa=(0,0,-.05)); o=Wzrok.oczy(l); w.ustaw(o,(TX-.2,TY,.95),t,1); pl.location=(4,0,-1.0*t); kam((TX+2.0,TY+.40+.06*u,.85),(TX-4.1,-2.48,1.0),56,6.5,8)
    return f
def u_krzyczy():
    pl=zimowe(400); a,l=auto()
    def f(t,u): x=10+1.2*t; a.ustaw(x,-1.05,-.15,-.2,t*6,.03*math.sin(t*13),kier=-.25+.12*math.sin(t*22)); jazda(a,l,**{**STR,'brwi':(.1,-1.1)},buzia=.75+.25*math.sin(t*17),glowa=(.05*math.sin(t*19),-.10,-.06)); kam((x+1.35-.40*e3(u),-1.05,1.20),(x-.05,-.84,.99),36,None,2.8,roll=.07*math.sin(t*6),drg=.010,t=t)
    return f
def u_slyszy():
    zimowe(200,pada=(1,8)); a,l=auto(snieg=0); podsufitka(a); w=Wzrok(ZOL,.016,.30)
    def f(t,u): x=10.3+1.1*t; a.ustaw(x,-1.25-.12*t,-.24,-.35,t*5,.02*math.sin(t*9),kier=-1.05); jazda(a,l,glowa=(0,0,-.05),powieki=(0,0)); o=zkier(a); w.ustaw(o,(TX,TY,1.0),t,1,sk=1+.3*math.sin(t*9)); wkabinie(a,(TX,TY+.35,lerp(.35,.80,e3(u))),lerp(76,56,e3(u)),t=t,drg=.004)
    return f
def u_zrob():
    pl=zimowe(300); a,l=auto(); w=Wzrok(ZOL,.013,.16)
    def f(t,u): x=12.0+.25*t; a.ustaw(x,-1.45,-.18,-.3,t*3,.02*math.sin(t*11),kier=-.9); d=.10*math.sin(t*13)*u; jazda(a,l,**{**STR,'powieki':(.12+.1*u,.12+.1*u),'brwi':(-.2,-.9)},buzia=.10,glowa=(.05*math.sin(t*15)*u,0,.05+.20*e3(u)+d*.3),patrz=(-.25-.35*u,0)); o=Wzrok.oczy(l); w.ustaw(o,(TX,TY,1.0),t,1,drga=.5*u); kam((x+1.25-.18*u,-1.42,1.16),(x-.02,-1.22,.99),36,None,2.8,drg=.004*u,t=t)
    return f
def u_przestan():
    """z góry: linia puszcza drzewo i przeskakuje na drogę"""
    pl=zimowe(200,pada=(0,2)); a,l=auto(); w=Wzrok(ZOL,.030,.34); b=Wzrok(BLE,.030,.34); T=.55
    def f(t,u):
        x=11.6+.9*t; k=e3((t-T)/.32); a.ustaw(x,-1.30,-.20,lerp(-.35,.25,k),t*4,.02*math.sin(t*9),kier=lerp(-.9,.5,k)); jazda(a,l,glowa=(0,0,lerp(-.1,.35,k)),patrz=(.1*k,0),**{**STR,'usmiech':-.2}); o=Wzrok.oczy(l); w.ustaw(o,(TX,TY,1.0),t,1,t<T); c=Vector((TX,TY,1.0)).lerp(Vector((20,-.5,.05)),k); b.ustaw(o,c,t,1,t>=T); kam((9.2+.3*t,.8,4.4),(15.2,-1.35,.35),50,None,8)
    return f
def u_droga():
    pl=zimowe(400); a,l=auto(); b=Wzrok(BLE,.020,.42)
    def f(t,u): x=11.6+1.3*t; k=e3(t/1.6); a.ustaw(x,-1.25+.35*k,lerp(-.12,.12,k),.12*(1-k),t*6,.015*math.sin(t*7),kier=.4*(1-k)); jazda(a,l,glowa=(0,-.02,.0)); o=Wzrok.oczy(l); b.ustaw(o,(x+11+4*k,-.62,.03),t,1); pl.location=(4-2*t,0,-1.0*t); kam((x-3.3,.25,1.72),(x+6,-1.05,.80),52,None,7)
    return f
def u_gaz():
    """stopa schodzi z pedału gazu"""
    niebo('#5b93d6','#ffe3c4',.6); C=mat('#23272d',.85,bump=.8,bscale=80,sheen=.4); box((0,0,-.03),(3,3,.06),C,0); box((.52,0,.45),(.08,3,1.2),mat('#2b3037',.8,bump=.5,bscale=60),.02,rot=(0,.25,0)); M=mat('#d5dade',.18,metal=1); G=mat('#15171a',.7)
    def pedal(y,w,h): e=pusty(None,(.40,y,.10)); box((0,0,h/2),(.035,w,h),M,.015,par=e); [box((-.022,0,h*(.18+.16*q)),(.016,w*.84,h*.07),G,.006,par=e) for q in range(5)]; tube([(.02,0,h*.8),(.10,0,h+.10),(.14,0,h+.35)],.018,G,par=e); return e
    g=pedal(-.26,.13,.34); h=pedal(.02,.20,.19); h.location.z=.20; sp=pedal(.30,.17,.19); sp.location.z=.20
    N=pusty(None); BU=mat('#f4f1ea',.4,coat=.3); ball((.02,0,.07),.12,BU,sc=(1.55,.95,.62),par=N); ball((.02,0,.025),.125,mat('#d9442b',.5),sc=(1.57,.97,.22),par=N); tube([(-.05,0,.10),(-.10,0,.32),(-.20,0,.62),(-.36,0,.95)],.095,mat(JA['spodnie'],.7,bump=.25,bscale=200),radii=[.95,1,1.1,1.2],par=N); [box((.06+.035*q,0,.140-.012*q),(.012,.09,.012),mat('#d9442b',.5),.004,par=N) for q in range(3)]
    light('AREA',(-.9,-1.0,1.3),(.3,-.2,.2),'#ffe0b0',26,.6); light('AREA',(-.4,1.2,1.2),(.3,-.1,.2),'#7fc4ff',18,.6); light('POINT',(.35,.55,.75),None,'#22c8ff',2.5,.1)
    def f(t,u): k=e3((t-.35)/.40); g.rotation_euler=(0,lerp(.62,.18,k),0); N.location=lv((.24,-.26,.17),(.02,-.26,.20),k); N.rotation_euler=(0,lerp(-.35,-.62,k),0); kam((-.95+.10*u,-.95,.66),(.30,-.15,.24),44,None,5)
    return f
def u_spokoj():
    zimowe(200,pada=(1,8)); a,l=auto(snieg=0); podsufitka(a); b=Wzrok(BLE,.013,.40)
    def f(t,u): x=12.4+1.2*t; k=e3(t/1.2); a.ustaw(x,-.90+.12*k,lerp(.08,.0,k),0,t*6,kier=lerp(.55,0,k)); jazda(a,l,glowa=(0,0,-.02)); o=zkier(a); b.ustaw(o,(x+13,-.62,.10),t,1); wkabinie(a,(x+3.4,-.62,.62),76,.03*(1-k))
    return f
def u_prostuje():
    pl=zimowe(500); a,l=auto(); b=Wzrok(BLE,.018,.3)
    def f(t,u): x=11.0+2.0*t; k=e3(t/.9); a.ustaw(x,-1.05+.25*k,lerp(.38,0,k),lerp(-.35,0,k),t*9,.04*(1-k)*math.sin(t*9),kier=lerp(-.9,0,k)); jazda(a,l,powieki=(.1,.1),brwi=(.7,.2),usmiech=.2); o=Wzrok.oczy(l); b.ustaw(o,(x+12,-.7,.05),t,1); pl.location=(5,0,-1.0*t); kam((x+3.7,.35,.80),(x+.1,-.75,.62),44,None,5)
    return f
def u_mija():
    pl=zimowe(500); a,l=auto(); sn=kuleczki(170,(-1.2,1.2),(-1.2,1.2),(-.2,.5),(.02,.07),('#ffffff',),mat('#ffffff',.6,sss=.2),seed=6)
    def f(t,u): x=12.6+4.6*t; a.ustaw(x,-.82,0,0,t*20,.01*math.sin(t*9),kier=0); jazda(a,l,powieki=(.05,.05),glowa=(0,0,-.5*max(0,1-abs(x-TX+.5)/2)),brwi=(.9,.3),usmiech=.3); q=max(0,t-.55); sn.location=(TX,TY,2.9-1.6*q-3.0*q*q); kam((TX+1.9,TY-3.3,1.15),(TX-.15+.35*u,TY+1.0,1.22),50,None,6)
    return f
def u_dumny():
    pl=zimowe(500,dr=0); a,l=auto()
    def f(t,u): x=2+3*t; a.ustaw(x,-.7,0,0,t*14,.012*math.sin(t*6),kier=.10*math.sin(t*3)); jazda(a,l,powieki=(.46,.46),brwi=(.8,-.5),usmiech=1.4,buzia=.15+.15*math.sin(t*6),glowa=(.10*math.sin(t*6.3),-.16,.06*math.sin(t*3)),patrz=(0,.05)); pl.location=(-1*t,0,-1.0*t); kam((x+1.62-.10*u,-.80,1.02),(x-.05,-.50,.92),38,None,3.2)
    return f
HX=17.0
def zima_z_dziura():
    pl=zimowe(500,dr=0); dl_=[o for o in D.objects if o.type=='MESH' and abs(o.dimensions.x-98)<.1 and o.dimensions.y>3]; o=dl_[0]; c=cyl((HX,-.62,0),.50,.6,None,seg=40,bev=0); c.scale=(1,.86,1); q=o.modifiers.new('d','BOOLEAN'); q.operation='DIFFERENCE'; q.object=c; q.solver='EXACT'; c.hide_render=True; plasko(o,c); dol(HX,-.62,.52,-.01); return pl
def u_widzisz():
    zima_z_dziura(); a,l=auto(); w=Wzrok(BLE,.022,.42); y=Wzrok(ZOL,.022,.50)
    def f(t,u): x=8.0+3.0*t; k=e3((t-.45)/.22); a.ustaw(x,-.66,0,0,t*14,0,kier=0); jazda(a,l,glowa=(0,.05*k,0),powieki=(0,0)); o=Wzrok.oczy(l); c=Vector((HX+6,-.6,.05)).lerp(Vector((HX,-.62,.05)),k); w.ustaw(o,c,t,1,k<.5); y.ustaw(o,c,t,1,k>=.5); kam((x-2.7,.75,1.95),(HX-1.6,-.62,.35),50,None,8)
    return f
def u_koniec():
    pl=zima_z_dziura(); a,l=auto(); od=kuleczki(130,(-.3,.3),(-.4,.4),(0,.2),(.008,.022),('#4b5057','#eef4fc'),None,seed=9); T=at(16,3)-UJ['koniec'][0]/FPS+.30; KO=pusty(None); cyl((0,0,0),.125,.025,mat('#dfe4e8',.12,metal=1),rot=(math.pi/2,0,0),par=KO); [box((.062*math.cos(q),-.016,.062*math.sin(q)),(.11,.012,.03),mat('#8d949b',.3,metal=1),.004,rot=(0,-q,0),par=KO) for q in np.linspace(0,2*math.pi,6)[:-1]]
    def f(t,u):
        k=max(0,t-T); p=e3(k/.16); x=HX-.72+min(0,3.2*(t-T)); b=math.exp(-k*3.2)*math.sin(k*17)*(k>0); a.ustaw(x,-.66,0,0,min(t,T)*14,0,kier=0); a.r.location.z=-.06*p+.05*b; a.r.rotation_euler=(-.05*p,.17*p+.05*b,0)
        z2=e3((k-.75)/.3); jazda(a,l,powieki=(lerp(-.03,.50,z2),)*2,brwi=(lerp(1.3,-.1,z2),lerp(.8,.1,z2)),usmiech=lerp(-.5,-.55,z2),buzia=.9*(1-e3(k/.5))*(k>0),glowa=(0,.30*b+.02,lerp(0,-.42,z2)),patrz=(0,0)); od.location=(HX+.1,-.95,.0+1.3*k-3.4*k*k) if k>0 else (0,0,-4); od.scale=(1+2.4*k,)*3
        g=max(0,k-.10); KO.location=(HX+.25+1.35*(1-math.exp(-g*1.3)),-1.05-.42*g/(1+g*.4),.125+.30*abs(math.sin(g*6))*math.exp(-g*2.6)) if k>0.1 else (0,0,-4); s_=min(1,max(0,(g-1.2)/.5)); KO.rotation_euler=(1.35*e3(s_),g*9*(1-.5*s_),-.6*g/(1+g)); 
        kam((HX+2.25-.15*u,-2.35,.98),(HX-.45,-.70,.55),46,None,6,drg=.035*max(0,1-k/.3)*(k>0),t=t)
    return f
if __name__=='__main__': uruchom()
