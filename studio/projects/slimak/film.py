"""Film „slimak”: ujęcia 3D. Użycie: python film.py <ujęcie|wszystko> <plik_wyj_%05d> [pct] [spp] [klatki a:b:krok | co=N | lista 1,2,3]
Czas ujęć bierze się z words.json po pauzach (/tmp/swiat3d/slimak/words.json)."""
import sys,os,json,math
P=os.path.dirname(os.path.abspath(__file__)); BAZA=os.path.join(P,'../../makieta')
for q in('slimak','ludzik','modele'): exec(open(f'{BAZA}/{q}.py').read())
FPS=30
W_=json.load(open('/tmp/swiat3d/slimak/words.json')); L_=[l.split() for l in open(P+'/script.txt') if l.strip()]; ST=np.cumsum([0]+[len(l) for l in L_])
at=lambda l,w=0: W_['words'][int(ST[l])+w]['t']
KON=W_['speech_end']+W_['tail']
KOL=[('kasa',0),('idzie',at(0,3)-.05),('dotyk',at(1)-.12),('mlotek',at(2)-.1),('mina',at(2,3)-.12),('sloik',at(3)-.12),('uciekasz',at(3,8)-.25),('mapa',at(4)-.1),('droga',at(5)-.1),('krupowki',at(6)-.1),('krakow',at(7)-.12),('basen',at(8)-.12),('warszawa',at(9)-.1),('nieje',at(10)-.1),('niespi',at(10,6)-.15),('zima',at(10,8)-.12),('gdansk',at(11)-.12),('drzwi',at(12)-.15),('plan',at(13)-.15),('pakuje',at(14)-.1),('pociag',at(14,2)-.1),('oscypek',at(14,6)-.1),('powrot',at(15)-.05),('bilety',at(16)-.1),('genialne',at(17)-.1),('otwiera',at(18)-.1),('slad',at(18,2)-.05),('trasa',at(19)-.2),('koniec',at(20)-.25)]
KL=[(n,round(t*FPS)) for n,t in KOL]+[('',round(KON*FPS))]
UJ={KL[i][0]:(KL[i][1],KL[i+1][1]) for i in range(len(KL)-1)}
if __name__=='__main__' and sys.argv[1]=='info':
    json.dump({'fps':FPS,'N':KL[-1][1],'uj':UJ},open('/tmp/swiat3d/slimak/uj.json','w')); print({k:round((b-a)/FPS,2) for k,(a,b) in UJ.items()},KL[-1][1]); sys.exit()
e3=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
def lerp(a,b,k): return a+(b-a)*k
def lv(a,b,k): return tuple(lerp(x,y,k) for x,y in zip(a,b))
def tw(t,*kk):
    """klucze (czas,wartość); wartości liczbowe albo krotki"""
    if t<=kk[0][0]: return kk[0][1]
    for (a,x),(b,y) in zip(kk,kk[1:]):
        if t<=b: k=e3((t-a)/(b-a)); return lv(x,y,k) if isinstance(x,tuple) else lerp(x,y,k)
    return kk[-1][1]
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
KAM=None
def kam(loc,to,fov,fok=None,f=2.8,roll=0,drg=0,t=0):
    global KAM
    if KAM is None: KAM=cam((0,0,0),(1,0,0),fov); KAM.data.dof.use_dof=True
    loc=Vector(loc);to=Vector(to)
    if drg: loc+=Vector((math.sin(t*61),math.sin(t*73+1),math.sin(t*67+2)))*drg
    q=(to-loc).to_track_quat('-Z','Y'); KAM.location=loc; KAM.rotation_euler=(q@Matrix.Rotation(roll,3,'Z').to_quaternion()).to_euler(); KAM.data.angle=math.radians(fov); KAM.data.dof.focus_distance=fok or (to-loc).length; KAM.data.dof.aperture_fstop=f
def kuleczki(N,x,y,z0,r,kol,m=None,seed=1):
    rg=np.random.default_rng(seed); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); V,F=dane(bpy.context.object)
    P_=np.stack([rg.uniform(*x,N),rg.uniform(*y,N),rg.uniform(*z0,N)],1); return rozsiej(V,F,P_,np.repeat(rg.uniform(*r,(N,1)),3,1),np.zeros(N),kolory(kol,N,.05),m or matkol(.6,0,10))
# ---------- miejsca ----------
def pokoj(noc=0,sciana='#2f6f73'):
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
def gory(y=9,sk=1,snieg=1,kol=('#5d6b78','#77858f')):
    """ściana Tatr z Giewontem (śpiący rycerz) w oddali, w stronę +Y"""
    n=220; X=np.linspace(-9,9,n); m=70; rg=np.random.default_rng(3); prof=1.6+.35*np.sin(X*.8+1)+.18*np.sin(X*2.3)+.10*np.sin(X*5.1+2)+.05*np.sin(X*11)
    g=lambda c,w,h:h*np.exp(-((X-c)/w)**2); prof+=g(.1,.42,1.25)+g(-.75,.30,.75)+g(-1.35,.28,.55)+g(.75,.22,.42)+g(3.4,.7,.9)+g(-4.2,.8,.9)
    V=[];K=[]
    for j in range(m):
        k=j/(m-1)
        for i in range(n):
            sz=.16*k*(1-k)*4*(math.sin(X[i]*7+j*.5)+math.sin(X[i]*13-j*.8)*.6+rg.normal()*.25); z=prof[i]*k*1.0+sz*.5; V.append((X[i]*sk,(y-3.0*(1-k)*.9+sz)*1,z*sk)); q=lin(kol[(i+j)%2])[:3]; sn=snieg*np.clip((k-.38+.25*math.sin(X[i]*9+j*.6)*.5)*4,0,1); K.append([lerp(a,b,sn) for a,b in zip(q,lin('#f4f8ff')[:3])]+[1])
    F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(m-1) for i in range(n-1)]; me=D.meshes.new('g'); me.from_pydata(V,[],F); a=me.attributes.new('kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.array(K,np.float32).ravel()); o=D.objects.new('g',me); bpy.context.collection.objects.link(o); fin(o,matkol(.8,.8,3,var=.25),False)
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
def xy(lat,lon): return ((lon-19.2)*1.112*math.cos(math.radians(52)),(lat-52)*1.112)
ZAK,KRK,WAW,GDA=xy(49.299,19.949),xy(50.062,19.937),xy(52.230,21.012),xy(54.352,18.647)
def makieta(kr=2,noc=0,drzew=2600):
    d=np.load(P+'/teren.npz'); H=d['H'][::kr,::kr].astype(float); M=d['mask'][::kr,::kr]/255; R=d['riv'][::kr,::kr]/255; n=H.shape[0]; X=np.linspace(-3.7,3.7,n); Y=np.linspace(-3.55,3.45,n); XX,YY=np.meshgrid(X,Y)
    h=np.clip(H,0,None)/1000; jj=np.ones(9)/9; B_=np.apply_along_axis(lambda v:np.convolve(v,jj,'same'),0,np.apply_along_axis(lambda v:np.convolve(v,jj,'same'),1,M)); Z=.10+.24*h**.85*np.clip((B_-.5)*2.2,0,1)**.7; Z=Z-.022*np.clip(R*1.6,0,1); Z=np.where(M>.5,Z,-.02)
    rg=np.random.default_rng(1); lk=rg.uniform(-3.7,3.7,(1500,2)); c=lambda k:np.array(lin(k)[:3])
    from mathutils.kdtree import KDTree
    kd=KDTree(1500); [kd.insert((a,b,0),i) for i,(a,b) in enumerate(lk)]; kd.balance(); pal=np.array([c(k) for k in('#6fa043','#8dB24a','#c9b84e','#5d9040','#a9bf55','#dcc25a','#77a848')]); wy=rg.integers(0,7,1500); idx=np.array([wy[kd.find((a,b,0))[1]] for a,b in zip(XX.ravel(),YY.ravel())]).reshape(XX.shape); C=pal[idx]
    las=(np.sin(XX*3.1+1)*np.sin(YY*2.7)+.6*np.sin(XX*7.3+YY*5.1)+.4*np.sin(YY*11-XX*6))+1.4*np.clip(h-.3,0,1); C=np.where((las>.62)[...,None],c('#2f6034'),C)
    k=np.clip((h-1.05)/.35,0,1)[...,None]; C=C*(1-k)+c('#7b746c')*k; k=np.clip((h-1.45)/.3,0,1)[...,None]; C=C*(1-k)+c('#f5f8ff')*k
    k=np.clip(R*2.2-.3,0,1)[...,None]*(h<1)[...,None]; C=C*(1-k)+c('#2f86c9')*k; C=np.where((M>.5)[...,None],C,c('#7a5a3c'))
    V=np.stack([XX,YY,Z],-1).reshape(-1,3); keep=M>.02; F=[]
    ii=np.arange(n*n).reshape(n,n); q=keep[:-1,:-1]|keep[1:,:-1]|keep[:-1,1:]|keep[1:,1:]; F=np.stack([ii[:-1,:-1][q],ii[:-1,1:][q],ii[1:,1:][q],ii[1:,:-1][q]],1)
    me=D.meshes.new('pl'); me.from_pydata(V.tolist(),[],F.tolist()); a=me.attributes.new('kol','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.concatenate([C.reshape(-1,3),np.ones((n*n,1))],1).astype(np.float32).ravel()); o=D.objects.new('pl',me); bpy.context.collection.objects.link(o); fin(o,matkol(.75,.35,40,var=.2),True)
    zf=lambda x,y:float(Z[min(n-1,max(0,round((y+3.55)/7*(n-1)))),min(n-1,max(0,round((x+3.7)/7.4*(n-1))))])
    pts=[];r2=random.Random(2)
    while len(pts)<drzew:
        x,y=r2.uniform(-3.5,3.5),r2.uniform(-3.4,3.3); i=round((y+3.55)/7*(n-1)); j=round((x+3.7)/7.4*(n-1))
        if M[i,j]>.95 and las[i,j]>.62 and h[i,j]<1.5 and R[i,j]<.1 and min(math.hypot(x-a,y-b) for a,b in(ZAK,KRK,WAW,GDA))>.17: pts.append((x,y,Z[i,j]-.005))
    tx,ty=trasa(np.linspace(.02,.99,900)); od=lambda x,y:float(np.hypot(tx-x,ty-y).min()); pts=[p if od(p[0],p[1])>.095 else (p[0],p[1],-5) for p in pts]  # śluz nie ginie w drzewach
    q=int(len(pts)*.65); drzewa(pts[:q],RG.uniform(.07,.12,q)); drzewa(pts[q:],RG.uniform(.07,.11,len(pts)-q),kol=('#5c9a3c','#79ad48','#4a8a3a'),iglaste=False)
    # domki: białe ściany, czerwone dachy, przy miastach
    mi=[ZAK,KRK,WAW,GDA]+[xy(*q) for q in((51.11,17.03),(52.41,16.93),(51.76,19.46),(53.43,14.55),(53.12,18.01),(50.26,19.02),(51.25,22.57),(53.13,23.16),(50.04,22.0),(53.78,20.48),(50.87,20.63),(54.18,16.18),(51.94,15.5))]
    Vd=[(-.5,-.4,0),(.5,-.4,0),(.5,.4,0),(-.5,.4,0),(-.5,-.4,.5),(.5,-.4,.5),(.5,.4,.5),(-.5,.4,.5)]; Fd=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]; Vr=[(-.58,-.5,.48),(.58,-.5,.48),(.58,.5,.48),(-.58,.5,.48),(-.58,0,.95),(.58,0,.95)]; Fr=[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]
    PP=[]
    for q,(a,b) in enumerate(mi):
        for _ in range(38 if q<4 else 20):
            an=r2.uniform(0,6.28); rr=r2.uniform(.09,.27) if q<4 else r2.uniform(0,.17); x,y=a+rr*math.cos(an),b+rr*math.sin(an); i=round((y+3.55)/7*(n-1)); j=round((x+3.7)/7.4*(n-1))
            if 0<=i<n and 0<=j<n and M[i,j]>.95 and h[i,j]<1.2: PP.append((x,y,Z[i,j]-.004))
    PP=[p if od(p[0],p[1])>.065 else (p[0],p[1],-5) for p in PP]; N=len(PP); sc=np.repeat(RG.uniform(.035,.055,(N,1)),3,1); rz=RG.uniform(0,3.1,N); rozsiej(Vd,Fd,PP,sc,rz,kolory(('#f3ead8','#e9cfa0','#e6b9a0','#d7ddd0'),N),matkol(.7,0,10),smooth=False); rozsiej(Vr,Fr,PP,sc,rz,kolory(('#a8432b','#8d3a28','#c0563a'),N),matkol(.7,0,10),smooth=False)
    mariacki((*KRK,zf(*KRK)),.085,noc); pkin((*WAW,zf(*WAW)),.085,noc); zuraw((GDA[0],GDA[1]+.02,zf(*GDA)),.10,math.pi,noc); q=chata(ZAK[0]+.26,ZAK[1]+.12,.10,.4,noc,1); q.location.z=zf(ZAK[0]+.26,ZAK[1]+.12)
    # morze z żywicy i blat
    m=D.materials.new('morze'); m.use_nodes=True; nt=m.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=lin('#1f7fb8'); b.inputs['Roughness'].default_value=.12; b.inputs['Coat Weight'].default_value=1; tc=_wezel(nt,'ShaderNodeTexCoord'); no=_wezel(nt,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=9; no.inputs['Detail'].default_value=5; nt.links.new(tc.outputs['Object'],no.inputs['Vector']); bu=_wezel(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.4; bu.inputs['Distance'].default_value=.05; nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
    o=box((.2,4.05,-.0),(9.5,4.2,.10),None,.03); o.data.materials.append(m)
    for i in range(14): box((0,-7+i*1.15,-.10),(26,1.13,.08),mat(['#4b2f1c','#553620','#432a19'][i%3],.4,bump=.3,bscale=5,var=.25,coat=.3),.01)
    for (x,y,r_) in((-1.9,2.9,.3),(1.4,3.2,.9)): # żaglówki
        e=pusty(None,(x,y,.05)); e.rotation_euler=(0,0,r_); e.scale=(.10,)*3; ball((0,0,.12),.5,mat('#f4efe4',.4),sc=(1.2,.4,.3),par=e); cyl((0,0,.8),.02,1.4,mat('#8a5a30',.6),par=e); me=D.meshes.new('z'); me.from_pydata([(.04,0,.3),(.75,0,.32),(.04,0,1.5),(-.05,0,.3),(-.5,0,.35),(-.05,0,1.3)],[],[(0,1,2),(3,5,4)]); q=D.objects.new('z',me); bpy.context.collection.objects.link(q); fin(q,mat('#ffffff',.7),False,e)
    return zf
TR=[ZAK,KRK,WAW,GDA]
def trasa(k,n=200):
    """punkt na trasie Zakopane-Kraków-Warszawa-Gdańsk, k 0..1 (wg długości), lekko falująca"""
    P_=np.array(TR); d=np.linalg.norm(np.diff(P_,axis=0),axis=1); c=np.concatenate([[0],np.cumsum(d)])/d.sum(); x,y=np.interp(k,c,P_[:,0]),np.interp(k,c,P_[:,1]); w=np.sin(np.pi*np.clip((k-np.array(c)[np.searchsorted(c,k,side='right').clip(1,3)-1])/np.diff(c)[np.searchsorted(c,k,side='right').clip(1,3)-1],0,1)); return x+.045*w*np.sin(k*46),y+.02*w*np.cos(k*39)
# ---------- ujęcia: każde zwraca anim(t,u) ----------
def lampy_makiety(): light('AREA',(4,-5,6),(0,0,0),'#ffe1b0',900,2.2); light('AREA',(-6,3,5),(0,1,0),'#8fc4ff',500,3); light('AREA',(2,7,4),(0,1,0),'#ffd6a0',300,2)
def u_kasa():
    pokoj(); swiatlo_pokoj(1.1); box((.25,0,.36),(1.5,2.2,.08),mat('#7a4a28',.35,bump=.25,bscale=8,var=.25,coat=.4),.02); [box((x,y,.16),(.08,.08,.34),mat('#5d3216',.5),.01) for x in(-.4,.9) for y in(-1,1)]
    w=Walizka((0,0,.40)); w.otworz(1); banknoty(w.r); z=Slimak((.02,0,.52),0,.46)
    def a(t,u): z.r.location=(.02+.05*t,0,.52); z.poza(faza=t*.7,powieki=(tw(t,(0,.42),(.9,.42),(1.0,1),(1.1,.42)),)*2,skret=0,kiw=.1*math.sin(t*2),oczy_do=KAM.location if KAM else None); kam((tw(u,(0,1.12),(1,1.55)),-.10-.16*u,tw(u,(0,.78),(1,1.02))),(0,0,.72-.05*u),44-2*u,1.0+.4*u,3.2)
    return a
def spacer(l,t,szyb=1.0,krok=.16,x0=0,bieg=0,**k):
    f=t*szyb/(krok*2.2)*math.pi; sx=math.sin(f); cx=math.cos(f); st=lambda s,c:(krok*s,0,max(0,c)*(.07+.08*bieg)); a,b=st(sx,cx),st(-sx,-cx)
    l.r.location.x=x0+szyb*t
    d=dict(stopaL=(a[0],.065,a[2]),stopaP=(b[0],-.065,b[2]),butL=.35*max(0,-sx)*(cx>0),butP=.35*max(0,sx)*(cx<0),biodra=(0,0,.295+.018*abs(cx)+.03*bieg*abs(cx)),pochyl=(.04*sx,.08+.16*bieg,.10*sx)); d.update(k); l.poza(**d); return sx
def u_idzie():
    niebo('#3f8fe0','#cfe8fb',.75,.6); slonce(-.6,.75,'#ffe6b8',4.2); pole(ile=60); l=Ludzik(); w=Walizka((0,0,0),0,.42); w.otworz(0); z=Slimak((0,0,.02),0,.66)
    def a(t,u):
        x=-1+.62*t; s_=spacer(l,t,.62,.13,-1,L=(.03,.21,.24),R=(.12*math.sin(t*9),-.20,.30),lokL=(-.3,1,0),glowa=(0,0,tw(t,(.7,0),(1.1,-.9),(2.2,-.9),(2.6,0))),patrz=(tw(t,(.7,0),(1.1,-.6),(2.2,-.6),(2.6,0)),tw(t,(.7,0),(1.1,-.2))),powieki=(tw(t,(.8,.3),(1.1,0)),)*2,brwi=(tw(t,(.8,.2),(1.1,1)),tw(t,(.8,0),(1.1,.7))),usmiech=tw(t,(.7,1),(1.1,-.6)))
        w.r.location=(x+.03,-.235,.02+.0); w.r.rotation_euler=(0,math.pi/2,math.pi/2) if 0 else (math.pi/2,0,0); w.r.location=(x+.02,.34,.20); w.r.rotation_euler=(math.pi/2,-math.pi/2,0)
        z.r.location=(x-1.0+.08*t,-.18,.02); z.poza(faza=t*1.4,powieki=(.45,.45),patrz=(0,.12)); kam((x+1.25,-2.4,.64),(x-.36,.0,.46),45,2.7,5)
    return a
def u_dotyk():
    niebo('#3f8fe0','#cfe8fb',.75,.6,2); slonce(-.9,.8,'#ffe6b8',4.2); pole(ile=60,seed=5); l=Ludzik((0,0,.02),0); g=Ludzik((0,0,.02),0,bluza='#8b8f94',spodnie='#6d7176',skora='#a9adb1',wlosy='#5c6064'); z=Slimak((-1.0,0,.02),0,.5); T0=at(1,1)-UJ['dotyk'][0]/FPS+.15
    kurz=[kuleczki(26,(-.5,.5),(-.35,.35),(0,.05),(.012,.032),('#e4d8bd','#cfc0a0'),seed=q) for q in(1,2)]
    def a(t,u):
        z.r.location=(tw(t,(0,-.86),(T0,-.52),(9,-.52)),0,.02); z.poza(faza=t*1.2,powieki=(.4,.4),patrz=(0,.45 if t>T0 else .2),szyja=1.0-.35*e3(t/T0),dlug=1)
        ziemia=t>T0+.10; [setattr(q,'hide_render',ziemia) for q in l.r.children_recursive if q.name not in ukr]; [setattr(q,'hide_render',not ziemia) for q in g.r.children_recursive]
        dd=dict(R=(.03,-.2,.31),L=(.03,.2,.31),powieki=(0,0),brwi=(1.2,.8),buzia=.9 if t>T0-.1 else .1,usmiech=-.6,glowa=(0,.0,0),patrz=(0,-.3)); l.poza(**dd); g.poza(**dd)
        f=max(0,t-T0-.28); k=min(1,(f/.42)**2.2) if f>0 else 0; odb=.05*math.sin(min(1,max(0,(f-.42)/.2))*math.pi); g.r.rotation_euler=(0,math.radians(89)*k-odb,0); g.r.location=(.10*k,0,.02+.10*k)
        for q,o in enumerate(kurz): kk=max(0,(f-.42)*2.2-.1*q); o.hide_render=not(0<kk<1); o.scale=(.7+1.1*kk,.7+1.2*kk,1.0); o.location=(.45,0,.02+.22*kk*(1-kk*.4)); o.scale=tuple(v*(1.0) for v in o.scale)
        kam((tw(u,(0,.15),(.35,.2),(.6,.62),(1,.72)),-3.0,.5),(tw(u,(0,-.18),(.3,-.12),(.6,.42),(1,.5)),0,.42),45,2.85,5,drg=.012*max(0,1-abs(f-.5)*6) if f>.40 else 0,t=t)
    ukr=set(); l.poza(buzia=.5); ukr={l.otw.name}; return a
def mlotek(par=None):
    e=pusty(par); cyl((0,0,.27),.022,.62,mat('#c08a4e',.5,bump=.3,bscale=20,var=.2),r2=.027,par=e); g=pusty(e,(0,0,.60)); M=mat('#5c636b',.28,metal=1,bump=.15,bscale=30); box((0,0,0),(.13,.12,.13),M,.02,par=g); cyl((.12,0,0),.085,.13,M,rot=(0,math.pi/2,0),bev=.015,par=g); cyl((-.12,0,0),.085,.13,M,rot=(0,math.pi/2,0),bev=.015,par=g); return e,g
def u_mlotek():
    pokoj(); swiatlo_pokoj(1.1); l=Ludzik((-.37,0,0),0); z=Slimak((.42,0,0),math.pi,.46) ; h,g=mlotek(); T0=at(2,2)-UJ['mlotek'][0]/FPS
    def a(t,u):
        kk=tw(t,(0,-.35),(.45,-1.25),(T0-.13,-1.45),(T0,1.52),(T0+.10,1.40),(T0+.2,1.52),(9,1.52)); d=Vector((math.sin(kk),0,math.cos(kk))); O=Vector((.14,0,.40)) if t<T0 else Vector((.27,0,.46)); 
        if kk<0: O=Vector((.02,0,.62+.10*min(1,-kk)))
        else: O=Vector((.29,0,.395))
        if T0-.13<t<T0: q=(t-T0+.13)/.13; O=lv((.02,0,.72),(.29,0,.395),q); O=Vector(O)
        l.poza(R=tuple(O+d*.0+Vector((0,-.02,0))),L=tuple(O+d*.10+Vector((0,.02,0))),lokP=(0,-1,0),lokL=(0,1,0),pochyl=(0,tw(t,(0,0),(T0-.15,-.22),(T0,.42)),0),glowa=(0,tw(t,(0,.1),(T0-.15,.35),(T0,.05)),0),patrz=(0,-.45),powieki=(tw(t,(0,.2),(T0-.1,.1),(T0,.8)),)*2,brwi=(.2,-1),usmiech=-.4,buzia=tw(t,(T0-.25,0),(T0-.1,.9)),stopaL=(.10,.075,0),stopaP=(-.10,-.075,0))
        h.location=l.r.location+O; h.rotation_euler=(0,kk,0); z.poza(faza=.2,powieki=(.4,.4),patrz=(0,.5 if t<T0 else .1),dlug=tw(t,(T0-.02,1),(T0+.03,.35),(T0+.2,.8)),sciag=.35 if t>T0 else 0)
        kam((.55,-2.35,.60),(.03,0,.58),54,2.35,5,drg=.03*max(0,1-(t-T0)*5) if t>T0 else 0,t=t)
    return a
def u_mina():
    pokoj(); swiatlo_pokoj(1.1); z=Slimak((0,0,0),0,.8); h,g=mlotek(); h.location=(.05,.95,.05); h.rotation_euler=(math.radians(88),.4,.9); e=pusty(); gw=[]
    for q in range(12): a_=q*.55; o=box((.05+.5*math.cos(a_),.1+.5*math.sin(a_),.02),(.05,.03,.02),mat('#5c636b',.3,metal=1),.004,rot=(a_,a_*2,a_)); gw.append(o)
    def a(t,u): z.poza(faza=.1+t*.12,powieki=(tw(t,(0,.15),(.35,.15),(.8,.55),(1.15,.55),(1.25,1),(1.35,.55)),)*2,usta=-.6,patrz=(0,.02),kiw=.05*math.sin(t),dlug=tw(t,(0,.75),(.3,1.05),(.5,1))); kam((lerp(1.85,1.58,u),-.22,.50),(.1,.05,.47),37,1.2,3.2)
    return a
def szklo(): return mat('#ffffff',.02,trans=1)
def u_sloik():
    pokoj(); swiatlo_pokoj(1.1); T1=at(3,6)-UJ['sloik'][0]/FPS-.1
    prof=[(.40,0),(.42,.02),(.42,.62),(.40,.72),(.32,.78),(.32,.86),(.30,.86),(.30,.77),(.38,.70),(.40,.62),(.40,.02),(.385,0)]; j=lathe(prof,szklo(),(0,0,.0)); j.visible_shadow=False; d=pusty(); cyl((0,0,.90),.335,.09,mat('#c8452f',.35,metal=.3,coat=.4),par=d); box((0,0,1.02),(.62,.46,.14),mat('#2d5f8a',.55,bump=.2),.02,par=d,rot=(0,0,.2)); box((0,0,1.15),(.56,.42,.11),mat('#e6b23c',.55,bump=.2),.02,par=d,rot=(0,0,-.15))
    z=Slimak((0,0,.012),-.25,.42); z2=Slimak((.72,-.42,0),-.35,.52); sl=sluz([(.40+.030*i,.05-.05*i+.03*math.sin(i*.8),0) for i in range(10)],.085)
    def a(t,u):
        b=t>T1; [setattr(q,'hide_render',b) for q in z.r.children_recursive]; [setattr(q,'hide_render',b) for q in z.mus.children_recursive]; [setattr(q,'hide_render',not b) for q in z2.r.children_recursive]; sl.hide_render=not b
        z.poza(faza=t,powieki=(.4,.4),skret=.4*math.sin(t*2)); z2.r.location=(.62+.12*(t-T1),-.36-.05*(t-T1),0); z2.poza(faza=t*1.2,powieki=(tw(t,(T1+.35,.5),(T1+.45,1),(T1+.55,.5)),)*2,usta=.5)
        if not b: kam((1.9,-.7-.2*t,.75),(0,0,.52),42,1.9,4)
        else: kam((2.0,-1.1,.62),(.22,-.16,.42),42,1.5,3.5)
    return a
def u_uciekasz():
    niebo('#3f8fe0','#cfe8fb',.75,.6,4); slonce(-.5,.7,'#ffe6b8',4.2); pole(ile=70,seed=7); l=Ludzik(); w=Walizka(sk=.42); z=Slimak((-3.0,.1,.02),0,.55)
    def a(t,u):
        s_=spacer(l,t,1.7,.17,-1.4,bieg=1,L=(.16*math.sin(t*17),.17,.40),R=(-.05,-.22,.30),lokP=(-.3,-1,0),powieki=(0,0),brwi=(1.2,.8),buzia=1,usmiech=-.3,patrz=(0,0)); x=-1.4+1.7*t; w.r.location=(x-.10,-.28,.19+.03*math.sin(t*20)); w.r.rotation_euler=(math.pi/2,-math.pi/2+.25*math.sin(t*17),0)
        z.r.location=(-3.0+.25*t,.15,.02); z.poza(faza=t*1.5,powieki=(.45,.45)); kam((x+1.6,-.55,.42),(x-.1,0,.56),46,1.7,3.2,roll=.03*math.sin(t*15))
    return a
def u_mapa():
    niebo('#28344a','#5a6478',.35); zf=makieta(); lampy_makiety(); z=Slimak((ZAK[0]-.04,ZAK[1]-.02,zf(*ZAK)+.02),math.pi/2,.34); l=Ludzik((GDA[0]-.16,GDA[1]-.05,zf(*GDA)),-math.pi/2,.42)
    fl=chorag(GDA[0]+.18,GDA[1]-.12,zf(*GDA),'#e4572e')
    def a(t,u):
        z.r.location=(ZAK[0]-.10,ZAK[1]+.26+.02*t,zf(ZAK[0]-.10,ZAK[1]+.28)+.025); z.poza(faza=t*1.2,powieki=(.45,.45)); m=.5+.5*math.sin(t*9); l.poza(R=(.03,-.24,.70+.06*m),L=(.03,.24,.70-.06*m),usmiech=1,buzia=.4,powieki=(.1,.1),brwi=(.8,.3),glowa=(.06*math.sin(t*6),0,0))
        k=e3((t-.75)/1.25); c=lv((ZAK[0]+.70,ZAK[1]-.55,.90),(GDA[0]+.18,GDA[1]-1.35,.80),k); c=(c[0],c[1],c[2]+1.5*math.sin(math.pi*k)); to=lv((ZAK[0]-.08,ZAK[1]+.28,.34),(GDA[0]-.10,GDA[1]+.02,.36),e3((t-.62)/1.3)); kam(c,to,42,None,6)
    return a
def chorag(x,y,z,kol,sk=.5):
    e=pusty(None,(x,y,z)); e.scale=(sk,)*3; cyl((0,0,.35),.012,.7,mat('#e9e4d8',.4,metal=.4),par=e); me=D.meshes.new('f'); V=[(q*.05,.02*math.sin(q*.9),.68-.0*q) for q in range(9)]+[(q*.05,.02*math.sin(q*.9),.44) for q in range(9)]; me.from_pydata(V,[],[(q,q+1,q+10,q+9) for q in range(8)]); o=D.objects.new('f',me); bpy.context.collection.objects.link(o); fin(o,mat(kol,.7,sheen=.3),True,e); return e
def u_droga():
    b=niebo('#3f8fe0','#cfe8fb',.75,.6,1); su=slonce(-.9,.6,'#ffe6b8',4.2); pole(ile=60,seed=9); z=Slimak((-1.4,-.35,.02),0,.62); C=mat('#7a4a28',.6,bump=.5,bscale=14)
    for x,tt in((-.98,'START'),(.98,'100 m')): cyl((x,.30,.42),.03,.86,C); box((x,.27,.78),(.62,.05,.26),mat('#f3ead6',.6,bump=.2),.02); napis(tt,(x,.24,.78),.15,mat('#c8452f' if x<0 else '#26343f',.6),rot=(math.pi/2,0,0)); [ball((x+q*.25,.24,.78),.012,mat('#888888',.3,metal=1)) for q in(-1,1)]
    sl=sluz([(-4+.05*i,-.35+.02*math.sin(i*.5),.022) for i in range(60)],.09)
    def a(t,u):
        x=-1.25+2.1*u; z.r.location=(x,-.35,.02); z.poza(faza=t*2.2,powieki=(.45,.45)); sl.location.x=x+.62-.0-.05*59+4-.95
        az=-2.6+3.4*u; el=.10+1.0*math.sin(math.pi*u); obr(su,az,max(.05,el)); q=max(0,math.sin(math.pi*u)); su.data.energy=1.2+3.4*q; su.data.color=lv((1,.42,.20),(1,.90,.72),min(1,q*1.6)); b.inputs[1].default_value=.22+.60*q
        kam((x*.62+.1,-3.0,.64),(x*.62+.02,.2,.52),48,2.75,4.5)
    return a
def u_krupowki():
    niebo('#6f93bd','#e9eef5',.6,.5,3); su=slonce(-1.35,.62,'#ffd9a8',3); light('AREA',(.6,-4.5,2.6),(0,0,.6),'#ffd9ae',150,2); gory(12,1.25); bruk(-1.25,1.25,-3.6,3.4,.14,('#8f949b','#a4a9ae','#7f858c','#c4cad2'))
    for s_,xx in((-1,-2.15),(1,2.15)):
        for i in range(4): chata(xx,-1.6+i*2.1,.98,s_*math.pi/2,1,1,seed=i*2+(s_>0),szyld=['OSCYPKI','KIERPCE','KARCZMA','CIUPAGI','PAMIĄTKI','GOFRY','SKARPETY','ZAKOPANE'][i*2+(s_>0)])
    for s_ in(-1,1): box((s_*1.75,0,-.02),(1.1,9,.10),mat('#eef4fb',.65,bump=.7,bscale=6,sss=.2),.03); [latarnia(s_*1.12,-1.9+i*2.0,1.5,noc=9,snieg=1) for i in range(3)]
    for s_ in(-1,1): tube([(s_*1.12,-1.9,1.6),(0,-1.2 if s_>0 else -.6,1.38),(-s_*1.12,.1,1.6)],.008,mat('#222222',.6)); [ball((s_*1.12*(1-2*k),-1.9+2.0*k,1.6-.36*math.sin(math.pi*k)*.98),.028,mat(['#ffcf5a','#ff6b5a','#7fd3ff'][q%3],.3,emit=6)) for q,k in enumerate(np.linspace(.08,.92,11))]
    kr=[]
    for q,(b,sp) in enumerate((('#c8452f','#2b3a4a'),('#2d6fa0','#3b3b3b'),('#4b8a4f','#4a3524'))): o=Ludzik((-.55+.52*q,1.0+.75*q,.0),(-1)**q*math.pi/2,.92,bluza=b,spodnie=sp,wlosy=['#2a1a12','#b5722e','#5a5a5a'][q]); kr.append(o)
    z=Slimak((0,-2.0,.0),math.pi/2+.0,.66); sl=sluz([(-.30+.02*math.sin(i*.6),-4.4+.05*i,0) for i in range(60)],.09)
    pl=kuleczki(420,(-2,2),(-3.2,4),(0,3.2),(.007,.016),('#ffffff',),mat('#ffffff',.6,emit=.8))
    def a(t,u):
        y=-2.25+.55*t; z.r.location=(-.30,y,0); z.poza(faza=t*2.2,powieki=(.45,.45)); sl.location.y=y+4.4-.05*59-.42
        for q,o in enumerate(kr): zz=(-1)**q; yy=[1.6,3.0,3.4][q]+zz*.95*t; o.r.location.y=yy; f=t*8+q; o.poza(stopaL=(.13*math.sin(f),.065,.05*max(0,math.cos(f))),stopaP=(-.13*math.sin(f),-.065,.05*max(0,-math.cos(f))),L=(-.1*math.sin(f),.2,.3),R=(.1*math.sin(f),-.2,.3),patrz=(0,0))
        d=.5+.5*math.cos(t*2*math.pi*1.2); su.data.energy=.8+4.2*d; s.world.node_tree.nodes['Background' if 'Background' in s.world.node_tree.nodes else 0].inputs[1].default_value=.42+.65*d
        pl.location=(.1*math.sin(t*2),0,-.55*t); kam((.34,y-2.1,.60),(-.10,y+1.1,.74),50,2.15,5)
    return a
def u_krakow():
    niebo('#3f8fe0','#d6ebfb',.8,.7,2); slonce(-1.05,.72,'#ffe0b0',4.4); bruk(-3,3,-3.6,3); mariacki((-.15,2.6,0),1.15)
    for i,k in enumerate(('#e8c07a','#d98f6a','#efe0b8')): kamienica(1.55+i*.97,2.3,.94,2.0+.15*i,k,seed=i,szczyt=i%2)
    for i,k in enumerate(('#c9d3b0','#eab6a0','#e6cf98')): kamienica(-1.75-i*.97,2.3,.94,1.9+.1*i,k,seed=i+5,szczyt=(i+1)%2)
    for x,kk in((-1.35,'#c8452f'),(1.45,'#2d6fa0')): # parasole i stragan z obwarzankami
        cyl((x,.9,.5),.02,1.0,mat('#efe6d2',.5)); lathe([(.52,.92),(.30,1.06),(0,1.16)],mat(kk,.7,sheen=.3),(x,.9,0),seg=8); cyl((x,.9,.36),.26,.03,mat('#7a4a28',.5)); cyl((x,.9,.18),.03,.36,mat('#444444',.5))
    W=mat('#7f8690',.8,bump=.2); GL=[]
    for q in range(9): # gołębie
        e=pusty(None,(-1.6+.42*q+.1*math.sin(q*5),.1+.5*math.sin(q*3.1),0)); e.rotation_euler=(0,0,q*1.3); ball((0,0,.075),.06,W,sc=(1.5,.8,.85),par=e); ball((.085,0,.145),.033,mat('#4f6b64',.4,metal=.3),par=e); box((.125,0,.142),(.03,.012,.01),mat('#d98a3a',.5),.002,par=e); box((-.11,0,.07),(.09,.05,.012),mat('#4d525a',.8),.004,par=e); GL.append(e)
    z=Slimak((-.9,-1.55,0),0,.8); sl=sluz([(-4+.05*i,-1.55+.02*math.sin(i*.5),0) for i in range(60)],.11)
    def a(t,u):
        x=-.42+.42*t; z.r.location=(x,-1.55,0); z.poza(faza=t*2,powieki=(.45,.45)); sl.location.x=x+4-.05*59-.5; [setattr(e,'rotation_euler',(0,.35*max(0,math.sin(t*7+q)),q*1.3)) for q,e in enumerate(GL)]
        kam((.55-.25*u,-4.75,.40),(.0,-.3,1.10+.1*u),52,3.2,5)
    return a
def u_basen():
    niebo('#1f86e6','#b9e4ff',.55,.45,5); slonce(-1.2,.95,'#ffe6b8',3.1); PL=mat('#efe4cf',.7,bump=.2,bscale=20,var=.08)
    box((0,-1.75,-.04),(6,1.5,.10),PL,.02); box((-2.35,1.2,-.04),(1.6,4.6,.10),PL,.02); box((2.35,1.2,-.04),(1.6,4.6,.10),PL,.02); box((0,2.6,-.04),(6,.9,.10),PL,.02); box((0,.6,-.6),(3.3,3.4,.1),mat('#2fa9cc',.4),0)
    for x in(-1.58,1.58): box((x,.6,-.25),(.06,3.3,.6),mat('#7fdcee',.3),0)
    box((0,2.18,-.25),(3.2,.06,.6),mat('#7fdcee',.3),0)
    m=D.materials.new('woda'); m.use_nodes=True; nt=m.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=lin('#25b4dc'); b.inputs['Roughness'].default_value=.04; b.inputs['Alpha'].default_value=.80; b.inputs['Coat Weight'].default_value=1; tc=_wezel(nt,'ShaderNodeTexCoord'); mp=_wezel(nt,'ShaderNodeMapping'); nt.links.new(tc.outputs['Object'],mp.inputs[0]); no=_wezel(nt,'ShaderNodeTexNoise'); no.inputs['Scale'].default_value=2.6; no.inputs['Detail'].default_value=3; nt.links.new(mp.outputs[0],no.inputs['Vector']); bu=_wezel(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.12; nt.links.new(no.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
    o=box((0,.6,-.10),(3.1,3.1,.02),None,0); o.data.materials.append(m); mo=box((0,14,-.35),(60,18,.02),None,0); mo.data.materials.append(m)
    box((0,4.0,-.12),(16,2.4,.1),mat('#ead7a4',.9,bump=.5,bscale=20,var=.1),0)
    # willa
    B=mat('#fbf7ee',.7,bump=.05); box((-2.75,3.0,1.0),(2.4,1.7,2.0),B,.03); box((-2.35,2.7,2.45),(2.0,1.8,.95),B,.03); box((-2.35,2.7,2.97),(2.2,2.0,.09),mat('#4b5058',.6),.02); [box((x,1.80,2.45),(.62,.04,.65),mat('#5fb0d8',.05,coat=1),.01) for x in(-2.75,-1.95)]; [box((x,2.13,.75),(.72,.04,1.35),mat('#5fb0d8',.05,coat=1),.01) for x in(-3.2,-2.35)]
    for x,y in((2.1,3.3),(2.75,2.4)): # palma w donicy / sosny
        tube([(x,y,0),(x+.06,y,.8),(x-.02,y,1.6),(x+.05,y,2.2)],.07,mat('#8a5e3a',.8,bump=.8,bscale=12)); 
        for q in range(11): a_=q*.571; tube([(x+.05,y,2.2),(x+.05+.4*math.cos(a_),y+.4*math.sin(a_),2.42),(x+.05+.85*math.cos(a_),y+.85*math.sin(a_),2.08)],.05,mat('#3f8f46',.6,sheen=.2),radii=[.5,1.3,.15])
    cyl((1.75,-1.35,.6),.02,1.2,mat('#ffffff',.4)); lathe([(.72,1.12),(.4,1.32),(0,1.42)],mat('#ff6b4a',.7,sheen=.3),(1.75,-1.35,0),seg=10); box((1.95,-1.2,.14),(.5,1.2,.08),mat('#ffffff',.6),.03,rot=(0,0,.15))
    e=pusty(); R_=mat('#ff5d8f',.35,coat=.5); bpy.ops.mesh.primitive_torus_add(major_radius=.40,minor_radius=.135,major_segments=64,minor_segments=24); fin(bpy.context.object,R_,True,e); tube([(.42,0,.05),(.60,0,.32),(.55,0,.62),(.72,0,.68)],.075,R_,radii=[1.3,1,1,1.15],par=e); ball((.70,0,.70),.095,R_,par=e); ball((.80,0,.68),.045,mat('#2a2a2a',.4),sc=(1.5,.7,.7),par=e); [ball((.74,q*.075,.74),.018,mat('#111111',.1,coat=1),par=e) for q in(-1,1)]
    l=Ludzik((0,0,0),0,1,kapielowki=True,okulary=True,spodnie='#ffd23f'); l.r.parent=e; l.r.location=(-.10,0,-.10); k=pusty(l.r); lathe([(0,0),(.045,0),(.06,.13),(.055,.13),(.04,.01)],szklo(),(0,0,0),par=k); cyl((0,0,.055),.046,.09,mat('#ff9a2e',.2,coat=1),par=k); tube([(0,0,.02),(.02,0,.24)],.006,mat('#ffffff',.4),par=k)
    e.scale=(1.05,)*3
    def a(t,u):
        e.location=(.05+.05*math.sin(t),.15+.10*t,-.03+.018*math.sin(t*2.4)); e.rotation_euler=(.03*math.sin(t*1.7),.03*math.cos(t*2),-.42-.16*t); r_=(.26,-.17,.50+.05*math.sin(t*2)); l.poza(biodra=(-.02,0,.17),pochyl=(0,-.42,0),stopaL=(.50,.13,.16),stopaP=(.52,-.11,.15),R=r_,L=(-.02,.36,.24),glowa=(0,.30,-.15),usmiech=1.1,brwi=(.6,-.2),kolL=(0,.2,1),kolP=(0,-.2,1),butL=-.9,butP=-.9); k.location=(r_[0]+.03,r_[1],r_[2]-.02); k.rotation_euler=(0,.1,0)
        mp.inputs['Location'].default_value=(t*.12,t*.16,t*.1); kam((.65-.25*u,-2.75,1.0),(.22,.25,.46),48,2.8,5)
    return a
def u_warszawa():
    niebo('#3b4f96','#ffb27a',.7,.75,6,'#ffd0b0'); slonce(-2.5,.32,'#ffb070',4.6); light('AREA',(3,-5,3),(0,0,1),'#ffd2a8',220,2); box((0,0,-.05),(24,24,.1),mat('#6b6e74',.8,var=.1,bump=.2,bscale=8),0); pkin((.25,4.6,0),1.12,0)
    szk=mat('#3f6e96',.06,metal=.55,coat=1); r=random.Random(8)
    for x,y,w,h in((-2.6,5.2,1.1,4.6),(-1.55,6.6,.9,3.6),(2.5,5.6,1.0,5.0),(3.6,6.4,1.1,4.0),(-3.9,6,1.1,3.4),(1.75,7.4,.8,3.9)):
        box((x,y,h/2),(w,w,h),szk,.02); 
        for q in range(int(h/.22)): box((x,y,q*.22+.1),(w+.02,w+.02,.022),mat('#cfd6dc',.4,metal=.5),0)
        for _ in range(9): box((x+r.choice((-1,0,1))*w*.28,y-w/2-.005,.2+.22*r.randrange(2,int(h/.22)-1)),(w*.24,.012,.16),mat('#ffd88a',.4,emit=2.5),0)
    box((0,.2,-.0),(24,2.1,.03),mat('#3f4247',.75,bump=.4,bscale=60),0); [box((q*.9,.2,.018),(.5,.06,.004),mat('#f2efe6',.6),0) for q in range(-9,10)]; [box((-.9+q*.34,.2,.019),(.19,2.0,.004),mat('#f2efe6',.6,var=.1),0) for q in range(6)]
    AU=[]
    for q,(kk,yy) in enumerate((('#e6b23c',.65),('#c8452f',-.25),('#e9e6df',.65))):
        e=pusty(None,(0,yy,.02)); box((0,0,.17),(.80,.36,.18),mat(kk,.25,coat=1),.06,par=e); box((-.03,0,.33),(.44,.32,.17),mat('#1c2630',.08,coat=1),.06,par=e); [cyl((x,y,.08),.08,.06,mat('#1b1b1d',.6),rot=(math.pi/2,0,0),par=e) for x in(-.26,.26) for y in(-.18,.18)]; [ball((.395*(1 if yy>0 else -1),y,.18),.032,mat('#fff2c8',.3,emit=9),par=e) for y in(-.12,.12)]; AU.append(e)
    box((0,-1.75,.02),(24,1.9,.10),mat('#a8a49b',.8,bump=.3,bscale=20,var=.12),.02); z=Slimak((-.8,-1.7,.07),0,.8); sl=sluz([(-4+.05*i,-1.7+.02*math.sin(i*.5),.07) for i in range(60)],.11)
    def a(t,u):
        x=-.45+.40*t; z.r.location=(x,-1.7,.07); z.poza(faza=t*2,powieki=(.45,.45)); sl.location.x=x+4-.05*59-.5; AU[0].location.x=-4+4.2*t; AU[2].location.x=-7.5+4.2*t; AU[1].location.x=4.2-3.9*t
        kam((.60-.15*u,-4.9,.42),(.12,0,1.55+.1*u),55,3.3,5)
    return a
def u_nieje():
    niebo('#6d86a8','#f0d9b0',.7,.6,3); slonce(-2.2,.45,'#ffcf90',4.4); light('AREA',(1,-4,2.5),(0,0,.3),'#ffe0b8',90,1.6); pole(jesien=1,ile=80,seed=12); z=Slimak((0,-.3,.02),0,.8); sa=pusty(None,(.75,.02,.02)); G=mat('#6fb03a',.55,bump=.5,bscale=14,sss=.2,var=.2)
    for q in range(26):
        r_=.07+.012*q; an=q*2.4; o=ball((r_*math.cos(an)*.9,r_*math.sin(an)*.9,.20-.004*q),.16+.003*q,G if q>7 else mat('#b7d96a',.55,bump=.5,bscale=14,sss=.2),sc=(1,.85,.16),rot=(0,1.25-.022*q,0),par=None,seg=24); o.rotation_euler=(0,-1.2+.018*q,an); o.parent=sa
    def a(t,u): x=-.80+.72*t; z.r.location=(x,-.38,.02); z.poza(faza=t*2.4,powieki=(.5,.5),patrz=(tw(t,(.4,0),(.6,.9),(.95,.9),(1.1,0)),0)); kam((.55,-2.55,.60),(.12,0,.46),44,2.2,4)
    return a
def u_niespi():
    niebo('#0a1230','#26396b',.35,0); slonce(1.9,.55,'#a9c4ff',2.2); light('AREA',(1.8,-3.2,2.2),(0,-.3,.3),'#7fa6ff',75,1.2); light('POINT',(-1.6,1.4,.9),None,'#ffb45a',14,.1); pole(ile=80,seed=14); z=Slimak((0,-.35,.02),0,.8); ball((1.1,15,6.2),.75,mat('#fff4d6',.6,emit=3.2)); g=kuleczki(320,(-14,14),(16,18),(2,14),(.015,.045),('#ffffff',),mat('#ffffff',.5,emit=7),3)
    V=[(-.0022,0,0),(.0022,0,0),(.0022,0,.17),(-.0022,0,.17)]; rg=np.random.default_rng(4); de=rozsiej(V,[(0,1,2,3)],np.stack([rg.uniform(-2.5,2.5,900),rg.uniform(-1.2,4,900),rg.uniform(0,5,900)],1),np.ones((900,3)),np.zeros(900),kolory(('#bcd4ff',),900),mat('#bcd4ff',.2,emit=.9),smooth=False)
    def a(t,u): x=-.35+.45*t; z.r.location=(x,-.35,.02); z.poza(faza=t*2,powieki=(.08,.08),oczy_do=KAM.location if KAM else None); de.location.z=-3.2*t; kam((.9-.2*u,-2.35,.50),(.05,-.1,.58),44,2.1,3.5)
    return a
def u_zima():
    niebo('#8fa9c9','#dfe9f6',.55,.6,8); slonce(-.9,.45,'#ffdcb0',2.7); pole(zima=1,ile=90,seed=16); z=Slimak((0,-.35,.02),0,.8); SN=mat('#f6faff',.6,bump=.4,bscale=8,sss=.3); 
    for q in range(15): a_=1.0+q*.085; ball((.300*math.cos(a_)*1.0,-.02,.300*math.sin(a_)+.0),.10*(1-((q-7)/9)**4*.6),SN,sc=(1,1.25,.62),rot=(0,math.pi/2-a_,0),par=z.mus)
    pl=kuleczki(1300,(-2.6,2.6),(-2.3,4),(0,6),(.008,.02),('#ffffff',),mat('#ffffff',.6,emit=.9)); sl=sluz([(-4+.05*i,-.35+.02*math.sin(i*.5),.022) for i in range(60)],.12,mat('#9fb6cf',.25,coat=.6))
    def a(t,u): x=-.50+.34*t; z.r.location=(x,-.35,.02); z.poza(faza=t*2,powieki=(.55,.55),patrz=(0,-.02),kiw=-.35-.1*math.sin(t*9)); sl.location.x=x+4-.05*59-.5; pl.location=(-1.1*t,0,-1.5*t+0); kam((1.05-.25*u,-2.4,.45),(.02,-.1,.50),44,2.2,4)
    return a
def u_gdansk():
    niebo('#0d1836','#3a4a86',.42,0); slonce(2.2,.6,'#9fbcff',1.2); light('AREA',(1.0,-3.6,1.5),(0,-1.5,.4),'#ffd9a8',42,.8); light('AREA',(-1.0,-.6,1.6),(0,-1.5,.4),'#8fb0ff',60,.8); bruk(-1.5,1.5,-3.6,3.6,.15,('#5f6470','#6d7280','#545a66'),mokry=.8)
    KK=['#c8553d','#e0b04a','#5b8f8a','#d98a9a','#7aa05a','#e8dcc0','#8a6aa0','#d9773a']
    for s_,xx in((-1,-1.22),(1,1.22)):
        for i in range(6): kamienica(xx,-2.3+i*.88,.86,2.3+.25*((i*3+(s_>0))%3),KK[(i*3+(s_>0)*2)%8],yaw=s_*-math.pi/2 if 0 else (math.pi/2 if s_<0 else -math.pi/2),noc=1,szczyt=(i+(s_>0))%2,pietra=5,osie=3,seed=i*2+(s_>0))
    zuraw((0,4.6,0),1.05,0,1); [latarnia(s_*.92,-1.1+i*1.9,1.35,noc=20) for i in range(3) for s_ in((-1,) if i%2 else (1,))]; box((0,8,-.1),(12,5,.05),mat('#122a4a',.08,coat=1),0); ball((-1.5,24,9),1.0,mat('#fff4d6',.6,emit=2.6)); kuleczki(200,(-14,14),(24,26),(3,18),(.02,.05),('#ffffff',),mat('#ffffff',.5,emit=6),3)
    z=Slimak((-.1,-1.7,0),-math.pi/2,.72); sl=sluz([(.0+.03*math.sin(i*.5),4.0-.07*i,0) for i in range(80)],.11,mat_sluz('#d8fff0',.45))
    def a(t,u): y=-1.35-.20*t; z.r.location=(0,y,0); z.poza(faza=t*1.8,powieki=(.5,.5),oczy_do=(0,y-3,.7)); sl.location.y=y-(4-.07*79)+.42; kam((.30,-3.75+.1*u,.34),(.02,-.6,.80),54,2.2,4)
    return a
def u_drzwi():
    niebo('#05070f','#0a0e1c',.2); 
    for i in range(16): box((.3,-3+i*.40,-.03),(5.4,.385,.06),mat(['#6c4627','#5f3d22','#754d2c'][i%3],.35,bump=.25,bscale=9,var=.2,coat=.4),.008)
    S=mat('#2a4a52',.85,bump=.08); box((-1.6,-1.95,1.6),(.12,2.9,3.2),S,0); box((-1.6,1.95,1.6),(.12,2.9,3.2),S,0); box((-1.6,0,2.75),(.12,1.02,1.0),S,0)
    DR=mat('#4a2c1c',.45,bump=.4,bscale=16,var=.2,coat=.3); SK=pusty(None,(-1.6,.49,0)); box((0,-.49,1.10),(.07,.98,2.16),DR,.01,par=SK); [box((.04,-.49+y,zz),(.03,.34,.66),mat('#3c2316',.5,bump=.4,bscale=16),.02,par=SK) for y in(-.23,.23) for zz in(.62,1.62)]; ball((.09,-.87,1.05),.05,mat('#d8b25a',.25,metal=1),par=SK); [box((-1.53,y,1.15),(.05,.10,2.3),mat('#e6dfd0',.5),.01) for y in(-.55,.55)]; box((-1.53,0,2.33),(.05,1.2,.10),mat('#e6dfd0',.5),.01)
    box((-3.4,0,1),(.1,6,5),mat('#ffcf8a',.6,emit=5),0); light('AREA',(-2.6,0,.5),(0,0,0),'#ffd08a',130,1.0,.6); light('AREA',(1.2,-1.8,1.6),(-1.4,-.2,.3),'#7fa0e6',40,.8); w=box((-.55,0,.015),(.9,.7,.03),mat('#7a2f35',.95,bump=.9,bscale=50,sheen=.5),.01); napis('WITAJ',(-.55,0,.032),.17,mat('#e9dcc3',.9),rot=(0,0,math.pi/2),gl_=.002)
    z=Slimak((-1.9,-.26,0),0,.50); w.location.z=.012
    def a(t,u):
        SK.rotation_euler=(0,0,-tw(t,(0,.02),(1.0,.62),(9,.66))); x=tw(t,(0,-2.35),(.55,-2.30),(1.6,-1.52),(9,-1.10)); z.r.location=(x,-.24,0); z.poza(faza=t*1.4,powieki=(tw(t,(1.62,.45),(1.70,1),(1.80,.45)),)*2,oczy_do=KAM.location if KAM else None)
        kam((lerp(1.05,.30,e3(u)),lerp(-.05,-.20,u),lerp(.70,.42,e3(u))),(-1.6,-.18,lerp(.62,.36,e3(u))),lerp(48,40,e3(u)),None,3.5)
    return a
def u_plan():
    pokoj(noc=1,sciana='#3b5a78'); light('AREA',(2.0,-1.6,2.4),(0,0,.7),'#ffd6a0',95,1); light('AREA',(-1.4,1.8,2.2),(0,0,.7),'#7fa8ff',70,1); l=Ludzik((0,0,0),0,siwy=True,bluza='#d99a1f')
    def a(t,u): k=e3((t-.25)/.3); l.poza(R=lv((.12,-.20,.42),(.19,-.17,.66),k),obrP=(0,-.3,0),L=(.02,.21,.31),glowa=(.10*k,.03,-.12),usmiech=tw(t,(0,.2),(.5,1.2)),powieki=(.42,tw(t,(.7,.42),(.8,1),(1.05,1),(1.15,.42))),brwi=(tw(t,(0,0),(.4,.9)),-.5),patrz=(-.08,.02),pochyl=(0,.03,0)); kam((lerp(1.75,1.45,u),-.42,.78),(0,-.01,.74),32,1.35,3)
    return a
UBR=['#2d6fa0','#c8452f','#efe6d2','#4b8a4f','#e6b23c']
def ubrania(par,z0=.06,seed=1,n=9):
    r=random.Random(seed)
    for q in range(n):
        x,y=-.20+.20*(q%3),-.34+.34*(q//3); m=mat(UBR[(q*2+seed)%5],.85,bump=.5,bscale=60,sheen=.4); o=box((x+r.uniform(-.02,.02),y+r.uniform(-.02,.02),z0+r.uniform(0,.02)),(.19,.31,.075),m,.03,rot=(0,0,r.uniform(-.12,.12)),par=par); box((o.location.x,o.location.y,o.location.z+.032),(.185,.29,.03),m,.014,rot=o.rotation_euler,par=par)
    [box((-.2+.2*q,.02,z0+.078),(.02,.9,.004),mat('#5d3216',.6),0,par=par) for q in()]
def u_pakuje():
    pokoj(noc=1,sciana='#3b5a78'); light('AREA',(2.2,-1.8,2.6),(0,0,.4),'#ffd6a0',130,1.1); light('AREA',(-1.4,1.8,2.2),(0,0,.5),'#7fa8ff',70,1); w=Walizka((-.15,0,0),0,.86); ubrania(w.r); l=Ludzik((.62,0,0),math.pi,siwy=True,bluza='#d99a1f'); sw=box((0,0,0),(.22,.30,.09),mat('#c8452f',.85,bump=.5,bscale=60,sheen=.4),.035); T1=.36
    def a(t,u):
        k=e3((t-T1)/.26); w.otworz(1-k); p=lv((.24,-.02,.62),(.46,0,.34),e3(t/.26)); h_=lv((.40,0,.62),(.30,0,.30),k); q=p if t<T1-.06 else h_; l.poza(R=(q[0],-.12,q[2]),L=(q[0],.12,q[2]),pochyl=(0,.30,0),biodra=(-.05,0,.28),glowa=(0,.05,-.25),patrz=(0,-.4),powieki=(.3,.3),usmiech=1.0,brwi=(.5,-.3)); sw.location=l.r.matrix_basis@Vector((p[0]+.05,0,p[2]-.02)); sw.hide_render=t>.27
        kam((.70-.1*u,-2.75,1.05),(.24,0,.48),45,None,5,drg=.012*max(0,1-(t-T1-.24)*8) if t>T1+.24 else 0,t=t)
    return a
def u_pociag():
    niebo('#28344a','#5a6478',.35); zf=makieta(); lampy_makiety(); G=[(GDA[0]+.10,GDA[1]-.35),xy(53.4,19.6),xy(52.6,20.6),(WAW[0]-.25,WAW[1]-.1),xy(51.2,20.3),(KRK[0]-.2,KRK[1]+.2),(ZAK[0]+.0,ZAK[1]+.35)]
    P_=np.array(G); c=np.linspace(0,1,len(G)); K=np.linspace(0,1,400); from_=lambda k:(float(np.interp(k,K,gx)),float(np.interp(k,K,gy))); gx=np.interp(K,c,P_[:,0]);gy=np.interp(K,c,P_[:,1]); j=np.ones(61)/61; gx=np.concatenate([gx[:30],np.convolve(gx,j,'valid'),gx[-30:]]);gy=np.concatenate([gy[:30],np.convolve(gy,j,'valid'),gy[-30:]]); hh=np.array([zf(a,b) for a,b in zip(gx,gy)]); hh=np.convolve(np.pad(hh,20,'edge'),np.ones(41)/41,'valid')+.035
    N_=np.stack([-np.gradient(gy),np.gradient(gx)],1); N_/=np.linalg.norm(N_,axis=1)[:,None]; tube([(a,b,h_-.025) for a,b,h_ in zip(gx[::6],gy[::6],hh[::6])],.050,mat('#8b8378',.9,bump=.8,bscale=60,var=.3),res=6)
    for s_ in(-1,1): tube([(a+n_[0]*s_*.022,b+n_[1]*s_*.022,h_+.026) for a,b,h_,n_ in zip(gx[::6],gy[::6],hh[::6],N_[::6])],.005,mat('#d0d4d8',.25,metal=1),res=6)
    V,F=dane(box((0,0,0),(.012,.075,.008),None,.002)); L_c=np.concatenate([[0],np.cumsum(np.hypot(np.diff(gx),np.diff(gy)))]); q=np.linspace(0,L_c[-1],int(L_c[-1]/.03)); px,py,pz=np.interp(q,L_c,gx),np.interp(q,L_c,gy),np.interp(q,L_c,hh); an=np.arctan2(np.gradient(py),np.gradient(px)); rozsiej(V,F,np.stack([px,py,pz+.022],1),np.ones((len(q),3)),an,kolory(('#5d3d24',),len(q)),matkol(.8,0,10))
    CZ=mat('#d8342b',.25,coat=1); BI=mat('#f4f1ea',.3,coat=.8); SZ=mat('#ffe2a0',.3,emit=2.4); CI=mat('#20262c',.4); wag=[]
    for w_ in range(4):
        e=pusty(); box((0,0,.085),(.30,.085,.10),CZ if w_==0 else BI,.018,par=e); box((0,0,.055),(.302,.087,.022),CI if w_ else BI,.004,par=e); box((0,0,.137),(.26,.07,.014),mat('#8f979e',.5),.006,par=e); [box((-.10+.05*q,0,.10),(.034,.088,.035),SZ,.004,par=e) for q in range(5 if w_ else 3)]; [cyl((x,y,.036),.017,.012,CI,rot=(math.pi/2,0,0),seg=16,bev=0,par=e) for x in(-.10,-.06,.06,.10) for y in(-.03,.03)]
        if w_==0: ball((.15,0,.075),.045,CZ,sc=(.9,.95,1),par=e); box((.135,0,.112),(.05,.075,.035),mat('#1c2630',.08,coat=1),.008,par=e); [ball((.185,y,.065),.008,mat('#fff2c8',.3,emit=20),par=e) for y in(-.025,.025)]
        wag.append(e)
    def a(t,u):
        d0=L_c[-1]*(.10+.52*t/.95)
        for w_,e in enumerate(wag): d=d0-w_*.325; x,y,zz=(float(np.interp(d,L_c,q)) for q in(gx,gy,hh)); x2,y2,z2=(float(np.interp(d+.05,L_c,q)) for q in(gx,gy,hh)); e.location=(x,y,zz+.024); e.rotation_euler=(0,-math.atan2(z2-zz,math.hypot(x2-x,y2-y)),math.atan2(y2-y,x2-x))
        x,y=wag[1].location.x,wag[1].location.y; kam((x+1.0,y-1.15,.85),(x+.02,y-.05,.18),42,None,5)
    return a
def izba(ogien=1):
    """góralska izba w Zakopanem, okno z Giewontem za plecami (x=-2)"""
    for i in range(16): box((.3,-3+i*.40,-.03),(5.4,.385,.06),mat(['#a9743f','#9b6838','#b57f49'][i%3],.42,bump=.25,bscale=9,var=.2,coat=.2),.008)
    B=mat('#a56a38',.6,bump=.6,bscale=12,var=.25); BC=mat('#d9c19a',.8)
    for i in range(14):
        z_=.11+i*.215
        if .85<z_<2.1: cyl((-2.1,-1.85,z_),.115,2.5,B,rot=(math.pi/2,0,0),seg=24); cyl((-2.1,1.95,z_),.115,2.3,B,rot=(math.pi/2,0,0),seg=24)
        else: cyl((-2.1,.05,z_),.115,6.2,B,rot=(math.pi/2,0,0),seg=24)
    box((-2.06,.1,1.47),(.16,1.42,.10),mat('#5d3a1e',.5),.02).location.z=.82; box((-2.06,.1,2.14),(.18,1.5,.10),mat('#5d3a1e',.5),.02); [box((-2.06,y,1.47),(.18,.10,1.36),mat('#5d3a1e',.5),.02) for y in(-.62,.10,.82)]; box((-2.06,.1,1.55),(.10,1.4,.05),mat('#5d3a1e',.5),.01)
    n0=nazwy(); gory(12,1.0); e=pusty(None,(0,0,0)); grupa(n0,e); e.rotation_euler=(0,0,math.pi/2); e.location=(2.0,0,-1.2)
    for q in range(3): box((-1.95,-1.75,1.0+.34*q),(.24,1.0,.035),mat('#7a4a28',.5),.008); [lathe([(0,0),(.05,0),(.08,.05),(.06,.16),(.05,.17)],mat(['#c8452f','#2d5f8a','#efe6d2','#4b8a4f'][(q+k)%4],.35,coat=.5),(-1.93,-2.12+.24*k,1.02+.34*q)) for k in range(4)]
    box((-1.98,1.75,1.55),(.04,.62,.80),mat('#5d3a1e',.5),.02); box((-1.955,1.75,1.55),(.02,.52,.70),mat('#efe3c4',.8),0); [ball((-1.94,1.75+.14*math.cos(k*1.05),1.55+.18*math.sin(k*1.05)),.05,mat(['#d63a3a','#e6b23c'][k%2],.8),sc=(.2,1,1)) for k in range(6)]; ball((-1.94,1.75,1.55),.06,mat('#4b8a4f',.8),sc=(.2,1,1))
    box((.2,0,.006),(2.1,2.6,.02),mat('#c9b48f',.95,bump=.9,bscale=60,sheen=.5),.006); [box((.2,y,.018),(2.1,.10,.006),mat('#b23a34',.95,bump=.6,bscale=60),0) for y in(-1.1,-.9,.9,1.1)]
    bok_izby(); light('AREA',(1.8,2.0,1.6),(0,0,.4),'#ff9a4a',75*ogien,.9); light('AREA',(1.6,-2.2,2.6),(0,0,.4),'#ffdcae',95,1.2); light('AREA',(-1.7,.1,1.7),(.6,0,.2),'#8fb6ff',45,1.0)
def bok_izby():
    B=mat('#a56a38',.6,bump=.6,bscale=12,var=.25); K=mat('#8b8681',.85,bump=.8,bscale=9,var=.35)
    for i in range(14): cyl((.3,2.6,.11+i*.215),.115,5.4,B,rot=(0,math.pi/2,0),seg=24)
    box((-.35,2.35,.62),(1.5,.4,1.24),K,.05); box((-.35,2.4,2.0),(.95,.35,1.7),K,.05); box((-.35,2.15,1.28),(1.7,.5,.09),mat('#5d3a1e',.5,bump=.3),.02); box((-.35,2.145,.50),(.86,.02,.70),mat('#120b08',.9),.0); [cyl((-.35+.0*q,2.10,.22+.07*q),.05,.6,mat('#4a2c18',.8,bump=.6),rot=(.0,math.pi/2,.25*(-1)**q),seg=16) for q in(0,1)]; [ball((-.55+.13*q,2.11,.36+.05*(q%2)),.075+.02*(q%2),mat('#ff8a2a',.5,emit=9),sc=(.7,.4,1.9)) for q in range(4)]; light('POINT',(-.35,1.8,.5),None,'#ff8a3a',30,.2)
    for q,k in enumerate(('#c8452f','#efe6d2','#2d5f8a')): lathe([(0,0),(.06,0),(.09,.07),(.06,.2),(.05,.21)],mat(k,.35,coat=.5),(-.85+.28*q,2.12,1.33))
def noc_izba(): niebo('#1b2a55','#6d6aa0',.55,0); slonce(-2.9,.35,'#c9d4ff',1.4)
def u_oscypek():
    noc_izba(); izba(); ST_=mat('#8a5730',.45,bump=.4,bscale=10,var=.2,coat=.3); cyl((.35,0,.40),.42,.06,ST_,seg=64); cyl((.35,0,.2),.06,.4,ST_); cyl((.35,0,.445),.17,.02,mat('#f4efe4',.3,coat=.6)); OS=mat('#d9983f',.45,bump=.35,bscale=70,sss=.3,var=.15)
    def osc(c,par=None,sk=1): return lathe([(0,-.13*sk),(.022*sk,-.125*sk),(.050*sk,-.075*sk),(.050*sk,-.066*sk),(.064*sk,-.040*sk),(.058*sk,-.034*sk),(.068*sk,-.012*sk),(.062*sk,0),(.068*sk,.012*sk),(.058*sk,.034*sk),(.064*sk,.040*sk),(.050*sk,.066*sk),(.050*sk,.075*sk),(.022*sk,.125*sk),(0,.13*sk)],OS,c,rot=(math.pi/2,0,.3),par=par,seg=32)
    osc((.33,.06,.50),None,.72); osc((.38,-.05,.50),None,.72); lathe([(0,0),(.05,0),(.055,.12),(.05,.12),(.04,.01)],mat('#c8452f',.35,coat=.5),(.50,.24,.43)); l=Ludzik((-.22,0,.12),0,siwy=True,bluza='#d99a1f'); box((-.24,0,.18),(.36,.44,.10),ST_,.02); [box((-.24+x,y,.07),(.05,.05,.16),ST_,.01) for x in(-.13,.13) for y in(-.17,.17)]; o=osc((0,0,0),None,.8); w=Walizka((-.35,-.86,.52),0,1.0); w.r.rotation_euler=(math.pi/2,-math.pi/2,0); w.r.location=(-.10,-.62,.30); w.r.scale=(.68,)*3
    def a(t,u): k=.5+.5*math.sin(t*7); r_=(.21,-.15,.44+.045*k); l.poza(biodra=(-.02,0,.16),stopaL=(.24,.10,-.10),stopaP=(.24,-.10,-.10),R=r_,L=(.18,.16,.36),pochyl=(0,.05,0),glowa=(.05,.02,-.10),buzia=.25+.6*k,usmiech=1.0,powieki=(.55,.55),brwi=(.7,-.3),kolL=(1,0,1),kolP=(1,0,1)); o.location=l.r.matrix_basis@Vector((r_[0]+.02,r_[1]+.09,r_[2]+.045)); kam((lerp(2.6,2.4,u),-.55,1.0),(-.15,-.19,.52),43,2.6,5)
    return a
def slady(zf,k0=.03,k1=.985,w=.034,emit=1.2,n=260):
    K=np.linspace(k0,k1,n); pts=[]; [pts.append((float(a),float(b),max(zf(float(a)+q,float(b)+w_) for q in(-.03,0,.03) for w_ in(-.03,0,.03))+.02)) for a,b in (trasa(np.array([k])) and (trasa(np.array([k]))[0][0],trasa(np.array([k]))[1][0]) for k in K)]
    zz=np.convolve(np.pad([p[2] for p in pts],4,'edge'),np.ones(9)/9,'valid'); pts=[(p[0],p[1],float(q)+.008) for p,q in zip(pts,zz)]; return sluz(pts,w,mat_sluz('#9dffd0',.85,emit)),pts
def u_powrot():
    niebo('#28344a','#5a6478',.35); zf=makieta(); lampy_makiety(); sl,pts=slady(zf); l=Ludzik((ZAK[0]+.0,ZAK[1]+.12,zf(ZAK[0],ZAK[1]+.12)+.01),-math.pi/2,.40,siwy=True,bluza='#d99a1f'); z=Slimak((GDA[0],GDA[1]-.10,zf(*GDA)+.02),-math.pi/2,.32)
    def a(t,u): z.poza(faza=t,powieki=(.5,.5)); z.r.location.y=GDA[1]-.12-.02*t; l.poza(R=(.14,-.20,.62),L=(-.02,.22,.32),usmiech=1.1,powieki=(.4,.4),brwi=(.6,-.4),glowa=(.05*math.sin(t*3),0,0)); k=e3(t/2.1); kam(lv((GDA[0]+.35,GDA[1]-1.25,.75),(ZAK[0]+.40,ZAK[1]-1.05,1.0),k)[:2]+(.75+2.1*math.sin(math.pi*k)+.1*k,),lv((GDA[0],GDA[1]-.25,.25),(ZAK[0]+.0,ZAK[1]+.14,.36),e3((t-.2)/1.9)),44,None,6)
    return a
def u_bilety():
    noc_izba(); light('AREA',(1.2,-1.6,2.2),(0,0,0),'#ffdcae',60,1.0); light('AREA',(-1.5,1.6,1.5),(0,0,0),'#8fb6ff',30,1.0); [box((-3+i*.5,0,-.03),(.485,6,.06),mat(['#8a5730','#7c4d29','#96613a'][i%3],.4,bump=.3,bscale=8,var=.22,coat=.3),.008) for i in range(13)]; T_=[at(16,q)-UJ['bilety'][0]/FPS for q in(0,1,2)]; bi=[]
    for q in range(3):
        e=pusty(None,(0,0,0)); K=mat(['#f3b83a','#ef7d4a','#4fb3a5'][q],.7,bump=.15,bscale=90); box((0,0,0),(1.10,.50,.016),K,.006,par=e); box((0,0,.009),(1.02,.42,.003),mat('#fff6e0',.75),.0,par=e); box((.33,0,.0115),(.006,.40,.002),K,0,par=e); D_=mat('#26343f',.7); napis('GDAŃSK – ZAKOPANE' if q%2==0 else 'ZAKOPANE – GDAŃSK',(-.10,.13,.012),.062,D_,rot=(0,0,0),gl_=.001,par=e); napis('+17 LAT',(-.10,-.05,.012),.17,mat('#c8452f',.6),rot=(0,0,0),gl_=.002,par=e); napis(str(q+1),(.43,0,.012),.22,D_,rot=(0,0,0),gl_=.001,par=e); [cyl((-.55,y,0),.022,.03,mat('#8a5730',.4),par=e) for y in np.linspace(-.2,.2,6)]; bi.append(e)
    C=[(-.02,.50,.02,.10),(.03,.06,.04,-.07),(-.02,-.37,.06,.06)]
    def a(t,u):
        for q,e in enumerate(bi): k=min(1,max(0,(t-(T_[q]*.8+q*.16))/.16)); k=k*k; e.location=(C[q][0]+(1-k)*.6,C[q][1]-(1-k)*.5,C[q][2]+1.5*(1-k)); e.rotation_euler=((1-k)*1.2,(1-k)*-.8,C[q][3]+(1-k)*1.4); e.scale=((1 if k>0 else 0),)*3
        kam((.02+.03*u,-.68,2.30-.12*u),(.0,-.12,0),56,None,7)
    return a
def u_genialne():
    noc_izba(); izba(); l=Ludzik((0,0,0),0,siwy=True,bluza='#d99a1f'); k=pusty(l.r); lathe([(0,0),(.05,0),(.055,.12),(.05,.12),(.04,.01)],mat('#c8452f',.35,coat=.5),par=k)
    def a(t,u): r_=(.20,-.20,tw(t,(0,.45),(.3,.68))); l.poza(R=r_,L=(.02,.21,.31),usmiech=1.3,powieki=(.5,.5),brwi=(.8,-.6),glowa=(-.08,-.05,0),patrz=(0,0)); k.location=(r_[0]+.045,r_[1],r_[2]-.05); kam((lerp(1.75,1.55,u),-.36,.80),(0,-.07,.72),36,1.45,3.5)
    return a
def u_otwiera():
    noc_izba(); izba(.8); w=Walizka((-.15,0,.02),0,.86); ubrania(w.r); slad_w_walizce(w.r); l=Ludzik((.62,0,.02),math.pi,siwy=True,bluza='#d99a1f')
    def a(t,u): k=e3((t-.25)/.5); w.otworz(k); h_=lv((.40,0,.24),(.30,0,.50),k); l.poza(R=(h_[0],-.14,h_[2]),L=(h_[0],.14,h_[2]),pochyl=(0,.38-.22*k,0),biodra=(-.05,0,.29),glowa=(0,.12,-.30),patrz=(0,-.45),powieki=(tw(t,(.6,.4),(.85,0)),)*2,usmiech=tw(t,(.5,1),(.9,-.6)),brwi=(tw(t,(.5,.3),(.9,1.2)),.4)); kam((.85-.12*u,-2.7,1.05-.05*u),(.24,0,.50),45,None,5)
    return a
def slad_w_walizce(par,do=.30):
    y=np.linspace(-.47,do,60); pts=[(.24-.20*(q-y[0])/.77+.05*math.sin(q*9),q,.178) for q in y]; o=sluz(pts,.036,mat_sluz('#c9ffe2',.38,.02)); o.parent=par; return o
def u_slad():
    noc_izba(); izba(.8); w=Walizka((0,0,.02),0,1); w.otworz(1); ubrania(w.r,.075); slad_w_walizce(w.r); light('AREA',(.4,.9,1.6),(0,0,.1),'#fff0d8',26,.5)
    def a(t,u): kam((lerp(1.05,.62,e3(u)),lerp(-.62,-.20,e3(u)),lerp(1.35,.92,e3(u))),(lerp(.05,-.02,u),lerp(-.12,.12,u),.18),42,None,3.5)
    return a
def u_trasa():
    niebo('#0b1022','#202a48',.25); zf=makieta(noc=1); light('AREA',(4,-5,6),(0,0,0),'#a9c0ff',800,2.5); light('AREA',(-6,3,5),(0,1,0),'#6f8cf0',480,3); sl,pts=slady(zf,emit=2.6); me=sl.data; F_=[tuple(p.vertices) for p in me.polygons]; z=Slimak((0,0,0),0,.30); Q=np.array(pts); m_=me.materials[0]
    def a(t,u):
        k=e3(min(1,t/(UJ['trasa'][1]-UJ['trasa'][0])*FPS*1.02)); n_=int(6+k*253); V_=np.array([v.co[:] for v in me.vertices]) if not hasattr(a,'V') else a.V; a.V=V_; R_=V_.copy(); R_[n_*9:]=V_[(n_-1)*9:(n_)*9].mean(0); me.vertices.foreach_set('co',R_.astype(np.float32).ravel()); me.update()
        p=Q[n_-1]; q=Q[min(259,n_+4)] if n_<255 else Q[n_-1]+(Q[n_-1]-Q[n_-6]); z.r.location=tuple(p); z.r.rotation_euler=(0,0,math.atan2(q[1]-p[1],q[0]-p[0])); z.poza(faza=t*3,powieki=(.45,.45)); kam((p[0]*.6+.9,p[1]-1.75+.1*k,1.8),(p[0]*.85,p[1]+.05,.1),44,None,8)
    return a
def u_koniec():
    noc_izba(); izba(.7); w=Walizka((0,0,.02),0,1); w.otworz(1); ubrania(w.r,.075); slad_w_walizce(w.r,-.02); z=Slimak((.02,.06,.195),0,.46); light('AREA',(1.4,-.5,.55),(0,0,.4),'#bfe6ff',10,.4); T1=at(20,1)-UJ['koniec'][0]/FPS
    def a(t,u):
        z.r.location=(.0+.035*max(0,t-T1),.06,.195); z.poza(faza=t*.6,powieki=(tw(t,(T1-.15,1),(T1+.15,.42),(T1+1.5,.42),(T1+1.6,1),(T1+1.7,.42)),)*2,usta=tw(t,(T1+1.0,0),(T1+1.6,1)),dlug=tw(t,(.2,.8),(T1+.2,1)),oczy_do=KAM.location if KAM else None,kiw=.06*math.sin(t*2)); k=e3((t+.1)/(T1+.1)); v=max(0,t-T1)
        kam(lv((.75,-.72,.62),(1.42-.10*v,-.02,.66-.02*v),k),lv((.12,-.30,.20),(0,.05,.44),k),42,None,3.6)
    return a
# ---------- render ----------
PRZES=dict(kasa=.04,idzie=.03,mlotek=.10,mina=.09,sloik=.11,droga=.07,basen=.04,warszawa=.125,nieje=.07,niespi=.07,zima=.08,krupowki=.05,krakow=.05,gdansk=.08,drzwi=.10,oscypek=.04,koniec=.09)  # o ile wyżej w kadrze, żeby napis (y 1395) nie zasłaniał ślimaka
def licz(nazwa,klatki,wyj,pct,spp):
    global s,KAM
    import time; t0=time.time(); _m.clear(); KAM=None; s=reset(1080,1920,pct,spp); s.cycles.adaptive_threshold=.03; s.render.use_persistent_data=True; s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=95; s.cycles.max_bounces=5; s.cycles.use_auto_tile=False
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
