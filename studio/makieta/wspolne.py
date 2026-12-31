"""Wspólne części filmów-makiet: czas słów, ujęcia, kamera, niebo, pola, miasto, salon, ruch ludzika, render.
W film.py projektu:  PROJ='nazwa'; exec(open(BAZA+'/wspolne.py').read()); KOL=[(ujęcie,start_s),...]; PRZES={}; def u_nazwa(): ... return a(t,u);  uruchom()
Użycie: python film.py <ujęcie|info> <plik_wyj_%05d.jpg> [pct] [spp] [u=0,.5,1 | f=1,2,3]"""
import json,os,sys,math
P=os.path.join(BAZA,'../projects',PROJ); ROB='/tmp/swiat3d/'+PROJ
for q in('slimak','ludzik','modele','pies'): exec(open(f'{BAZA}/{q}.py').read())
FPS=30
W_=json.load(open(ROB+'/words.json')); L_=[l.split() for l in open(P+'/script.txt') if l.strip()]; ST=np.cumsum([0]+[len(l) for l in L_])
at=lambda l,w=0: W_['words'][int(ST[l])+w]['t']
KON=W_['speech_end']+W_['tail']
def ujecia(KOL):
    global UJ,NKL
    KL=[(n,round(max(0,t)*FPS)) for n,t in KOL]+[('',round(KON*FPS))]; NKL=KL[-1][1]
    UJ={KL[i][0]:(KL[i][1],KL[i+1][1]) for i in range(len(KL)-1)}; assert all(b>a for a,b in UJ.values()),UJ
def chw(naz,l,w=0): return at(l,w)-UJ[naz][0]/FPS   # chwila słowa w czasie ujęcia
e3=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def lerp(a,b,k): return a+(b-a)*k
def lv(a,b,k): return tuple(lerp(x,y,k) for x,y in zip(a,b))
def tw(t,*kk):
    """klucze (czas,wartość); wartości liczbowe albo krotki"""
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
def niebo(gora,dol,st,chmury=0,ziarno=0,kchm='#ffffff'):
    w=D.worlds.new('w'); s.world=w; w.use_nodes=True; nt=w.node_tree; b=next(n for n in nt.nodes if n.type=='BACKGROUND'); L=nt.links.new
    g=_wezel(nt,'ShaderNodeTexCoord'); se=_wezel(nt,'ShaderNodeSeparateXYZ'); L(g.outputs['Generated'],se.inputs[0]); r=rampa(nt,se.outputs[2],[(0,dol),(.10,dol),(.55,gora),(1,gora)]); o=r
    if chmury:
        mp=_wezel(nt,'ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.6,1.6,5); mp.inputs['Location'].default_value=(ziarno,0,0); L(g.outputs['Generated'],mp.inputs[0]); n=_wezel(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2.2; n.inputs['Detail'].default_value=7; L(mp.outputs[0],n.inputs['Vector'])
        k=rampa(nt,n.outputs[0],[(.62-.2*chmury,'#000000'),(.80-.2*chmury,'#ffffff')]); mx=_wezel(nt,'ShaderNodeMix',data_type='RGBA'); L(k,mx.inputs[0]); c=[i for i in mx.inputs if i.type=='RGBA']; L(r,c[0]); c[1].default_value=lin(kchm); o=[q for q in mx.outputs if q.type=='RGBA'][0]
    L(o,b.inputs[0]); b.inputs[1].default_value=st; return b
def slonce(az,el,c,e,mieko=.03):
    o=light('SUN',(0,0,5),None,c,e,mieko); obr(o,az,el); return o
def obr(o,az,el):
    d=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
def kuleczki(N,x,y,z0,r,kol,m=None,seed=1):
    rg=np.random.default_rng(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); V,F=dane(bpy.context.object)
    P_=np.stack([rg.uniform(*x,N),rg.uniform(*y,N),rg.uniform(*z0,N)],1); return rozsiej(V,F,P_,np.repeat(rg.uniform(*r,(N,1)),3,1),np.zeros(N),kolory(kol,N,.05),m or matkol(.6,0,10))
def teren_pole(zima=0,jesien=0):
    n=160; X=np.linspace(-9,9,n); Y=np.linspace(-3,15,n); XX,YY=np.meshgrid(X,Y); Z=(.10*np.sin(XX*.9+YY*.5)+.08*np.sin(XX*1.7-YY*.8))*np.clip((np.abs(YY)-.8)/2,0,1)+.05*np.clip(YY-3,0,9)-.02
    V=np.stack([XX,YY,Z],-1).reshape(-1,3); F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(n-1) for i in range(n-1)]; pal=['#eef3fa']*4 if zima else (['#b98a35','#c9a04a','#8f7a35','#a56b2c'] if jesien else ['#5f9440','#7fa845','#d9b84a','#4c8038'])
    kk=np.array([lin(h)[:3]+[1] for h in pal],np.float32); idx=((np.floor(XX/1.9+YY*.12)+2*np.floor(YY/2.3))%4).astype(int); C=kk[idx].reshape(-1,4)
    me=D.meshes.new('t'); me.from_pydata(V.tolist(),[],F); a=me.attributes.new('kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',C.ravel()); o=D.objects.new('t',me); bpy.context.collection.objects.link(o); fin(o,matkol(.85,.6,22,var=.3),True); return lambda x,y:float((.10*math.sin(x*.9+y*.5)+.08*math.sin(x*1.7-y*.8))*min(1,max(0,(abs(y)-.8)/2))+.05*max(0,y-3)-.02)
def szosa(zima=0): # wzdłuż X, y -.75...75
    box((0,0,-.005),(18,1.5,.05),mat('#565a60' if not zima else '#c9d3df',.75,bump=.5,bscale=60,var=.18),0)
    if not zima:
        for i in range(-9,10): box((i*.95,0,.0215),(.5,.06,.004),mat('#f2efe6',.6,var=.1),0)
    for y in(-.82,.82): box((0,y,-.002),(18,.16,.06),mat('#8f7d5f' if not zima else '#e8eef6',.9,bump=.8,bscale=30,var=.3),0)
def pole(zima=0,jesien=0,ile=70,seed=2,gest=9000):
    zf=teren_pole(zima,jesien); szosa(zima); rg=np.random.default_rng(seed); pts=[]
    while len(pts)<ile:
        x,y=rg.uniform(-8,8),rg.uniform(1.6,13)
        if all((x-a)**2+(y-b)**2>.55 for a,b,_ in pts): pts.append((x,y,zf(x,y)-.02))
    q=len(pts)//2; drzewa(pts[:q],rg.uniform(.9,1.7,q),snieg=bool(zima)); drzewa(pts[q:],rg.uniform(.9,1.6,len(pts)-q),kol=('#e9eff6','#dfe8f2') if zima else (('#d9822b','#c65a22','#e0a93a') if jesien else ('#5c9a3c','#79ad48','#4a8a3a')),iglaste=False)
    if not zima:
        for zn in(1,-1): G=np.stack([rg.uniform(-3.2,3.2,gest//2),zn*rg.uniform(.86,2.2,gest//2),np.zeros(gest//2)],1); G[:,2]=[zf(a,b)-.01 for a,b in G[:,:2]]; trawa3(G,.13,kol=('#b98a35','#a3752c','#8a7a38') if jesien else ('#4f7f35','#6a9440','#3e6b2e','#8aa54c'))
    return zf
def spacer(l,t,szyb=1.0,krok=.16,x0=0,bieg=0,**k):
    f=t*szyb/(krok*2.2)*math.pi; sx=math.sin(f); cx=math.cos(f); st=lambda s,c:(krok*s,0,max(0,c)*(.07+.08*bieg)); a,b=st(sx,cx),st(-sx,-cx)
    l.r.location.x=x0+szyb*t
    d=dict(stopaL=(a[0],.065,a[2]),stopaP=(b[0],-.065,b[2]),butL=.35*max(0,-sx)*(cx>0),butP=.35*max(0,sx)*(cx<0),biodra=(0,0,.295+.018*abs(cx)+.03*bieg*abs(cx)),pochyl=(.04*sx,.08+.16*bieg,.10*sx)); d.update(k); l.poza(**d); return sx
def emit(kol,sila):
    m=D.materials.new('em'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); e=_wezel(nt,'ShaderNodeEmission'); o=_wezel(nt,'ShaderNodeOutputMaterial'); e.inputs[0].default_value=lin(kol); e.inputs[1].default_value=sila; nt.links.new(e.outputs[0],o.inputs[0]); return m,e
def lampa_huku(loc,to,e,size=1.2,spread=None): o=light('AREA',loc,to,'#ffffff',0,size,None,spread); o['e']=e; o.visible_camera=False; o.visible_glossy=False; return o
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
def podloga(x0=-2.2,x1=3.2,y0=-3,y1=3,kol=('#9c6a3c','#8d5e34','#a87545','#94643a')):
    n=int((y1-y0)/.4)
    for i in range(n): box(((x0+x1)/2,y0+.2+i*.4,-.03),(x1-x0,.388,.06),mat(kol[i%len(kol)],.42,bump=.25,bscale=9,var=.2,coat=.25),.006)
def czapka(l):
    lathe([(.205,.10),(.215,.12),(.20,.20),(.14,.30),(.05,.36),(0,.37)],mat('#c8452f',.95,bump=.9,bscale=60,sheen=.6),(-.012,0,.13),par=l.gl); lathe([(.20,.08),(.232,.10),(.232,.16),(.20,.18)],mat('#f1e8d8',.95,bump=.9,bscale=60,sheen=.6),(-.012,0,.13),par=l.gl); ball((-.012,0,.53),.06,mat('#f1e8d8',.95,bump=1,bscale=40,sheen=.8),par=l.gl)
def plytki(c,w,h,os_,kol,k=.24):
    """ściana z kafelków: os_='x' ściana prostopadła do X, 'y' do Y, 'z' podłoga"""
    V,F=dane(box((0,0,0),(1,1,1),None,.05)); P_=[]; 
    for i in range(int(w/k)):
        for j in range(int(h/k)): a=-w/2+k*(i+.5); b=k*(j+.5); P_.append((c[0],c[1]+a,c[2]+b) if os_=='x' else (c[0]+a,c[1],c[2]+b) if os_=='y' else (c[0]+a,c[1]-h/2+b,c[2]))
    N_=len(P_); q=k*.965; sc=dict(x=(.03,q,q),y=(q,.03,q),z=(q,q,.03))[os_]; rozsiej(V,F,P_,np.repeat([sc],N_,0),np.zeros(N_),kolory(kol,N_,.05),matkol(.16,0,10,coat=.8,var=.05))
def licz(nazwa,klatki,wyj,pct,spp):
    global s,KAM
    import time; t0=time.time(); _m.clear(); KAM=None; s=reset(1080,1920,pct,spp); s.cycles.adaptive_threshold=.03; s.render.use_persistent_data=True; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.cycles.max_bounces=4; s.cycles.use_auto_tile=False
    s.view_settings.look=GL.get('LOOK','AgX - Medium High Contrast'); s.view_settings.exposure=GL.get('EKSP',.35)
    a0,b0=UJ[nazwa]; an=GL['u_'+nazwa](); an(0,0); KAM.data.shift_y=-PRZES.get(nazwa,.05); print(nazwa,'budowa',round(time.time()-t0,1),'s',flush=True)
    for f in klatki:
        t1=time.time(); t=(f-a0)/FPS; an(t,(f-a0)/max(1,b0-a0-1)); s.render.filepath=wyj%f if '%' in wyj else wyj; bpy.ops.render.render(write_still=True); print(nazwa,f,round(time.time()-t1,1),'s',flush=True)
GL=globals()
def uruchom():
    ujecia(KOL)
    if sys.argv[1]=='info':
        json.dump({'fps':FPS,'N':NKL,'uj':UJ},open(ROB+'/uj.json','w')); json.dump({'shots':{'fps':FPS,'width':1080,'height':1920,'shots':[{'id':n,'frames':b-a} for n,(a,b) in UJ.items()]}},open(P+'/final.json','w'),indent=1); print({k:round((b-a)/FPS,2) for k,(a,b) in UJ.items()},NKL,round(NKL/FPS,1),'s'); return
    pct=int(sys.argv[3]) if len(sys.argv)>3 else 60; spp=int(sys.argv[4]) if len(sys.argv)>4 else 32; q=sys.argv[5] if len(sys.argv)>5 else ''; a0,b0=UJ[sys.argv[1]]; kl=list(range(a0,b0))
    if q.startswith('u='): kl=[min(b0-1,a0+round(float(x)*(b0-a0-1))) for x in q[2:].split(',')]
    elif q.startswith('f='): kl=[int(x) for x in q[2:].split(',')]
    licz(sys.argv[1],kl,sys.argv[2],pct,spp)
