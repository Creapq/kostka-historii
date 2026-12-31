"""Film „pyk”: sylwester oczami psa, ujęcia 3D. Użycie jak w projects/slimak/film.py:
python film.py <ujęcie|info> <plik_wyj_%05d> [pct] [spp] [u=0,.5,1 | f=1,2,3]"""
import sys,os,json,math
P=os.path.dirname(os.path.abspath(__file__)); BAZA=os.path.join(P,'../../makieta'); ROB='/tmp/swiat3d/pyk'
for q in('slimak','ludzik','modele','pies'): exec(open(f'{BAZA}/{q}.py').read())
FPS=30
W_=json.load(open(ROB+'/words.json')); L_=[l.split() for l in open(P+'/script.txt') if l.strip()]; ST=np.cumsum([0]+[len(l) for l in L_])
at=lambda l,w=0: W_['words'][int(ST[l])+w]['t']
KON=W_['speech_end']+W_['tail']
KOL=[('pyk',0),('to',at(1)-.10),('slyszy',at(2)-.12),('nikt',at(3)-.12),('atak',at(4)-.12),('ucieka',at(5)-.12),('wanna',at(6)-.12),('niema',at(7)-.12),('kanapa',at(7,4)-.05),('balkon',at(8)-.12),('polnoc',at(8,6)-.06),('boisie',at(9)-.12),('wychodzi',at(9,7)-.10),('huk',at(10)-.12),('pociebie',at(10,5)-.15),('widzi',at(10,5)+.75),('zegar',at(11)-.12),('spacer',at(12)-.12),('smycz',at(12,6)-.12),('zaslony',at(13)-.12),('tv',at(13,2)-.10),('obok',at(14)-.12),('przytul',at(15)-.12),('strach',at(15,3)-.12),('sen',at(16)-.15),('koniec',at(16,4)-.35)]
KL=[(n,round(t*FPS)) for n,t in KOL]+[('',round(KON*FPS))]
UJ={KL[i][0]:(KL[i][1],KL[i+1][1]) for i in range(len(KL)-1)}
Z='#ffc05a';C='#ff5a4a';N='#6aa8ff';F_='#d07aff';G='#7dff9a';B_='#fff1d0'
# wybuchy: ujęcie -> [(czas od początku ujęcia, kolor, siła)]; ten sam plan czyta dzwieki.py
HUK={'pyk':[(-.12,Z,.5),(.75,N,.35)],'to':[(at(1,3)-at(1)+.10,C,1.6),(at(1,3)-at(1)+.42,Z,1.2)],'slyszy':[(.5,N,.7),(1.5,C,.7),(2.3,Z,.6)],'nikt':[(.35,Z,.6),(1.6,N,.7)],
 'atak':[(.05,C,1.3),(.40,Z,1.1),(.78,F_,1.2),(1.12,C,1.4),(1.5,N,1.1),(1.85,Z,1.3)],'ucieka':[(.10,C,1.3),(.55,Z,1.2),(1.0,N,1.1),(1.45,C,1.3),(1.9,Z,1.1)],'wanna':[(.35,N,.8),(1.05,C,.9),(1.7,Z,.8)],'niema':[(.2,Z,.6)],'kanapa':[(.10,N,1.1),(.62,C,1.0)],
 'balkon':[(.45,Z,.5),(1.3,N,.6),(2.0,F_,.6)],'polnoc':[(.02,Z,1.6),(.16,C,1.4),(.32,N,1.3),(.5,G,1.3),(.7,F_,1.3),(.9,Z,1.3)],'boisie':[(.1,C,1.2),(.5,Z,1.1),(.95,N,1.2),(1.4,F_,1.1),(1.9,C,1.2)],'wychodzi':[(.3,Z,1.0),(.9,N,1.1)],
 'huk':[(.08,C,1.6),(.52,Z,1.5),(.95,N,1.5),(1.35,C,1.6),(1.8,F_,1.5)],'pociebie':[(.05,Z,1.0),(.8,N,.8),(1.5,F_,.7)],
 'widzi':[(-.05,N,.8),(.45,Z,1.1),(.95,F_,1.0)],
 'obok':[(.4,Z,.5),(1.1,N,.5),(1.7,C,.5)],'przytul':[(.5,F_,.4)],'strach':[(.4,N,.4),(1.2,Z,.4)],'sen':[(.5,Z,.35),(1.4,C,.3)],'koniec':[(.6,N,.3),(1.7,Z,.3)]}
if __name__=='__main__' and sys.argv[1]=='info':
    json.dump({'fps':FPS,'N':KL[-1][1],'uj':UJ,'huk':{k:[(round(UJ[k][0]/FPS+t,3),g) for t,_,g in v] for k,v in HUK.items()}},open(ROB+'/uj.json','w'))
    json.dump({'shots':{'fps':FPS,'shots':[{'id':n,'frames':b-a} for n,(a,b) in UJ.items()]}},open(P+'/final.json','w'),indent=1)
    json.dump({k:[(round(UJ[k][0]/FPS+t,3),g) for t,_,g in v] for k,v in HUK.items()},open(P+'/huki.json','w')); print({k:round((b-a)/FPS,2) for k,(a,b) in UJ.items()},KL[-1][1]); sys.exit()
e3=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def lerp(a,b,k): return a+(b-a)*k
def lv(a,b,k): return tuple(lerp(x,y,k) for x,y in zip(a,b))
def tw(t,*kk):
    if t<=kk[0][0]: return kk[0][1]
    for (a,x),(b,y) in zip(kk,kk[1:]):
        if t<=b: k=e3((t-a)/(b-a)); return lv(x,y,k) if isinstance(x,tuple) else lerp(x,y,k)
    return kk[-1][1]
KAM=None
def kam(loc,to,fov,fok=None,f=2.8,roll=0,drg=0,t=0):
    global KAM
    if KAM is None: KAM=cam((0,0,0),(1,0,0),fov); KAM.data.dof.use_dof=True
    loc=Vector(loc);to=Vector(to)
    if drg: loc+=Vector((math.sin(t*61),math.sin(t*73+1),math.sin(t*67+2)))*drg
    q=(to-loc).to_track_quat('-Z','Y'); KAM.location=loc; KAM.rotation_euler=(q@Matrix.Rotation(roll,3,'Z').to_quaternion()).to_euler(); KAM.data.angle=math.radians(fov); KAM.data.dof.focus_distance=fok or (to-loc).length; KAM.data.dof.aperture_fstop=f
def niebo(gora,dol,st):
    w=D.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; b=next(n for n in nt.nodes if n.type=='BACKGROUND'); L=nt.links.new
    g=_wezel(nt,'ShaderNodeTexCoord'); se=_wezel(nt,'ShaderNodeSeparateXYZ'); L(g.outputs['Generated'],se.inputs[0]); r=rampa(nt,se.outputs[2],[(0,dol),(.03,dol),(.5,gora),(1,gora)]); L(r,b.inputs[0]); b.inputs[1].default_value=st; return b
# ---------- fajerwerki ----------
def emit(kol,sila):
    m=D.materials.new('em'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=_wezel(nt,'ShaderNodeEmission'); o=_wezel(nt,'ShaderNodeOutputMaterial'); e.inputs[0].default_value=lin(kol); e.inputs[1].default_value=sila; nt.links.new(e.outputs[0],o.inputs[0]); return m,e
class Kula:
    """jeden wybuch: iskry lecące promieniście z ogonami; ustaw(dt) od chwili wybuchu"""
    def __init__(z,c,R,kol,n=150,gr=.012,seed=0,E=26):
        rg=np.random.default_rng(seed); v=rg.normal(size=(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; z.v=v*rg.uniform(.78,1.05,(n,1)); z.c=np.array(c,float); z.R=R; z.n=n; z.m,z.e=emit(kol,0); z.E=E; z.fl=rg.uniform(0,6,n)
        z.h=D.hair_curves.new('k'); z.h.add_curves([5]*n); a=z.h.attributes.get('radius') or z.h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.tile(np.array([.15,.35,.6,.9,1.2],np.float32)*gr*R,n)); z.h.materials.append(z.m); z.o=D.objects.new('k',z.h); bpy.context.collection.objects.link(z.o)
    def ustaw(z,dt):
        z.o.hide_render=not(0<=dt<1.9)
        if z.o.hide_render: return
        P_=[]
        for q in range(5): d=max(0,dt-.20*(4-q)/4*(.5+dt)); P_.append(z.c+z.v*z.R*(1-math.exp(-4.2*d))+np.array([0,0,-.30*z.R*d*d]))
        z.h.attributes['position'].data.foreach_set('vector',np.stack(P_,1).astype(np.float32).ravel()); z.h.update_tag(); z.e.inputs[1].default_value=z.E*(math.exp(-dt*1.6))*min(1,(1.9-dt)*3)
def kule(naz,miejsca,R,E=26,n=150,gr=.012):
    E=E*.13; K=[(t0,Kula(miejsca[i%len(miejsca)],R*(.75+.35*g),k,n,gr,seed=i,E=E)) for i,(t0,k,g) in enumerate(HUK.get(naz,[]))]
    return lambda t:[k.ustaw(t-t0) for t0,k in K]
def blysk(naz,t,ped=.22):
    """(siła, kolor) światła wybuchów w chwili t ujęcia"""
    s_=0;c=np.zeros(3)
    for t0,k,g in HUK.get(naz,[]):
        if t>=t0-.02: v=g*math.exp(-max(0,t-t0)/ped)*(1+.25*math.sin((t-t0)*70)*(t-t0>.12)); s_+=v; c+=np.array(lin(k)[:3])*v
    return s_,(c/s_ if s_>1e-4 else np.ones(3))
def lampa_huku(loc,to,e,size=1.2,spread=None): o=light('AREA',loc,to,'#ffffff',0,size,None,spread); o['e']=e; o.visible_camera=False; o.visible_glossy=False; return o
def swiec(naz,t,lampy,ped=.22,min_=0):
    v,c=blysk(naz,t,ped)
    for o in lampy: o.data.energy=o['e']*(v+min_); o.data.color=tuple(c/max(c.max(),1e-3))
# ---------- miasto ----------
def okna(P4,m):
    """prostokąty okien: lista (środek, wektor pół-szerokości, pół-wysokość)"""
    V=[];F=[]
    for c,u,h in P4: b=len(V); c=np.array(c);u=np.array(u); z=np.array([0,0,h]); V+=[c-u-z,c+u-z,c+u+z,c-u+z]; F.append((b,b+1,b+2,b+3))
    me=D.meshes.new('ok'); me.from_pydata([tuple(v) for v in V],[],F); o=D.objects.new('ok',me); bpy.context.collection.objects.link(o); return fin(o,m,False)
def bloki(lista,noc=1,seed=3):
    """panelaki: (x,y,szer wzdłuż Y,gł X,wys,kolor); okna na ścianie +X i -Y"""
    r=random.Random(seed); swiatla=[[],[],[]]; ciemne=[]; balk=[]
    for x,y,w,d_,h,k in lista:
        box((x,y,h/2),(d_,w,h),mat(k,.85,bump=.15,bscale=20,var=.06),.01); box((x,y,h+.03),(d_*.4,w*.2,.10),mat('#8a8f96',.8),.01)
        np_=max(3,round(h/.34)); no=max(3,round(w/.36)); box((x+d_/2+.004,y-w*.30,h/2),(.012,w*.18,h*.98),mat('#d98a4a' if (len(ciemne)+len(k))%2 else '#5f8fae',.8),0)
        for i in range(np_):
            for j in range(no):
                c=(x+d_/2+.012,y-w/2+w/no*(j+.5),h/np_*(i+.52)); L_ok=r.random()<(.42 if noc else .0); (swiatla[r.randrange(3)] if L_ok else ciemne).append((c,(0,w/no*.27,0),h/np_*.28))
                if j%3==1: balk.append((x+d_/2+.05,c[1],c[2]-h/np_*.30))
    if balk: V,F=dane(box((0,0,0),(.10,.26,.12),None,0)); rozsiej(V,F,balk,np.ones((len(balk),3)),np.zeros(len(balk)),kolory(('#d8d4cc','#c9c4ba'),len(balk),.05),matkol(.8,0,10),smooth=False)
    for q,k in enumerate(('#ffd27a','#ffe6b0','#ffb866')):
        if swiatla[q]: okna(swiatla[q],mat(k,.4,emit=2.6))
    okna(ciemne,mat('#1b2a40' if noc else '#9fc3dd',.10,coat=1))
PAL=['#c9c3b8','#d8cfc0','#b9c0c6','#cfc4b2','#c2b9ad']
def miasto(x0=-9,seed=2,n=11,rozp=1.75):
    r=random.Random(seed); L=[]
    for i in range(n): L.append((x0+r.uniform(-1.2,.6),(i-n/2+.5)*rozp+r.uniform(-.2,.2),r.uniform(1.1,1.6),.8,r.uniform(2.0,4.3),PAL[i%5]))
    for i in range(n+4): L.append((x0-5+r.uniform(-1,1),(i-(n+4)/2+.5)*rozp*1.1,r.uniform(1.1,1.7),.8,r.uniform(3.2,6.0),PAL[(i+2)%5]))
    bloki(L,seed=seed); box((x0-2,0,-.08),(16,40,.1),mat('#1c2430',.9),0)
# ---------- salon ----------
SC='#c98f5a'
def podloga(x0=-2.2,x1=3.2,y0=-3,y1=3,kol=('#9c6a3c','#8d5e34','#a87545','#94643a')):
    n=int((y1-y0)/.4)
    for i in range(n): box(((x0+x1)/2,y0+.2+i*.4,-.03),(x1-x0,.388,.06),mat(kol[i%len(kol)],.42,bump=.25,bscale=9,var=.2,coat=.25),.006)
def zaslona(y0,y1,kol='#b5443c',z=2.5,x=-2.02):
    n=90; Y=np.linspace(0,1,n); fal=max(4,abs(y1-y0)/.12); V=[];F=[]
    for j in(0,1): V+=[(x+.045*math.sin(q*fal*6.28)+(.01*math.sin(q*31) if j else 0),y0+(y1-y0)*q,.03+j*(z-.03)) for q in Y]
    me=D.meshes.new('z'); me.from_pydata(V,[],[(i,i+1,n+i+1,n+i) for i in range(n-1)]); o=D.objects.new('z',me); bpy.context.collection.objects.link(o); return fin(o,mat(kol,.9,bump=.3,bscale=120,sheen=.5),True)
def salon(zasl=.0,choinka=1,miasto_=1,swiatlo=1,kol='#3d6b74'):
    """okno balkonowe w ścianie x=-2.2 (y -.95...95), kanapa pod ścianą y=+2.6, kamera patrzy w stronę -X"""
    podloga(); S=mat(kol,.88,bump=.08,bscale=60,var=.05); BI=mat('#f3eee2',.5)
    box((-2.25,-2.1,1.6),(.1,2.3,3.2),S,0); box((-2.25,2.1,1.6),(.1,2.3,3.2),S,0); box((-2.25,0,2.80),(.1,1.9,.80),S,0); [box((-2.2,y,1.2),(.12,.07,2.4),BI,.01) for y in(-.95,0,.95)]; box((-2.2,0,2.38),(.12,1.95,.07),BI,.01); box((-2.2,0,.05),(.12,1.95,.10),BI,.01); ball((-2.12,.07,1.05),.03,mat('#c9c9c9',.2,metal=1),sc=(1,1,2.4))
    box((-2.8,0,.0),(1.1,3.2,.06),mat('#8c8f94',.8),0); [box((-3.32,y,.5),(.03,.03,1.0),mat('#5a6068',.4,metal=.6),0) for y in np.linspace(-1.5,1.5,13)]; box((-3.32,0,1.0),(.05,3.1,.05),mat('#5a6068',.4,metal=.6),.01)
    box((.5,2.65,1.6),(5.4,.1,3.2),S,0); box((.5,2.58,.09),(5.4,.05,.18),BI,.01); [box((-2.18,y,.09),(.05,2.2,.18),BI,.01) for y in(-2.05,2.05)]
    box((-2.02,0,2.56),(.05,3.0,.04),mat('#d8b25a',.3,metal=1),.01)
    w=1.45-1.42*zasl; zaslona(-1.45,-1.45+max(.42,1.45*zasl)); zaslona(1.45,1.45-max(.42,1.45*zasl))
    K=mat('#d9a441',.92,bump=.3,bscale=80,sheen=.4)   # kanapa
    box((.1,2.20,.24),(1.9,.7,.30),K,.09); box((.1,2.48,.58),(1.9,.24,.62),K,.10); [box((x,2.2,.40),(.24,.72,.44),K,.10) for x in(-.95,1.15)]; [box((x,2.30,.56),(.38,.15,.36),mat(k,.9,bump=.3,bscale=60,sheen=.4),.06,rot=(-.25,.1,0)) for x,k in((-.55,'#c8452f'),(.65,'#2f7d86'))]
    box((-.1,.1,.008),(2.5,2.6,.022),mat('#e6dac2',.95,bump=1,bscale=70,sheen=.6),.008); box((-.1,.1,.012),(2.2,2.3,.022),mat('#cf6f4c',.95,bump=1,bscale=70,sheen=.6),.008); box((-.1,.1,.016),(1.9,2.0,.022),mat('#e6dac2',.95,bump=1,bscale=70,sheen=.6),.008)
    if choinka:
        e=pusty(None,(-1.55,-1.95,0)); T=[]
        for q in range(5): lathe([(0,.62+.30*q),(.10,.52+.30*q),(.46-.075*q,.24+.30*q),(.40-.07*q,.27+.30*q),(0,.36+.30*q)],mat('#2c5f38',.85,bump=1,bscale=26,var=.35),par=e,seg=26)
        cyl((0,0,.12),.05,.26,mat('#5a3a22',.8),par=e); cyl((0,0,.05),.20,.12,mat('#c8452f',.5),par=e); r=random.Random(5)
        for q in range(46):
            zz=r.uniform(.30,1.62); rr=(.48-.27*(zz-.28))*.97; a=r.uniform(0,6.28); k=r.choice(['#ffcf5a','#ff5a4a','#6fb8ff','#ffe9b0']); ball((rr*math.cos(a),rr*math.sin(a),zz),.016 if q%3 else .042,mat(k,.2,emit=9) if q%3 else mat(k,.15,metal=.7,coat=1),par=e,seg=16)
        ball((0,0,1.90),.06,mat('#ffd75a',.3,emit=6),par=e)
    if miasto_: miasto()
    if swiatlo: light('AREA',(1.8,-2.0,2.8),(0,.2,.3),'#ffd39a',70*swiatlo,1.3); light('AREA',(1.2,2.4,1.9),(0,0,.4),'#ffb978',34*swiatlo,.8); light('AREA',(-1.7,0,2.2),(.2,0,.3),'#6f9cff',30,1.2); light('POINT',(-1.3,-1.7,.9),None,'#ffb35a',8*swiatlo,.3)
def noc(): niebo('#070b1a','#1c2748',.55)
OKNO=lambda e=420:[lampa_huku((-2.9,0,1.7),(.3,0,.3),e,1.9),lampa_huku((-2.0,0,2.1),(.6,.4,.3),e*.35,1.2)]
SK=.62
def pies(loc,yaw=0,sk=SK,**k): return Pies(loc,yaw,sk,**k)
BOI=dict(uszy=-1,powieki=(.0,.0),brwi=(.9,1),ogon=(-1.5,0),usmiech=-.6)
LEZY=((.20,.02,0),(.20,-.02,0),(.16,.07,0),(.16,-.07,0))
WLA=dict(bluza='#2f7d86',spodnie='#39465c',wlosy='#3a2418')
# ---------- ujęcia ----------
def balkon_scena(lam=1):
    noc(); miasto(-10,seed=6,n=13); box((0,0,-.05),(1.6,5,.1),mat('#9a9ca0',.8,bump=.2),.01); M=mat('#39414c',.35,metal=.7); box((-.72,0,.52),(.05,5,.05),M,.015); box((-.72,0,.06),(.03,5,.03),M,.01); [box((-.72,y,.28),(.022,.022,.46),M,.004) for y in np.linspace(-2.4,2.4,33)]
def sciana_balkonu():
    S=mat('#d6cdbd',.9,bump=.4,bscale=40,var=.08); return S
def czapka(l):
    lathe([(.205,.10),(.215,.12),(.20,.20),(.14,.30),(.05,.36),(0,.37)],mat('#c8452f',.95,bump=.9,bscale=60,sheen=.6),(-.012,0,.13),par=l.gl); lathe([(.20,.08),(.232,.10),(.232,.16),(.20,.18)],mat('#f1e8d8',.95,bump=.9,bscale=60,sheen=.6),(-.012,0,.13),par=l.gl); ball((-.012,0,.53),.06,mat('#f1e8d8',.95,bump=1,bscale=40,sheen=.8),par=l.gl)
def u_pyk():
    balkon_scena(); l=Ludzik((-.36,.0,0),math.pi,1,**WLA); czapka(l); F=kule('pyk',[(-13,-.7,5.5),(-14,2.3,6.4)],1.9,60,150,.014); light('AREA',(1.6,-1.2,1.9),(-.4,0,.7),'#ffc98a',42,1); light('AREA',(-2.5,2,3),(-.4,0,.6),'#7f9cff',45,1.4); kub=cyl((0,0,0),.035,.08,mat('#e4572e',.3,coat=1)); la=[lampa_huku((-3.5,.3,2.6),(-.3,0,.7),160,1.5)]
    [box((-.62,y,.70),(.24,.34,.22),mat('#8a4a2c',.8),.02) for y in(-1.05,1.05)]; [ball((-.62+.06*math.cos(q*2),y+.10*math.sin(q*1.7),.86+.03*(q%3)),.09,mat('#2f5a34',.8,bump=1,bscale=30),seg=20) for y in(-1.05,1.05) for q in range(4)]
    def a(t,u): F(t); swiec('pyk',t,la); l.poza(R=(.18,-.12,.50),L=(.20,.17,.46),pochyl=(0,.06,0),glowa=(0,-.18,.12*math.sin(t)),usmiech=.6); q=l.r.matrix_basis@Vector((.24,-.12,.54)); kub.location=q; kam((2.05-.12*u,.42,1.05),(-.6,.08,1.05),44,2.4,7)
    return a
def u_to():
    noc(); salon(); z=pies((-.35,0,.02),-.10); la=OKNO(520); T=HUK['to'][0][0]; F=kule('to',[(-8,-1.2,3.0),(-9,1.3,3.6)],1.7,45); W=lampa_huku((1.6,-1.0,1.2),(-.3,0,.4),26,1)
    def a(t,u):
        k=e3((t-T)/.07); F(t); swiec('to',t,la+[W],.30); z.poza(t=t,uszy=lerp(.12,-1,k),powieki=(lerp(.30,-.02,k),)*2,brwi=(lerp(.1,1,k),k),usmiech=lerp(.5,-.5,k),biodra=(-.05*k,0,.44-.12*k),glowa=(0,-.05+.10*k,.0),ogon=(lerp(.7,-1.4,k),1-k),drz=1.6*k,patrz=(0,.05),buzia=.35*max(0,1-abs(t-T-.2)*4))
        d=max(0,1-(t-T)/.55) if t>T else 0; kam((lerp(1.18,.72,k),-.12,.52),(-.12,-.02,.44),lerp(38,41,k),None,3.4,roll=.05*d*math.sin(t*50),drg=.028*d,t=t)
    return a
def pierscienie(n=5):
    R=[]
    for q in range(n): m,e=emit(['#7fe3ff','#ffd92e','#ff7a5a'][q%3],0); c=D.curves.new('p','CURVE'); c.dimensions='3D'; c.bevel_depth=.008; sp=c.splines.new('NURBS'); sp.points.add(23); sp.use_cyclic_u=True; [setattr(sp.points[i],'co',(0,math.cos(i*math.pi/12),math.sin(i*math.pi/12),1)) for i in range(24)]; o=D.objects.new('p',c); bpy.context.collection.objects.link(o); c.materials.append(m); R.append((o,e))
    return R
def u_slyszy():
    noc(); salon(); z=pies((-.25,.10,.02),-1.15,.80); la=OKNO(300); R=pierscienie(7); F=kule('slyszy',[(-8,-1.0,3.2),(-9,1.0,3.8)],1.4,40)
    def a(t,u):
        F(t); swiec('slyszy',t,la); g=.5+.5*math.sin(t*13); z.poza(t=t,uszy2=(.95+.06*g,.35+.25*math.sin(t*9)),powieki=(.05,.05),brwi=(.8,.6),glowa=(.22,-.05,.25),ogon=(-.3,0),drz=.4,oczy_do=(-2.2,-.6,1.4)); E=z.gl.matrix_world.translation
        for i,(o,e) in enumerate(R):
            f=(t*.62+i/7)%1; p=Vector((-2.1,.0,1.75)).lerp(Vector((E.x+.02,E.y+.10,E.z+.22)),f); o.location=p; o.rotation_euler=(0,math.atan2(1.75-E.z,2.0)*.8,0); r=lerp(.50,.05,f**.8); o.scale=(r,r,r); e.inputs[1].default_value=7*math.sin(math.pi*min(1,f*1.02))**.6
        kam((1.30,-.75-.15*u,.80),(-.35,.10,.66),42,1.75,4)
    return a
def u_nikt():
    noc(); salon(miasto_=1); z=pies((-.62,-.34,.02),.2); la=OKNO(260); F=kule('nikt',[(-8,.3,3.4)],1.3,40)
    K=mat('#f7f3ea',.6); n0=nazwy(); box((0,0,0),(.03,.62,.78),K,.008); box((.004,0,.30),(.034,.62,.20),mat('#d8342b',.6),.004); napis('GRUDZIEŃ',(.024,0,.30),.095,mat('#ffffff',.5),gl_=.003); napis('31',(.020,0,-.04),.40,mat('#20242c',.5),gl_=.004); napis('SYLWESTER',(.020,0,-.30),.072,mat('#d8342b',.5),gl_=.003); e=pusty(None,(-1.93,1.42,1.18)); 
    grupa(n0,e); e.scale=(1.0,)*3; e.location=(-.78,.40,.62); st=[box((-.80,y-.26,.12),(.05,.05,.3),mat('#8a5a30',.5),.01) for y in(.45,.87)]; box((-.80,.40,.24),(.10,.7,.05),mat('#8a5a30',.5),.01)
    def a(t,u): F(t); swiec('nikt',t,la); k=e3((t-.9)/.25); z.poza(t=t,glowa=(lerp(.0,.42,k),-.04,lerp(.75,.45,e3((t-.75)/.3))),uszy2=(.1,lerp(.0,.6,k)),powieki=(.10,.10),brwi=(.8,.5),ogon=(-.2,0),drz=.25,patrz=(.35-.35*k,.15),usmiech=-.2); kam((1.62,-.02,.62),(-.62,.06,.52),53-2*u,2.15,4.5)
    return a
def u_atak():
    noc(); salon(swiatlo=.18); z=pies((-.35,.12,.02),math.pi+.10); la=OKNO(520); F=kule('atak',[(-8,-1.1,2.4),(-9,1.1,3.4),(-8.5,.1,4.0),(-7.5,-.5,2.0),(-9,.9,2.3)],2.1,60,190,.013)
    def a(t,u): F(t); swiec('atak',t,la,.26); v,_=blysk('atak',t,.14); z.poza(t=t,**{**BOI,'ogon':(-1.4,0)},biodra=(-.06*v,0,.33),glowa=(0,-.15,.12*math.sin(t*5)),drz=1.5); kam((1.55-.25*u,.02,.40),(-1.2,0,.82),50,1.9,4,drg=.010*min(1.6,v),t=t)
    return a
def korytarz(lam=1):
    """korytarz wzdłuż X od x=-3.2 (okno balkonowe) do x=3; ściany y=±.75"""
    podloga(-3.4,3.6,-.8,.8,('#8d5e34','#9c6a3c')); S=mat('#8a5f52',.88,bump=.08,bscale=60,var=.05); BI=mat('#f3eee2',.5); [box((0,y*.80,1.3),(7,.1,2.6),S,0) for y in(1,-1)]; [box((0,y*.735,.09),(7,.03,.18),BI,.008) for y in(1,-1)]; box((0,0,2.62),(7,1.7,.08),mat('#e9e2d4',.8),0)
    [box((-3.3,y,1.1),(.08,.06,2.2),BI,.01) for y in(-.60,0,.60)]; box((-3.3,0,2.4),(.1,1.6,.5),S,0); [box((-3.3,y*.70,1.1),(.1,.18,2.2),S,0) for y in(1,-1)]; box((-3.3,0,2.18),(.1,1.2,.06),BI,.01); box((-3.3,0,.05),(.1,1.2,.1),BI,.01)
    for x,y,k in((-1.6,-1,'#e6b23c'),(-.4,1,'#4b8a4f'),(.7,-1,'#c8452f')): box((x,y*.74,1.35),(.46,.03,.60),mat('#5b3a22',.4),.008); box((x,y*.722,1.35),(.38,.02,.52),mat('#f4ecd8',.7),0); ball((x,y*.712,1.38),.13,mat(k,.7),sc=(1,.05,1))
    box((-1.3,.66,.32),(.7,.16,.64),mat('#6d4729',.5,bump=.3,bscale=14),.02); [box((-1.45+.3*q,.55,.03),(.20,.10,.07),mat(['#2d5f8a','#d8342b'][q],.6),.03) for q in(0,1)]
    [cyl((1.1+.18*q,.70,1.55),.014,.09,mat('#c9c9c9',.3,metal=1),rot=(math.pi/2,0,0)) for q in range(3)]; box((1.1,.62,1.15),(.24,.12,.72),mat('#2f4a73',.9,sheen=.4),.05); box((1.46,.62,1.20),(.22,.12,.62),mat('#d99a1f',.9,sheen=.4),.05); box((0,0,.004),(4.6,.62,.014),mat('#7a2f35',.95,bump=.9,bscale=60,sheen=.5),.004); [box((0,y*.26,.010),(4.6,.03,.010),mat('#e6b23c',.95),0) for y in(1,-1)]
    miasto(-10)
def u_ucieka():
    noc(); korytarz(); z=pies((-2.2,0,.01),0); la=[lampa_huku((-3.7,0,1.3),(1,0,.3),600,1.2)]; F=kule('ucieka',[(-9,-.3,2.4),(-10,.5,3.0)],1.9,60); light('AREA',(2.8,0,2.2),(0,0,.4),'#ffc58a',40,.6); light('AREA',(-1.8,0,2.4),(-1.4,0,0),'#ffc58a',16,.6)
    def a(t,u): F(t); swiec('ucieka',t,la,.28); v=3.4; x=-2.3+SK*v*t; z.r.location=(x,.05*math.sin(t*5),.01); z.chod(t,v*1.0,.19,1,**{q:w for q,w in BOI.items()},buzia=.25,drz=.5); kam((x+1.55-.25*u,-.16,.34),(x+.10,0,.32),46,None,3.2,roll=.025*math.sin(t*17),drg=.008,t=t)
    return a
def obrys(a,b,r,n=72):
    """zaokrąglony prostokąt"""
    P_=[]
    for i in range(n): t=2*math.pi*i/n; c,s_=math.cos(t),math.sin(t); e=.42; P_.append((a*math.copysign(abs(c)**e,c),b*math.copysign(abs(s_)**e,s_)))
    return P_
def wanna(m):
    pr=[(.80,.04),(.90,.02),(.97,.12),(1.0,.44),(1.045,.475),(1.06,.495),(1.04,.515),(.99,.52),(.94,.505),(.91,.46),(.87,.22),(.80,.13),(.66,.10),(.3,.095),(.01,.095)]; n=72; V=[];F=[]
    for k,zz in pr: V+=[(x*k if abs(k)>.1 else 0,y*(k if k<.95 else 1+(k-1)*1.6) if k>.1 else 0,zz) for x,y in obrys(.80,.42,0,n)]
    for j in range(len(pr)-1): F+=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n)]
    me=D.meshes.new('w'); me.from_pydata(V,[],F); o=D.objects.new('w',me); bpy.context.collection.objects.link(o); fin(o,m,True); o.modifiers.new('s','SUBSURF').levels=1; return o
def plytki(c,w,h,os_,kol,k=.24):
    """ściana z kafelków: os_='x' ściana prostopadła do X, 'y' do Y, 'z' podłoga"""
    V,F=dane(box((0,0,0),(1,1,1),None,.05)); P_=[]; 
    for i in range(int(w/k)):
        for j in range(int(h/k)): a=-w/2+k*(i+.5); b=k*(j+.5); P_.append((c[0],c[1]+a,c[2]+b) if os_=='x' else (c[0]+a,c[1],c[2]+b) if os_=='y' else (c[0]+a,c[1]-h/2+b,c[2]))
    N_=len(P_); q=k*.965; sc=dict(x=(.03,q,q),y=(q,.03,q),z=(q,q,.03))[os_]; rozsiej(V,F,P_,np.repeat([sc],N_,0),np.zeros(N_),kolory(kol,N_,.05),matkol(.16,0,10,coat=.8,var=.05))
def lazienka():
    plytki((-1.45,0,0),4.8,3.1,'x',('#5fa3a0','#6db0ab','#58989a','#78b9b2')); plytki((.4,1.25,0),4.3,3.1,'y',('#5fa3a0','#6db0ab','#58989a','#78b9b2')); plytki((.6,0,-.015),4.4,4.8,'z',('#e9e6de','#dcd8ce','#efece5'),.30); box((-1.47,0,1.5),(.02,5,3.2),mat('#e8e4da',.8),0); box((.4,1.27,1.5),(4.6,.02,3.2),mat('#e8e4da',.8),0); box((.6,0,-.04),(4.6,5,.02),mat('#b8b2a6',.8),0)
    wanna(mat('#fbfaf6',.10,coat=1)); CH=mat('#e4e8ec',.08,metal=1); cyl((-.98,0,.62),.020,.30,CH); tube([(-.98,0,.76),(-.94,0,.80),(-.82,0,.80),(-.78,0,.74)],.020,CH); [ball((-.98,y,.70),.034,CH) for y in(-.10,.10)]
    for i,(y,k) in enumerate(((-.52,'#ff8a4a'),(.50,'#7fd3ff'),(.62,'#ffd92e'))): lathe([(0,0),(.045,0),(.045,.13),(.02,.16),(.02,.19),(0,.19)],mat(k,.25,coat=.8),(-1.12+.02*i,y,.52)); 
    box((-1.15,.0,.49),(.34,2.0,.05),mat('#f4f1ea',.3,coat=.5),.01); ball((-1.10,-.72,.60),.075,mat('#ffcf2e',.3,coat=.6)); ball((-1.07,-.72,.70),.05,mat('#ffcf2e',.3,coat=.6)); ball((-1.02,-.72,.695),.02,mat('#ff7a2a',.4),sc=(1.4,1,.5))
    box((.75,1.16,1.35),(.62,.04,.46),mat('#d6473c',.95,bump=.8,bscale=60,sheen=.5),.02); cyl((.75,1.17,1.60),.012,.80,CH,rot=(0,math.pi/2,0)); box((1.25,-.75,.012),(.7,.9,.03),mat('#e6b23c',.95,bump=1,bscale=60,sheen=.6),.012)
def sw_lazienka(e=1): light('AREA',(.2,-.4,2.7),(-.1,0,.2),'#ffe2b8',34*e,.8); light('AREA',(-1.0,.8,1.9),(0,0,.4),'#7fb0ff',20,.8); return [lampa_huku((2.9,-1.5,1.5),(-.3,0,.4),120,.8),lampa_huku((2.2,-1.9,.9),(-.2,0,.4),45,.6)]
DW=.098
def u_wanna():
    noc(); lazienka(); la=sw_lazienka(); z=pies((-.02,0,DW),-.12)
    def a(t,u): swiec('wanna',t,la,.3); v,_=blysk('wanna',t,.12); z.poza(t=t,**BOI,biodra=(-.05,0,.21),lapy=LEZY,glowa=(0,.10+.10*min(1,v),.10*math.sin(t*1.3)),drz=2.4,patrz=(0,.12)); z.bio.scale=(1,)*3; kam((lerp(1.75,1.30,e3(u)),-.62,lerp(1.28,1.02,e3(u))),(.05,-.02,.33),42,None,4,drg=.004*min(1.5,v),t=t)
    return a
def u_niema():
    noc(); lazienka(); la=sw_lazienka(); z=pies((.12,0,DW),0)
    def a(t,u): swiec('niema',t,la,.3); k=e3((t-.45)/.3); z.poza(t=t,uszy=lerp(-1,.75,k),powieki=(lerp(.25,-.02,k),)*2,brwi=(lerp(.7,1.1,k),1),usmiech=-.5,ogon=(-1.2,0),biodra=(-.05,0,lerp(.21,.36,k)),lapy=LEZY,glowa=(.22*e3((t-.75)/.3),lerp(.22,-.10,k),lerp(.0,-.42,e3((t-.55)/.3))),drz=lerp(2.2,.7,k),patrz=(-.25*k,.05)); kam((lerp(1.25,1.10,u),-.40,.80),(.24,-.02,lerp(.42,.52,k)),36,None,3)
    return a
def u_kanapa():
    noc(); salon(swiatlo=.30); la=OKNO(800); F=kule('kanapa',[(-8,.0,3)],1.7,50); light('AREA',(.6,.6,2.4),(.1,2.2,.4),'#ffcf96',30,.6)
    nx,ny=60,70; V=[];  # koc zwisający z siedziska
    for j in range(ny):
        q=j/(ny-1)*1.05
        for i in range(nx):
            x=-.02+.72*i/(nx-1)+.05*math.sin(q*7); yy,zz=(2.32-q,.425) if q<.42 else (1.86-.055*math.sin(min(1,(q-.42)/.10)*1.57),.425-max(0,q-.45)); zz+=.018*math.sin(x*22+q*5)*(q<.45)+.008*math.sin(x*47-q*14); yy-=.028*math.sin(x*26+1)*min(1,max(0,(q-.42)*5)); V.append((x,yy,zz))
    me=D.meshes.new('k'); me.from_pydata(V,[],[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]); ko=D.objects.new('k',me); bpy.context.collection.objects.link(ko); fin(ko,mat('#5fa39a',.95,bump=1,bscale=50,sheen=.7),True); ko.modifiers.new('g','SOLIDIFY').thickness=.022
    [ (box((-.18+.19*q,1.36-.05*q,.050),(.13,.27,.06),mat('#5f6f8c',.95,bump=.8,bscale=60,sheen=.7),.028,rot=(0,0,.2-.5*q)),ball((-.18+.19*q,1.27-.05*q,.080),.075,mat('#5f6f8c',.95,bump=.8,bscale=60,sheen=.7),sc=(.9,1.1,.65))) for q in(0,1)]
    def a(t,u): F(t); swiec('kanapa',t,la,.30); kam((.55-.12*u,-.35+.10*u,.80),(.06,2.1,.36),52,2.0,5)
    return a
def palce(d,n):
    return
def u_balkon():
    noc(); S=mat('#d6cdbd',.9,bump=.4,bscale=40,var=.08); box((-1.35,0,1.6),(.1,7,3.4),S,0); box((-1.29,.95,1.0),(.05,1.1,2.1),mat('#f3eee2',.5),.01); box((-1.26,.95,1.02),(.04,.92,1.9),mat('#ffcf8a',.5,emit=1.6),0); box((-1.23,.95,1.02),(.04,.05,1.9),mat('#f3eee2',.5),0)
    box((0,0,-.05),(2.8,6,.1),mat('#9a9ca0',.8,bump=.2),.01); M=mat('#39414c',.35,metal=.7); l=Ludzik((-.10,0,0),0,1,**WLA); T=[at(8,q)-UJ['balkon'][0]/FPS for q in(4,5)]; la=[lampa_huku((2.6,-.6,2.6),(-.3,0,.6),230,1.4),lampa_huku((2.2,1.4,2.2),(-.3,0,.6),120,1)]; light('AREA',(-.9,1.5,1.7),(0,0,.7),'#ffc07a',46,.7); light('AREA',(2.0,-1.4,1.8),(0,0,.6),'#8fa8ff',36,1)
    czapka(l); [ball((-1.20,-1.9+.21*q,1.95+.07*math.sin(q*1.3)),.030,mat(['#ffcf5a','#ff6b5a','#7fd3ff','#7dff9a'][q%4],.3,emit=7),seg=16) for q in range(19)]; tube([(-1.21,-1.9+.21*q,1.97+.07*math.sin(q*1.3)) for q in range(19)],.007,mat('#2a2a2a',.6))
    def a(t,u):
        swiec('balkon',t,la,.3); k=e3((t-T[0]+.25)/.25); b=.06*abs(math.sin(max(0,t-T[0])*7.5)) if t>T[0]-.1 else 0; l.poza(R=lv((.10,-.22,.40),(.10,-.24,.86+b),k),L=lv((.10,.22,.42),(.10,.24,.84-b*.5),k),biodra=(0,0,.30+b*.4),usmiech=1.1,buzia=.25+.5*k*abs(math.sin(t*9)),powieki=(.12,.12),brwi=(.8,.3),glowa=(.05*math.sin(t*5),-.14,.0),patrz=(0,.35)); kam((2.0-.18*u,-.35,.70),(-.1,.0,.78),42,None,4)
    return a
def u_polnoc():
    noc(); miasto(-8.5,seed=9,n=13); F=kule('polnoc',[(-11,0,6.4),(-12,-3.0,5.2),(-11,2.9,5.6),(-12,.9,8.6),(-10,-1.9,8.0),(-11,2.2,8.9)],2.7,60,230,.011); la=[lampa_huku((-4,0,9),(-9,0,1),800,5),lampa_huku((-6,3,7),(-9,0,1),350,3)]
    def a(t,u): F(t); swiec('polnoc',t,la,.5); kam((2.2-.4*u,0,2.0),(-10,0,5.2+.3*u),52,12,12)
    return a
def u_boisie():
    noc(); lazienka(); la=sw_lazienka(.6); z=pies((.10,0,DW),-.05)
    def a(t,u): swiec('boisie',t,la,.28); v,_=blysk('boisie',t,.12); v=min(1.5,v); z.poza(t=t,**{**BOI,'powieki':(lerp(.10,.95,min(1,v)),)*2},biodra=(-.08,0,.20),lapy=LEZY,glowa=(.05*math.sin(t*4),.10+.10*v,.0),drz=3.2); kam((lerp(1.34,1.20,u),-.40,.92),(.22,-.02,.38),38,None,3,drg=.008*v,t=t)
    return a
def u_wychodzi():
    noc(); lazienka(); la=sw_lazienka(.6); z=pies((.0,0,DW),0); Tj=at(9,10)-UJ['wychodzi'][0]/FPS; light('AREA',(1.9,-1.0,2.2),(.9,0,.2),'#ffe2b8',26,.8)
    def a(t,u):
        swiec('wychodzi',t,la,.28); k1=e3((t-Tj+.75)/.45); k2=min(1,max(0,(t-Tj)/.42)); k3=e3((t-Tj-.40)/.2); kw=max(0,t-Tj-.62); x=lerp(.0,.22,k1)+1.0*e3(k2); zz=lerp(DW,.0,e3((t-Tj-.20)/.24))+.30*math.sin(math.pi*k2)
        pr=(lerp(.18,.30,k1)*(1-k2)+.20*math.sin(math.pi*k2),0,.72*k1*(1-e3(k2*1.6))+.12*math.sin(math.pi*k2)); ty=(-.20*math.sin(math.pi*k2)-.02,0,.10*math.sin(math.pi*k2)); z.r.location=(x,0,zz); z.poza(t=t,uszy=lerp(-1,-.55,k1),powieki=(.02,.02),brwi=(.9,1),usmiech=-.4,ogon=(-1.0,0),biodra=(-.02,0,lerp(.26,.44,k1)-.08*k3*(1-e3((t-Tj-.65)/.2))),pochyl=(0,-.42*k1*(1-k2)+.30*math.sin(math.pi*k2)*(k2>.5),0),glowa=(0,.18*k1*(1-k2),0),lapy=((pr[0],.0,pr[2]),(pr[0]+.02,.0,pr[2]*.98),ty,ty),drz=1.4)
        kam((2.65,-.75,.52),(lerp(.25,1.05,k2),-.02,lerp(.52,.34,k2)),44,None,4)
    return a
def u_huk():
    noc(); korytarz(); la=[lampa_huku((3.3,-.3,1.5),(-.5,0,.3),70,.9),lampa_huku((-3.7,0,1.3),(1,0,.3),420,1.2)]; F=kule('huk',[(-9,-.3,2.4),(-10,.5,3.0)],2.0,60); z=pies((1.7,0,.01),math.pi); v=1.05; light('AREA',(2.4,0,2.3),(.6,0,.2),'#ffb878',22,.7); light('AREA',(-2.6,0,2.2),(-.6,0,.2),'#7f9cff',22,.8)
    def a(t,u): F(t); swiec('huk',t,la,.30); w,_=blysk('huk',t,.12); w=min(1.6,w); x=1.35-SK*v*t; z.r.location=(x,0,.01); z.chod(t,v,.13,0,uszy=-1,powieki=(.0,.0),brwi=(.9,1),ogon=(-1.4,0),biodra=(0,0,.34-.05*w),glowa=(0,.10+.15*w,0),drz=2.0); kam((x+1.30,.30,.30+.05*u),(x-1.5,-.05,.62),50,1.5,3.5,drg=.012*w,t=t)
    return a
def drzwi_balkonu(x):
    S=mat('#d6cdbd',.9,bump=.4,bscale=40,var=.08); BI=mat('#f3eee2',.5); box((x,-2.0,1.4),(.1,2.8,3),S,0); box((x,2.0,1.4),(.1,2.8,3),S,0); box((x,0,2.45),(.1,1.4,.9),S,0); [box((x+.02,y,1.0),(.10,.07,2.0),BI,.01) for y in(-.60,.60)]; box((x+.02,0,2.0),(.1,1.25,.07),BI,.01); box((x+.02,0,.04),(.1,1.25,.08),BI,.01)
def u_pociebie():
    """zza szyby: pies z łapą na szkle, szuka człowieka"""
    noc(); drzwi_balkonu(-1.0); box((0,0,-.05),(2.6,6,.1),mat('#9a9ca0',.8,bump=.2),.01); podloga(-3.6,-.95,-1.6,1.6); box((-3.6,0,1.5),(.1,4,3),mat('#3d6b74',.9),0); light('AREA',(-1.5,-.9,1.7),(-1.4,.05,.3),'#ffcf96',46,.7); [ball((-3.45,-1.2+.25*q,1.5+.08*math.sin(q*2)),.034,mat(['#ffcf5a','#ff6b5a','#7fd3ff'][q%3],.3,emit=5),seg=16) for q in range(10)]
    z=pies((-1.42,.02,.01),0); la=[lampa_huku((1.6,.8,1.6),(-1.3,0,.4),190,1.0),lampa_huku((1.2,-1.2,1.0),(-1.3,0,.4),70,.8)]; light('AREA',(.6,.9,.9),(-1.3,0,.4),'#8fa8ff',12,.6)
    def a(t,u): swiec('pociebie',t,la,.35); z.poza(t=t,uszy=lerp(-1,-.2,e3((t-.3)/.3)),powieki=(-.02,-.02),brwi=(1,1.2),usmiech=-.4,ogon=(-.9,0),glowa=(.10,-.30,.10),lapy=((.10,0,.26+.02*math.sin(t*9)),(0,0,0),(0,0,0),(0,0,0)),drz=1.8,oczy_do=(.3,.25,.95)); kam((lerp(.30,.12,u),.18,.44),(-1.30,.02,.38),40,None,4)
    return a
def u_widzi():
    """z mieszkania: człowiek odwraca się i widzi psa za szybą"""
    noc(); n0=nazwy(); miasto(-10,seed=6,n=13); e=pusty(None,(0,0,0)); grupa(n0,e); e.rotation_euler=(0,0,math.pi); drzwi_balkonu(-1.0); box((.1,0,-.05),(2.6,6,.1),mat('#9a9ca0',.8,bump=.2),.01); podloga(-4.6,-.95,-1.6,1.6); M=mat('#39414c',.35,metal=.7); box((.75,0,.52),(.05,5,.05),M,.015); [box((.75,y,.28),(.022,.022,.46),M,.004) for y in np.linspace(-2.4,2.4,33)]
    z=pies((-1.45,.40,.01),0); l=Ludzik((-.25,-.14,0),0,1,**WLA); czapka(l); la=[lampa_huku((2.8,0,2.4),(-1,0,.4),420,1.6)]; F=kule('widzi',[(12,.9,4.6),(12,-1.6,4.9),(13,.3,6.2)],1.8,45); light('AREA',(-1.5,-.9,1.6),(-.25,-.05,.6),'#ffd9a8',30,.6); light('AREA',(-2.8,.8,1.8),(-1.4,.2,.4),'#ffcf96',24,.8)
    def a(t,u):
        F(t); swiec('widzi',t,la,.30); k=e3((t-.02)/.30); k2=e3((t-.38)/.30); z.poza(t=t,uszy=lerp(-1,.1,k2),powieki=(0,0),ogon=(lerp(-1,.4,k2),k2),glowa=(0,-.35,-.10),lapy=((.06,0,.24),(0,0,0),(0,0,0),(0,0,0)),drz=1.0)
        l.r.rotation_euler=(0,0,lerp(.6,2.97,k)); l.poza(R=lv((.06,-.21,.30),(.20,-.12,.52),k2),L=lv((.06,.21,.30),(.20,.12,.50),k2),biodra=(0,0,lerp(.30,.22,k2)),pochyl=(0,.16*k2,0),glowa=(0,.10+.10*k2,0),patrz=(0,-.30),powieki=(.02,.02),brwi=(1.1,-.8),usmiech=lerp(.4,-.5,k),buzia=.45*k); kam((-3.05+.25*u,.32,.66),(-.55,.05,.50),46,2.6,4.5)
    return a
def u_zegar():
    niebo('#141a2c','#2a3350',.5); box((-.2,0,0),(.1,8,8),mat('#3d6b74',.88,bump=.08,bscale=60,var=.05),0); R=1.0; cyl((-.06,0,0),R,.12,mat('#8a4a2c',.35,coat=.6,bump=.2),rot=(0,math.pi/2,0),bev=.03,seg=96); cyl((-.02,0,0),R*.90,.10,mat('#fbf5e6',.5),rot=(0,math.pi/2,0),seg=96)
    X=.036; [box((X,.80*math.sin(a),.80*math.cos(a)),(.012,.035 if q%3 else .05,.10 if q%3 else .15),mat('#2a2422',.5),.004,rot=(-a,0,0)) for q in range(12) for a in(q*math.pi/6,)]; [napis(str(n),(X,.60*math.sin(n*math.pi/6),.60*math.cos(n*math.pi/6)),.20,mat('#2a2422',.5),gl_=.004) for n in(12,3,6,9)]
    H=pusty(None,(.055,0,0)); box((0,0,.21),(.014,.055,.50),mat('#1b1d24',.4),.006,par=H); M=pusty(None,(.075,0,0)); box((0,0,.33),(.014,.038,.78),mat('#d8342b',.35),.006,par=M); ball((.085,0,0),.055,mat('#d8b25a',.2,metal=1),sc=(.4,1,1)); sz=cyl((.12,0,0),R*.92,.01,mat('#ffffff',.0,trans=1,alpha=.08),rot=(0,math.pi/2,0),seg=96,bev=0); sz.visible_shadow=False
    a1=light('AREA',(2,-1.6,2.0),(0,0,0),'#7f9cff',150,1); a2=light('AREA',(2.2,1.8,1.2),(0,0,0),'#ffc070',20,1.2)
    def a(t,u): k=e3((t-.12)/(UJ['zegar'][1]-UJ['zegar'][0]-8)*FPS); h=12-9*k; an=-h/12*2*math.pi; H.rotation_euler=(an if 0 else -(h/12)*2*math.pi,0,0); M.rotation_euler=(-(h%1)*2*math.pi,0,0); a1.data.energy=150*(1-k)+25; a2.data.energy=20+260*k; kam((2.9-.35*k,-.35*(1-k),.0),(0,0,0),50,None,5,roll=.10*math.sin(k*math.pi))
    return a
def osiedle():
    niebo('#5f9fe0','#ffd9b0',.8); o=light('SUN',(0,0,5),None,'#ffd092',5.0,.02); o.rotation_euler=(-Vector((math.cos(-.9)*math.cos(.38),math.sin(-.9)*math.cos(.38),math.sin(.38)))).to_track_quat('-Z','Y').to_euler()
    bloki([(-9,-5.2,2.6,1,4.0,PAL[0]),(-10,-1.6,2.8,1,5.2,PAL[1]),(-9,2.2,2.8,1,4.2,PAL[2]),(-10,5.8,2.8,1,5.6,PAL[3])],noc=0); box((-3,0,-.06),(20,24,.1),mat('#eef3fa',.75,bump=1,bscale=7,sss=.15),0); box((-2,0,-.005),(16,1.5,.03),mat('#a9a49c',.85,bump=.4,bscale=30,var=.12),.01); [box((-2,y*.80,.012),(16,.09,.06),mat('#c9c4ba',.8),.01) for y in(1,-1)]
    rg=np.random.default_rng(4); pts=[(x,y*s_,0) for x,y,s_ in((-1.6,1.7,1),(-3.6,1.9,1),(-5.8,2.0,1),(-2.4,1.9,-1),(-4.6,1.8,-1),(-7,2.0,-1),(-6.5,3.4,1),(-6,3.6,-1))]; drzewa(pts,rg.uniform(1.5,2.1,len(pts)),snieg=True)
    [box((-2,y*1.0,.03),(16,.34,.14),mat('#f4f7fc',.7,bump=1,bscale=9,sss=.2),.06) for y in(1,-1)]; [latarnia(-1.2-2.6*q,-1.05,1.8) for q in range(3)]; n=170; rg2=np.random.default_rng(8); P0_=np.stack([rg2.uniform(-5,2,n),rg2.uniform(-.7,.7,n),np.full(n,.012)],1); V,F=dane(ball((0,0,0),1,None,sc=(1,.8,.25),seg=10)); rozsiej(V,F,P0_,np.repeat(rg2.uniform(.02,.07,(n,1)),3,1),rg2.uniform(0,6,n),kolory(('#f4f7fc',),n,.02),matkol(.7,0,10))
def smycz(): return tube([(0,0,0)]*6,.010,mat('#d8262b',.6,bump=.3))
def ustaw_smycz(o,l,z,dl):
    A=z.obr.matrix_world@Vector((-.10,0,.09)); Bq=Vector(dl); ustaw(o,[A.lerp(Bq,k)+Vector((0,0,-.16*math.sin(math.pi*k))) for k in np.linspace(0,1,6)])
def u_spacer():
    osiedle(); l=Ludzik((0,.30,.012),0,1,**WLA); czapka(l); z=pies((0,-.22,.012),0); o=smycz(); v=.80
    def a(t,u):
        x=-1.0+v*t; f=t*v/(.16*2.2)*math.pi; sx,cx=math.sin(f),math.cos(f); l.r.location.x=x-.10; z.r.location.x=x+.24
        l.poza(stopaL=(.16*sx,.065,max(0,cx)*.07),stopaP=(-.16*sx,-.065,max(0,-cx)*.07),butL=.35*max(0,-sx)*(cx>0),butP=.35*max(0,sx)*(cx<0),biodra=(0,0,.295+.018*abs(cx)),pochyl=(.04*sx,.05,.08*sx),R=(.20,-.19,.36),L=(-.12*sx,.2,.30),usmiech=1,brwi=(.6,.8),glowa=(0,.12,-.30),patrz=(-.2,-.2),powieki=(.2,.2)); z.chod(t,v/SK,.17,0,uszy=.10+.12*math.sin(t*12),powieki=(.22,.22),brwi=(.4,0),usmiech=1,buzia=.75,ogon=(1.0,1),glowa=(.05*math.sin(t*6),-.16,.10)); bpy.context.view_layer.update(); ustaw_smycz(o,l,z,l.r.matrix_basis@Vector((.21,-.19,.38))); kam((x+1.95,-.72,.55),(x+.05,.02,.50),45,None,4.5)
    return a
def u_smycz():
    osiedle(); z=pies((0,0,.012),0); o=smycz(); v=.55
    def a(t,u): x=-.6+v*t; z.r.location.x=x; z.chod(t,v/SK,.13,0,uszy=.15*math.sin(t*11),powieki=(.45,.45),brwi=(.3,0),usmiech=1.2,buzia=.9,ogon=(1.0,1),glowa=(.10*math.sin(t*7),-.14,0),oczy_do=KAM.location if KAM else None); bpy.context.view_layer.update(); ustaw_smycz(o,None,z,(x-.62,.55,.95)); kam((x+1.20,-.30,.42),(x+.12,0,.40),38,None,3)
    return a
def ruch_zaslon():
    return
def u_zaslony():
    noc_=niebo('#2a2f5e','#ff9a5a',.7); salon(zasl=0,swiatlo=1); [D.objects.remove(o) for o in list(D.objects) if o.name.startswith('z') and o.type=='MESH' and abs(o.data.vertices[0].co.x+2.02)<.06 and len(o.data.vertices)==180]
    zz=[zaslona(-1.45,-1.0),zaslona(1.45,1.0)]; B0=[np.array([v.co[:] for v in q.data.vertices]) for q in zz]; l=Ludzik((-1.62,0,0),math.pi,1,**WLA); z=pies((-.45,.40,.02),math.pi-.5); light('AREA',(-3.2,0,1.8),(0,0,.4),'#ff9a5a',110,1.6)
    def a(t,u):
        k=e3((t-.10)/.75); w=lerp(.45,1.44,k)
        for q,(o,b) in enumerate(zip(zz,B0)): zn=1-2*q; c=b.copy(); c[:,1]=-1.45*zn+(b[:,1]+1.45*zn)*w/.45; o.data.vertices.foreach_set('co',c.astype(np.float32).ravel()); o.data.update()
        d=lerp(1.0,.16,k); l.poza(L=(.24,-0+min(.30,d*.36),.62),R=(.24,-min(.30,d*.36),.62),usmiech=.6,glowa=(0,-.05,0),biodra=(.02,0,.30)); z.poza(t=t,uszy=.1,ogon=(.7,1),glowa=(.12,-.20,-.25),powieki=(.2,.2)); kam((1.55-.2*u,.10,.80),(-1.6,.06,.78),46,2.6,5)
    return a
def telewizor(x=1.9,y=0):
    """telewizor stoi przed kamerą bokiem; ekran w stronę -X"""
    box((x,y,.22),(.36,1.3,.40),mat('#5b3a22',.5,bump=.3,bscale=14),.02); box((x,y,.80),(.05,1.15,.68),mat('#14161a',.3,coat=.5),.015); m,e=emit('#8fc4ff',3.5); o=box((x-.03,y,.80),(.012,1.08,.61),m,0); return o,e
def u_tv():
    niebo('#0a0f22','#1c2748',.3); salon(zasl=1,swiatlo=.55,miasto_=0); z=pies((-.30,-.05,.02),.35); l_=light('AREA',(1.6,-.9,.8),(-.3,0,.35),'#9fd0ff',50,.9); m,e=emit('#8fd0ff',3); ram=box((-1.93,0,1.45),(.05,1.30,.80),mat('#101216',.25,coat=.7),.015); box((-1.895,0,1.45),(.012,1.22,.72),mat('#7fc6f2',.4,emit=1.5),0)
    # na ekranie: łąka i motyl
    n0=nazwy(); box((0,0,-.22),(.006,1.22,.28),mat('#7cc05a',.6,emit=1.2),0); [ball((0,yy,-.08),.16,mat('#5fa848',.6,emit=1.0),sc=(.02,1.4,.6)) for yy in(-.40,.32)]; ball((0,.36,.20),.09,mat('#fff0a8',.5,emit=3),sc=(.04,1,1)); g=pusty(None,(0,0,0)); grupa(n0,g); g.location=(-1.886,0,1.45); mo=pusty(None); sk=[ball((0,b*.062,.01),.075,mat('#ff8a3a',.5,emit=2),sc=(.05,1,1.2),par=mo) for b in(1,-1)]; ball((.006,0,0),.016,mat('#3a2010',.5),sc=(.4,1,5),par=mo)
    def a(t,u): mo.location=(-1.87,.30*math.sin(t*2.4-.6),1.45+.10*math.sin(t*5)); [setattr(q,'scale',(.05,.72+.28*abs(math.sin(t*16)),1.2)) for q in sk]; l_.data.energy=40+14*math.sin(t*9)+8*math.sin(t*23); z.poza(t=t,biodra=(-.04,0,.21),lapy=LEZY,uszy2=(.15,.3+.2*math.sin(t*6)),powieki=(.28,.28),brwi=(.2,0),usmiech=.9,ogon=(.35,.8),glowa=(.10,-.06,-.30),patrz=(-.1,.08)); kam((1.50-.14*u,-.42,.62),(-.62,-.02,.70),50,1.85,5)
    return a
def razem(naz,okn=130):
    noc(); salon(zasl=1,swiatlo=.62,miasto_=0); la=[lampa_huku((-1.75,0,1.5),(.5,0,.3),okn*.30,1.2)]; l=Ludzik((-.42,.28,.02),0,1,**WLA); z=pies((-.30,-.26,.02),.30); light('AREA',(1.5,-1.4,1.2),(-.3,0,.4),'#ffc890',26,.8)
    wk=[lampa_huku((-2.9,0,1.5),(-1.9,0,1.3),900,1.6)]; box((-.80,.25,.16),(.40,.9,.30),mat('#2f7d86',.92,bump=.5,bscale=60,sheen=.5),.12); return la+wk,l,z
SIAD=dict(biodra=(0,0,.115),stopaL=(.40,.11,0),stopaP=(.36,-.09,0),kolL=(.2,.25,1),kolP=(.2,-.2,1),pochyl=(-.03,-.06,0))
def zeg_sciana():
    n0=nazwy(); cyl((0,0,0),.24,.05,mat('#8a4a2c',.35,coat=.6),rot=(0,math.pi/2,0)); cyl((.02,0,0),.21,.04,mat('#fbf5e6',.5,emit=.15),rot=(0,math.pi/2,0)); [box((.045,.17*math.sin(q*math.pi/6),.17*math.cos(q*math.pi/6)),(.006,.012,.03),mat('#2a2422',.5),0,rot=(-q*math.pi/6,0,0)) for q in range(12)]; box((.048,0,.05),(.006,.018,.11),mat('#1b1d24',.4),0); box((.054,0,.07),(.006,.012,.15),mat('#d8342b',.4),0); e=pusty(None,(-1.86,0,0)); grupa(n0,e); return e
def u_obok():
    la,l,z=razem('obok'); c=zeg_sciana(); c.location=(-1.90,.02,1.62); c.scale=(1.35,)*3
    def a(t,u): swiec('obok',t,la,.35); v,_=blysk('obok',t,.15); l.poza(**SIAD,R=(.20,-.42,.42),L=(.24,.16,.18),lokP=(-.2,-1,.2),glowa=(.12,.20,-.55),patrz=(-.2,-.15),powieki=(.35,.35),usmiech=.9,brwi=(.6,-.7)); z.poza(t=t,biodra=(-.04,0,.21),lapy=LEZY,uszy=lerp(0,-.45,min(1,v)),powieki=(.12,.12),brwi=(.7,.7),usmiech=.1,ogon=(-.2,0),glowa=(-.10,-.16,.42),drz=.5,oczy_do=l.gl.matrix_world.translation+Vector((.15,0,.15))); kam((1.75-.18*u,-.30,.72),(-.55,-.02,.68),48,2.1,5)
    return a
def u_przytul():
    la,l,z=razem('przytul')
    def a(t,u): swiec('przytul',t,la,.35); k=e3((t-.10)/.45); z.r.location=(lerp(-.30,-.22,k),lerp(-.30,-.12,k),.02); z.r.rotation_euler=(0,0,lerp(.3,.55,k)); l.poza(**{**SIAD,'pochyl':(.22*k,.10,-.35*k)},R=lv((.20,-.42,.42),(.26,-.44,.36),k),L=lv((.24,.16,.18),(.36,-.20,.30),k),lokP=(-.2,-1,.2),glowa=(.28*k,.22,-.40),powieki=(lerp(.35,.55,k),)*2,usmiech=1.1,brwi=(.6,-.7)); z.poza(t=t,biodra=(-.04,0,.23),lapy=LEZY,uszy=-.25,powieki=(lerp(.12,.55,k),)*2,brwi=(.6,.5),usmiech=.6,ogon=(.2,.5),glowa=(-.22*k,-.12,.30*k),drz=.2,patrz=(.1,.1)); kam((1.30-.12*u,-.52,.62),(-.28,-.05,.40),42,None,4)
    return a
def u_strach():
    la,l,z=razem('strach'); 
    def a(t,u): swiec('strach',t,la,.35); q=.05*math.sin(t*5.5); z.r.location=(-.16,-.14,.02); z.r.rotation_euler=(0,0,.10); l.poza(**{**SIAD,'pochyl':(.18,.10,-.30)},R=(.36+q,-.36,.50),L=(.36,.16,.17),lokP=(-.2,-1,.4),obrP=(0,.5,0),glowa=(.15,.25,-.40),powieki=(.36,.36),patrz=(0,-.25),usmiech=.9,brwi=(.6,-.7)); z.poza(t=t,biodra=(-.04,0,.21),lapy=LEZY,uszy=-.15,powieki=(tw(t,(0,.45),(1.2,.75)),)*2,brwi=(.3,.3),usmiech=.9,ogon=(.3,.9),glowa=(.05*math.sin(t*2),-.02,-.05),patrz=(0,.05)); kam((1.05-.08*u,-.40,.56),(.06,-.14,.36),40,None,3.2)
    return a
def u_sen(naz='sen'):
    la,l,z=razem(naz); T0=UJ['sen'][0]/FPS; o0=UJ[naz][0]/FPS-T0; Tc=at(16,6)-T0; 
    def a(t,u):
        g=t+o0; swiec(naz,t,la,.35); q=.04*math.sin(g*4); br=.006*math.sin(g*2.4); z.r.location=(-.14,-.16,.02); z.r.rotation_euler=(0,0,.05); l.poza(**{**SIAD,'pochyl':(.18,.10,-.30)},R=(.30+q,-.40,.47),L=(.40,.10,.17),lokP=(-.2,-1,.4),obrP=(0,.5,0),glowa=(.18,.25,-.42),powieki=(.38,.38),patrz=(0,-.25),usmiech=1.0,brwi=(.6,-.7))
        ot=tw(g,(0,.95),(Tc-.45,.98),(Tc-.15,.18),(Tc+1.15,.22),(Tc+1.75,1.0)); z.poza(t=t,biodra=(-.04,0,.20+br),lapy=LEZY,uszy2=(-.05,.0+.35*max(0,1-abs(g-1.0)*5)),powieki=(ot,ot),brwi=(tw(g,(Tc-.45,.0),(Tc-.1,.7),(Tc+1.6,.1)),.35),usmiech=1.0,ogon=(.3,1.0 if g>Tc-.2 else .15),glowa=(.10,.24-.10*(1-ot),-.02),patrz=(0,.12))
        G_=UJ['koniec'][1]/FPS-T0; w=e3(g/G_); kam((lerp(1.16,.86,w),-.34,lerp(.56,.46,w)),(.10,-.15,lerp(.42,.40,w)),44,None,3.2)
    return a
def u_koniec(): return u_sen('koniec')
# ---------- render ----------
PRZES=dict(pyk=.05,to=.07,slyszy=.05,nikt=.06,atak=.03,ucieka=.09,wanna=.08,niema=.08,kanapa=.09,balkon=.05,polnoc=.0,boisie=.10,wychodzi=.08,huk=.05,pociebie=.06,widzi=.05,zegar=.03,spacer=.07,smycz=.10,zaslony=.05,tv=.06,obok=.07,przytul=.09,strach=.10,sen=.11,koniec=.11)
def licz(nazwa,klatki,wyj,pct,spp):
    global s,KAM
    import time; t0=time.time(); _m.clear(); KAM=None; s=reset(1080,1920,pct,spp); s.cycles.adaptive_threshold=.03; s.render.use_persistent_data=True; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.cycles.max_bounces=4; s.cycles.use_auto_tile=False
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.35
    a0,b0=UJ[nazwa]; an=globals()['u_'+nazwa](); an(0,0); KAM.data.shift_y=-PRZES.get(nazwa,0); print(nazwa,'budowa',round(time.time()-t0,1),'s',flush=True)
    for f in klatki:
        t1=time.time(); t=(f-a0)/FPS; an(t,(f-a0)/max(1,b0-a0-1)); s.render.filepath=wyj%f if '%' in wyj else wyj; bpy.ops.render.render(write_still=True); print(nazwa,f,round(time.time()-t1,1),'s',flush=True)
if __name__=='__main__':
    naz,wyj=sys.argv[1:3]; pct=int(sys.argv[3]) if len(sys.argv)>3 else 60; spp=int(sys.argv[4]) if len(sys.argv)>4 else 32; q=sys.argv[5] if len(sys.argv)>5 else ''
    a0,b0=UJ[naz]; kl=list(range(a0,b0))
    if q.startswith('u='): kl=[min(b0-1,a0+round(float(x)*(b0-a0-1))) for x in q[2:].split(',')]
    elif q.startswith('f='): kl=[int(x) for x in q[2:].split(',')]
    licz(naz,kl,wyj,pct,spp)
