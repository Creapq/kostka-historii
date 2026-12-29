# Detal i przyroda: tekstury z kilku warstw (tx), drzewa z liśćmi, trawa, góry porośnięte lasem, mgiełka w oddali.
# Wczytuje to miejsca.py; w swoim miejscu używaj: tx, las, gory_las, trawa, kamyki, sciezka, mgla.
MGLA=None
def mgla(c='#bcd3e2',od=30,do=190,ile=.75):
    global MGLA; MGLA=(c,od,do,ile)
_t={}
def tx(kind,c,c2=None,ax='x',sc=1.0,rough=None,coat=0,bump=1.0):
    """kind: ziemia, trawa, asfalt, beton, drewno (ax = kierunek słojów), gont, wykladzina, tynk, kora, blacha"""
    k=(kind,c,c2,ax,sc,rough,coat,bump)
    if k in _t: return _t[k]
    m=D.materials.new(kind); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'],mp.inputs[0])
    A=lin(c)[:3]; B=lin(c2)[:3] if c2 else [x*.45 for x in A]
    def nz(s_,det=8,dist=0,v=None):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s_*sc; n.inputs['Detail'].default_value=det; n.inputs['Distortion'].default_value=dist; L.new(v or mp.outputs[0],n.inputs['Vector']); return n.outputs[0]
    def ramp(f,p0,p1,q0,q1):
        r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=p0; r.color_ramp.elements[1].position=p1; r.color_ramp.elements[0].color=[*q0,1]; r.color_ramp.elements[1].color=[*q1,1]; L.new(f,r.inputs[0]); return r.outputs[0]
    def mix(a,b_,f,mode='MIX'):
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; s0=[i for i in x.inputs if i.enabled]
        if hasattr(f,'links'): L.new(f,s0[0])
        else: s0[0].default_value=f
        L.new(a,s0[1]); L.new(b_,s0[2]); return [o for o in x.outputs if o.enabled][0]
    W=(1,1,1); g=lambda x:(x,x,x)
    P=dict(ziemia=(2.2,38,.95,.03),trawa=(1.1,46,.95,.03),asfalt=(.7,95,.9,.012),beton=(.8,60,.85,.01),tynk=(1.2,70,.9,.008),wykladzina=(1.0,170,1,.012),kora=(3,20,.95,.03),blacha=(.9,30,.6,.004)).get(kind)
    if kind=='drewno':
        mp.inputs['Scale'].default_value={'x':(.5,9,9),'y':(9,.5,9),'z':(9,9,.5)}[ax]
        f=nz(1.6,10,1.4); f2=nz(9,6,.3); col=mix(ramp(f,.3,.68,B,A),ramp(f2,.25,.6,g(.62),W),.8,'MULTIPLY'); h=f2; d=.006; ro=.5
    elif kind=='gont':
        br=N.new('ShaderNodeTexBrick'); L.new(mp.outputs[0],br.inputs['Vector']); I=br.inputs; I['Scale'].default_value=3.2*sc; I['Color1'].default_value=[*A,1]; I['Color2'].default_value=[*[x*.55 for x in A],1]; I['Mortar'].default_value=[*[x*.18 for x in A],1]; I['Mortar Size'].default_value=.035; I['Brick Width'].default_value=.6; I['Row Height'].default_value=.42
        col=mix(br.outputs['Color'],ramp(nz(1.4),.3,.7,g(.6),W),.8,'MULTIPLY'); h=br.outputs['Fac']; d=-.03; ro=.9
    else:
        s1,s2,ro,d=P; col=mix(ramp(nz(s1,8,.4),.34,.66,B,A),ramp(nz(s2,4),.3,.62,g(.5 if kind in('ziemia','trawa','asfalt') else .78),W),.85,'MULTIPLY'); h=nz(s2*.6,8)
        if kind in('asfalt','beton'):   # spękania
            v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=(.38 if kind=='asfalt' else .3)*sc
            w=N.new('ShaderNodeMix'); w.data_type='VECTOR'; e=[i for i in w.inputs if i.enabled]; e[0].default_value=.12; L.new(mp.outputs[0],e[1]); n3=N.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=2.5; n3.inputs['Detail'].default_value=8; L.new(mp.outputs[0],n3.inputs['Vector']); L.new(n3.outputs[1],e[2]); L.new([o for o in w.outputs if o.enabled][0],v.inputs['Vector'])
            col=mix(col,ramp(v.outputs[0],.0,.012,g(.35),W),.4,'MULTIPLY')
    L.new(col,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough if rough is not None else ro; b.inputs['Coat Weight'].default_value=coat
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=min(1,.8*bump); bu.inputs['Distance'].default_value=abs(d); bu.invert=d<0; L.new(h,bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    _t[k]=m; return m
# ---- siatki z wielu części (jeden obiekt = szybkie kopiowanie) ----
class Siatka:
    def __init__(s_): s_.v=[]; s_.f=[]; s_.m=[]
    def kula(s_,c,r,mi,n=9,sz=.12,q=(1,1,1)):
        o=len(s_.v); R=n//2+2
        for j in range(R+1):
            for i in range(n):
                a=2*math.pi*i/n; b=math.pi*j/R; p=Vector((math.sin(b)*math.cos(a),math.sin(b)*math.sin(a),math.cos(b))); k=r*(1+sz*noise.noise(p*2+Vector(c))*2); s_.v.append((c[0]+p.x*k*q[0],c[1]+p.y*k*q[1],c[2]+p.z*k*q[2]))
        for j in range(R):
            for i in range(n): a=o+j*n+i; b=o+j*n+(i+1)%n; s_.f.append((a,a+n,b+n,b)); s_.m.append(mi)
    def rura(s_,p,q,r0,r1,mi,n=8):
        o=len(s_.v); p=Vector(p); q=Vector(q); z=(q-p).normalized(); x=z.orthogonal().normalized(); y=z.cross(x)
        for c,r in((p,r0),(q,r1)):
            for i in range(n): a=2*math.pi*i/n; s_.v.append(tuple(c+x*r*math.cos(a)+y*r*math.sin(a)))
        for i in range(n): s_.f.append((o+i,o+(i+1)%n,o+n+(i+1)%n,o+n+i)); s_.m.append(mi)
    def lisc(s_,c,k,sz,mi,w=.55):
        o=len(s_.v); c=Vector(c); k=Vector(k).normalized(); u=k.orthogonal().normalized(); u=(Matrix.Rotation(random.random()*6.28,3,k)@u); t=k.cross(u)
        for a,b in((0,-1),(w,0),(0,1),(-w,0)): s_.v.append(tuple(c+t*a*sz+u*b*sz+k*(abs(a)*sz*.25)))
        s_.f.append((o,o+1,o+2,o+3)); s_.m.append(mi)
    def tri(s_,a,b,c,mi): o=len(s_.v); s_.v+= [tuple(a),tuple(b),tuple(c)]; s_.f.append((o,o+1,o+2)); s_.m.append(mi)
    def obj(s_,mats,smooth=False):
        me=D.meshes.new('sm'); me.from_pydata(s_.v,[],s_.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',s_.m); me.polygons.foreach_set('use_smooth',[smooth]*len(s_.f)); me.update()
        o=D.objects.new('sm',me); bpy.context.collection.objects.link(o); return o
def lm(c): return mat(c,.75,sheen=.15)
def drzewo(kol=('#3f7f33','#5d9e3c','#2c6229'),n=5200,le=.115,ziarno=0):
    random.seed(100+ziarno); S=Siatka(); H=1.7+random.random()*.5; S.rura((0,0,-.4),(.05,.03,H),.17,.11,0); B=[]
    for i in range(15):
        a=i*2.4+ziarno; r=1.15*math.sqrt((i+.3)/15); z=H+.55+1.75*(1-(r/1.25)**2)*random.uniform(.55,1)+.1; c=(r*math.cos(a),r*math.sin(a),z); R=random.uniform(.5,.72); B.append((c,R)); S.kula(c,R*.9,3,8,.15)
        if i%3==0: S.rura((.05,.03,H-.3),(c[0]*.8,c[1]*.8,c[2]-.2),.07,.03,0,6)
    for i in range(n):
        c,R=B[i%15]; p=Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(.25,1))).normalized(); q=Vector(c)+p*R*random.uniform(.85,1.14)
        S.lisc(q,p+Vector((random.gauss(0,.45),random.gauss(0,.45),random.gauss(.2,.4))),le*random.uniform(.7,1.25),1 if p.z>random.uniform(-.3,.7) else 2)
    return S.obj([tx('kora','#6b4c36','#3a281d'),lm(kol[1]),lm(kol[0]),lm(kol[2])])
def swierk(k1='#24563a',k2='#34714a',k3='#173a29',w=11,g=17,ziarno=0):
    random.seed(200+ziarno); S=Siatka(); S.rura((0,0,-.4),(0,0,5.6),.15,.02,0); 
    for j in range(w):
        t=j/(w-1); z=.75+5.45*t**.9; r=1.6*(1-t)**.95+.07; nb=max(6,int(g*(1-t*.55)))
        for i in range(nb):
            a=2*math.pi*(i+random.random()*.6)/nb+j; rr=r*random.uniform(.82,1.12); d=Vector((math.cos(a),math.sin(a),0)); sd=Vector((-d.y,d.x,0)); 
            for q in range(6):
                u=(q+.6)/6; p=d*rr*u+Vector((0,0,z+.12-.3*rr*u*u)); l=.34*rr*(1.15-u*.55)+.07
                for sg in(-1,1): S.tri(p,p+d*l*.35+Vector((0,0,.03)),p+(d*.75+sd*sg).normalized()*l*1.15+Vector((0,0,-.07)),1 if(q+i)%3 else 2)
            S.tri(d*rr*.05+Vector((0,0,z+.2))+sd*.09,d*rr*.05+Vector((0,0,z+.2))-sd*.09,d*rr*1.08+Vector((0,0,z+.12-.33*rr)),3)
    S.rura((0,0,.7),(0,0,6.3),.66,.02,3,9); return S.obj([tx('kora','#5a4030','#2e2019'),lm(k1),lm(k2),lm(k3)])
LETNIE=[('#3f7f33','#64a83f','#2c6229'),('#4d8a35','#7ab548','#35662a'),('#35733a','#4f9a4a','#245230')]
JESIENNE=[('#b8642a','#dc8a35','#7a3f1f'),('#a8862f','#d6b045','#6e5520'),('#4d8a35','#7ab548','#35662a'),('#9a3f2a','#c65a35','#5f261b')]
_pr={}
def proto(jesien=False,daleko=False):
    k=(jesien,daleko)
    if k not in _pr:
        st0=random.getstate(); L_=[drzewo(c,1500 if daleko else 5200,.2 if daleko else .115,i) for i,c in enumerate(JESIENNE if jesien else LETNIE)]; I_=[swierk(w=15 if daleko else 19,g=11 if daleko else 17,ziarno=i) for i in range(2)]; random.setstate(st0)
        for o in L_+I_: o.hide_render=True
        _pr[k]=(L_,I_)
    return _pr[k]
def kop(o,loc,rot=0,sc=1,nach=None):
    q=o.copy(); q.hide_render=False; bpy.context.collection.objects.link(q); s3=sc if isinstance(sc,tuple) else (sc,sc,sc); q.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((*s3,1)); return q
def las(n,x0,x1,y0,y1,zf=lambda x,y:0,jesien=False,sc=(1.2,2.0),iglaste=.3,daleko=False,omin=None,odstep=1.5):
    L_,I_=proto(jesien,daleko); P=[]; pr=0
    while len(P)<n and pr<n*12:
        pr+=1; x=random.uniform(x0,x1); y=random.uniform(y0,y1); k=random.uniform(*sc)
        if omin and omin(x,y): continue
        if any((x-a)**2+(y-b)**2<(odstep*(k+c)/2)**2 for a,b,c in P): continue   # korony na siebie nie wchodzą
        P.append((x,y,k)); kop(random.choice(I_ if random.random()<iglaste else L_),(x,y,zf(x,y)-.05*k),random.random()*6.28,(k,k,k*random.uniform(.9,1.15)))
def gory_las(y=60,h=26,glab=55,ziarno=1.0,x=None,dno=0,jesien=False,sc=(1.7,2.7),krok=4.2,iglaste=.35,kol='#3a5a2c',dol=0):
    """Zaokrąglona góra (Appalachy) w całości porośnięta drzewami; kilka takich za sobą robi głębię."""
    x=x or (y+glab)*.36+10
    def zf(px,py):
        t=max(0,min(1,(py-y)/glab)); g=.62+.55*noise.fractal(Vector((px/(h*2.1)+ziarno,ziarno*3,.3)),1,2,3)+.18*noise.noise(Vector((px/9,py/9,ziarno)))
        return dno+h*max(.12,g)*math.sin(t*math.pi/2)**.9+(dol*max(0,abs(px)/x-.25) if dol else 0)
    grid(lambda u,t:(-x+2*x*u,y+glab*t,zf(-x+2*x*u,y+glab*t)),90,50,tx('ziemia',kol,'#2a4020',sc=.4))
    L_,I_=proto(jesien,True); py=y+1
    while py<y+glab:
        px=-x+random.random()*krok
        while px<x: 
            k=random.uniform(*sc); X=px+random.uniform(-.35,.35)*krok; Y=py+random.uniform(-.35,.35)*krok; kop(random.choice(I_ if random.random()<iglaste else L_),(X,Y,zf(X,Y)-.3),random.random()*6.28,(k,k,k*random.uniform(.9,1.2))); px+=krok*random.uniform(.85,1.2)
        py+=krok*.9
def _kepa(kol,n=46,h=(.1,.26),r=.34,kw=None):
    S=Siatka()
    for i in range(n):
        a=random.random()*6.28; d=r*math.sqrt(random.random()); p=Vector((d*math.cos(a),d*math.sin(a),-.02)); H=random.uniform(*h); b=random.random()*6.28; k=Vector((math.cos(b),math.sin(b),0)); w=Vector((-k.y,k.x,0))*random.uniform(.008,.016); t=p+k*H*random.uniform(.15,.6)+Vector((0,0,H)); m=p+k*H*.12+Vector((0,0,H*.55))
        S.tri(p-w,p+w,m+w*.8,i%3); S.tri(p-w,m+w*.8,m-w*.8,i%3); S.tri(m-w*.8,m+w*.8,t,i%3)
        if kw and i%12==0: [S.lisc(t+Vector((random.gauss(0,.015),random.gauss(0,.015),.01)),(0,0,1),.03,3) for _ in range(4)]
    return S.obj([lm(c) for c in kol]+[lm(kw or '#ffffff')])
def trawa(n,x0,x1,y0,y1,zf=lambda x,y:0,omin=None,kol=('#5d8f35','#79ad45','#456f2a'),sc=(.7,1.4),kwiaty=True):
    st0=random.getstate(); K=[_kepa(kol) for _ in range(4)]+([_kepa(kol,kw=c) for c in('#f4efe0','#f2c93f','#c78ad0')] if kwiaty else []); random.setstate(st0); [setattr(o,'hide_render',True) for o in K]
    i=pr=0
    while i<n and pr<n*8:
        pr+=1; y=y0+(y1-y0)*random.random()**1.7; x=random.uniform(x0,x1)
        if omin and omin(x,y): continue
        i+=1; kop(K[random.randrange(4)] if random.random()<.88 or not kwiaty else random.choice(K[4:]),(x,y,zf(x,y)),random.random()*6.28,random.uniform(*sc))
def kamyki(n,x0,x1,y0,y1,zf=lambda x,y:0,r=(.015,.06),kol=('#8f877b','#6f6a62','#b0a797','#7d6a55'),omin=None):
    st0=random.getstate(); K=[]
    for c in kol:
        S=Siatka(); S.kula((0,0,0),1,0,9,.35,(1,.8,.55)); K.append(S.obj([tx('beton',c,sc=3)],True)); K[-1].hide_render=True
    random.setstate(st0); i=pr=0
    while i<n and pr<n*8:
        pr+=1; x=random.uniform(x0,x1); y=y0+(y1-y0)*random.random()**1.5
        if omin and omin(x,y): continue
        i+=1; kop(random.choice(K),(x,y,zf(x,y)),random.random()*6.28,random.uniform(*r))
def sciezka(sr,szer,y0,y1,zf=lambda x,y:0,m=None,n=90):
    """Wydeptana ścieżka z nierównym brzegiem; sr(y) = środek w poziomie."""
    def fn(u,t):
        y=y0+(y1-y0)*t; w=szer*(1+.22*noise.noise(Vector((y*1.7,u>.5 and 7 or 1,0)))+.1*noise.noise(Vector((y*6,u>.5 and 3 or 9,2)))); k=2*u-1; x=sr(y)+k*w/2; return (x,y,zf(x,y)+.035*(1-k**8)-.01+.012*noise.noise(Vector((x*5,y*5,0))))
    return grid(fn,16,n,m or tx('ziemia','#9a7a55','#6b4f35'))
