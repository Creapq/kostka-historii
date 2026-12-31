"""Modele i miejsca do filmów-makiet (Blender). Wczytywane po slimak.py i ludzik.py."""
import random, bmesh
FONT=os.path.join(BAZA,'../kreska/fonty/Poppins-ExtraBold.ttf')
def napis(t,loc,size,m,rot=(math.pi/2,0,math.pi/2),gl_=.01,par=None):
    c=D.curves.new('n','FONT'); c.body=t; c.size=size; c.extrude=gl_; c.align_x='CENTER'; c.align_y='CENTER'; c.font=D.fonts.load(FONT,check_existing=True)
    o=D.objects.new('n',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; c.materials.append(m)
    if par: o.parent=par
    return o
def grupa(n0,par):
    """wszystko, co powstało od liczby n0, dostaje rodzica par (jeśli nie ma innego)"""
    for o in list(D.objects)[:]:
        if o.name not in n0 and o.parent is None and o is not par: o.parent=par
def nazwy(): return {o.name for o in D.objects}
def matkol(rough=.7,bump=.3,bscale=30,sheen=0,coat=0,var=.25):
    """materiał, który bierze kolor z atrybutu 'kol'"""
    m=D.materials.new('k'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); L=nt.links.new
    a=_wezel(nt,'ShaderNodeAttribute',attribute_name='kol'); tc=_wezel(nt,'ShaderNodeTexCoord'); n=_wezel(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=bscale; n.inputs['Detail'].default_value=5; L(tc.outputs['Object'],n.inputs['Vector'])
    r=rampa(nt,n.outputs[0],[(.3,'#%02x%02x%02x'%((int(255*(1-var)),)*3)),(.65,'#ffffff')]); mx=_wezel(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; c=[i for i in mx.inputs if i.type=='RGBA']; L(a.outputs['Color'],c[0]); L(r,c[1]); L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    if bump: bu=_wezel(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=.01; L(n.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Sheen Weight'].default_value=sheen; return m
def rozsiej(V,F,pos,sc,rz,kol,m,tilt=None,smooth=True):
    """wiele kopii siatki (V,F) jako jeden obiekt; pos Nx3, sc Nx3, rz N, kol Nx3 (liniowe)"""
    V=np.asarray(V,np.float32); N=len(pos); n=len(V); P=np.repeat(V[None],N,0)*np.asarray(sc,np.float32)[:,None,:]
    if tilt is not None:
        tx,ty=tilt[:,0:1],tilt[:,1:2]; y=P[...,1]*np.cos(tx)-P[...,2]*np.sin(tx); zz=P[...,1]*np.sin(tx)+P[...,2]*np.cos(tx); x=P[...,0]*np.cos(ty)+zz*np.sin(ty); zz=-P[...,0]*np.sin(ty)+zz*np.cos(ty); P=np.stack([x,y,zz],-1)
    c,s=np.cos(rz)[:,None],np.sin(rz)[:,None]; P=np.stack([P[...,0]*c-P[...,1]*s,P[...,0]*s+P[...,1]*c,P[...,2]],-1)+np.asarray(pos,np.float32)[:,None,:]
    f=[tuple(q+i*n for q in ff) for i in range(N) for ff in F]
    me=D.meshes.new('r'); me.from_pydata(P.reshape(-1,3).tolist(),[],f); a=me.attributes.new('kol','FLOAT_COLOR','POINT'); K=np.ones((N,n,4),np.float32); K[...,:3]=np.asarray(kol,np.float32)[:,None,:]; a.data.foreach_set('color',K.ravel()); me.update()
    o=D.objects.new('r',me); bpy.context.collection.objects.link(o); return fin(o,m,smooth)
def dane(o):
    dg=bpy.context.evaluated_depsgraph_get(); e=o.evaluated_get(dg); me=e.to_mesh(); V=[tuple(o.matrix_basis@v.co) for v in me.vertices]; F=[tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear(); D.objects.remove(o); return V,F
RG=np.random.default_rng(5)
def kolory(lista,N,v=.12):
    c=np.array([lin(h)[:3] for h in lista])[RG.integers(0,len(lista),N)]; return np.clip(c*(1+RG.uniform(-v,v,(N,1))),0,1)
def bruk(x0,x1,y0,y1,k=.15,kol=('#7d7a78','#8d8782','#6c6a6c','#9a928a'),mokry=.0,z=0):
    b=box((0,0,-.42),(.93,.93,.84),None,.16); V,F=dane(b); xs=np.arange(x0,x1,k); ys=np.arange(y0,y1,k); G=np.array([(x+(j%2)*k*.5,y,z) for i,x in enumerate(xs) for j,y in enumerate(ys)]); N=len(G)
    G[:,:2]+=RG.uniform(-.008,.008,(N,2)); G[:,2]+=RG.uniform(-.012,.0,N)
    box(((x0+x1)/2,(y0+y1)/2,z-.06),(x1-x0,y1-y0,.06),mat('#3b3734',.9),0)
    return rozsiej(V,F,G,np.repeat([[k,k,k]],N,0)*RG.uniform(.93,1.04,(N,1)),RG.uniform(-.06,.06,N),kolory(kol,N),matkol(.55-.35*mokry,.35,45,coat=mokry),RG.uniform(-.04,.04,(N,2)))
def drzewa(P,sc,kol=('#2f5a2c','#3c6b33','#264d2b'),iglaste=True,snieg=False):
    N=len(P); P=np.asarray(P,float)
    if iglaste:
        V=[];F=[]
        for q,(z0,r,h) in enumerate([(.12,.30,.45),(.36,.235,.42),(.60,.165,.42)]):
            b=len(V); n=14
            for i in range(n):
                a=2*math.pi*i/n; rr=r*(1 if i%2 else .78); V.append((rr*math.cos(a),rr*math.sin(a),z0-(.04 if i%2 else 0)))
            V.append((0,0,z0+h)); V.append((0,0,z0+.06))
            for i in range(n): F+=[(b+i,b+(i+1)%n,b+n),(b+(i+1)%n,b+i,b+n+1)]
    else:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.34,location=(0,0,.62)); o=bpy.context.object
        for v in o.data.vertices:
            d=1+.16*math.sin(v.co.x*17+v.co.y*11)*math.sin(v.co.z*15+v.co.y*9); v.co*=d
        V,F=dane(o)
    S=np.asarray(sc).reshape(-1,1)*np.array([[1,1,1.15]])*RG.uniform(.9,1.1,(N,3)); m=matkol(.8,.5,18,sheen=.2)
    o=rozsiej(V,F,P,S,RG.uniform(0,6.28,N),kolory(kol,N,.2),m,smooth=not iglaste)
    if snieg: rozsiej([(x*.96,y*.96,zz+.035) for x,y,zz in V],F,P,S,RG.uniform(0,6.28,N),kolory(('#eef4fb',),N,.02),matkol(.6,.2,20),smooth=not iglaste)
    c=cyl((0,0,.08),.045,.2,None,seg=10,bev=0); V,F=dane(c); rozsiej(V,F,P,S,np.zeros(N),kolory(('#4d3624',),N),m); return o
def trawa3(P,h=.12,kol=('#4f7f35','#6a9440','#3e6b2e','#8aa54c'),m=None):
    N=len(P); V=[(-.012,0,0),(.012,0,0),(.009,.10,.55),(-.009,.10,.55),(0,.30,1)]; F=[(0,1,2,3),(3,2,4)]
    return rozsiej(V,F,P,np.stack([np.ones(N)*h*8,np.ones(N)*h*1.2,h*RG.uniform(.5,1.2,N)],1),RG.uniform(0,6.28,N),kolory(kol,N,.25),m or matkol(.6,0,10,sheen=.2),smooth=False)
def szyba(noc): return mat('#ffd27a',.4,emit=5) if noc else mat('#23384a',.08,coat=1)
def kamienica(x,y,w,h,kol,yaw=0,noc=0,dach='#8f3f2a',szczyt=0,pietra=4,osie=3,g=.8,seed=0,brama=True):
    """fasada patrzy w -Y; x,y = środek podstawy fasady"""
    r=random.Random(seed); n0=nazwy(); K=mat(kol,.75,bump=.25,bscale=25,var=.10); J=mat('#f1e8d8',.7,bump=.1,bscale=40); R=mat(dach,.7,bump=.5,bscale=30,var=.25)
    box((0,g/2,h/2),(w,g,h),K,.012); box((0,-.012,.05),(w*1.0,.05,.10),mat('#8d857b',.8,bump=.3),.01)
    ph=(h-.12)/pietra; ow=w/osie
    for p in range(pietra):
        if p: box((0,-.012,.10+p*ph),(w*1.01,.035,.022),J,.006)
        for o in range(osie):
            xx=-w/2+ow*(o+.5); zz=.12+ph*(p+.5)
            if p==0 and brama and o==osie//2: box((xx,-.012,.12+ph*.42),(ow*.62,.05,ph*.86),J,.02); box((xx,-.03,.12+ph*.38),(ow*.46,.04,ph*.76),mat('#4a2c1c',.5,bump=.3),.02); continue
            sw=noc and r.random()<.45; hh=ph*(.62 if p<pietra-1 else .46)
            box((xx,-.006,zz),(ow*.60,.035,hh+.035),J,.008); box((xx,-.016,zz),(ow*.46,.03,hh),szyba(sw),.004); box((xx,-.034,zz),(.010,.012,hh),J,0); box((xx,-.034,zz+hh*.12),(ow*.46,.012,.010),J,0); box((xx,-.03,zz-hh/2-.02),(ow*.66,.06,.018),J,.005)
    if szczyt==0:   # trójkąt lub schodki
        me=D.meshes.new('d'); a=w/2+.02; t=w*.62; me.from_pydata([(-a,-.03,h),(a,-.03,h),(0,-.03,h+t),(-a,g,h),(a,g,h),(0,g,h+t)],[],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5),(0,3,4,1)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,R,False)
        me=D.meshes.new('d'); a=w/2-.015; me.from_pydata([(-a,-.034,h),(a,-.034,h),(0,-.034,h+t-.03)],[],[(0,1,2)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,K,False); box((0,-.036,h+t*.32),(.09,.02,.13),J,.01); box((0,-.046,h+t*.32),(.06,.02,.10),szyba(0),.0)
    else:
        for i in range(4): box((0,.03,h+.06+i*.10),(w*(1-.24*i)-.02,.10,.125),K,.012); box((0,.03,h+.125+i*.10),(w*(1-.24*i)+.02,.13,.018),J,.005)
        ball((0,.03,h+.52),.045,J); me=D.meshes.new('d'); a=w/2; t=w*.5; me.from_pydata([(-a,.08,h),(a,.08,h),(0,.08,h+t),(-a,g,h),(a,g,h),(0,g,h+t)],[],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,R,False)
    e=pusty(None,(x,y,0)); e.rotation_euler=(0,0,yaw); grupa(n0,e); return e
def mariacki(loc,sk=1,noc=0):
    n0=nazwy(); C=mat('#a8502f',.8,bump=.6,bscale=60,var=.25); J=mat('#d9c9ac',.8,bump=.2); M=mat('#3f5d57',.45,metal=.3,var=.3); W=mat('#ffcf74',.4,emit=6) if noc else mat('#1d1a1c',.3)
    def okno(x,zz,w,h,y=-.312): box((x,y,zz),(w+.03,.03,h+.03),J,.01); box((x,y-.012,zz),(w,.03,h),W,.01)
    for x,h in((-.42,2.7),(.42,2.15)):
        box((x,0,h/2),(.52,.60,h),C,.01)
        for q in range(1,6 if h>2.4 else 5): box((x,0,q*h/6),(.55,.63,.03),J,.006)
        for q in range(5 if h>2.4 else 4): okno(x-.09,h*.25+q*.40,.09,.26); okno(x+.09,h*.25+q*.40,.09,.26)
        if h>2.4:
            cyl((x,0,h+.12),.27,.28,C,seg=8); cyl((x,0,h+.72),.24,1.0,M,r2=.015,seg=8,bev=0); ball((x,0,h+.85),.085,mat('#e3b341',.25,metal=1),sc=(1,1,.35))
            for a in range(8): aa=a*math.pi/4; cyl((x+.25*math.cos(aa),.25*math.sin(aa),h+.36),.045,.42,M,r2=.004,seg=8,bev=0)
            ball((x,0,h+1.24),.03,mat('#e3b341',.25,metal=1))
        else:
            box((x,0,h+.03),(.56,.64,.06),J,.01); cyl((x,0,h+.18),.23,.24,C,seg=8); ball((x,0,h+.32),.235,M,sc=(1,1,.85)); cyl((x,0,h+.60),.06,.22,M); ball((x,0,h+.72),.075,M); cyl((x,0,h+.88),.02,.26,mat('#e3b341',.25,metal=1),r2=.004)
    box((0,.5,.85),(.5,1.6,1.7),C,.01); okno(0,1.05,.22,.62,-.32)
    me=D.meshes.new('d'); me.from_pydata([(-.3,-.25,1.7),(.3,-.25,1.7),(0,-.25,2.35),(-.3,1.4,1.7),(.3,1.4,1.7),(0,1.4,2.35)],[],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,C,False)
    box((0,-.36,.32),(.46,.16,.64),J,.02); box((0,-.45,.26),(.24,.03,.5),mat('#3b2417',.6),.02)
    e=pusty(None,loc); e.scale=(sk,)*3; grupa(n0,e); return e
def pkin(loc,sk=1,noc=0):
    n0=nazwy(); K=mat('#c9b48f',.8,bump=.3,bscale=50,var=.12); O=mat('#ffd98a',.4,emit=4) if noc else mat('#4a4640',.35)
    def blok(z0,h,w,osie,g=None,pas=True):
        g=g or w; box((0,0,z0+h/2),(w,g,h),K,.012)
        for s in range(4):
            c,ss=math.cos(s*math.pi/2),math.sin(s*math.pi/2); ww=w if s%2==0 else g; gg=g if s%2==0 else w
            for i in range(osie):
                a=-ww/2+ww/osie*(i+.5); x,y=a*c+gg/2*ss,a*ss-gg/2*c; box((x,y,z0+h*.48),(ww/osie*.42 if s%2==0 else .012,.012 if s%2==0 else ww/osie*.42,h*.82),O,0)
        if pas: box((0,0,z0+h),(w*1.05,g*1.05,.035),K,.01)
    blok(0,.55,2.5,11,1.7); blok(0,.95,1.25,7,1.25)
    for x in(-1,1):
        for y in(-1,1):
            box((x*.52,y*.52,1.05),(.2,.2,.5),K,.01); cyl((x*.52,y*.52,1.42),.05,.28,K,r2=.01,seg=8,bev=0)
    blok(.95,2.05,.86,7); blok(3.0,.30,.70,5); blok(3.3,.34,.52,5); blok(3.64,.26,.38,3); cyl((0,0,4.0),.13,.26,K,seg=12); cyl((0,0,4.55),.075,.95,mat('#b9a47f',.5,metal=.3),r2=.006,seg=10,bev=0)
    for x in(-1,1):
        for y in(-1,1): cyl((x*.36,y*.36,3.12),.045,.30,K,r2=.008,seg=8,bev=0); cyl((x*.25,y*.25,3.76),.035,.24,K,r2=.006,seg=8,bev=0)
    for s in(0,1): cyl((0,(-.27),3.47),.105,.03,mat('#f5ecd2',.4,emit=2.0 if noc else .2),rot=(math.pi/2,0,0),seg=32)
    e=pusty(None,loc); e.scale=(sk,)*3; grupa(n0,e); return e
def zuraw(loc,sk=1,yaw=0,noc=0):
    n0=nazwy(); C=mat('#8e4029',.8,bump=.6,bscale=60,var=.25); W=mat('#3a281c',.75,bump=.6,bscale=25,var=.3); R=mat('#7a3423',.75,bump=.5,bscale=30,var=.2); O=mat('#ffcf74',.4,emit=6) if noc else mat('#201a18',.4)
    for x in(-.52,.52):
        cyl((x,0,.75),.34,1.5,C,seg=40); cyl((x,0,1.78),.40,.62,R,r2=.02,seg=40,bev=0); cyl((x,0,1.49),.37,.05,mat('#c9b79a',.8),seg=40)
        for zz in(.45,.95):
            for a in(-.35,.25): aa=-math.pi/2+a; box((x+.335*math.cos(aa),.335*math.sin(aa),zz),(.07,.05,.16),O,.01,rot=(0,0,a))
    box((0,.05,1.15),(.72,.55,2.3),W,.01); box((0,-.18,1.95),(.80,.72,.95),W,.01); box((0,-.30,2.62),(.74,.86,.52),W,.01)
    for zz in(1.5,1.75,2.0,2.25,2.45,2.7): box((0,-.32,zz),(.84,.80,.018),mat('#281b13',.8),.0)
    me=D.meshes.new('d'); me.from_pydata([(-.46,-.80,2.86),(.46,-.80,2.86),(0,-.80,3.42),(-.46,.36,2.86),(.46,.36,2.86),(0,.36,3.42)],[],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5),(0,3,4,1)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,R,False)
    box((0,-.745,2.6),(.18,.03,.2),O,.0); cyl((0,-.70,1.9),.008,1.5,mat('#6b5a42',.9),seg=8,bev=0); ball((0,-.70,1.15),.05,mat('#222222',.5))
    e=pusty(None,loc); e.scale=(sk,)*3; e.rotation_euler=(0,0,yaw); grupa(n0,e); return e
def chata(x,y,sk=1,yaw=0,noc=0,snieg=1,seed=0,szyld=None):
    """dom góralski, front w -Y"""
    n0=nazwy(); r=random.Random(seed); B=mat(r.choice(['#7a4a26','#8a5730','#6b4022']),.65,bump=.7,bscale=14,var=.3); C=mat('#4a2c18',.7,bump=.5,bscale=20); K=mat('#8b8681',.85,bump=.8,bscale=9,var=.35); O=szyba(1) if noc else szyba(0); J=mat('#e9dcc3',.6)
    box((0,.6,.14),(1.5,1.24,.28),K,.03)
    for i in range(7): cyl((0,-.0,.35+i*.125),.066,1.56,B,rot=(0,math.pi/2,0),seg=20); cyl((-.76,.6,.35+i*.125),.066,1.3,B,rot=(math.pi/2,0,0),seg=16); cyl((.76,.6,.35+i*.125),.066,1.3,B,rot=(math.pi/2,0,0),seg=16)
    box((0,.62,.75),(1.46,1.2,1.0),B,0)
    for x_ in(-.48,.48): box((x_,-.075,.72),(.34,.05,.42),J,.01); box((x_,-.095,.72),(.26,.04,.34),O,.005); box((x_,-.12,.72),(.018,.02,.34),J,0); box((x_,-.12,.76),(.26,.02,.018),J,0); box((x_,-.12,.50),(.42,.10,.05),C,.01); [ball((x_+q*.08,-.14,.56),.045,mat(['#d63a3a','#e86a8a','#f2f2f2'][q%3],.7)) for q in(-2,-1,0,1,2)]
    box((0,-.08,.58),(.30,.06,.62),C,.01); box((0,-.11,.58),(.24,.03,.55),mat('#5b3519',.55,bump=.4,bscale=20),.01); ball((.08,-.135,.56),.018,mat('#d6a53a',.3,metal=1))
    box((0,-.18,.10),(.5,.3,.2),K,.02)
    # dach stromy
    a=.95; z0=1.12; t=1.15; me=D.meshes.new('d'); me.from_pydata([(-a,-.30,z0),(a,-.30,z0),(0,-.30,z0+t),(-a,1.42,z0),(a,1.42,z0),(0,1.42,z0+t)],[],[(0,1,2),(4,3,5),(1,4,5,2),(3,0,2,5),(0,3,4,1)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,C,False)
    me=D.meshes.new('d'); me.from_pydata([(-a+.12,-.31,z0+.03),(a-.12,-.31,z0+.03),(0,-.31,z0+t-.12)],[],[(0,1,2)]); q=D.objects.new('d',me); bpy.context.collection.objects.link(q); fin(q,B,False); box((0,-.32,z0+.36),(.28,.03,.32),J,.01); box((0,-.335,z0+.36),(.20,.03,.25),O,0)
    for s_ in(-1,1):
        n=math.hypot(a,t); ang=math.atan2(t,a); box((s_*(a/2+.03),.56,z0+t/2+.05),(n+.14,1.86,.09 if snieg else .05),mat('#f3f7fc',.65,sss=.2,bump=.3,bscale=5) if snieg else mat('#4d3322',.75,bump=.7,bscale=16),.04,rot=(0,s_*ang,0))
        if snieg:
            for q in range(9): cyl((s_*(a+.05),-.32+q*.2,z0-.10-r.random()*.05),.016,.16+.1*r.random(),mat('#dff1ff',.08,trans=.6),r2=.001,rot=(math.pi,0,0),seg=8,bev=0)
    if szyld: box((0,-.40,1.10),(1.0,.05,.20),mat('#3a2413',.6,bump=.4),.02); napis(szyld,(0,-.44,1.10),.13,mat('#f3d58a',.5,emit=.6 if noc else .1),rot=(math.pi/2,0,0))
    e=pusty(None,(x,y,0)); e.rotation_euler=(0,0,yaw); e.scale=(sk,)*3; grupa(n0,e); return e
def latarnia(x,y,h=1.7,noc=0,snieg=0):
    C=mat('#1d2226',.4,metal=.6); cyl((x,y,h/2),.028,h,C,r2=.018); cyl((x,y,.08),.06,.16,C); cyl((x,y,h+.03),.05,.03,C); cyl((x,y,h+.13),.055,.17,mat('#ffe3a6',.3,emit=14 if noc else .6),r2=.075,seg=6); cyl((x,y,h+.26),.10,.09,C,r2=.01,seg=6)
    if snieg: ball((x,y,h+.30),.075,mat('#f3f7fc',.65),sc=(1,1,.5))
    if noc: light('POINT',(x,y,h+.10),None,'#ffc26a',noc,.08)
def sluz(pts,w=.10,m=None,z=.004):
    """mokry ślad: gładka wstęga po punktach (x,y,z), zwężona na końcach"""
    P=np.array(pts,float); n=len(P); T=np.gradient(P,axis=0); q=np.ones(7)/7; T=np.stack([np.convolve(np.pad(T[:,i],3,'edge'),q,'valid') for i in range(3)],1); N=np.stack([-T[:,1],T[:,0],0*T[:,0]],1); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
    s=np.arange(n); kon=np.sqrt(np.clip(np.minimum(s,n-1-s)/5,0,1)); ww=w*(1+.10*np.sin(s*.22)+.07*np.sin(s*.51+1))*np.maximum(kon,.05); ks=np.linspace(-1,1,9); V=np.array([[p+k_*nn*k+np.array([0,0,z+.10*w*(1-k*k)]) for k in ks] for p,nn,k_ in zip(P,N,ww)]).reshape(-1,3)
    f=[(i*9+j,(i+1)*9+j,(i+1)*9+j+1,i*9+j+1) for i in range(n-1) for j in range(8)]
    me=D.meshes.new('sl'); me.from_pydata(V.tolist(),[],f); o=D.objects.new('sl',me); bpy.context.collection.objects.link(o)
    return fin(o,m or mat_sluz(),True)
def mat_sluz(kol='#cfe9d8',a=.34,emit=0):
    k='sluz%s%s%s'%(kol,a,emit)
    if k in _m: return _m[k]
    m=D.materials.new('sluz'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); I=b.inputs; I['Base Color'].default_value=lin(kol); I['Alpha'].default_value=a; I['Roughness'].default_value=.06; I['Specular IOR Level'].default_value=1; I['Coat Weight'].default_value=1; I['Coat Roughness'].default_value=.03
    if emit: I['Emission Color'].default_value=lin(kol); I['Emission Strength'].default_value=emit
    tc=_wezel(nt,'ShaderNodeTexCoord'); n=_wezel(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=26; nt.links.new(tc.outputs['Object'],n.inputs['Vector']); bu=_wezel(nt,'ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.02; nt.links.new(n.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],I['Normal']); nt.links.new(bu.outputs[0],I['Coat Normal'])
    _m[k]=m; return m
class Walizka:
    """walizka leży na z=0, przód (zamki) w +X, zawias w -X; otworz(0..1)"""
    def __init__(z,loc=(0,0,0),yaw=0,sk=1,kol='#9c5a2b',podszewka='#8e2f35'):
        S=mat(kol,.45,bump=.45,bscale=50,coat=.25,var=.14); P=mat(podszewka,.75,bump=.3,bscale=90,sheen=.4); M=mat('#d8b25a',.25,metal=1); C=mat('#5d3216',.5,bump=.4,bscale=40)
        z.r=pusty(None,loc); z.r.rotation_euler=(0,0,yaw); z.r.scale=(sk,)*3; z.wieko=pusty(z.r,(-.36,0,.17)); W,G=.72,1.04
        def misa(h,par,dz,znak):
            t=.03; box((0+dz[0],0,dz[1]+znak*t/2),(W,G,t),S,.012,par=par); box((dz[0],0,dz[1]+znak*(t+.004)),(W-.05,G-.05,.008),P,0,par=par)
            for x,y,sx,sy in((W/2-t/2,0,t,G),(-W/2+t/2,0,t,G),(0,G/2-t/2,W,t),(0,-G/2+t/2,W,t)):
                box((x+dz[0],y,dz[1]+znak*h/2),(sx,sy,h),S,.012,par=par); box((x*.94+dz[0],y*.96,dz[1]+znak*(h/2+.004)),(max(.006,sx-.06) if sx>.1 else .012,max(.006,sy-.06) if sy>.1 else .012,h-.02),P,0,par=par)
            for x in(-1,1):
                for y in(-1,1): ball((x*(W/2-.03)+dz[0],y*(G/2-.03),dz[1]+znak*.04),.055,C,sc=(1,1,1),par=par)
            for y in(-.3,.3): box((dz[0],y,dz[1]+znak*h/2),(W+.012,.06,h+.012),C,.008,par=par) if False else [box((W/2+.004+dz[0],y,dz[1]+znak*h/2),(.012,.06,h),C,.004,par=par),box((dz[0],y,dz[1]-znak*.004),(W,.06,.012),C,.004,par=par)]
        misa(.17,z.r,(0,0),1); misa(.13,z.wieko,(.36,.13),-1)
        for y in(-.3,.3): box((W/2+.016,y,.145),(.02,.075,.06),M,.008,par=z.r)
        tube([(W/2,-.10,.10),(W/2+.07,-.09,.11),(W/2+.085,0,.11),(W/2+.07,.09,.11),(W/2,.10,.10)],.016,C,par=z.r)
    def otworz(z,k): z.wieko.rotation_euler=(0,-math.radians(108)*k,0)
def banknoty(par,ile=(5,4),warstwy=2,wys=.035,ziarno=3):
    """pliki pieniędzy w walizce (bez wzoru prawdziwych banknotów)"""
    r=random.Random(ziarno); K=[mat('#7fa886',.7,bump=.25,bscale=120,var=.1),mat('#89b08c',.7,bump=.25,bscale=120,var=.1)]; B=mat('#f4efe2',.6); W=mat('#4d7a5a',.7); a,b=.62/ile[0],.92/ile[1]
    for w in range(warstwy):
        for i in range(ile[0]):
            for j in range(ile[1]):
                x,y=-.31+a*(i+.5)+r.uniform(-.006,.006),-.46+b*(j+.5)+r.uniform(-.006,.006); zz=.02+wys*(w+.5)+.004*w; rz=r.uniform(-.05,.05); e=pusty(par,(x,y,zz)); e.rotation_euler=(0,0,rz)
                box((0,0,0),(a*.92,b*.93,wys),K[(i+j)%2],.005,par=e); box((0,0,.001),(a*.95,.045,wys+.004),B,.003,par=e)
                if w==warstwy-1:
                    for yy in(-1,1): cyl((0,yy*b*.29,wys/2+.001),.028,.002,W,seg=24,bev=0,par=e)
                    for yy in(-1,1): box((0,yy*b*.44,wys/2+.001),(a*.8,.006,.002),W,0,par=e)
                    napis('100',(0,-b*.29,wys/2+.003),.03,mat('#eef4e6',.6),rot=(0,0,math.pi/2),gl_=.0005,par=e)
