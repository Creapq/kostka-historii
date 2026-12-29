# Miejsca do filmu „vulcan”: Vulcan (Wirginia Zachodnia), lata 70. Wąska dolina Tug Fork, tory kolei, domki górnicze.
# Plik wczytuje tla/miejsca.py, więc są tu box, cyl, ball, tube, mat, light, cam, card, mount, fir, maple, house itd.
def dwor(pora='day',sky=None):
    global FAR; FAR=150
    if pora=='night': world('#1f2e66',.5); light('SUN',(-30,-20,40),(0,20,0),'#8fa8ff',1.0,.05)
    elif pora=='dawn': world('#d9a28e',.75); light('SUN',(-34,-22,20),(0,20,0),'#ffc08a',4.2,.03)
    elif pora=='grey': world('#b8c0cc',1.0); light('SUN',(-20,-30,40),(0,20,0),'#e8ecf2',1.4,.2)
    elif pora=='summer': world('#a8d4f5',1.0); light('SUN',(-30,-25,38),(0,20,0),'#fff0d2',4.4,.02)
    else: world('#a8d4f5',.95); light('SUN',(-30,-25,38),(0,20,0),'#fff0d2',4.0,.02)
    skycard(sky or {'night':'sky_night','dawn':'sky_swit','grey':'sky_szare'}.get(pora,'sky_day'),1.0)
def gory(y=90,c='#2f5a3a',seed=3.3,h=46,x=160,jesien=False,noc=False):   # trzy grzbiety w lesie, coraz dalej w mgiełce
    gory_las(y*.62,h*.5,34,seed,jesien=jesien,krok=4.6); gory_las(y*1.08,h*.95,55,seed+4,jesien=jesien,krok=6.2,sc=(2.4,3.6))
    gory_las(y*1.8,h*1.75,80,seed+9,jesien=jesien,krok=9.5,sc=(3.8,5.4))
    mgla(*(('#16224a',20,210,.8) if noc else ('#c3d3e0',26,230,.72)))
def drzewa(n,x0,x1,y0,y1,zf=lambda x,y:0,jesien=False,sc=(1.0,1.8),omin=None): las(n,x0,x1,y0,y1,zf,jesien,sc,omin=omin,odstep=2.6)
_mat=mat
def mat(c,rough=.5,metal=0,**k):   # duże gładkie powierzchnie dostają prawdziwą teksturę
    if k.get('emit') or k.get('alpha',1)<1 or metal>.35: return _mat(c,rough,metal,**k)
    t=DREWNO.get(str(c).lower())
    if t: return tx('drewno',c,ax=t,coat=k.get('coat',0)*.5,rough=rough)
    if c in('#c9c4ba','#b8b3aa','#a8a39a'): return tx('beton',c,'#8f897c')
    if c=='#3f4350': return tx('asfalt','#5b5d63','#33353b')
    return _mat(c,rough,metal,**k)
DREWNO={**{c:'z' for c in('#7a4a2a','#5a3420','#6a4020','#8a5a34','#5a3a2a','#6a4a32','#5a4030','#5a4334')},**{c:'x' for c in('#6a3e22','#4a2a16','#6a4a2a','#4a2e18','#c9a46a','#7a5a3a','#5a3e22','#4a3626')}}
def tory(x,y0,y1,rot=0,z=0):
    P=D.objects.new('tory',None); bpy.context.collection.objects.link(P); P.location=(x,0,z); P.rotation_euler=(0,0,rot)
    L=y1-y0; c=(y0+y1)/2
    box((0,c,.12),(3.4,L,.3),tx('ziemia','#9a948c','#5f5b56',sc=1.6),.05,par=P)
    for k in range(int(L/.62)): box((0,y0+.3+k*.62,.3),(2.6,.24,.14),mat('#4a3626',.9,var=.3,bscale=8),.01,par=P)
    for sx in(-.72,.72): box((sx,c,.43),(.08,L,.13),mat('#6e6a66',.35,.8),.005,par=P)
    return P
def wagon(loc,rot=0,c='#7a3a2a',napis=True):
    P=D.objects.new('w',None); bpy.context.collection.objects.link(P); P.location=loc; P.rotation_euler=(0,0,rot)
    b=tx('drewno',c,ax='z',rough=.8)
    box((0,0,2.75),(3.1,13.5,3.2),b,.04,par=P)
    for k in range(-10,11): box((1.57,k*.62,2.75),(.05,.1,3.15),mat(c,.7,var=.1),0,par=P); box((-1.57,k*.62,2.75),(.05,.1,3.15),mat(c,.7,var=.1),0,par=P)
    for sx in(-1,1): box((sx*1.6,0,2.6),(.06,2.4,2.7),mat('#5d2b20',.8,var=.2),.01,par=P); box((sx*1.65,0,3.9),(.05,2.8,.08),mat('#333333',.5,.6),0,par=P)
    box((0,0,1.08),(2.7,13.8,.22),mat('#26211f',.8),.02,par=P); box((0,0,4.4),(3.15,13.6,.12),mat('#3e2a24',.8),.02,par=P)
    for y in(-4.9,4.9):
        box((0,y,.78),(2.6,2.1,.35),mat('#22201f',.6,.4),.02,par=P)
        for sy in(-.65,.65):
            for sx in(-.75,.75): cyl((sx,y+sy,.47),.46,.13,mat('#3a3633',.45,.6),(0,math.pi/2,0),seg=28,par=P); cyl((sx*1.06,y+sy,.47),.18,.05,mat('#8a8480',.4,.7),(0,math.pi/2,0),seg=18,par=P)
    for y in(-6.9,6.9): box((0,y,.95),(.4,.5,.3),mat('#2a2826',.5,.6),.02,par=P)
    tube([(-1.3,-6.8,1.3),(-1.3,-6.8,4.2)],.025,mat('#d9c9a0',.6),par=P)
    return P
def domek(c,okna=None):
    side=tx('drewno',c,ax='y',rough=.8); roof=tx('gont','#96604c'); w=okna or win
    box((0,0,1.5),(4.6,6.2,2.8),side,.03)
    for k in range(12): box((-2.31,0,.25+k*.22),(.03,6.2,.03),mat(c,.9,var=.1),0); box((2.31,0,.25+k*.22),(.03,6.2,.03),mat(c,.9,var=.1),0)
    for sx in(-1,1): box((0,sx*1.55,3.55),(5.0,3.4,.12),roof,.02,(sx*math.radians(-28),0,0))
    v=[(-2.3,-3.1,2.9),(2.3,-3.1,2.9),(0,-3.1,4.4)]; me=D.meshes.new('ga'); me.from_pydata(v,[],[(0,1,2)]); o=D.objects.new('ga',me); bpy.context.collection.objects.link(o); fin(o,side,False)
    box((-1.1,-3.13,1.7),(1.0,.06,1.1),w,0); box((1.0,-3.13,1.25),(.9,.06,2.0),mat('#5a3a2c',.7),.01)
    box((0,-3.9,1.3),(4.6,1.6,.12),mat('#7a6a5a',.8),.02); [cyl((sx*2.1,-4.6,.65),.06,1.3,wht) for sx in(-1,1)]
    box((0,-3.9,2.6),(4.9,1.9,.1),roof,.02,(math.radians(8),0,0))
    box((1.4,1.5,4.0),(.45,.45,1.3),mat('#7a4a3a',.9),.02)
def pikap(loc,rot=0,c='#3a74c9'):
    P=D.objects.new('p',None); bpy.context.collection.objects.link(P); P.location=loc; P.rotation_euler=(0,0,rot)
    b=mat(c,.35,coat=.6)
    box((0,1.2,.85),(1.9,2.2,.8),b,.12,par=P); box((0,-.35,1.0),(1.9,1.1,1.1),b,.15,par=P); box((0,-.35,1.75),(1.75,1.0,.75),b,.15,par=P)
    box((0,-.86,1.75),(1.55,.05,.55),mat('#9fc4d8',.05,coat=1),0,par=P); box((0,-1.95,.85),(1.9,1.3,.7),b,.15,par=P)
    box((0,-2.62,.7),(1.95,.12,.25),st,.03,par=P); [ball((sx*.62,-2.6,.95),.11,mat('#fff6d0',.2,emit=2),seg=14,par=P) for sx in(-1,1)]
    box((0,2.3,.55),(1.95,.1,.4),mat('#2a2a2a',.6),.02,par=P); box((0,1.2,1.25),(1.9,2.2,.06),mat('#2e2b28',.8),0,par=P)
    for y in(-1.9,1.3):
        for sx in(-1,1): cyl((sx*.95,y,.38),.38,.3,mat('#1e1e22',.8),(0,math.pi/2,0),seg=24,par=P); cyl((sx*1.1,y,.38),.17,.02,st,(0,math.pi/2,0),seg=16,par=P)
    return P
def flaga(loc,h=4,s=1.0,yaw=0,maszt=True):
    if maszt: cyl((loc[0],loc[1],h/2),.03,h,mat('#cfd3d6',.3,.8),seg=10); ball((loc[0],loc[1],h+.03),.06,brass,seg=10)
    card(T+'flaga.png',(loc[0]+.95*s,loc[1],h-.95*s),.95*s,emit=.15,yaw=yaw,rough=.9)
def gruz(n,x0,x1,y0,y1,z=0):
    for i in range(n): ball((random.uniform(x0,x1),random.uniform(y0,y1),z),random.uniform(.12,.45),mat(random.choice(['#6d6a66','#8a857e','#5a5652','#9a8f80']),.9,bump=.6,bscale=6),(1,random.uniform(.6,1),random.uniform(.4,.7)),seg=10)
def woda(x0,x1,y0,y1,z=-1.2,c='#4f6f5a'):
    box(((x0+x1)/2,(y0+y1)/2,z),(x1-x0,y1-y0,.1),_mat(c,.2,bump=.5,bscale=5,var=.12),0)
    box(((x0+x1)/2,(y0+y1)/2,z-.6),(x1-x0,y1-y0,.1),mat('#3a4a34',.9),0)
# ---------- 1. brzeg rzeki Tug Fork z kładką (brzeg_dawn, brzeg, brzeg_budowa, brzeg_nowy) ----------
def brzeg():
    pora='dawn' if name.endswith('dawn') else 'summer' if name.endswith('nowy') else 'day'
    dwor(pora); bud=name.endswith('budowa'); nowy=name.endswith('nowy')
    def gr(u,t):
        x=-30+60*u; y=-6+46*t
        if y<4.2: z=0.0+.08*noise.noise(Vector((x*.4,y*.4,1)))
        elif y<6.5: z=-(y-4.2)/2.3*1.7
        elif y<15: z=-1.8
        elif y<17.5: z=-1.8+(y-15)/2.5*1.8
        else: z=(y-17.5)*.55+1.5*noise.noise(Vector((x*.1,y*.1,3)))
        return (x,y,z)
    grid(gr,160,200,tx('trawa','#6f9a40','#4a6b2c'))
    zf=lambda x,y:gr((x+30)/60,(y+6)/46)[2]; sr=lambda y:.12*math.sin(y*1.3)
    woda(-30,30,6.2,15.5,-1.25,*(['#3f7f94'] if pora=='dawn' else []))
    sciezka(sr,1.35,-6,4.6,zf); om=lambda x,y:abs(x-sr(y))<.66 or (abs(x)<2.6 and y>4.2) or (x+.75)**2+(y-.9)**2<.3
    trawa(1500,-5,5,-3.4,4.7,zf,om,sc=(.55,1.15)); trawa(900,-11,11,16.8,27,zf,lambda x,y:nowy and abs(x)<2.6,sc=(1,2)); kamyki(260,-1.2,1.2,-3.3,4.4,zf)
    kamyki(140,-9,9,4.9,7.0,zf,(.08,.34),omin=lambda x,y:abs(x)<1.9); kamyki(110,-10,10,14.6,17.2,zf,(.1,.42),omin=lambda x,y:abs(x)<1.9)
    drzewa(8,-14,-4.4,1,4,zf,sc=(.9,1.2)); drzewa(8,4.4,14,1,4,zf,sc=(.9,1.2))
    las(46,-20,20,20.5,38,zf,jesien=(pora=='day'),sc=(1.1,1.7),omin=lambda x,y:abs(x)<3.0 and y<27,odstep=2.2)
    gory(95,h=40,jesien=(pora=='day'));
    ball((-.75,.9,.12),.42,tx('beton','#9a948a','#6a655c',sc=2),(1.3,1,.55),seg=32)    # kamień widza
    pal=tx('drewno','#7a5a40',ax='z'); lina=mat('#3a3a3a',.5,.6)
    if not nowy:
        for sx in(-.8,.8):
            bud or (cyl((sx,4.4,.9),.12,1.9,pal,seg=20),cyl((sx,16.9,.7),.13,2.6,pal,seg=20))
            if bud: continue
            tube([(sx,4.4,1.7),(sx*1.05,6.5,-.6),(sx*1.1,8.2,-1.25),(sx*1.0,9.4,-1.4)],.025,lina)
            tube([(sx,16.9,1.7),(sx*1.05,14.5,-.4),(sx*1.0,12.8,-1.3)],.025,lina)
        if not bud:
            for i in range(22 if pora=='dawn' else 9): box((random.uniform(-1.4,1.4)*(1.7 if pora=='dawn' else 1),random.uniform(7.5,13),-1.18),(1.4,.22,.05),mat('#7a5a3a',.9,var=.3,bscale=6),.01,(random.uniform(-.1,.1),random.uniform(-.1,.1),random.uniform(-.9,.9)))
    if bud:
        for x in(-1.6,1.6): box((x,6.2,-.2),(.8,1.2,2.6),mat('#b8b3aa',.9,bump=.5,bscale=20),.02); box((x,15.5,-.2),(.8,1.2,2.6),mat('#b8b3aa',.9,bump=.5,bscale=20),.02)
        box((0,10.8,-.4),(4,.8,2.2),mat('#a8a39a',.9,bump=.4,bscale=20),.02)
        box((0,5.6,.55),(4.2,1.4,.9),mat('#c9a46a',.8,var=.3,bscale=6),.02)   # szalunek
        box((0,5.6,.9),(3.8,1.1,.25),mat('#9a968e',.95,bump=.5,bscale=30),.0)
        # betoniarka
        cyl((3.2,3.2,1.5),.7,1.4,mat('#e8a02a',.5,coat=.3),(math.radians(60),0,0),r2=.35,seg=24); box((3.2,2.8,.6),(1.4,2.4,.6),mat('#4a4e5a',.6),.04)
        for y in(2,3.6): [cyl((3.2+sx*.75,y,.35),.32,.2,mat('#1e1e22',.8),(0,math.pi/2,0),seg=20) for sx in(-1,1)]
        tube([(3.0,3.5,1.75),(2.3,4.4,1.5),(1.5,5.2,1.25)],.1,mat('#8a8e94',.5,.6))
        for i in range(6): box((random.uniform(-4,-2),random.uniform(1,3.5),.06+i*.09),(2.4,.2,.08),mat('#c9a46a',.8,var=.3),.01,(0,0,random.uniform(-.3,.3)))
        for i in range(3): box((-3.4+i*.5,4.2,.4),(.4,.4,.8),mat('#d9cfbf',.9),.02)
    if nowy:
        con=mat('#c9c4ba',.85,bump=.4,bscale=25,var=.1)
        box((0,11.6,0.0),(4.2,15.6,.5),con,.04)
        for y in(8.0,11.6,15.2): box((0,y,-1.2),(1.6,1.0,2.2),con,.03)
        for sx in(-1,1):
            box((sx*2.0,11.6,.5),(.18,15.6,.6),con,.02)
            for k in range(6): flaga((sx*2.0,4.6+k*2.6,1.8),h=1.6,s=.5,maszt=True)
    s.view_settings.exposure=1.05 if pora=='dawn' else .25
    cam((0,-3.6,3.7),(0,10,-1.0),54) if pora=='dawn' else cam((0,-3.6,2.5),(0,10,-.5),54)
# ---------- 2. osada z góry: domki między górą, torami i rzeką ----------
def osada():
    dwor('day')
    def gr(u,t):
        x=-90+180*u; y=-20+300*t
        if x<-11.8: z=(-11.8-x)**1.25*1.1
        elif x<11: z=0
        elif x<20: z=-2.2
        else: z=(x-20)*1.2
        return (x,y,z+.3*noise.noise(Vector((x*.2,y*.2,2))))
    grid(gr,240,260,tx('trawa','#6f9a40','#4a6b2c',sc=.5))
    woda(11,20,-20,280,-1.9,'#3f8aa0')
    tory(8.6,-20,240)
    for i in range(11):
        for sx,x in((0,-8.2),(1,3.2)):
            y=-6+i*9.6+(3 if sx else 0)
            h=capture(lambda c=SID[(i+sx)%6]:domek(c)); [setattr(o,'location',o.location) for o in h]
            for o in h: o.matrix_world=Matrix.Translation((x,y,0))@Matrix.Rotation(math.pi/2*(1 if sx==0 else -1),4,'Z')@Matrix.Scale(.8,4)@o.matrix_world
            for q in range(4): box((x-2.6+q*1.7,y+3.7,.35),(1.6,.06,.7),wht,.01)
    sciezka(lambda y:-2.5+.25*math.sin(y*.12),2.2,-20,110,n=200)
    zf=lambda x,y:gr((x+90)/180,(y+20)/300)[2]; las(420,-48,-13.5,-14,125,zf,sc=(1.2,2.0),daleko=True,odstep=1.9); las(420,21.5,60,-14,125,zf,sc=(1.2,2.0),daleko=True,odstep=1.9); trawa(500,-10,11,-14,24,sc=(1.6,2.6),omin=lambda x,y:-9.8<x<6.9)
    pikap((-2.5,8,0),.05); pikap((-2.4,29,0),.0,'#c8562f'); gory(210,h=56); mgla('#c3d3e0',55,330,.7)
    s.view_settings.exposure=1.1; cam((1,-30,26),(1,32,2),46)
# ---------- 3. droga kolei przy torach ----------
def droga():
    dwor('day'); s.render.resolution_percentage=int(pct*1.35)
    def gr(u,t):
        x=-40+80*u; y=-8+108*t
        z=0 if -6<x<7 else ((-6-x)*.9 if x<=-6 else (x-7)*.15)
        return (x,y,z+.15*noise.noise(Vector((x*.3,y*.3,5))))
    grid(gr,200,260,tx('trawa','#6f9a40','#4a6b2c')); zf=lambda x,y:gr((x+40)/80,(y+8)/108)[2]
    sciezka(lambda y:-1.6+.25*math.sin(y*.2),3.5,-8,96,zf,n=300,m=tx('ziemia','#a89a86','#6f6252'))
    kamyki(700,-3.4,.2,-6,16,zf,(.015,.07)); trawa(900,-7,8,-5.5,16,zf,lambda x,y:-3.3<x<.15 or .8<x<4.4,sc=(.7,1.5)); trawa(110,-1.9,-1.3,-1,30,zf,sc=(.25,.5))
    tory(2.6,-8,100)
    for k in range(10): cyl((5.6,2+k*9,2.8),.12,5.6,mat('#5a4334',.9),seg=10)
    for q in(-.4,.4): tube([(5.6+q,-6+j*9,5.3-(.35 if j%2 else 0)) for j in range(12)],.015,mat('#15151c',.6))
    box((-3.8,3.5,1.0),(.08,.06,2.0),mat('#cfd3d6',.4,.6),0); box((-3.8,3.45,1.95),(.9,.04,.6),mat('#f2f2ea',.6),.01)
    box((-3.8,3.42,1.95),(.8,.02,.12),mat('#c8302f',.6),0)
    drzewa(60,-40,-8,-6,100,lambda x,y:gr((x+40)/80,(y+8)/108)[2],sc=(1.1,1.8),omin=lambda x,y:x>-6.5); drzewa(40,8.5,40,8,60,sc=(1.1,1.8))
    gory(110,h=44); pikap((-1.7,9,0),.03,'#3a74c9')
    s.view_settings.exposure=.25; cam((-1.0,-6.5,1.6),(-.6,14,1.2),54)
# ---------- 4. sala sądowa ----------
def sad():
    world('#3a2a22',.4); pan=mat('#7a4a2a',.5,var=.3,bscale=4)
    box((0,3,-.02),(9,12,.04),tx('wykladzina','#8a3230','#742826'),0); box((0,6.2,2.2),(9,.2,4.6),pan,0); box((0,3,4.4),(9,12,.1),mat('#e6dcc6',.9),0)
    for sx in(-1,1): box((sx*3.6,3,2.2),(.2,12,4.6),pan,0)
    for i in range(11): box((-3.2+i*.64,6.08,2.0),(.05,.05,4.0),mat('#5a3420',.6),0)
    box((0,5.2,.75),(3.4,1.2,1.5),mat('#6a3e22',.5,var=.25,bscale=5),.03); box((0,4.58,1.2),(3.6,.1,.12),mat('#4a2a16',.5),.01)
    box((0,5.2,1.52),(3.6,1.3,.06),mat('#5a3420',.4),.01)
    flaga((1.3,5.7,0),h=3.0,s=.6,yaw=0)
    box((0,5.6,2.1),(.9,.5,1.3),mat('#3a2a2a',.6),.06)   # fotel sędziego
    for x in(-2.2,2.2): box((x,1.6,.5),(1.6,.5,1.0),pan,.02); box((x,1.6,1.02),(1.7,.6,.05),mat('#5a3420',.4),.01)
    for x in(-3.0,-1.4,1.4,3.0): box((x,-.6,.45),(1.3,.45,.9),pan,.02)
    lathe([(.0,0),(.12,0),(.1,.3),(.0,.32)],brass,(1.2,5.0,1.55));
    for x in(-1.4,1.4): lathe([(.02,.2),(.25,0)],mat('#d9a441',.4),(x,3,4.1)); ball((x,3,4.1),.08,mat('#ffe2a8',1,emit=20),seg=12)
    light('AREA',(-2.5,-1,3.5),(0,4,1),'#ffe2c0',220,2); light('AREA',(0,3,4.2),(0,3,0),'#ffe9cc',160,3)
    s.view_settings.exposure=.55; cam((0,-2.6,1.55),(0,5,1.5),54)
# ---------- 5. tory i stojące wagony, mgła ----------
def wagony():
    dwor('dawn' if not name.endswith('kolo') else 'dawn')
    box((0,10,-.02),(80,60,.04),tx('trawa','#7a9048','#4d5f2e'),0); trawa(1700,-5,5,-7.2,-2.0,sc=(.35,.8)); kamyki(600,-6,6,-3.0,-1.6,r=(.02,.09),zf=lambda x,y:.02)
    tory(0,-30,30,rot=math.pi/2,z=0)
    for k,c in enumerate(['#7a3a2a','#5a4a3a','#3a5a6a','#7a3a2a']): wagon((-21+k*14.2,0,0),math.pi/2,c)
    gruz(10,-6,6,-3,-1.8,-.15)
    m=mat('#e6e2e8',1,alpha=.28)
    for k in range(4): box((0,6+k*4,3),(90,.05,8),m,0)
    for i in range(6):
        h=capture(lambda c=SID[i]:domek(c)); [setattr(o,'location',o.location) for o in h]
        for o in h: o.matrix_world=Matrix.Translation((-14+i*6.2,16,0))@o.matrix_world
    las(40,-24,24,23,40,sc=(1.3,2.2)); gory(95,h=40)
    light('AREA',(0,-6,.8),(0,0,.6),'#ffd2b0',60,4)
    s.view_settings.exposure=.85; 
    if name.endswith('blisko'): c_=cam((0,-9.5,.55),(0,2,.735),23.4)
    else: cam((0,-9.5,.55),(0,2,1.25),54)
# ---------- 6. bar Johna ----------
def bar():
    noc=name.endswith('night'); world('#2a1a22',.4); dk=mat('#6a3e22',.45,var=.3,bscale=4,coat=.3)
    for i in range(-7,8):
        for j in range(-2,12): box((i*.6,j*.6,-.02),(.59,.59,.04),mat('#2a2a2e' if (i+j)%2 else '#d9d2c2',.4,coat=.3),0)
    box((0,5.2,1.6),(8,.2,3.4),mat('#5a3a2a',.8,var=.2,bscale=3),0); box((0,2,3.2),(8,10,.1),mat('#3a2a22',.9),0)
    for sx in(-1,1): box((sx*3.6,2,1.6),(.2,10,3.4),mat('#6a4a32',.8,var=.2,bscale=3),0)
    for i in range(14): box((-3.4+i*.52,5.08,1.6),(.04,.04,3.2),mat('#4a2a1a',.7),0)
    box((0,3.3,.55),(5.2,.7,1.1),dk,.03); box((0,3.25,1.12),(5.4,.85,.07),mat('#4a2a16',.25,coat=.8),.02)
    for x in(-2,-1,0,1,2): cyl((x,2.55,.38),.04,.76,st,seg=10); cyl((x,2.55,.8),.22,.1,mat('#c8302f',.5,sheen=.4),seg=20)
    for z in(1.5,1.95): box((0,5.0,z),(4.8,.35,.04),mat('#4a2a16',.5),.01)
    for z in(1.5,1.95):
        for i in range(16): cyl((-2.2+i*.29,5.0,z+.17),.05,.3,mat(random.choice(['#3f7a4a','#8a5a2a','#c9a24a','#5a2a1a','#9fc4b8']),.1,coat=1,trans=.3),seg=10)
    card(T+'neon_bar.png',(0,5.08,2.3),.7,emit=6 if noc else 3)
    light('POINT',(0,4.6,2.6),None,'#ff4a5a',60,.3)
    box((2.5,5.0,.9),(.8,.35,1.8),mat('#b8b0a4',.4,.5),.04); box((2.5,4.82,1.3),(.6,.02,.5),mat('#ffcf73',.3,emit=2),0)   # szafa grająca
    box((-2.8,3.0,1.3),(.4,.3,.3),mat('#2a2a2e',.5),.02)   # kasa
    for x in(-1.4,1.4): lathe([(.02,.2),(.25,0)],mat('#2f5f3a',.4),(x,2.5,2.9)); ball((x,2.5,2.92),.07,mat('#ffe2a8',1,emit=18),seg=12); light('POINT',(x,2.5,2.75),None,'#ffc27a',70,.1)
    for x in(-2.5,2.5): cyl((x,.5,.36),.4,.04,mat('#4a2a16',.4),seg=24); cyl((x,.5,.18),.04,.36,st,seg=8)
    light('AREA',(-2,-1.5,2.5),(0,3,1),'#ffe0c0',90,2)
    s.view_settings.exposure=.55; cam((0,-1.9,1.55),(0,5,1.35),56)
# ---------- 7. urząd stanowy ----------
def urzad():
    world('#c8ccd0',.5)
    for i in range(-7,8):
        for j in range(-2,14): box((i*.5,j*.5,-.02),(.49,.49,.04),mat('#b8ad94' if (i+j)%2 else '#9a8f78',.4,coat=.2),0)
    box((0,6.2,1.6),(9,.2,3.4),mat('#d9d2bf',.85,var=.08,bscale=3),0); box((0,6.1,.5),(9,.06,1.0),mat('#7a6a52',.7),0)
    for sx in(-1,1): box((sx*3.6,3,1.6),(.2,10,3.4),mat('#cfc8b4',.85,var=.08,bscale=3),0)
    box((0,3,3.2),(9,10,.1),mat('#ecebe4',.9),0)
    for x in(-1.6,1.6): box((x,3,3.13),(.4,2.6,.05),mat('#ffffff',1,emit=5),0)
    card(T+'s_urzad.png',(0,6.08,2.4),.5,emit=.3)
    for x in(-2.2,2.2):
        box((x,6.05,1.6),(1.2,.06,1.1),mat('#bfe0f0',.1,emit=1.2),0)
        for k in range(9): box((x,6.0,1.12+k*.12),(1.25,.03,.04),mat('#e8e4da',.6),0)
    box((0,3.9,.72),(2.2,1.0,.06),mat('#6a4a2a',.4,coat=.4),.01);
    for sx in(-1,1): box((sx*.9,3.9,.36),(.4,.95,.7),mat('#5a3e22',.5),.02)
    for k in range(5): box((-.55+random.uniform(-.05,.05),3.8,.78+k*.05),(.42,.3,.05),mat('#f3efe4',.7),.004,(0,0,random.uniform(-.2,.2)))
    for k in range(8): box((.65,3.95,.78+k*.05),(.4,.3,.05),mat('#efe8d4',.7),.004,(0,0,random.uniform(-.3,.3)))
    box((0,4.4,1.0),(.6,.5,.9),mat('#3a3a44',.6),.08)
    cyl((-.2,3.6,.82),.05,.14,mat('#e2483d',.5)); box((.2,3.6,.77),(.25,.15,.06),mat('#2a2a2e',.4),.02)
    for x in(-3.0,2.9):
        box((x,5.4,.75),(.55,.65,1.5),mat('#7a8288',.4,.5),.02)
        for z in(.35,.75,1.15): box((x,5.06,z),(.45,.03,.3),mat('#8a9298',.3,.6),.01)
    flaga((-1.95,5.6,0),h=2.15,s=.55)
    light('AREA',(-2.5,-1,2.8),(0,4,1),'#f0f4ff',140,2); light('AREA',(0,3,3.1),(0,3,0),'#fff6e6',140,3)
    s.view_settings.exposure=.45; cam((0,-1.8,1.55),(0,6,1.3),56)
# ---------- 8. przyczepa Johna nocą ----------
def przyczepa():
    dwor('night')
    box((0,10,-.02),(80,60,.04),tx('trawa','#4a7040','#2c4526'),0); sr=lambda y:1.2+.25*math.sin(y); sciezka(sr,1.3,-11,4.3)
    trawa(1500,-7,7,-9.5,4.2,omin=lambda x,y:abs(x-sr(y))<.7 or (abs(x-1.2)<1 and y>2.6),sc=(.8,1.6)); kamyki(160,.4,2,-9.5,4)
    for k in range(3): box((1.2,3.9-k*.35,.42-k*.14),(1.3,.4,.14),mat('#6a4a2a',.8),.01)
    ball((2.05,4.25,2.35),.09,mat('#ffe2a8',1,emit=22),seg=14); light('POINT',(2.05,3.9,2.3),None,'#ffc27a',140,.12)
    pikap((-3.6,1.2,0),1.2,'#c8302f')
    w=mat('#ffcf73',.3,emit=6,emitc='#ffb84a'); b=mat('#e8e2d0',.5,var=.1,bscale=3)
    box((0,6,1.6),(9.5,3.2,2.4),b,.25); box((0,4.38,1.25),(9.5,.03,.25),mat('#3a74c9',.5),0); box((0,4.38,1.65),(9.5,.03,.12),mat('#c8302f',.5),0)
    for x in(-3,-.6,2.6): box((x,4.37,2.1),(1.3,.04,.8),w,0); light('POINT',(x,4.8,2.1),None,'#ffb85a',40,.3)
    box((1.2,4.36,1.4),(.95,.05,1.95),mat('#7a4a2a',.6),.02); box((1.2,4.33,1.85),(.5,.03,.55),w,0); ball((1.52,4.32,1.35),.04,brass,seg=10)
    for x in(-3.5,3.5): box((x,6,.3),(.3,2.6,.6),mat('#5a5a5a',.8),.02)
    flaga((3.6,3.4,0),h=4.6,s=.8)
    cyl((-4.8,4.8,.45),.3,.9,mat('#8a8e94',.5,.6))
    drzewa(36,-22,22,11,34,sc=(1.2,2.0)); gory(80,h=30,noc=True)
    for i in range(40): ball((random.uniform(-60,60),140,random.uniform(30,120)),.3,mat('#ffffff',1,emit=30),seg=6)
    light('AREA',(-6,-4,5),(0,5,1),'#9fb4ff',300,4)
    s.view_settings.exposure=.7; cam((-.5,-11,1.7),(0,6,2.6),54)
# ---------- 9. wnętrze przyczepy: stolik z lampką ----------
def wnetrze():
    world('#1a1a2a',.3); pan=mat('#8a5a34',.55,var=.3,bscale=4)
    box((0,2,-.02),(5,6,.04),mat('#6a6a3a',.98,bump=.9,bscale=70,var=.14),0); box((0,2.6,1.2),(5,.1,2.4),pan,0); box((0,1.5,2.3),(5,5,.1),mat('#d9d0bc',.9),0)
    for i in range(10): box((-2.2+i*.48,2.54,1.2),(.03,.03,2.4),mat('#6a4020',.7),0)
    for sx in(-1,1): box((sx*1.6,1.5,1.2),(.1,5,2.4),pan,0)
    box((.7,2.53,1.45),(.9,.04,.7),mat('#1a2a5a',.1,emit=.4,coat=1),0); [box((.7+q*.45,2.5,1.45),(.05,.05,.75),wht,.01) for q in(-1,0,1)]
    box((0,1.9,.72),(1.6,.8,.05),mat('#c9b48a',.3,coat=.5),.01); cyl((0,1.9,.36),.05,.72,st)
    box((-.15,1.75,.755),(.3,.21,.01),mat('#fbf6e8',.8),.002,(0,0,.1)); box((.25,1.8,.755),(.24,.12,.01),mat('#f0e6cc',.8),.002,(0,0,-.2))
    cyl((-.6,2.05,.76),.09,.03,brass); cyl((-.6,2.05,.95),.012,.38,brass); lathe([(.17,0),(.09,.15)],mat('#2f6f4a',.3,coat=.8,emit=.9),(-.6,2.05,1.08)); light('POINT',(-.6,2.0,1.06),None,'#ffc979',40,.05)
    cyl((.55,2.1,.8),.04,.12,mat('#e6e2d8',.4)); box((.5,1.6,.76),(.12,.08,.02),mat('#c8302f',.5),.003)
    for i in range(17):
        for j in range(6): box((-.8+(i+.5)*.0941,1.49,.695-(j+.5)*.098),(.0941,.012,.098),_mat('#c8453a' if (i+j)%2 else '#f0e6d2',.85),0)
    for k in range(3): box((-.95+k*.24,2.53,1.62+(k%2)*.12),(.2,.02,.26),_mat(['#d9c9a0','#8fa9c9','#e6dcc0'][k],.7),.006)
    box((-1.1,2.3,.45),(.7,.4,.9),mat('#6a4a32',.6),.02)
    light('AREA',(1,-1,1.8),(0,2,.8),'#8fa0d8',30,1.5)
    s.view_settings.exposure=.85; cam((0,-.6,1.35),(0,2.5,.95),54)
# ---------- 10. poczta ----------
def poczta():
    world('#c8b898',.4)
    for i in range(-7,8):
        for j in range(-2,10): box((i*.5,j*.5,-.02),(.49,.49,.04),mat('#c9b8a0' if (i+j)%2 else '#8a6a4a',.4,coat=.2),0)
    box((0,4.4,1.6),(8,.2,3.4),mat('#e2d6bc',.85,var=.08,bscale=3),0); box((0,2,3.2),(8,8,.1),mat('#efe8d8',.9),0)
    for sx in(-1,1): box((sx*3.4,2,1.6),(.2,8,3.4),mat('#d8ccb0',.85),0)
    box((0,2.6,.55),(4.6,.6,1.1),mat('#6a4a2a',.5,var=.25,bscale=5),.03); box((0,2.55,1.13),(4.8,.75,.06),mat('#4a2e18',.3,coat=.6),.02)
    for x in range(-4,5):
        for z in range(5): box((x*.36,4.28,1.3+z*.3),(.32,.04,.26),mat('#c9a24a',.25,.9),.01); ball((x*.36+.1,4.25,1.3+z*.3),.02,mat('#2a2a2a',.4),seg=8)
    card(T+'s_poczta.png',(0,4.28,2.85),.32,emit=.3)
    box((-1.6,2.5,1.25),(.4,.3,.18),mat('#8a9298',.3,.7),.02); cyl((-1.6,2.5,1.38),.16,.02,mat('#c9ced2',.3,.8))
    for k in range(4): box((1.4+k*.05,2.5,1.17+k*.03),(.4,.25,.03),mat('#f3efe4',.7),.004,(0,0,random.uniform(-.3,.3)))
    box((2.6,3.2,.6),(.7,.6,1.2),mat('#2f4f8a',.5),.05); box((2.6,2.88,.95),(.5,.03,.08),mat('#f2e6c8',.6),0)
    light('AREA',(-2,-1,2.8),(0,3,1),'#fff0dc',120,2); light('AREA',(0,2,3.1),(0,2,0),'#fff2d8',120,2.5)
    s.view_settings.exposure=.45; cam((0,-1.8,1.5),(0,4,1.5),56)
# ---------- 11. błotnista uliczka w grudniu ----------
def uliczka():
    dwor('grey')
    grid(lambda u,t:(-4+8*u,-10+80*t,.03*noise.fractal(Vector((u*9,t*50,1)),1,2,5)),120,500,tx('ziemia','#8a7458','#54442f',coat=.25,rough=.55)); kamyki(700,-3.9,3.9,-4,16,r=(.02,.08))
    trawa(700,-6,-3.4,-3,22,sc=(.7,1.4),kol=('#8a8a4a','#a59a55','#6b6f3a'),kwiaty=False); trawa(500,3.6,6,-3,22,sc=(.7,1.4),kol=('#8a8a4a','#a59a55','#6b6f3a'),kwiaty=False)
    for sx in(-1,1): box((sx*14,20,-.03),(20,80,.04),tx('trawa','#8a8a55','#5f5f3a'),0)
    for i in range(5):
        for sx in(-1,1):
            h=capture(lambda c=SID[(i*2+(sx>0))%6]:domek(c)); [setattr(o,'location',o.location) for o in h]
            for o in h: o.matrix_world=Matrix.Translation((sx*7.0,3+i*8+(3 if sx>0 else 0),0))@Matrix.Rotation(-sx*math.pi/2,4,'Z')@o.matrix_world
    for i in range(8): box((4.2*(1 if i%2 else -1),2+(i//2)*8,.5),(.08,3.8,1.0),mat('#8a7a6a',.9),0)
    pikap((1.4,5.5,0),math.pi+.15,'#7a8a9a')
    drzewa(40,-20,20,44,62,jesien=True,sc=(1.2,2)); gory(100,h=42,jesien=True)
    s.view_settings.exposure=.35; cam((-.4,-5,1.6),(0,14,1.6),54)
# ---------- 12. sala konferencyjna ----------
def konferencja():
    world('#2a3048',.4); s.render.resolution_percentage=int(pct*1.35)
    box((0,3,-.02),(9,12,.04),tx('wykladzina','#4a5f8a','#40537c'),0); grid(lambda u,t:(-4.2+8.4*u,5.42+.07*math.sin(u*8.4*9)+.02*math.sin(u*31),3.7*t),420,8,tx('wykladzina','#35568c','#223a63'))
    box((0,5.3,.1),(8.4,.05,.2),mat('#7a4a2a',.5),.01); box((0,5.28,3.3),(8.4,.12,.3),mat('#7a4a2a',.5),.01)
    cyl((-.1,5.3,2.55),.42,.05,brass,(math.pi/2,0,0)); cyl((-.1,5.27,2.55),.35,.04,_mat('#2f4f7a',.6),(math.pi/2,0,0)); [ball((-.1+.26*math.cos(k*.7854),5.24,2.55+.26*math.sin(k*.7854)),.035,wht,seg=10) for k in range(8)]; ball((-.1,5.23,2.55),.11,brass,(1,.3,1),seg=20); box((0,3,3.6),(9,12,.1),mat('#d9d6cc',.9),0)
    for sx in(-1,1): box((sx*3.8,3,1.8),(.2,12,3.8),mat('#c9c4b4',.85),0)
    box((0,4.2,.75),(2.4,.7,.06),mat('#6a4a2a',.4,coat=.4),.01); box((0,4.25,.38),(2.3,.6,.7),mat('#e8e2d0',.8),.02)
    for i in range(9):
        a=-.6+i*.15; tube([(a*1.2,3.9+abs(a)*.2,.8),(a*.6,4.0,1.05),(a*.25,4.05,1.28)],.012,mat('#2a2a2e',.5))
        ball((a*.25,4.05,1.3),.045,mat(random.choice(['#2a2a2e','#8a8e94','#c8302f']),.4,.5),seg=12)
    card(T+'plansza.png',(1.12,5.15,1.1),1.15,emit=.25); [cyl((1.12+q,5.2,.55),.02,1.1,st) for q in(-.5,.5)]
    for x in(-2.6,-1.6): flaga((x,5.3,0),h=2.6,s=.6)
    for x in(-2.4,-.8,.8,2.4): box((x,1.6,.42),(1.2,.45,.12),mat('#7a8296',.6),.02); box((x,1.8,.7),(1.2,.08,.6),mat('#7a8296',.6),.02)
    for x in(-1.4,1.4): lathe([(.02,.2),(.25,0)],mat('#8a8e94',.4,.6),(x,3,3.4)); ball((x,3,3.42),.07,mat('#ffe2a8',1,emit=18),seg=12)
    light('SPOT',(0,-1,3.2),(0,4.2,1.2),'#fff6e6',600,.3); light('AREA',(0,3,3.5),(0,3,0),'#eef2ff',120,3)
    s.view_settings.exposure=.5; cam((0,-2.0,1.55),(0,5,1.35),54)
# ---------- 13. szosa nad budową ----------
def szosa():
    dwor('day')
    def gr(u,t):
        x=-40+150*u; y=-8+158*t
        if x<4: z=0
        elif x<12: z=-(x-4)*1.1
        else: z=-8.8
        return (x,y,z+(0 if -4.2<x<3.6 else .2*noise.noise(Vector((x*.2,y*.2,7)))))
    grid(gr,200,260,tx('trawa','#6f9a40','#4a6b2c')); zf=lambda x,y:gr((x+40)/150,(y+8)/158)[2]
    trawa(700,-9,-3.9,-4,24,sc=(.8,1.6)); trawa(300,3.0,4.0,-4,24,sc=(.7,1.2)); kamyki(500,-4.1,-3.3,-5,25,r=(.02,.07)); kamyki(300,2.7,3.1,-5,25,r=(.02,.06))
    box((-.5,40,.03),(6.5,100,.06),mat('#3f4350',.85,bump=.3,bscale=20,var=.1),0)
    for i in range(30): box((-.5,-6+i*3.6,.065),(.12,1.7,.012),mat('#f2d25a',.7),0)
    for k in range(25): box((3.2,-6+k*4,.4),(.15,.15,.8),mat('#8a8e94',.4,.6),.01)
    for x in(-3.45,2.55): box((x,40,.062),(.12,100,.008),mat('#e8e4d8',.7),0)
    box((3.25,40,.65),(.05,100,.3),mat('#c9ced2',.3,.8),.01)
    
    box((20,24,-8.2),(14,3.6,.4),mat('#c9c4ba',.85,bump=.4,bscale=25),.04); box((20,24,-8.9),(1.6,1.0,1.4),mat('#b8b3aa',.9),.02)
    cyl((15,20,-7.6),.7,1.4,mat('#e8a02a',.5,coat=.3),(math.radians(60),0,0),r2=.35,seg=24)
    las(60,-40,-6.5,2,80,sc=(1.2,1.9),odstep=2.5); las(260,25,78,8,110,lambda x,y:-8.8,sc=(1.4,2.4),daleko=True); gory(120,h=36)
    car=pikap((1.2,2.0,0),.05,'#7a2a2a')
    s.view_settings.exposure=.25; cam((-2.6,-6,2.4),(6,16,-3.5),54)
# ---------- 14. nowy most w Dzień Niepodległości ----------
def most():
    dwor('summer')
    con=mat('#c9c4ba',.85,bump=.4,bscale=25,var=.1)
    box((0,30,-.2),(4.4,80,.4),con,.03); box((0,30,.004),(3.7,80,.012),tx('asfalt','#8b8c8e','#5e6064'),0)
    for k in range(26): box((0,-7+k*3,.014),(.12,1.5,.008),mat('#f2d25a',.7),0)
    for k in range(9): box((0,-6+k*9,.013),(4.2,.06,.01),_mat('#3a3a3a',.8),0)
    for sx in(-1,1): box((sx*1.72,30,.012),(.09,80,.008),mat('#f3efe4',.7),0); [box((sx*1.98,-8+k*2.5,.36),(.03,.05,.7),_mat('#8a857c',.9),0) for k in range(20)]
    for sx in(-1,1):
        box((sx*2.1,30,.35),(.22,80,.7),con,.02)
        for k in range(10): flaga((sx*2.1,1.5+k*3.2,.7),h=1.4,s=.5)
    woda(-80,80,-10,120,-5)
    def gr(u,t):
        x=-60+120*u; y=-10+130*t
        return (x,y,-4.8+(max(0,y-48)*.6)+.6*noise.noise(Vector((x*.1,y*.1,2))))
    grid(gr,100,100,tx('trawa','#6f9a40','#4a6b2c'))
    for y in(12,26,40): box((0,y,-2.6),(1.6,1.2,4.4),con,.03)
    for sx in(-1,1): cyl((sx*2.6,6,2.0),.06,4.0,mat('#cfd3d6',.3,.8),seg=10)
    card(T+'baner4.png',(0,6,2.9),1.0,emit=.3)
    las(260,-40,40,50,119,lambda x,y:gr((x+60)/120,(y+10)/130)[2],sc=(1.3,2.2),omin=lambda x,y:abs(x)<3 and y<53,odstep=1.7); gory(150,h=46)
    s.view_settings.exposure=.25; cam((0,-4.5,1.55),(0,14,1.2),54)
