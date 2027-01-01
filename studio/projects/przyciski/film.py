"""Film „przyciski”: czerwony albo niebieski, cała Polska ma minutę. Użycie: patrz makieta/wspolne.py"""
import os
BAZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../makieta'); PROJ='przyciski'
for q_ in('wspolne','auto','otchlan','pieniadze','zycie'): exec(open(f'{BAZA}/{q_}.py').read())
LOOK='AgX - Punchy'; EKSP=.65
KOL=[('spada',0),('wies',at(1)-.14),('blok',at(1,6)-.10),('czerwony',at(2)-.14),('niebieski',at(3)-.14),('waga_',at(3,3)-.12),('znikaja',at(4)-.14),('klik',at(5)-.14),('babcia_',at(6)-.14),('ladny',at(7)-.14),('telefony',at(8)-.14),('slupki',at(9)-.14),('siodmy',at(10)-.14),('sekund',at(11)-.14),('polowa',at(12)-.14),('brak',at(13)-.14),('twoj',at(13,3)-.10),('zmienia',at(14)-.14),('uratowani',at(15)-.14),('babcia2',at(16)-.14),('dlaciebie',at(17)-.12),('znowu',at(18)-.14),('puf',at(18,5)+.40)]
PRZES=dict(spada=.0,czerwony=.0,ladny=.0,puf=.0,klik=.0,zmienia=.0,twoj=.0)
OR='#f2a516'; SC='#2f7f74'
def bohater(): return Ludzik(bluza=OR,spodnie='#37415a',wlosy='#1f1713',skora='#f0b88f')
ZDZ=dict(powieki=(-.05,-.05),brwi=(1.1,-.2),usmiech=-.2,buzia=.6); STR=dict(powieki=(-.05,-.05),brwi=(.9,-.9),usmiech=-.6)
LUD=(dict(bluza='#c8452f',spodnie='#2f3f63',wlosy='#c99a4a'),dict(bluza='#3f86c9',spodnie='#3a3550',wlosy='#1f1713',kaptur=False),dict(bluza='#5a8a4a',spodnie='#4a3b2a',wlosy='#7a3a1c'),dict(bluza='#eadfca',spodnie='#22262e',siwy=True,kaptur=False),dict(bluza='#8a5aa6',spodnie='#22262e',wlosy='#15120f',okulary=True,kaptur=False))
def tlumek(n,bab=(1,4)):
    L=[]
    for i in range(n): L.append(kobieta(('#e0567f','#2f9fb0','#d98a2a')[i%3],'#3a3550',('#a8481e','#2c1a12','#d9a84a')[i%3]) if i%3==1 else Ludzik(**LUD[i%5]))
    return L
def pok(): pokoj(0,SC); swiatlo_pokoj(1.1)
def scena_stol(yl=0,gx=.14):
    pok(); stol(); g=Guziki((gx,0,.44),.95); l=bohater(); l.r.location=(-.60,yl,.24); light('AREA',(1.3,-.5,1.6),(-.2,0,.7),'#fff3d6',30,.5); return l,g
def dlon(rek=OR,sk=1):
    """wielka ręka do zbliżeń: palec wskazujący w dół (-Z), rękaw do tyłu (-X)"""
    d=pusty(); d.scale=(sk,)*3; S=mat('#f0b88f',.42,coat=.25,sss=.25); ball((0,0,.16),.085,S,sc=(1.1,1,.9),par=d); tube([(.045,0,.14),(.062,0,.07),(.055,0,.0)],.028,S,radii=[1.1,1,.85],par=d); [tube([(.05,y,.15),(.075,y,.095),(.03,y,.085)],.026,S,par=d) for y in(-.045,.045)]; tube([(-.01,.07,.16),(.045,.095,.12),(.07,.07,.085)],.025,S,par=d); tube([(-.05,0,.19),(-.25,0,.27),(-.62,0,.40)],.085,mat(rek,.62,bump=.25,bscale=160,sheen=.3),radii=[.95,1.05,1.2],par=d); return d
# ---------- wybór ----------
def u_spada():
    """skrzynka właśnie spadła na stół: kurz, talerz w powietrzu, on odskakuje"""
    l,g=scena_stol(); K=Roj(150,('#e9e0cf','#d3c6ae','#b98a5a'),matkol(.9,0,10)); rg=np.random.default_rng(3); a=rg.uniform(0,6.28,150); v=rg.uniform(.5,1.6,150); T=lathe([(0,0),(.10,.0),(.15,.035),(.145,.04),(.09,.012),(0,.012)],mat('#f4f1ea',.2,coat=1)); J=Roj(5,('#fff3c4','#ffd23a'),matkol(.4,0,10)); box((.10,0,2.62),(.95,1.35,.02),mat('#151515',1),0)
    def f(t,u):
        q=t+.05; h=.10*abs(math.sin(min(t,.33)*9.5))*max(0,1-t/.33); g.r.location.z=.44+h; g.r.rotation_euler=(.05*math.sin(t*16)*max(0,1-t/.5),.04*math.sin(t*14)*max(0,1-t/.5),0); r=.35+v*(1-np.exp(-q*3))*.6; K.ustaw(np.stack([.14+r*np.cos(a)*.7,r*np.sin(a),np.maximum(.47,.47+1.2*v*q*(.3+.7*np.sin(a*5)**2)-2.2*q*q)],1),(.012+.018*(v/1.6)).reshape(-1,1)*max(.001,1-t/1.6)); g.wcisk(0,0,.5+.4*math.sin(t*7),.5-.4*math.sin(t*7))
        T.location=(.30+.15*t,.70+.45*t,.60+1.9*q-4.2*q*q) if q<.50 else (.38,.93,.445); T.rotation_euler=(q*7,q*3,0) if q<.5 else (0,0,0); P_=np.array([[.30,.62+.06*i,.62] for i in range(5)])+np.array([[.3-.1*i,.5+.2*i,1.9+.25*i] for i in range(5)])*q; P_[:,2]=np.maximum(P_[:,2]-4.5*q*q,.02); J.ustaw(P_,np.array([[.05,.05,.03],[.03,.03,.03],[.045,.05,.03],[.03,.03,.03],[.04,.04,.02]]))
        k=e3((t-.55)/.35); s_=.25*math.sin(t*3.0)*k; l.poza(powieki=(-.05,-.05),brwi=(1.1,-.5),usmiech=-.3,buzia=lerp(1,.35,k),L=lv((.02,.33,.70),(.20,.17,.38),k),R=lv((.02,-.33,.70),(.20,-.17,.38),k),lokL=(0,1,-.1),lokP=(0,-1,-.1),pochyl=(0,lerp(-.32,.10,k),0),glowa=(0,lerp(-.1,.18,k),s_),patrz=(1.5*s_,-.35*k)); kam((1.85-.30*u,-.10,1.30-.08*u),(-.10,.0,.80),50,2.0,4,drg=.03*max(0,1-t/.35),t=t)
    return f
def spad_skrzynki(N,XY,seed=1):
    rg=np.random.default_rng(seed); G=[]
    for i in range(N): g=Guziki((0,0,0),1); G.append(g)
    return G
def u_wies():
    """skrzynki lecą z nieba na wieś, jedna ląduje na aucie"""
    niebo('#2f86e6','#cfe8fb',.9,.55,3); slonce(-.6,.8,'#ffe6b8',4.2); box((-4,0,-.05),(26,26,.1),mat('#6f9a4a',.9,bump=.6,bscale=10,var=.2),0); box((.35,0,-.02),(1.7,26,.06),mat('#6a6d72',.8,bump=.5,bscale=50),0); [chata(-2.6,y,1.25,math.pi/2,snieg=0,seed=i+1) for i,y in enumerate((-2.9,.1,3.1))]; rg=np.random.default_rng(4); pts=[(rg.uniform(-12,-5),rg.uniform(-9,9),0) for _ in range(40)]+[(-1.6,-1.45,0),(-1.5,1.75,0)]; drzewa(pts,rg.uniform(1.3,2.2,len(pts)),kol=('#5c9a3c','#79ad48','#4a8a3a'),iglaste=False); a=Auto((.35,.05,0),math.pi/2+.1,'#d8b13a',0,1)
    D_=[(.35,.05,1.02,.16,.78),(-2.6,.1,2.9,.30,.9),(-1.0,1.25,0,.5,.7),(.2,-1.35,0,.62,.7),(-3.0,-2.6,3.2,.75,.9),(-2.5,3.0,3.1,.55,.9),(-5,1.5,1,.4,.9),(-5.5,-1.5,1,.7,.9)]; G=[Guziki((x,y,9),sk,.3*i) for i,(x,y,z,T,sk) in enumerate(D_)]; K=Roj(120,('#e9e0cf','#bfe3ff','#d3c6ae'),matkol(.5,0,10)); v=rg.normal(0,1,(120,3)); v[:,2]=abs(v[:,2])*1.3+.3
    def f(t,u):
        for i,(g,(x,y,z,T,sk)) in enumerate(zip(G,D_)): q=T-t; zz=z+7.5*q+2*q*q if q>0 else z+.14*abs(math.sin(min(-q,.3)*10.4))*max(0,1+q/.3); g.r.location=(x,y,zz); g.r.rotation_euler=(.5*q if q>0 else 0,.7*q if q>0 else (.05 if i==0 else 0),.3*i)
        k=e3((t-.16)/.06); a.r.scale=(1+.05*k,1+.08*k,1-.24*k); q=max(0,t-.16); K.ustaw(np.array([.35,.05,.9])+v*q*np.array([1.1,1.1,1.0])-np.array([0,0,3.2])*q*q if q>0 else np.full((120,3),-9.),.02+.015*(np.arange(120)%3).reshape(-1,1)); kam((5.0-.3*u,-1.2,1.75),(-.8,.10,1.35),47,None,9,drg=.03*max(0,1-abs(t-.24)/.2),t=t)
    return f
def u_blok():
    niebo('#3f8fe0','#d8ecfb',.9,.6,6); slonce(-.6,.7,'#ffe6b8',4.0); bloki([(-3.4,-1.9,3.4,1.2,5.6,PAL[1]),(-3.6,2.1,3.6,1.2,4.9,PAL[3]),(-6.4,0,4.6,1.2,7.2,PAL[2]),(-6.6,-5.8,4.0,1.2,6.4,PAL[4]),(-6.6,5.8,4.0,1.2,6.8,PAL[0])],0); box((-2,0,-.06),(24,24,.1),mat('#6f9a4a',.9,bump=.6,bscale=10,var=.2),0); rg=np.random.default_rng(4); drzewa([(-1.9,-.2,0),(-1.8,.7,0),(-1.6,-3.2,0),(-1.6,3.3,0)],np.array([1.3,1.1,1.5,1.4]),kol=('#5c9a3c','#79ad48'),iglaste=False); N=26; P0=np.stack([rg.uniform(-5.6,-1.0,N),rg.uniform(-3.6,3.6,N),rg.uniform(0,9,N)],1); G=[Guziki((0,0,0),.8) for _ in range(N)]
    def f(t,u):
        for i,g in enumerate(G): g.r.location=(P0[i,0],P0[i,1],(P0[i,2]-4.2*t)%9); g.r.rotation_euler=(.5*math.sin(t*3+i),.5*math.cos(t*2.6+i*2),i+.8*t)
        kam((5.6-.6*u,-.9,1.1),(-2.6,.0,3.0+.1*u),52,None,10)
    return f
def u_czerwony():
    """z góry na czerwony guzik: on w czerwonym świetle trzyma kciuk w górze"""
    l,g=scena_stol(); light('POINT',(.1,.26,.95),None,'#ff3020',16,.15); g.r.location=(.16,0,.44)
    def f(t,u): g.wcisk(.0,0,1.0+.5*math.sin(t*8),.08); l.poza(powieki=(.35,.35),brwi=(.4,.3),usmiech=1,L=(.20,.17,.38),R=(.20,-.21,.60),obrP=(0,0,0),lokP=(-.2,-1,-.6),glowa=(0,.14,.25),patrz=(.25,-.35)); kam((1.05-.15*u,.42,1.22),(-.12,.12,.68),48,1.15,4)
    return f
def u_niebieski():
    niebo('#3f86e6','#dbeaff',.9,.5,2); slonce(-.6,.7,'#ffeccc',3.4); podloga(-4,3,-4,4,('#cfd8e4','#dbe2ec','#c6d0dd')); L=tlumek(7); g=babcia(); L.append(g); light('AREA',(1.6,0,2.2),(-.6,0,.5),'#9fc4ff',90,1.6); PO=[(0,-.62),(-.05,.0),(0,.62),(-.55,-.95),(-.6,-.32),(-.6,.32),(-.55,.95),(.42,.26)]; K=Konfetti(160,(-1.6,1.2),(-1.8,1.8),2.8)
    def f(t,u):
        K.ust(t)
        for i,(l,(x,y)) in enumerate(zip(L,PO)): h=.07*abs(math.sin(t*8+i*1.1)); l.r.location=(x,y,h); l.poza(powieki=(.3,.3),brwi=(.6,0),usmiech=1.1,buzia=.5*(i%2),L=(.05,.27,.76),R=(.05,-.27,.76),lokL=(0,1,0),lokP=(0,-1,0),glowa=(.08*math.sin(t*6+i),-.05,0)) if i!=7 else l.poza(powieki=(.45,.45),usmiech=1.1,L=(.14,.14,.40),R=(.14,-.14,.40),glowa=(.08*math.sin(t*5),0,0))
        kam((3.0-.3*u,-.15,1.35),(-.2,.02,.66),48,None,7)
    return f
def rynek():
    niebo('#3f8fe0','#ffe0b8',.95,.55,5); slonce(-.8,.6,'#ffe2b0',4.2); bruk(-3.2,3,-3.2,3.2,.17,('#a59c90','#b5aba0','#978f86')); mariacki((-4.6,.9,0),1.75).rotation_euler=(0,0,math.pi/2); [kamienica(-4.2,y,1.5,2.4+.3*i,k,math.pi/2,szczyt=i%2,seed=i) for i,(y,k) in enumerate(((-2.0,'#e8c27a'),(-3.5,'#d98a6a'),(-5.0,'#9cc0b0')))]; kamienica(-4.2,3.4,1.5,2.7,'#c9a6c4',math.pi/2,szczyt=1,seed=7)
def u_waga_():
    rynek(); W=Waga((-.3,0,0),1.15,50,r=.60); L=tlumek(4); PO=[(-.9,-1.35,.5),(-.9,1.35,-.5),(.55,-1.25,1.9),(.60,1.20,-2.0)]
    def f(t,u):
        D1=(UJ['waga_'][1]-UJ['waga_'][0])/FPS; k=e3((t-D1*.35)/.5); W.ustaw(lerp(-.55,.75,k)+.05*math.sin(t*9)*math.exp(-3*max(0,t-D1*.35-.5)))
        for i,(l,(x,y,w)) in enumerate(zip(L,PO)): l.r.location=(x,y,0); l.r.rotation_euler=(0,0,w); l.poza(powieki=(0,0),brwi=(.9,-.2),usmiech=lerp(-.2,1,k),buzia=.4,glowa=(0,-.25,0),L=(.05,.2,.32),R=(.05,-.2,.32))
        kam((4.3-.4*u,-.5,1.35),(-.3,0,1.12),50,None,8)
    return f
def u_znikaja():
    niebo('#3f86e6','#dbeaff',.8,.5,2); slonce(-.6,.7,'#ffeccc',3.0); podloga(-4,3,-4,4,('#cfd8e4','#dbe2ec','#c6d0dd')); L=tlumek(5); PO=[(0,-.62),(.05,.02),(0,.64),(-.6,-.34),(-.6,.36)]; D1=(UJ['znikaja'][1]-UJ['znikaja'][0])/FPS; T0=chw('znikaja',4,5)-.10; TT=[T0+.02,T0+.50,T0+.18,T0+.34,T0+.10]; PF=[Puf(seed=i+1) for i in range(5)]; light('AREA',(1.6,0,2.2),(-.4,0,.5),'#9fc4ff',80,1.6)
    def f(t,u):
        for i,(l,(x,y),T,p) in enumerate(zip(L,PO,TT,PF)):
            l.r.location=(x,y,0); b=e3((t-T0+.1)/.2); l.poza(powieki=(-.05,-.05),brwi=(1,-.8),usmiech=-.5,buzia=.3+.4*b,glowa=(0,0,(.7*(-1)**i)*b),L=(.12,.22,.36+.14*b),R=(.12,-.22,.36+.14*b),patrz=(.3*math.sin(t*6+i),0)); p.ust(l,t,T,(x,y,0))
        kam((2.55-.2*u,-.12,1.15),(-.15,.01,.60),47,None,6)
    return f
def u_klik():
    """zbliżenie: pięść wbija czerwony guzik"""
    l,g=scena_stol(gx=-.14); T=chw('klik',5,2)-.02; light('POINT',(.5,.26,.9),None,'#ff3020',8,.15)
    def f(t,u):
        k=e3((t-T+.14)/.14); q=min(1,max(0,(t-T)/.05))*(1-.15*e3((t-T-.1)/.2)); g.wcisk(q,0,.4+2.2*q,.2); R=lv((.18,.05,.86),(.60,.255,.475-.0),k); l.poza(powieki=(lerp(.2,.5,k),)*2,brwi=(.2,.5),usmiech=.8,L=(lerp(.10,.37,k),lerp(.25,.25,k),lerp(.78,.52-.06*q,k)),lokL=(-.4,.8,.5),R=(.14,-.20,.38),pochyl=(0,lerp(-.10,.42,k),lerp(.1,-.1,k)),glowa=(0,lerp(0,-.15,k),.1)); kam((1.15-.1*u,.10,1.14),(-.25,.12,.70),48,1.3,4,drg=.02*max(0,1-abs(t-T-.08)/.12),t=t)
    return f
# ---------- babcia ----------
def kuchnia():
    plytki((-1.5,0,.85),5,1.3,'x',('#f3ead8','#efe2c8','#e8d8b6'),.24); box((-1.52,0,.42),(.1,6,.9),mat('#d9a84a',.8),0); box((-1.52,0,2.6),(.1,6,1.0),mat('#e8c98a',.85),0); podloga(-1.5,2.8,-2.5,2.5,('#b5683a','#a85d32','#c0744a')); box((-1.25,-1.15,.42),(.5,1.3,.84),mat('#f4ecd8',.5,coat=.3),.02); box((-1.22,-1.15,.86),(.56,1.35,.05),mat('#8a5a34',.4,coat=.4),.01); lathe([(0,0),(.13,0),(.15,.02),(.15,.17),(.155,.18),(.0,.18)],mat('#3f86c9',.2,coat=1),(-1.2,-.95,.89)); tube([(-1.2,-.79,1.03),(-1.2,-.72,1.03)],.02,mat('#1a1a1a',.4)); ball((-1.2,-.95,1.10),.025,mat('#1a1a1a',.4)); lathe([(0,0),(.06,0),(.08,.09),(.05,.14),(.055,.16)],mat('#c8452f',.3,coat=.6),(-1.2,-1.45,.89)); [ball((-1.2+.07*math.cos(a),-1.45+.07*math.sin(a),1.16+.03*math.sin(a*3)),.04,mat(k,.6)) for a,k in((0,'#ffffff'),(1.3,'#ffd23a'),(2.6,'#ff7ab0'),(3.9,'#ffffff'),(5.1,'#ffd23a'))]; box((-1.46,.75,1.75),(.05,.95,1.05),mat('#f3eee2',.5),.02); box((-1.43,.75,1.75),(.03,.83,.93),mat('#bfe3ff',.3,emit=2.0),0); box((-1.41,.75,1.75),(.03,.04,.93),mat('#f3eee2',.5),0); [tube([(-1.36+.02*math.sin(q*2),.75+b*(.20+.09*q),2.25-q*.26) for q in range(4)],.09,mat('#f6f6f0',.8,sheen=.5)) for b in(1,-1)]
    stol('#a8733f','#f8f4ea'); light('AREA',(1.8,-1.4,2.5),(0,0,.6),'#ffe2b8',110,1.2); light('AREA',(-.9,1.3,2.0),(.2,0,.5),'#cfe6ff',45,.8)
def doniczka(par,loc,sk=1): 
    e=pusty(par,loc); e.scale=(sk,)*3; lathe([(0,0),(.05,0),(.065,.09),(.055,.09)],mat('#c9673f',.6),par=e); [tube([(0,0,.07),(.04*math.cos(a),.04*math.sin(a),.16)],.008,mat('#3f7d3f',.5),par=e) for a in(0,2,4)]; [ball((.045*math.cos(a),.045*math.sin(a),.18),.035,mat(k,.5),par=e) for a,k in((0,'#3f6fe0'),(2,'#6f9cff'),(4,'#3f6fe0'))]; return e
def serwetka(): cyl((-.04,-.27*.95,.452),.33,.006,mat('#ffffff',.8,bump=.4,bscale=60,sheen=.3),bev=0,seg=48)
def u_babcia_():
    kuchnia(); g=Guziki((-.04,0,.44),.9); b=babcia(); b.r.location=(-.44,0,.22); T=telefon('',tlo='#22252c',sk=.66); doniczka(None,(.30,-.68,.45)); TT=chw('babcia_',6,4)-.05; light('POINT',(.3,-.25,.95),None,'#3f7aff',7,.15)
    def f(t,u):
        k=e3((t-TT+.12)/.14); q=min(1,max(0,(t-TT)/.06)); g.wcisk(0,q,.15,.35+1.8*q); R=(.07,.225,.72); b.poza(powieki=(.35,.35),brwi=(.4,-.2),usmiech=.9,buzia=.4*max(0,math.sin(t*14))*(t<TT-.1),L=R,lokL=(-.2,1,-.4),R=lv((.22,-.16,.42),(.36,-.235,.52-.05*q),k),lokP=(-.3,-.8,.5),pochyl=(0,lerp(.02,.34,k),0),glowa=(.10,lerp(.02,-.12,k),0),patrz=(-.2*k,-.25*k)); bpy.context.view_layer.update(); w=b.dlon[0].matrix_world.translation; T.location=w+Vector((.03,.0,.06)); T.rotation_euler=(0,.2+.3*k,1.4); kam((1.75-.2*u,-.12,1.18),(-.18,-.01,.74),48,None,4.5)
    return f
def u_ladny():
    """niebieski guzik z serwetką i kwiatkiem, babcia głaszcze go i jest zachwycona"""
    kuchnia(); g=Guziki((-.04,0,.44),.9); b=babcia(); b.r.location=(-.44,-.20,.22); serwetka(); doniczka(None,(.20,-.66,.45),1.3); doniczka(None,(-.15,-.68,.45),1.1); light('POINT',(.45,-.25,.95),None,'#5f9aff',6,.15); H=[serce(.045,mat('#ff5a8a',.3,coat=1)) for _ in range(5)]
    def f(t,u):
        g.wcisk(0,.15,.1,1.0+.3*math.sin(t*6)); b.poza(powieki=(.55,.55),brwi=(.5,-.2),usmiech=1.2,L=(.15,.12,.56),lokL=(-.3,1,-.5),R=(.33+.03*math.sin(t*7),-.02+.05*math.cos(t*7),.50),lokP=(-.3,-.8,.5),pochyl=(0,.34,0),glowa=(.16+.04*math.sin(t*4),-.05,0),patrz=(-.05,-.4))
        for i,o in enumerate(H): q=(t*.7+i*.2)%1; o.location=(.30+.08*math.sin(i*2),-.24+.16*math.sin(i*2.4+t),.66+.5*q); o.scale=(max(.001,math.sin(q*3.14)),)*3
        kam((1.25-.15*u,-.36,1.10),(-.05,-.22,.70),47,1.3,4)
    return f
# ---------- liczby ----------
def u_telefony():
    """ogromny telefon z ankietą nad tłumem"""
    niebo('#101a38','#27407a',.8); gwiazdy(200); podloga(-5,3,-5,5,('#2b3350','#323b5c','#262e48')); e=pusty(None,(-1.9,0,1.55)); box((0,0,0),(.14,1.9,3.1),mat('#0f1116',.2,coat=1),.10,par=e); box((.075,0,0),(.01,1.74,2.94),mat('#eef2fa',.5,emit=.55),.06,par=e); IN=mat('#1a2030',.6); napis('CZERWONY',(.09,.0,1.28),.19,mat(CZ_,.5,emit=.5),par=e); napis('CZY',(.09,0,1.08),.12,IN,par=e); napis('NIEBIESKI?',(.09,0,.88),.19,mat(NB_,.5,emit=.5),par=e); [cyl((.10,y,.40),.32,.08,mat(k,.15,coat=1,emit=.5),rot=(0,math.pi/2,0),par=e,seg=64) for y,k in((-.43,CZ_),(.43,NB_))]; LI_=[napis(x,(.09,0,-.18),.36,IN,par=e) for x in('12 480','31 955','58 301','79 644','95 500')]; napis('GŁOSÓW',(.09,0,-.46),.16,mat('#5a6478',.6),par=e)
    L=tlumek(7); PO=[(.55,-.95),(.75,-.35),(.60,.30),(.70,.92),(0,-.70),(.05,0.0),(0,.70)]; light('AREA',(-1.2,0,1.9),(.6,0,.4),'#dfe8ff',110,1.6); light('AREA',(2.5,-1.5,2.5),(0,0,.8),'#ffc99a',110,1)
    def f(t,u):
        i=min(4,int(u*6)); [setattr(o,'hide_render',j!=i) for j,o in enumerate(LI_)]
        for j,(l,(x,y)) in enumerate(zip(L,PO)): l.r.location=(x,y,.05*abs(math.sin(t*7+j))); l.r.rotation_euler=(0,0,math.pi+.15*math.sin(j)); up=j%2==0; l.poza(glowa=(.06*math.sin(t*5+j),-.28,0),L=(.06,.24,.80) if up else (.05,.2,.32),lokL=(0,1,0),R=(.05,-.2,.32))
        kam((4.0-.5*u,-.35,1.15),(-.6,0,1.42),50,None,9)
    return f
def u_slupki():
    """dwa słoje z kulkami: niebieski 58, czerwony 42"""
    pok(); stol(); S=mat('#dff0ff',.04,coat=1,alpha=.13); light('AREA',(1.3,-.5,1.9),(.1,0,.8),'#fff3d6',45,.6); light('AREA',(-.9,0,1.9),(.1,0,.8),'#ffffff',30,.6); R_=[]; rg=np.random.default_rng(4)
    for y,k,n in((-.27,('#1b62f0','#3f86ff','#1348c0'),58),(.27,('#e8261c','#ff4a3d','#c41a12'),42)):
        lathe([(0,0),(.235,0),(.24,.02),(.24,1.02),(.25,1.03),(.235,1.03),(.228,1.0),(.228,.02),(0,.015)],S,(.15,y,.44)); P_=[]
        for i in range(n): w=i//7; j=i%7; a=j*1.047+w*.5; rr=0 if j==6 else .143; P_.append((.15+rr*math.cos(a),y+rr*math.sin(a),.515+.108*w))
        r=Roj(n,k,matkol(.15,0,10,coat=1,var=.05),seed=3); R_.append((r,np.array(P_),n))
    N1=napis('58%',(.42,-.27,.66),.17,mat('#ffffff',.4,emit=.9)); N2=napis('42%',(.42,.27,.66),.17,mat('#ffffff',.4,emit=.9)); l=bohater(); D1=(UJ['slupki'][1]-UJ['slupki'][0])/FPS
    def f(t,u):
        for r,P_,n in R_: T=D1*.55*np.arange(n)/58; d=np.clip(T-t+.12,0,None); Q=P_.copy(); Q[:,2]+=4*d+6*d*d; Q[:,2]=np.where(d>.5,9,Q[:,2]); r.ustaw(Q,.064)
        l.r.location=(-.72,0,.30); l.poza(powieki=(0,0),brwi=(.9,-.1),usmiech=.3,buzia=.3,glowa=(0,.02,-.35*e3((t-.4)/.3)),patrz=(-.3,0),L=(.2,.25,.33),R=(.2,-.25,.33)); N1.hide_render=N2.hide_render=t<D1*.5; kam((2.35-.2*u,-.05,1.20),(.05,0,.88),54,None,6)
    return f
def u_siodmy():
    """siedmiu w rzędzie na niebieskim; ostatni ucieka na czerwone"""
    niebo('#3f86e6','#dbeaff',.9,.5,2); slonce(-.5,.75,'#ffeccc',3.4); box((0,-.62,-.05),(3.2,3.35,.1),mat('#2f6fe8',.5,bump=.1,coat=.3),0); box((0,2.55,-.05),(3.2,2.95,.1),mat('#e03a2e',.5,bump=.1,coat=.3),0); box((-3.5,0,-.08),(8,14,.1),mat('#cfd8e4',.8),0); L=tlumek(6)+[Ludzik(bluza='#e9eef2',spodnie='#4a5a6e',wlosy='#d9a84a',skora='#f4c9a4')]; T=chw('siodmy',10,5)-.20
    def f(t,u):
        for i,l in enumerate(L[:6]): k=e3((t-T-.1-.03*(6-i))/.2); l.r.location=(-.12*(i%2),-1.24+.36*i,0); l.poza(powieki=(.25-.3*k,)*2,brwi=(.8*k,0),usmiech=.6-.9*k,buzia=.4*k,glowa=(0,0,.75*k),L=(.05,.19,.32),R=(.05,-.19,.32))
        l=L[6]; q=max(0,t-T); dr=.012*math.sin(t*60)*(q==0); p=min(1,q/.45); l.r.location=(.05,.92+dr+.68*p,.38*math.sin(math.pi*p)); k=e3(q/.15); l.r.rotation_euler=(0,0,1.0*k*(1-e3((q-.5)/.2))); l.poza(powieki=(-.05,-.05),brwi=(1,-1),usmiech=-.6,buzia=.25+.5*k*(p<1),L=lv((.15,.07,.56),(.05,.33,.72),k*(p<1)),R=lv((.15,-.07,.56),(.05,-.33,.72),k*(p<1)),lokL=(0,1,-.5),lokP=(0,-1,-.5),glowa=(0,.05,0)); kam((lerp(4.5,3.5,e3((t-T+.1)/.5)),lerp(-.25,.85,e3((t-T+.1)/.5)),1.35),(-.05,lerp(-.14,.98,e3((t-T+.1)/.5)),.60),50,None,7)
    return f
# ---------- końcówka ----------
def u_sekund():
    pok(); d=pusty(None,(-1.25,0,1.62)); cyl((0,0,0),.52,.10,mat('#f6f3ea',.4,coat=.4),rot=(0,math.pi/2,0),par=d,seg=96); obrecz(.52,.045,mat('#c8232c',.25,coat=1),d,'x',64); [box((.055,.43*math.sin(a),.43*math.cos(a)),(.01,.022,.06 if i%3 else .10),mat('#1a1d24',.5),0,par=d,rot=(-a,0,0)) for i,a in enumerate(np.linspace(0,2*math.pi,13)[:-1])]; w=pusty(d,(.07,0,0)); box((0,0,.17),(.012,.028,.42),mat('#c8232c',.4),.004,par=w); cyl((.01,0,0),.035,.03,mat('#1a1d24',.4),rot=(0,math.pi/2,0),par=w); stol(); g=Guziki((.14,0,.44),.95); l=bohater(); light('AREA',(1.3,-.5,1.7),(-.6,0,1.0),'#fff3d6',45,.6); K=Roj(8,('#9fdcff',),mat('#9fdcff',.05,coat=1)); g.wcisk(.9,0,1.2,.3)
    def f(t,u):
        l.r.location=(-.60,0,.14); w.rotation_euler=(.95*0-(-math.pi*2*(10-math.floor(t*4))/60)*-1,0,0); l.poza(**STR,glowa=(0,.05,.35*math.sin(t*5)),patrz=(.45*math.sin(t*5),-.3),L=(.13,.13,.46),R=(.13,-.13,.46),buzia=.3); q=(t*.8+np.arange(8)/8)%1; K.ustaw(np.stack([np.full(8,-.45),.17*np.sign(np.sin(np.arange(8)*3+1))*(1+.3*q),.80+.14-.30*q*q],1),.014); g.wcisk(.9,0,.7+.6*math.sin(t*13),.7-.6*math.sin(t*13)); kam((1.75-.25*u,-.06,1.22),(-.6,0,1.10),49,None,5,drg=.004,t=t)
    return f
def u_polowa():
    rynek(); W=Waga((-.3,0,0),1.15,60,r=.60); L=tlumek(4); PO=[(-1.0,-1.35,.5),(-1.0,1.35,-.5),(.60,-1.25,1.9),(.65,1.20,-2.0)]
    def f(t,u):
        W.ustaw(.55*math.exp(-2.6*t)*math.cos(t*7))
        for i,(l,(x,y,w)) in enumerate(zip(L,PO)): l.r.location=(x,y,0); l.r.rotation_euler=(0,0,w); l.poza(**STR,buzia=.3,glowa=(0,-.25,.25*math.sin(t*5+i)),L=(.14,.10,.56),R=(.14,-.10,.56),lokL=(0,1,-.5),lokP=(0,-1,-.5))
        kam((4.1-.5*u,.45,1.30),(-.3,0,1.12),50,None,8)
    return f
def u_brak():
    l,g=scena_stol(gx=-.05); g.wcisk(.9,0,1.2,.3)
    def f(t,u): d=math.sin(t*9)*.16; l.poza(**STR,L=(.20,.18,.36),R=(.34,-.02+d,.56+.01*math.sin(t*40)),lokP=(-.3,-1,.2),glowa=(0,.16,.7*d),patrz=(1.8*d,-.38),pochyl=(0,.14,0)); g.wcisk(.9,0,.5+.5*(d>0),.3+1.0*(d<0)); kam((1.45-.3*u,-.05,1.16),(-.20,0,.80),46,1.5,4)
    return f
def u_twoj():
    """jego oczami: dłoń wisi nad guzikami, wszyscy z okna patrzą"""
    l,g=scena_stol(); l.r.location.x=-9; d=dlon(); L=tlumek(3); [setattr(q.r,'location',(.98+.12*(i%2),(i-1)*.52,.16)) for i,q in enumerate(L)]; [setattr(q.r,'rotation_euler',(0,0,math.pi+(1-i)*-.25)) for i,q in enumerate(L)]; box((2.6,0,1.5),(.1,7,3.2),mat(SC,.85),0); light('AREA',(-.3,0,2.0),(1,0,.6),'#fff0d8',60,.8)
    def f(t,u):
        y=.24*math.sin(t*3.6+1.2); d.location=(.06,y,.72+.012*math.sin(t*30)); d.rotation_euler=(0,.10,0); g.wcisk(.5,0,.3+.9*(y>0),.3+.9*(y<0)); [q.poza(powieki=(-.05,-.05),brwi=(1,-.5),usmiech=-.3,buzia=.35,glowa=(0,.22,0),patrz=(0,-.3),L=(.14,.08,.58),R=(.14,-.08,.58),lokL=(0,1,-.5),lokP=(0,-1,-.5)) for q in L]; kam((-.95+.1*u,.0,1.38),(.55,0,.66),56,1.35,5)
    return f
def u_zmienia():
    l,g=scena_stol(gx=-.14); T=chw('zmienia',14,2)+.05; light('POINT',(.5,-.26,.9),None,'#3070ff',8,.15)
    def f(t,u):
        k=e3((t-T+.14)/.14); q=min(1,max(0,(t-T)/.05)); g.wcisk(.9*(1-q),q,.9*(1-q)+.1,.3+2.4*q); l.poza(powieki=(lerp(0,.45,k),)*2,brwi=(.5,lerp(-.8,-.2,k)),usmiech=lerp(-.3,.3,k),buzia=.5*k,R=(lerp(.10,.37,k),lerp(-.25,-.25,k),lerp(.80,.52-.06*q,k)),lokP=(-.4,-.8,.5),L=(.14,.20,.38),pochyl=(0,lerp(-.12,.42,k),lerp(-.1,.1,k)),glowa=(0,lerp(0,-.15,k),-.1)); kam((1.15-.1*u,-.10,1.14),(-.25,-.12,.70),48,1.3,4,drg=.022*max(0,1-abs(t-T-.08)/.12),t=t)
    return f
def u_uratowani():
    rynek(); K=Konfetti(420,(-2.4,1.8),(-2,2),3.4,.028); L=tlumek(8); l=bohater(); P_=[(-.05,-.95,0),(-.05,-.58,1),(.0,.60,0),(.0,.97,1),(-.95,-.55,0),(-.95,-.18,1),(-.95,.55,0),(-.95,.90,1)]
    def f(t,u):
        K.ust(t,1.1)
        for i,(q,(x,y,s_)) in enumerate(zip(L,P_)): h=.05*abs(math.sin(t*9+(i//2))); q.r.location=(x,y,h); q.r.rotation_euler=(0,0,(-1.05 if s_ else 1.05)); q.poza(powieki=(.75,.75),usmiech=1.2,L=(.25,.06 if s_ else .13,.50),R=(.25,-.13 if s_ else -.06,.50),glowa=(.10*(1-2*s_),.05,0),pochyl=(0,.10,0))
        h=.16*abs(math.sin(t*6.5)); l.r.location=(.30,0,h); l.poza(powieki=(.2,.2),brwi=(.9,0),usmiech=1.2,buzia=.8,L=(.03,.31,.86),R=(.03,-.31,.86),lokL=(0,1,.2),lokP=(0,-1,.2),glowa=(0,-.12,0)); kam((3.5-.4*u,-.25,1.05),(-.15,0,.80),49,None,7)
    return f
def ramka(par,loc,l_kol=OR):
    e=pusty(par,loc); e.rotation_euler=(0,-.16,-.25); box((0,0,.17),(.03,.30,.36),mat('#d8b25a',.3,metal=.8),.012,par=e); box((.014,0,.17),(.01,.24,.30),mat('#bfe0f4',.7),0,par=e); ball((.018,0,.19),.066,mat('#f0b88f',.5),sc=(.12,1,1),par=e); ball((.020,0,.235),.064,mat('#1f1713',.6),sc=(.14,1.05,.55),par=e); ball((.018,0,.07),.09,mat(l_kol,.7),sc=(.10,1,.55),par=e); [ball((.028,y,.20),.011,mat('#111111',.3),sc=(.4,1,1),par=e) for y in(-.025,.025)]; tube([(.028,-.025,.165),(.028,0,.155),(.028,.025,.165)],.004,mat('#7a3326',.5),par=e); return e
def u_babcia2():
    """babcia sama w kuchni, patrzy na zdjęcie wnuka, jej ręka sunie nad guzikami w stronę czerwonego"""
    kuchnia(); g=Guziki((-.04,0,.44),.9); b=babcia(); b.r.location=(-.44,0,.22); ramka(None,(-.44,.44,.45)); doniczka(None,(.30,-.68,.45)); light('POINT',(.4,.45,.95),None,'#ffb070',5,.15)
    def f(t,u):
        k=e3((t-.35)/1.0); g.wcisk(0,.9*(1-e3((t-.3)/.2)),.3+.7*k,1.0-.8*k); b.poza(powieki=(.42,.42),brwi=(.7,-.8),usmiech=.25,L=(.16,.12,.50),lokL=(-.3,1,-.5),R=(lerp(.35,.30,k),lerp(-.24,.06,k),.52+.08*math.sin(math.pi*k)),lokP=(-.3,-.8,.5),pochyl=(0,.26,.25*k),glowa=(.05,.04,lerp(-.1,.42,k)),patrz=(lerp(-.2,.35,k),-.25)); kam((1.70-.25*u,.12,1.15),(-.12,.10,.74),47,None,4.5)
    return f
def u_dlaciebie():
    kuchnia(); g=Guziki((-.04,0,.44),.9); b=babcia(); b.r.location=(-.44,.02,.22); ramka(None,(-.44,.46,.45)); light('POINT',(.5,.25,.9),None,'#ff3a28',7,.15); T=chw('dlaciebie',17,1)+.05
    def f(t,u):
        k=e3((t-T+.15)/.15); q=min(1,max(0,(t-T)/.07)); g.wcisk(q,0,.4+1.8*q,.12); z=e3((t-T-.45)/.35); b.poza(powieki=(lerp(.45,.72,z),)*2,brwi=(.7,-.9),usmiech=lerp(.2,.75,z),L=(.36,.235,.53-.05*q),lokL=(-.3,.8,.5),R=(.14,-.06,.52),lokP=(-.3,-1,-.5),pochyl=(0,.32,0),glowa=(.14*z,-.02,lerp(.05,.38,z)),patrz=(.35*z,-.2)); kam((lerp(1.55,1.15,u),.16,1.12),(-.14,lerp(.10,.16,u),.76),45,None,4)
    return f
def u_znowu():
    rynek(); W=Waga((-.3,0,0),1.15,60,r=.60); K=Konfetti(200,(-2.4,1.8),(-2,2),3.4,.028); L=tlumek(4); PO=[(-1.0,-1.35,.5),(-1.0,1.35,-.5),(.60,-1.25,1.9),(.65,1.20,-2.0)]
    def f(t,u):
        K.ust(.2*t,.5); k=e3((t-.15)/.45); W.ustaw(lerp(.6,0,k)+.10*math.sin((t-.6)*14)*math.exp(-5*max(0,t-.6))*(t>.6))
        for i,(l,(x,y,w)) in enumerate(zip(L,PO)): l.r.location=(x,y,0); l.r.rotation_euler=(0,0,w); l.poza(powieki=(-.05,-.05),brwi=(lerp(.5,1.1,k),-.8*k),usmiech=lerp(1,-.5,k),buzia=.3,glowa=(0,-.28,0),L=lv((.05,.28,.76),(.10,.2,.40),k),R=lv((.05,-.28,.76),(.10,-.2,.40),k),lokL=(0,1,-.3),lokP=(0,-1,-.3))
        kam((3.9-.5*u,-.3,1.35),(-.3,0,1.15),49,None,8)
    return f
def u_puf():
    """on z konfetti na głowie patrzy na swoje ręce i znika; zostają guziki"""
    l,g=scena_stol(); P_=Puf(190,('#8fc0ff','#ffffff','#3f86ff','#ffd23a')); T=.95; K=[ball((.02+.07*math.cos(i*1.7),.11*math.sin(i*2.3),.365+.01*(i%2)),.018,mat(k,.5),sc=(1,1,.25),par=l.gl) for i,k in enumerate(('#ff4a3d','#3f86ff','#4fd06a','#ffd23a','#ff7ac0','#ff4a3d'))]; g.wcisk(0,.9,.2,1)
    def f(t,u):
        k=e3((t-.25)/.25); l.poza(powieki=(lerp(.2,-.05,k),)*2,brwi=(lerp(.5,1.1,k),lerp(0,-1,k)),usmiech=lerp(1,-.5,k),buzia=lerp(.4,.25,k),L=lv((.10,.28,.50),(.24,.11,.56),k),R=lv((.10,-.28,.50),(.24,-.11,.56),k),glowa=(0,.14*k,0),patrz=(0,-.35*k)); P_.ust(l,t,T,(-.60,0,.24)); g.wcisk(0,.9*(1-e3((t-T-.5)/.2)),.25+.5*max(0,math.sin((t-T)*6))*(t>T+.5),.9+.5*math.sin(t*5)); kam((1.75-.30*u,-.10,1.20),(-.22,0,.80),48,None,4)
    return f
if __name__=='__main__': uruchom()
