"""Film „grosz”: milion od ręki albo grosz, który codziennie się podwaja. Użycie: patrz makieta/wspolne.py"""
import os
BAZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../makieta'); PROJ='grosz'
for q_ in('wspolne','auto','pieniadze'): exec(open(f'{BAZA}/{q_}.py').read())
LOOK='AgX - Punchy'; EKSP=.7
KOL=[('milion',0),('grosz',at(0,5)-.08),('dwoi',at(0,8)-.08),('bierze',at(1)-.12),('tydzien',at(2)-.14),('kabrio',at(3)-.14),('deszcz_',at(4)-.14),('wgroszach',at(5)-.12),('tona',at(6)-.14),('czternascie',at(7)-.14),('strop',at(8)-.14),('trzask',at(9)-.10),('rosol',at(9,1)+.10),('wygrana',at(10)-.14),('bank',at(11)-.14),('liczy',at(11,3)-.10),('lata',at(12)-.12),('problem',at(13)-.14),('konczy',at(14)-.14),('palac',at(15)-.14),('polska',at(16)-.14),('pas',at(17)-.16)]
PRZES=dict(grosz=.0,milion=.03)
BL='#f2b705'
def bohater(**k): return Ludzik(**k)
def kumpel(): return Ludzik(bluza='#e9eef2',spodnie='#c9b28a',wlosy='#d9a84a',okulary=True,kaptur=False)
def sasiad(): return Ludzik(bluza='#f4f4f0',spodnie='#4a5a6e',siwy=True,kaptur=False)
def pani(siwa=0):
    l=Ludzik(bluza='#a5264a',spodnie='#22262e',wlosy='#d8d5cf' if siwa else '#7a3a1c',kaptur=False); ball((-.10,0,.40),.095,mat('#d8d5cf' if siwa else '#7a3a1c',.5,bump=.5,bscale=25),par=l.gl)
    C=mat('#2a2d33',.3); [obr_(l,b,C) for b in(1,-1)]; tube([(.196,-.022,.185),(.20,0,.19),(.196,.022,.185)],.005,C,par=l.gl); return l
def obr_(l,b,C): o=obrecz(.052,.006,C,l.gl,'x'); o.location=(.197,b*.066,.183)
DUMA=dict(powieki=(.45,.45),brwi=(.3,.15),usmiech=1.0); STRACH=dict(powieki=(-.05,-.05),brwi=(.6,-.9),usmiech=-.6,buzia=.45); ZDZ=dict(powieki=(0,0),brwi=(1.1,.3),usmiech=-.2,buzia=.6)
STW=(-.05,0)
def stol(): 
    box((.05,0,.40),(1.1,2.1,.08),mat('#7a4a28',.35,bump=.25,bscale=8,var=.25,coat=.4),.02); [box((x,y,.18),(.08,.08,.36),mat('#5d3216',.5),.01) for x in(-.40,.50) for y in(-.95,.95)]
def podest(x,y,z=.44): cyl((x,y,z+.02),.17,.05,mat('#8e1f35',.8,bump=.2,bscale=90,sheen=.6),bev=.015); cyl((x,y,z-.0),.185,.02,mat('#d8b25a',.25,metal=1))
# ---------- wybór ----------
def u_milion():
    pokoj(); swiatlo_pokoj(1.15); stol(); w=Walizka((.06,.27,.44),0,.52); banknoty(w.r); podest(.22,-.30); g=moneta_duza(None,.115); l=bohater(loc=(-.66,-.02,.34))
    light('AREA',(1.2,.4,2.0),(0,.4,.5),'#fff0cc',40,.5)
    def f(t,u):
        w.otworz(tw(t,(0,.35),(.35,1.06),(.5,1)));
        z=.44+.045+.115; k=max(0,1-t/1.1); g.location=(.22,-.30,z+.28*abs(math.cos(t*6.2+.5))*k*k); g.rotation_euler=(math.pi/2,0,math.pi/2+(5*t*k+.0)); q=e3((t-.9)/.3)
        l.poza(**ZDZ if 0 else dict(powieki=(-.05,-.05),brwi=(1.0,.2),usmiech=.9,buzia=.5),glowa=(0,.20,lerp(.25,-.25,q)),patrz=(lerp(.35,-.35,q),-.25),L=(.20,.16,.36),R=(.20,-.16,.36),pochyl=(0,.10,0)); kam((2.25-.3*u,-.02,1.30-.05*u),(-.05,.0,.80),49,2.0,4)
    return f
def u_grosz():
    pokoj(); swiatlo_pokoj(1.15); stol(); podest(.22,0); g=moneta_duza(None,.20); l=bohater(loc=(-.62,.0,.22)); light('AREA',(1.3,-.5,1.3),(.2,0,.6),'#fff3d6',26,.4)
    def f(t,u):
        g.location=(.22,0,.44+.045+.20); g.rotation_euler=(math.pi/2,0,math.pi/2+2.2*(1-e3(t/.9))); l.poza(powieki=(.3,.3),brwi=(.2,-.5),usmiech=-.35,glowa=(.12,.12,0),patrz=(0,-.3),L=(.2,.16,.36),R=(.2,-.16,.36)); kam((1.35-.2*u,-.12,.78),(.0,0,.74),40,1.1,3.2)
    return f
def u_dwoi():
    pokoj(); swiatlo_pokoj(1.1); stol(); N=64; G=[moneta_duza(None,.10) for _ in range(N)]; rg=np.random.default_rng(3); T0=max(.15,chw('dwoi',0,11)-.75); light('AREA',(1.3,-.5,1.6),(.1,0,.5),'#fff3d6',30,.5)
    P_=[(.28,0)]; 
    for i in range(1,N): a=i*2.4; rr=.107*math.sqrt(i)*1.0; P_.append((.24-.95*rr*abs(math.cos(a))*(1 if math.cos(a)>0 else -.25),1.05*rr*math.sin(a)))
    def f(t,u):
        for i,o in enumerate(G):
            gen=0 if i==0 else int(math.floor(math.log2(i)))+1; q=(t-T0-.20*(gen-1))/.22 if gen else 1; par_=P_[i-2**(gen-1)] if gen else P_[0]; k=e3(q); x,y=lerp(par_[0],P_[i][0],k),lerp(par_[1],P_[i][1],k); o.location=(x,y,(.452+.0008*i+.16*math.sin(math.pi*min(1,max(0,q)))) if q>=0 else -6); o.rotation_euler=(0,6.283*k if gen else 0,math.pi/2+.3*math.sin(i*5)*(gen>0))
        kam((.95+.10*u,-.02,1.10+.28*u),(.12,0,.44),44,None,5)
    return f
def u_bierze():
    pokoj(); swiatlo_pokoj(1.15); l=bohater(loc=(0,0,0)); g=moneta_duza(None,.075); w=Walizka((-.75,1.25,.0),-.5,.6); light('AREA',(1.3,.6,1.5),(0,0,.8),'#fff3d6',22,.5)
    def f(t,u):
        k=e3((t-.05)/.35); R=lv((.12,-.2,.42),(.19,-.215,.72),k); l.poza(**DUMA,R=R,L=(.03,.19,.32),lokP=(-.3,-1,-.6),glowa=(.06*math.sin(t*3),-.04,-.22),patrz=(-.45,.05)); g.location=Vector(R)+Vector((.035,.0,.09)); g.rotation_euler=(math.pi/2,0,math.pi/2-.25+.35*math.sin(t*4)); kam((1.55-.15*u,-.28,.86),(0,-.06,.76),40,1.4,3.2)
    return f
def u_tydzien():
    pokoj(); swiatlo_pokoj(1.1); stol(); M=Monety(64,.042,g=.008); P_=[]; l=bohater(loc=(-.56,0,.20)); st=[(.12,-.34),(.20,-.17),(.10,0),(.20,.17),(.12,.34),(.30,-.02)]; i=0
    for q,(x,y) in enumerate(st):
        for j in range([12,11,12,11,12,6][q]): P_.append((x+.003*math.sin(j*3+q),y+.003*math.cos(j*5),.447+.0155*j)); i+=1
    P_=np.array(P_); T=np.array([.02*k for k in range(64)])-.4
    def f(t,u):
        deszcz(M,P_,T,t,2.5,np.zeros(64)); b=e3((t-.9)/.4); l.poza(powieki=(.62,.62),brwi=(-.1,-.3),usmiech=-.5,glowa=(.20,.12,0),patrz=(.2*math.sin(t*1.5),-.35),R=(.17,-.13,.47),lokP=(.3,-1,-.2),L=(.24,.17,.30),pochyl=(0,.16,0)); kam((1.45,-.10+.12*u,.88),(0,0,.64),42,1.35,4)
    return f
def u_kabrio():
    niebo('#3f8fe0','#cfe8fb',.8,.5,4); slonce(-.6,.75,'#ffe6b8',4.0); pole(ile=60,seed=7); a=kabriolet(); l=kumpel(); a.kierowca(l)
    def f(t,u):
        x=-3.1+2.9*e3(min(1,t/1.3)*.5+.0)*2 if t<1.3 else -.2+.0; x=-3.0+2.55*(1-(1-min(1,t/1.5))**2); a.ustaw(x,-.08,0,toczenie=x/.21); d=a.rece(); k=e3((t-.9)/.3); d['R']=lv(d['R'],(.08,-.34,.78+.05*math.sin(t*11)),k); d['lokP']=(-.1,-1,.1); l.poza(**{**a.SIAD,**d},usmiech=1,buzia=.45*k,glowa=(0,-.05,-.65*k),brwi=(.5,0)); kam((2.35,-2.35+.15*u,.86),(-.45+.25*(x+.45),0,.74),47,None,5)
    return f
# ---------- mieszkanie ----------
def stozek(h,r,cx=0,cy=0): 
    def z(X,Y): d=np.hypot(np.asarray(X)-cx,np.asarray(Y)-cy); return h*np.clip(1-d/r,0,1)**1.15*(1+.10*np.sin(np.asarray(X)*5+1)*np.cos(np.asarray(Y)*4))-.012-(d>r*.97)*.05
    return z
def u_deszcz_():
    pokoj(); swiatlo_pokoj(1.1); l=bohater(loc=(-.25,0,.0)); zf=stozek(.42,1.05,-.15,0); kopiec(zf,(-1.25,.95),(-1.1,1.1),4200,.032,2); N=900; M=Monety(N,.032,seed=8); rg=np.random.default_rng(5); xy=rg.normal(0,.5,(N,2)); xy[:,0]-=.1; P_=np.stack([xy[:,0],xy[:,1],np.maximum(0,zf(xy[:,0],xy[:,1]))+.02],1); T=rg.uniform(-.6,3.2,N)
    def f(t,u):
        deszcz(M,P_,T,t,2.2); a=.04*math.sin(t*13); l.r.location=(-.22,0,.10); l.poza(powieki=(.1,.1),brwi=(1,.1),usmiech=1.1,buzia=.8,L=(.06,.30,.86+a),R=(.06,-.30,.86-a),lokL=(0,1,.2),lokP=(0,-1,.2),glowa=(.08*math.sin(t*9),-.18,0),biodra=(0,0,.30+.02*abs(math.sin(t*9)))); kam((2.25-.25*u,-.25,.62),(-.15,0,.66),47,2.2,4)
    return f
def u_wgroszach():
    pokoj(); swiatlo_pokoj(1.1); l=bohater(loc=(-.22,0,.10)); zf=stozek(.42,1.05,-.15,0); kopiec(zf,(-1.25,.95),(-1.1,1.1),4200,.032,2); N=70; M=Monety(N,.030,seed=4); rg=np.random.default_rng(6); o1=rg.normal(0,.045,(N,2)); tt=rg.uniform(.35,1.6,N); light('AREA',(1.3,.5,1.4),(0,0,.7),'#fff3d6',18,.5)
    def f(t,u):
        k=e3((t-.15)/.4); H=np.array([-.22+.215,0,.10+.60]); d=np.clip(t-tt,0,None); P_=np.stack([H[0]+.04+o1[:,0]+.12*d,H[1]+o1[:,1]*(1+2*d),np.maximum(H[2]-.02+np.arange(N)*.0009-2.6*d*d,.33)],1); M.ustaw(P_,.5*np.sin(np.arange(N))+d*8)
        l.poza(powieki=(.15+.15*k,)*2,brwi=(.3,-.8*k),usmiech=lerp(.8,-.7,k),buzia=.2*(1-k),L=(.20,.045,.565),R=(.20,-.045,.565),lokL=(-.1,1,-.6),lokP=(-.1,-1,-.6),glowa=(0,.20,0),patrz=(0,-.35+.3*e3((t-.9)/.2))); kam((1.25-.1*u,-.14,.95),(-.05,0,.78),42,1.15,3.5)
    return f
class Blok2:
    """przekrój dwóch mieszkań jedno nad drugim; strop z dwóch połówek na zawiasach przy ścianach"""
    W,X0,X1,H=1.45,-1.7,.9,1.95
    def __init__(z,sterta=1,ile=5200,h=.62,r=1.15):
        niebo('#4f9be6','#d8ecfb',.7,.5,3); slonce(.5,.7,'#ffe9c0',2.2); W,X0,X1,H=z.W,z.X0,z.X1,z.H; cx=(X0+X1)/2; B=mat('#b9b2a6',.9,bump=.5,bscale=25,var=.15)
        for z0,k,pod in((0,'#2f6f73',('#9c6a3c','#8d5e34','#a87545')),(-H-.22,'#c98a4b',('#8f8a80','#a29c90','#98927f'))):
            S=mat(k,.85,bump=.08,bscale=60,var=.05); box((X0-.06,0,z0+H/2),(.12,2*W+.3,H),S,0); [box((cx,q*(W+.09),z0+H/2),(X1-X0,.18,H),S,0) for q in(1,-1)]; [box((X1+.02,q*(W+.09),z0+H/2),(.06,.20,H+.22),B,.01) for q in(1,-1)]; box((X0+.02,0,z0+.07),(.04,2*W,.14),mat('#f3eee2',.5),.01)
            box((X0+.03,-.55,z0+1.15),(.05,.84,.95),mat('#f3eee2',.5),.02); box((X0+.05,-.55,z0+1.15),(.03,.72,.83),mat('#bfe3ff',.3,emit=1.8),0); box((X0+.07,-.55,z0+1.15),(.03,.04,.83),mat('#f3eee2',.5),0)
        box((cx,0,H+.11),(X1-X0+.1,2*W+.4,.22),B,.02); box((cx,0,-H-.33),(X1-X0+.1,2*W+.4,.22),B,.02); [box((X1-.09-.2*i,0,-H-.215),(.19,2*W,.03),mat(('#8f5f38','#a0703f','#85552f')[i%3],.42,bump=.25,bscale=9,var=.2,coat=.2),.006) for i in range(13)]; [box((X1+.03,q*.5+.25,H+.11),(.05,.06,.2),mat('#8e877b',.9),0) for q in(-2,-1,0,1)]
        z.pol=[]
        for q in(1,-1): # połówki stropu
            n0=nazwy(); box((cx,-q*W/2,-.13),(X1-X0,W-.005,.18),B,.01); [box((cx,-q*(.10+.2*i+.0),-.02),(X1-X0,.19,.05),mat(('#9c6a3c','#8d5e34','#a87545')[i%3],.42,bump=.25,bscale=9,var=.2,coat=.2),.006) for i in range(7)]; [cyl((X1-.05-.5*i,-q*.06,-.13),.012,.24,mat('#6b4a3a',.5,metal=.8),rot=(math.pi/2,0,0)) for i in range(4)]; e=pusty(None,(0,q*W,-.1)); grupa(n0,e); [setattr(o,'location',o.location-Vector((0,0,-.1))) for o in e.children]; z.pol.append((e,q))
        # górne mieszkanie: kanapa, obraz, lampa
        box((X0+.42,.80,.22),(.62,1.1,.30),mat('#c96a45',.9,bump=.3,bscale=80,sheen=.4),.08); box((X0+.2,.80,.52),(.22,1.1,.55),mat('#c96a45',.9,bump=.3,bscale=80,sheen=.4),.09); box((X0+.03,.80,1.35),(.05,.62,.48),mat('#5b3a22',.4),.01); box((X0+.06,.80,1.35),(.02,.52,.38),mat('#f1e3c0',.7),0); ball((X0+.07,.72,1.38),.10,mat('#e4572e',.7),sc=(.1,1,1))
        D_=-H-.22; z.D=D_; z.stol=pusty(None,(-.1,0,D_)); [box((0,0,.50),(.72,1.0,.06),mat('#f2ede2',.5),.02,par=z.stol)]; [box((x,y,.24),(.06,.06,.48),mat('#7a4a28',.5),.01,par=z.stol) for x in(-.28,.28) for y in(-.4,.4)]
        z.miska=pusty(None,(.0,.0,D_+.53)); rosol(z.miska); box((X0+.25,1.0,D_+.45),(.42,.7,.9),mat('#e8e0cc',.5),.02); box((X0+.47,1.0,D_+.45),(.02,.6,.8),mat('#d6cbb0',.5),.01); [cyl((X0+.25,.8+.2*i,D_+1.0),.07,.2,mat(('#d8452f','#f2b705','#2f7fc1')[i],.4,coat=.5)) for i in range(3)]
        light('AREA',(.6,-.6,1.85),(-.4,0,.2),'#ffe0b0',42,.9); light('AREA',(.6,.5,D_+1.85),(-.3,0,D_+.5),'#ffdba0',46,.9); light('AREA',(3.2,-1.5,.8),(0,0,-.3),'#fff2dd',130,1.6)
        if sterta: z.zf=stozek(h,r,-.25,0); z.st,z.M=kopiec(z.zf,(-1.55,.84),(-1.3,1.3),ile,.034,3)
    def zlam(z,k):
        for e,q in z.pol: e.rotation_euler=(q*1.25*k,0,0)
def rosol(par):
    lathe([(.0,0),(.10,.0),(.12,.015),(.20,.09),(.225,.13),(.235,.13),(.215,.08),(.13,-.0),(.10,-.012),(0,-.012)],mat('#f4f1ea',.2,coat=1),par=par); z=mat('#e7a52a',.08,coat=1,alpha=.92); cyl((0,0,.095),.20,.012,z,bev=0,par=par); r=random.Random(3)
    [tube([(r.uniform(-.13,.13),r.uniform(-.13,.13),.103) for _ in range(5)],.007,mat('#f6dd8a',.4,coat=.5),par=par) for _ in range(9)]; [cyl((.11*math.cos(a),.11*math.sin(a),.106),.028,.010,mat('#e8702a',.4,coat=.5),par=par) for a in(.5,2.4,4.3)]; [ball((r.uniform(-.12,.12),r.uniform(-.12,.12),.104),.010,mat('#3f8a3a',.5),sc=(1.6,1,.3),par=par) for _ in range(9)]
def u_tona():
    b=Blok2(1,3600,.36,.95); n=sasiad(); l=bohater()
    def f(t,u):
        l.r.location=(.10,-.95,0); l.r.rotation_euler=(0,0,.45); l.poza(powieki=(.3,.3),brwi=(.2,-.5),usmiech=-.3,L=(.10,.10,.50),R=(.02,-.2,.34),glowa=(.10,.10,.5)); siedzi(n,b,t); kam((5.4-.5*u,-.5,.35),(-.25,0,-.05+.25),46,None,8)
    return f
def siedzi(n,b,t,**k):
    n.r.location=(-.62,0,b.D+.16); q=max(0,math.sin(t*3.2)); d=dict(biodra=(0,0,.24),stopaL=(.20,.09,0),stopaP=(.20,-.09,0),L=(.24,.12,.42),R=lv((.36,-.06,.47),(.20,-.05,.66),q),powieki=(.45,.45),usmiech=.6,glowa=(0,.14,0),patrz=(0,-.3),buzia=.5*(q>.7)); d.update(k); n.poza(**d)
def u_czternascie():
    b=Blok2(0); zf=stozek(1.0,1.5,-.35,0); st,_=kopiec(zf,(-1.66,.84),(-1.4,1.4),7500,.034,3); n=sasiad(); l=bohater(); N=700; M=Monety(N,.034,seed=8); rg=np.random.default_rng(5); xy=np.stack([rg.normal(-.3,.45,N),rg.normal(0,.5,N)],1); P_=np.stack([xy[:,0],xy[:,1],np.maximum(0,zf(xy[:,0],xy[:,1]))+.02],1); T=rg.uniform(-.5,3,N)
    def f(t,u):
        k=e3(t/1.1); st.scale=(1,1,.45+.55*k); Q=P_.copy(); Q[:,2]*=.45+.55*k; deszcz(M,Q,T,t,2.0); l.r.location=(.52,-.78,0); l.r.rotation_euler=(0,0,-.1); l.poza(**STRACH,L=(.12,.20,.52),R=(.12,-.20,.52),pochyl=(0,-.12,0),glowa=(0,-.05,.6)); siedzi(n,b,t+1); kam((4.3-.4*u,-.45,.85),(-.25,-.05,.62),43,None,8)
    return f
def u_strop():
    b=Blok2(0); zf=stozek(1.0,1.5,-.35,0); st,_=kopiec(zf,(-1.66,.84),(-1.4,1.4),7000,.034,3); n=sasiad(); K=mat('#2a2420',1); pek=[]; rg=np.random.default_rng(2)
    for q in(1,-1):
        for i in range(5): y=q*(.02+.17*i); zg=lambda j:-.13+.055*(1 if j%2 else -1)*(1-.12*j); o=tube([(b.X1+.006,q*.17*i,zg(i)),(b.X1+.006,q*(.17*i+.08),zg(i)*.5+zg(i+1)*.5+.02),(b.X1+.006,q*.17*(i+1),zg(i+1))],.008,K); pek.append((o,i))
    P0=rg.uniform((-.5,-.35,0),(.5,.35,1),(260,3)); V,F=dane(box((0,0,0),(1,1,1),None,0)); G=rozsiej(V,F,np.zeros((260,3)),np.ones((260,3))*.02,np.zeros(260),kolory(('#b9b2a6','#d8d2c6'),260),matkol(.9,0,10),smooth=False); V=np.array(V)
    def f(t,u):
        k=.055*e3(t/1.6)+.006*math.sin(t*50)*(t>.4); b.zlam(k); st.location=(0,0,-.9*k-.02); [setattr(o,'hide_render',t<.25+.14*i) for o,i in pek]
        fz=(P0[:,2]*1.3+t)%1.3; Q=np.stack([P0[:,0]-.1,P0[:,1],-.28-1.2*fz*fz],1); sc=.008+.014*P0[:,2:3]; G.data.vertices.foreach_set('co',(V[None]*sc[:,None]+Q[:,None]).astype(np.float32).ravel()); G.data.update()
        siedzi(n,b,0,glowa=(0,-.45*e3((t-.5)/.3),0),patrz=(0,.5*e3((t-.4)/.2)),powieki=(.45-.45*e3((t-.5)/.2),)*2,brwi=(1.0*e3((t-.5)/.2),-.2),buzia=.5*e3((t-.6)/.2),usmiech=-.2,R=(.34,-.06,.60)); kam((3.6-.5*u,-.75,-.60),(-.25,0,-.72),44,None,8,drg=.006*(t>.4),t=t)
    return f
def u_trzask():
    b=Blok2(0); zf=stozek(1.0,1.5,-.35,0); n=sasiad(); l=bohater(); N=3800; M=Monety(N,.036,seed=8); rg=np.random.default_rng(5); xy=np.stack([rg.uniform(-1.5,.8,N),rg.uniform(-1.3,1.3,N)],1); z0=np.maximum(0,zf(xy[:,0],xy[:,1]))*rg.uniform(.1,1,N); d0=rg.uniform(0,.35,N)
    def f(t,u):
        b.zlam(min(1,(t/.42)**1.6)); q=np.clip(t-.02-d0*.6+.05,0,None); z=np.maximum(z0-5.2*q*q,b.D+.05+.25*rg.uniform(0,0,N)+.35*np.exp(-np.hypot(xy[:,0]+.1,xy[:,1])**2)*((np.arange(N)%10)/10)); P_=np.stack([xy[:,0]*(1-.3*np.clip(q*2,0,1)),xy[:,1]*(1-.45*np.clip(q*2,0,1)),z],1); M.ustaw(P_,q*9+.3*np.sin(np.arange(N)))
        h=max(b.D+.55,.55-5.0*max(0,t)**2); l.r.location=(.12,0,h); l.r.rotation_euler=(0,-.15,0); w=math.sin(t*30)*.06; l.poza(**STRACH if 0 else dict(powieki=(-.05,-.05),brwi=(.9,-.8),usmiech=-.4,buzia=1),L=(.05,.34,.66+w),R=(.05,-.34,.66-w),lokL=(0,1,0),lokP=(0,-1,0),stopaL=(.18,.14,.10),stopaP=(.16,-.14,.02)); siedzi(n,b,0,glowa=(0,-.5,0),patrz=(0,.5),powieki=(-.05,-.05),brwi=(1.2,-.3),buzia=.9,usmiech=-.3); kam((4.7,-.4,-.1-.5*u),(-.2,0,lerp(-.1,-1.0,e3(u))),46,None,8,drg=.02,t=t)
    return f
def u_rosol():
    b=Blok2(0); b.zlam(1); D_=b.D; b.stol.location.z=D_-.02; b.stol.rotation_euler=(.05,0,0); n=sasiad(); l=bohater(); b.miska.location=(.06,-.20,D_+.53); b.miska.scale=(1.35,)*3; zf=lambda X,Y:D_+.10+.50*np.exp(-((np.asarray(Y)-1.1)/.5)**2)+.5*np.exp(-((np.asarray(Y)+1.2)/.45)**2)+.04*np.sin(np.asarray(X)*6); kopiec(zf,(-1.6,.9),(-1.4,1.4),5500,.034,5,maska=lambda X,Y:zf(X,Y)>D_+.05); P_=mat('#f6dd8a',.4,coat=.5)
    for i in range(5): tube([(.13,-.10+.05*i,.355),(.175,-.11+.055*i,.30),(.19,-.10+.05*i,.24-.02*(i%3))],.008,P_,par=l.gl)
    cyl((.05,.06,.375),.035,.012,mat('#e8702a',.4,coat=.5),rot=(.3,.2,0),par=l.gl); N=60; M=Monety(N,.034,seed=3); rg=np.random.default_rng(3); xy=rg.uniform((-.3,-.45),(.34,.49),(N*9,2)); xy=xy[(np.hypot(xy[:,0]-.06,xy[:,1]+.20)>.40)&(np.hypot(xy[:,0]+.42,xy[:,1]-.48)>.30)][:N]; T=rg.uniform(-.3,2.2,N); kr=kuleczki(50,(-.01,.01),(-.01,.01),(0,.01),(.006,.016),('#e7a52a','#f0bf4a'),mat('#e7a52a',.1,coat=1)); KV=np.random.default_rng(2).normal(0,1,(50,3)); light('AREA',(1.6,-.9,D_+1.5),(0,0,D_+.7),'#fff0d8',45,.6)
    import numpy as _n; vv=_n.zeros(len(kr.data.vertices)*3); kr.data.vertices.foreach_get('co',vv); vv=vv.reshape(50,-1,3)
    def f(t,u):
        deszcz(M,np.stack([xy[:,0],xy[:,1],np.full(N,D_+.545)],1),T,t,2.5); w=max(0,1-t/.5); l.r.location=(.06,-.20,D_+.42+.05*w*math.sin(t*25)); l.r.rotation_euler=(0,0,.10); l.poza(biodra=(0,0,.24),stopaL=(.36,.13,.22),stopaP=(.36,-.13,.20),kolL=(.3,.2,1),kolP=(.3,-.2,1),L=(.16,.24,.24),R=(.16,-.24,.24),powieki=(.35,.35),brwi=(.2,-.6),usmiech=-.35,glowa=(.10,0,0),patrz=(.5*e3((t-.5)/.2),0))
        n.r.location=(-.42,.48,D_+.18); n.r.rotation_euler=(0,0,-.40); n.poza(biodra=(0,0,.28),L=(.20,.14,.40),R=(.24,-.10,.60),powieki=(.38,.38),brwi=(-.2,.7),usmiech=-.5,glowa=(0,.02,-.35),patrz=(-.25,0))
        v=vv+(KV*_n.array([.7,.7,.25])+_n.array([.2,0,1.5]))[:,None]*t*.9; v[...,2]-=3.5*t*t; kr.data.vertices.foreach_set('co',v.astype(_n.float32).ravel()); kr.data.update(); kr.location=(.06,-.20,D_+.70); kr.hide_render=t>.8
        kam((2.25-.25*u,-.10,D_+1.05),(-.05,.0,D_+.84),46,2.0,4.5,drg=.02*w,t=t)
    return f
def dzwiek_monet(): pass
# ---------- wygrana ----------
def u_wygrana():
    niebo('#3f8fe0','#cfe8fb',.85,.5,2); slonce(-.7,.65,'#ffe6b8',4.2); bloki([(-3.4,0,5.2,1.2,4.6,PAL[1]),(-4.4,-5.4,3.6,1.2,5.4,PAL[3]),(-4.4,5.2,3.6,1.2,4.9,PAL[2])],0); box((0,0,-.06),(24,24,.1),mat('#6f9a4a',.9,bump=.6,bscale=10,var=.2),0); drzewa([(-1.8,3.9,0),(-1.5,-3.9,0),(.6,4.1,0),(.2,-4.3,0)],np.array([1.4,1.5,1.2,1.3]),kol=('#5c9a3c','#79ad48'),iglaste=False)
    zf=stozek(1.65,3.6,-.9,0); kopiec(zf,(-3,2.6),(-3.4,3.4),15000,.042,4); l=bohater(); N=900; M=Monety(N,.042,seed=9); rg=np.random.default_rng(4); okn=rg.integers(0,3,N); y0=np.array([-1.27,.0,1.27])[okn]+rg.uniform(-.14,.14,N); z0=np.array([3.0,3.6,2.7])[okn]; T=rg.uniform(-1.6,3.2,N)
    def f(t,u):
        q=np.clip(t-T,0,1.1); x=-2.75+1.1*q; z=z0-2.6*q*q; zz=np.maximum(z,zf(x,y0)+.02); ok=t>T; P_=np.stack([x,y0*(1+.15*q),_np_where(ok,zz,-5)],1); M.ustaw(P_,q*8)
        l.r.location=(-.85,0,1.50); a=.05*math.sin(t*10); l.poza(powieki=(.2,.2),brwi=(.9,.1),usmiech=1.1,buzia=.85,L=(.04,.30,.88+a),R=(.04,-.30,.88+a),lokL=(0,1,.2),lokP=(0,-1,.2),glowa=(0,-.15,0),stopaL=(.02,.10,0),stopaP=(-.02,-.10,0)); kam((3.3-.5*u,-.9+.3*u,.95),(-.95,0,1.85),50,4.0,7)
    return f
_np_where=np.where
def bank(stary=0):
    podloga(-2.4,3.2,-3,3,('#cfc8ba','#d8d1c4','#c6bfb0')); S=mat('#1f4f7a',.8,bump=.06,bscale=60); box((-1.5,0,1.5),(.1,7,3),S,0); napis('BANK',(-1.43,-.02,1.62),.34,mat('#ffe2a0',.3,emit=1.5)); K=mat('#7a4a28',.35,bump=.25,bscale=8,var=.25,coat=.4); box((.0,0,.30),(.42,3.4,.60),K,.02); box((.02,0,.62),(.56,3.5,.05),mat('#e9e4da',.2,coat=1),.015); box((.215,0,.30),(.02,3.3,.44),mat('#5d3216',.5),.01)
    cz=pusty(None,(-1.42,.88,1.50)); cyl((0,0,0),.22,.04,mat('#f6f3ea',.4),rot=(0,math.pi/2,0),par=cz); obrecz(.22,.018,mat('#d8b25a',.3,metal=1),cz,'x'); h1=pusty(cz,(.03,0,0)); box((0,0,.08),(.01,.018,.17),mat('#1a1a1a',.5),0,par=h1); h2=pusty(cz,(.035,0,0)); box((0,0,.05),(.01,.022,.11),mat('#1a1a1a',.5),0,par=h2)
    lathe([(0,0),(.10,0),(.12,.2),(.11,.2)],mat('#c9673f',.6),(-.95,-1.0,0)); [tube([(-.95,-1.0,.2),(-.95+.1*math.cos(a),-1.0+.1*math.sin(a),.5),(-.95+.3*math.cos(a),-1.0+.3*math.sin(a),.7 if not stary else .22)],.018,mat('#3f7d3f' if not stary else '#8a6a35',.6),radii=[.5,1.4,.2]) for a in np.linspace(0,6.28,9)[:-1]]
    zf=stozek(.34,.52,.02,.62); zb=lambda X,Y:np.where(zf(X,Y)>-.3,.655+np.maximum(zf(X,Y),-.01),-9); e,M=kopiec(zb,(-.24,.28),(.12,1.14),2200,.026,3,maska=lambda X,Y:zf(X,Y)>-.3); [D.objects.remove(o) for o in list(e.children) if o.name.startswith('ko')]
    zk=lambda X,Y:-.01+.5*np.exp(-((np.asarray(Y)-1.5)/.7)**2-((np.asarray(X)-1.2)/.8)**2); kopiec(zk,(.4,2.0),(.7,2.6),3500,.032,6,maska=lambda X,Y:zk(X,Y)>.03)
    swiatlo_pokoj(1.1); light('AREA',(1.6,-.6,2.0),(-.2,0,.8),'#fff3d6',55,.7); return h1,h2
def u_bank():
    h1,h2=bank(); h2.rotation_euler=(-1.3,0,0); n=pani(); l=bohater(); M=Monety(1,.03); M.o.hide_render=True
    def f(t,u):
        l.r.location=(.78+.25*(1-e3(t/.8)),-.42,0); l.r.rotation_euler=(0,0,math.pi-.25); l.poza(**DUMA,L=(.18,-.05,.52),R=(.10,-.2,.36)); n.r.location=(-.45,-.05,.26); n.poza(powieki=(0,0),brwi=(1.1,-.2),usmiech=-.1,buzia=.5,glowa=(0,.02,.35),patrz=(.3,-.1),L=(.2,.16,.36),R=(.2,-.16,.36)); kam((2.75-.2*u,-.95,1.25),(.05,.02,.78),49,None,5)
    return f
def liczenie(stary):
    h1,h2=bank(stary); n=pani(stary); l=bohater(siwy=bool(stary)); G=moneta_duza(None,.05); M=Monety(8 if not stary else 60,.030,g=.006); 
    if stary: lathe([(0,-.16),(.05,-.13),(.085,-.06),(.10,.02),(.085,.06),(.0,.05)],mat('#cfcac2',.6,bump=.6,bscale=25),(.10,0,.04),par=l.gl)
    def f(t,u):
        v=3.0 if not stary else 3.0; k=.5-.5*math.cos(t*v); R=lv((.34,-.02,.50),(.30,-.20,.44),k) if not stary else lv((.34,.02,.47),(.30,-.16,.43),k); h1.rotation_euler=(-t*(1 if not stary else 9),0,0); h2.rotation_euler=(-1.3-t*(.1 if not stary else 1.4),0,0); nn=M.N; P_=np.array([(.02+.075*(i//12)*(1 if (i//12)%2 else -.6)+.0,-.30-.07*((i//12)%3),.652+.0118*(i%12)) for i in range(nn)]); 
        if not stary: P_[:,2]=np.where(np.arange(nn)<1+int(t*v/6.28),P_[:,2],-3)
        M.ustaw(P_); n.r.location=(-.45,-.05,.26); w=Vector(n.r.location)+Vector(R); G.location=w+Vector((.045,0,.045)); G.rotation_euler=(math.pi/2,0,math.pi/2-.2)
        n.poza(powieki=(.45 if not stary else .62,)*2,brwi=(.2,-.1),usmiech=-.1,buzia=.35*(math.sin(t*9)>0),glowa=(0,.18,-.12),patrz=(-.1,-.3),L=(.2,.16,.38),R=R)
        if not stary: l.r.location=(.72,-.95,0); l.r.rotation_euler=(0,0,math.pi-.95); l.poza(powieki=(.2,.2),brwi=(.4,-.5),usmiech=-.3,L=(.1,.2,.32),R=(.1,-.2,.32),glowa=(0,0,-.5)); kam((1.75-.25*u,-.02,1.16),(-.25,-.10,.90),42,1.9,4)
        else: l.r.location=(.50,-.72,0); l.r.rotation_euler=(0,0,.35); l.poza(powieki=(.66,.66),brwi=(.2,-.6),usmiech=-.6,glowa=(.10,.12,.10),pochyl=(0,.10,0),L=(.04,.19,.30),R=(.04,-.19,.30)); kam((2.45-.2*u,-.48,1.10),(-.05,-.40,.82),47,1.7,4.5)
    return f
def u_liczy(): return liczenie(0)
def u_lata(): return liczenie(1)
# ---------- noc ----------
def u_problem():
    pokoj(1,'#2b4a66'); light('AREA',(-1.5,1.4,2.4),(.1,0,.3),'#8fb4ff',110,.8); light('AREA',(1.6,-1.0,1.9),(0,0,.4),'#ffb56b',40,.9); zf=lambda X,Y:.16+.05*np.sin(np.asarray(X)*4)*np.cos(np.asarray(Y)*3); kopiec(zf,(-1.8,1.5),(-1.5,1.5),7000,.034,5); l=bohater(); box((-.55,0,.36),(.34,.62,.15),mat('#f4f4f2',.8,bump=.2,sheen=.3),.07,rot=(0,-.25,0))
    def f(t,u):
        k=e3((t-.55)/.16); l.r.location=(-.02,0,.30); l.r.rotation_euler=(0,-math.pi/2+.18,0); l.r.location=(.45,0,.36); l.poza(powieki=(lerp(1,-.05,k),)*2,brwi=(.8*k,-.7*k),usmiech=lerp(.5,-.5,k),L=(.16,.08,.38),R=(.16,-.08,.38),glowa=(0,.30*k,.25*k),patrz=(.3*k,0),buzia=.3*k); kam((1.20-.15*u,-.30,1.62-.08*u),(.02,.0,.40),42,None,4)
    return f
def u_konczy():
    niebo('#05070f','#0a1020',.4); box((0,0,-.05),(9,9,.1),mat('#20283c',.35,bump=.15,bscale=12,coat=.4,var=.2),0); light('AREA',(-1.2,1.6,2.2),(0,0,.1),'#8fb4ff',90,.7); light('AREA',(1.5,-1.4,1.2),(0,0,.1),'#ffc27a',45,.5); N=1024; M=Monety(N,.10,g=.02,n=28); rg=np.random.default_rng(3); G=moneta_duza(None,.16); P_=np.zeros((N,3)); gen=np.zeros(N,int)
    for i in range(1,N): gen[i]=int(math.log2(i))+1; a=i*2.39996; rr=.155*math.sqrt(i); P_[i]=(rr*math.cos(a),rr*math.sin(a),0)
    P_[:,2]=.022+.03*(np.arange(N)%3)*(np.arange(N)>6); dl=(UJ['konczy'][1]-UJ['konczy'][0])/FPS; T=dl*.22+np.where(gen>0,(gen-1)*dl*.066,0); par_=np.array([i-2**(gen[i]-1) if gen[i] else 0 for i in range(N)]); th=rg.uniform(-.16,.16,N)*(np.arange(N)>6)
    def f(t,u):
        q=np.clip((t-T)/.26,0,1); k=q*q*(3-2*q); A=P_[par_]; Q=A+(P_-A)*k[:,None]; Q[:,2]+=.30*np.sin(math.pi*q)*(gen>0); Q[(t<T)|(np.arange(N)==0),2]=-4; M.ustaw(Q,th+6.283*k*(gen>0)); G.location=(0,0,.02); G.rotation_euler=(0,0,.9+.1*t); kam((lerp(.62,2.5,e3(u)),-.10,lerp(.50,2.3,e3(u))),(0,0,.02),46,None,6)
    return f
# ---------- Warszawa i Polska ----------
def u_palac():
    niebo('#2b62c0','#ffb877',.95,.7,6,'#fff0dc'); slonce(-1.1,.38,'#ffc98a',4.6); pkin((0,0,0),1.0); r=random.Random(4); L=[]
    for i in range(150):
        a=r.uniform(0,6.28); rr=r.uniform(2.6,15); L.append((rr*math.cos(a),rr*math.sin(a),r.uniform(.5,1.1),.5,r.uniform(.35,1.1) if r.random()<.9 else r.uniform(1.8,2.9),PAL[i%5]))
    bloki_male(L); box((0,0,-.05),(60,60,.1),mat('#7c8a6a',.9,bump=.5,bscale=3,var=.3),0); zf=lambda X,Y:4.9*np.clip(1-np.hypot(X,Y)/8.6,0,1)**1.12*(1+.06*np.sin(np.asarray(X)*1.7)*np.cos(np.asarray(Y)*1.3))-.02; e,M=kopiec(zf,(-5,8.6),(-8.3,6.5),26000,.085,4,90,maska=lambda X,Y:np.hypot(X,Y)<8.5); N=900; R_=Monety(N,.10,seed=9); rg=np.random.default_rng(4); xy=rg.uniform((-3,-5),(7,4),(N,2)); T=rg.uniform(-.5,4.5,N)
    def f(t,u):
        k=lerp(.34,.98,e3(u*.95+.0)); e.scale=(k**.6,k**.6,k); zz=k*zf(xy[:,0]/k**.6,xy[:,1]/k**.6); deszcz(R_,np.stack([xy[:,0],xy[:,1],np.maximum(0,zz)+.05],1),T,t,7); kam((15.0-1.0*u,-6.5+1.5*u,3.6),(0,.0,2.9),36,None,20)
    return f
def bloki_male(L):
    V,F=dane(box((0,0,.5),(1,1,1),None,0)); n=len(L); rozsiej(V,F,np.array([(x,y,0) for x,y,*_ in L]),np.array([(d_,w,h) for _,_,w,d_,h,_ in L]),np.array([.2*(i%3) for i in range(n)]),np.array([lin(q[5])[:3] for q in L]),matkol(.8,.2,12),smooth=False); P4=[]
    for i,(x,y,w,d_,h,_) in enumerate(L):
        c,s_=math.cos(.2*(i%3)),math.sin(.2*(i%3))
        for a in range(max(2,int(h/.13))):
            for b in(-.34,-.12,.12,.34):
                for (nx,ny,ux,uy,A,B) in((1,0,0,1,d_/2,w),(0,-1,1,0,w/2,d_)): px,py=nx*(A+.006)+ux*b*B,ny*(A+.006)+uy*b*B; P4.append(((x+px*c-py*s_,y+px*s_+py*c,.09+.13*a),((ux*c-uy*s_)*.055*B,(ux*s_+uy*c)*.055*B,0),.035)) if .13*a+.14<h else None
    okna([p for p in P4 if p],mat('#31455c',.15,coat=1))
def polska(poziom):
    """pole zalane groszami; cała obsada stoi w nich po kolana albo po pas"""
    niebo('#2f86e6','#bfe0fb',.9,.45,3); slonce(-.75,.55,'#ffdca6',4.2); e0=nazwy(); zf=lambda X,Y:.02*np.sin(np.asarray(X)*3+np.asarray(Y)*2)+.014*np.sin(np.asarray(X)*7-np.asarray(Y)*5); m,M=kopiec(zf,(-3.6,2.6),(-2.6,2.6),16000,.036,5,n=20); m2,_=kopiec(lambda X,Y:zf(X,Y)+.04*np.sin(np.asarray(X)*.8),(-22,-3.4),(-14,14),15000,.085,6); m.location.z=m2.location.z=poziom
    chata(-5.2,1.9,1.5,math.pi/2,snieg=0,seed=1); [kamienica(-6.5+.6*i,-2.9-1.5*i,1.3,2.2+.3*i,k,math.pi/2,szczyt=i%2,seed=i) for i,k in enumerate(('#e8c27a','#d98a6a','#9cc0b0'))]; rg=np.random.default_rng(4); pts=[(rg.uniform(-16,-7),rg.uniform(-9,9),-.2) for _ in range(60)]; drzewa(pts[:30],rg.uniform(1.3,2.3,30)); drzewa(pts[30:],rg.uniform(1.3,2.2,30),kol=('#5c9a3c','#79ad48','#4a8a3a'),iglaste=False)
    cyl((-2.1,-.80,.6),.03,1.5,mat('#9aa3ad',.4,metal=.7)); box((-2.07,-.80,1.28),(.03,.86,.34),mat('#f6f6f2',.4),.02); box((-2.065,-.80,1.195),(.032,.84,.165),mat('#d4213d',.4),.01); napis('POLSKA',(-2.048,-.80,1.36),.15,mat('#14181f',.5),gl_=.004)
    a=kabriolet((-1.5,.95,-.05),-.35); k=kumpel(); a.kierowca(k); l=bohater(); n=sasiad(); p=pani(); l.r.location=(.15,-.05,0); n.r.location=(-.45,-.62,0); n.r.rotation_euler=(0,0,.25); p.r.location=(-.55,.42,0); p.r.rotation_euler=(0,0,-.2); return m,m2,a,k,l,n,p
def obsada(a,k,l,n,p,t,pas=0):
    k.poza(**{**a.SIAD},usmiech=-.5,buzia=.3,glowa=(0,0,.25),L=(.16,.2,.42),R=(.16,-.2,.42),brwi=(.6,-.5)); n.poza(powieki=(.4,.4),brwi=(-.2,.7),usmiech=-.5,glowa=(0,0,.25),patrz=(.4,0),L=(.05,.20,.40+.0),R=(.17,-.08,.52),lokP=(-.2,-1,-.2)); p.poza(powieki=(.4,.4),brwi=(.2,-.2),usmiech=-.1,buzia=.35*(math.sin(t*9)>0),glowa=(0,.18,-.1),patrz=(0,-.3),L=(.18,.07,.50),R=(.18,-.05,.52))
def u_polska():
    m,m2,a,k,l,n,p=polska(.15)
    def f(t,u):
        z=lerp(.02,.155,e3(t/1.5)); m.location.z=m2.location.z=z; obsada(a,k,l,n,p,t); l.poza(powieki=(.15,.15),brwi=(.7,-.7),usmiech=-.4,glowa=(0,.10,.3*math.sin(t*1.4)),patrz=(.2*math.sin(t*1.4),-.2),L=(.12,.24,.44),R=(.12,-.24,.44)); kam((3.6-.7*u,-.35+.2*u,1.0-.1*u),(-.55,-.02,.66),46,None,7)
    return f
def u_pas():
    m,m2,a,k,l,n,p=polska(.16); G=moneta_duza(None,.06); T=chw('pas',17,4)+.35
    def f(t,u):
        z=lerp(.155,.37,e3((t-.5)/1.5))+.004*math.sin(t*40)*(t>.5); m.location.z=m2.location.z=z; obsada(a,k,l,n,p,t); d=e3((t-.5)/.5); l.poza(powieki=(-.05,-.05),brwi=(1,-.8),usmiech=-.55,buzia=.25*d,glowa=(0,lerp(.25,-.02,e3((t-1.3)/.25)),0),patrz=(0,lerp(-.4,0,e3((t-1.2)/.2))),L=(.10,.27,.40+.22*d),R=(.10,-.27,.40+.22*d),lokL=(0,1,-.2),lokP=(0,-1,-.2))
        q=t-T; G.location=(.15+.05+max(0,q)*1.0,-.05,.985+(2.4*q*q*2 if q<0 else .5*q-2.2*q*q)) if q>-.9 else (0,0,9); G.location.z=max(G.location.z,z+.03); G.rotation_euler=(t*9,t*5,0); kam((1.95-.35*u,-.22,.98),(.05,-.03,.70),43,1.7,4,drg=.004*(t>.5),t=t)
    return f
if __name__=='__main__': uruchom()
