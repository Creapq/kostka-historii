# Miejsca do filmu „huescar”: Huéscar (Andaluzja, koło Granady), 1981 i 1809. Białe domy, dachówka, sierra z sosnami, gaje oliwne.
# Plik wczytuje tla/miejsca.py: są tu box, cyl, ball, tube, lathe, mat, light, cam, card, grid, skycard, capture, inst, hide oraz detal.py (tx, las, gory_las, trawa, kamyki, sciezka, mgla).
_mat=mat
def dwor(pora='day'):
    global FAR; FAR=150
    if pora=='dawn': world('#e0b49a',.8); light('SUN',(-34,-22,18),(0,20,0),'#ffc890',4.0,.03)
    elif pora=='mgla': world('#c8ccd2',1.1); light('SUN',(-20,-30,40),(0,20,0),'#eef0f4',1.0,.3)
    elif pora=='dusk': world('#c98a9a',.7); light('SUN',(-60,30,14),(0,10,0),'#ffa766',3.0,.03)
    else: world('#a8d4f5',.95); light('SUN',(-30,-25,40),(0,20,0),'#fff0d2',4.4,.02)
    skycard({'dawn':'sky_swit','mgla':'sky_szare','dusk':'sky_dusk'}.get(pora,'sky_day'),1.0)
def sierra(y=90,h=40,seed=2.2,mg=('#d9d6cc',26,230,.6)):   # suche wzgórza z sosnami, trzy grzbiety coraz dalej
    gory_las(y*.62,h*.45,30,seed,krok=6.5,iglaste=.8,kol='#8a7a52'); gory_las(y*1.05,h*.9,55,seed+4,krok=7.5,sc=(2.2,3.4),iglaste=.85,kol='#7a6a4a')
    gory_las(y*1.8,h*1.8,80,seed+9,krok=10,sc=(3.6,5.2),iglaste=.9,kol='#6a6050'); mgla(*mg)
TYNK=lambda c='#f4f1e8':tx('tynk',c,'#d9d2c2',sc=1.3)
DACH=lambda:tx('gont','#b8643a')
def okno(x,y,z,w=.7,h=.9,krata=True,lit=False):
    box((x,y,z),(w+.14,.12,h+.14),tx('drewno','#5a3a24',ax='z'),.01)
    box((x,y-.03,z),(w,.1,h),mat('#ffcf73',.3,emit=3) if lit else mat('#2a3440',.08,coat=1),0)
    for sx in(-1,1): box((x+sx*(w*.5+.2),y-.08,z),(.36,.05,h+.1),tx('drewno','#2f6a4a',ax='z'),.01)   # okiennice
    if krata:
        for k in range(5): cyl((x-w*.4+k*w*.2,y-.14,z),.012,h+.06,mat('#1e1c1c',.5,.6),seg=6,bev=0)
        for q in(-.3,.3): cyl((x,y-.14,z+q*h),.012,w,mat('#1e1c1c',.5,.6),(0,math.pi/2,0),seg=6,bev=0)
    box((x,y-.12,z-h*.5-.1),(w+.3,.3,.08),TYNK('#ece6d8'),.01)
def doniczki(x,y,z,n=3,par=None):
    for k in range(n):
        cyl((x+k*.32,y,z),.11,.2,mat('#b85a32',.8),r2=.14,seg=16,par=par)
        for i in range(6): ball((x+k*.32+random.uniform(-.08,.08),y+random.uniform(-.06,.06),z+.16+random.uniform(0,.08)),.06,mat(random.choice(['#d62a3a','#e8506a','#3f8a3a','#4f9a3c']),.7),seg=8,par=par)
def dom(c='#f4f1e8',w=6,d=6,h=3.2,okna=2,drzwi=True,lit=False,pietro=False):
    """Biały dom andaluzyjski: tynk, dach z dachówki, okna z kratą i okiennicami (front w -y)."""
    H=h*(2 if pietro else 1); box((0,0,H/2),(w,d,H),TYNK(c),.04)
    box((0,-d/2-.01,.35),(w+.02,.04,.7),tx('tynk','#b8a88a','#8a7a62'),0)   # brudny cokół
    # dach dwuspadowy: kalenica w środku, okap na zewnątrz (dodatni obrót!), pod nim trójkątny szczyt z tynku
    a=math.radians(17); up=(w/2)*math.tan(a)
    for sx in(-1,1): box((sx*(w*.25+.12),0,H+up/2-.12*math.tan(a)+.1),((w/2+.3)/math.cos(a),d+.5,.14),DACH(),.02,(0,sx*a,0))
    box((0,0,H+up+.16),(.24,d+.52,.12),DACH(),.03)
    q=w/2-.01; me=D.meshes.new('szczyt'); me.from_pydata([(-q,-d/2,H-.05),(q,-d/2,H-.05),(0,-d/2,H+up),(-q,d/2,H-.05),(q,d/2,H-.05),(0,d/2,H+up)],[],[(0,1,2),(4,3,5)]); o=D.objects.new('szczyt',me); bpy.context.collection.objects.link(o); fin(o,TYNK(c),False)
    for i in range(okna): okno(-w/2+(i+.5)*w/okna+(.4 if drzwi and i==okna-1 else 0),-d/2-.06,H-1.5 if pietro else 1.6,lit=lit)
    if pietro:
        for i in range(okna): okno(-w/2+(i+.5)*w/okna,-d/2-.06,1.5,lit=lit)
        box((0,-d/2-.4,h+.05),(w*.4,.8,.1),mat('#2a2828',.5,.5),.01)
        for k in range(9): cyl((-w*.2+k*w*.05,-d/2-.78,h+.5),.012,.8,mat('#1e1c1c',.5,.6),seg=6,bev=0)
    if drzwi: box((w*.12,-d/2-.04,1.1),(1.0,.08,2.2),tx('drewno','#6a3e22',ax='z'),.02); ball((w*.12+.35,-d/2-.1,1.05),.04,brass,seg=10)
def miasto(n=60,x0=-40,x1=40,y0=30,y1=90,omin=None,lit=False):   # dachy białego miasteczka w oddali
    hs=[capture(lambda c=c,w=w,p=p:dom(c,w,6,3.2,2,True,lit,p)) for c,w,p in(('#f4f1e8',6,False),('#efe6d2',7,True),('#f6f3ea',5,False),('#ead9b8',6,True))]; [hide(h) for h in hs]
    k=0; y=y0
    while y<y1:
        x=x0+random.uniform(0,3)
        while x<x1:
            if not(omin and omin(x,y)):
                h=hs[k%4]; k+=1; [setattr(o,'hide_render',False) for o in h]; inst(h,(x,y,0),random.choice([0,0,math.pi/2]),random.uniform(.9,1.1)); [setattr(o,'hide_render',True) for o in h]
            x+=random.uniform(6.5,8.5)
        y+=random.uniform(7,9)
def wieza_kosciola(x,y,s=1.0):
    kam=tx('beton','#d9c09a','#a88f6a',sc=.8)
    box((x,y,9*s),(5*s,5*s,18*s),kam,.06); box((x,y,18.6*s),(5.6*s,5.6*s,1.2*s),kam,.05)
    box((x,y,21*s),(4.6*s,4.6*s,3.4*s),kam,.05)
    box((x,y-2.32*s,21*s),(1.5*s,.1*s,2.4*s),mat('#2a2420',.9),0)
    box((x,y,23.1*s),(5.2*s,5.2*s,.8*s),kam,.04)
    cyl((x,y,25.2*s),2.6*s,3.4*s,DACH(),r2=.15*s,seg=4,bev=0); ball((x,y,27*s),.25*s,brass,seg=12)
    box((x+8*s,y+4*s,6*s),(10*s,16*s,12*s),kam,.06); box((x+8*s,y+4*s,12.8*s),(10.4*s,16.4*s,1.4*s),DACH(),.03)
def oliwki(n,x0,x1,y0,y1,zf=lambda x,y:0,omin=None,sc=(.55,.8)): las(n,x0,x1,y0,y1,zf,False,sc,iglaste=0,omin=omin,odstep=2.4)
def ziemia(x0=-60,x1=60,y0=-10,y1=200,c='#b89a6a',zf=None):
    grid(lambda u,t:(x0+(x1-x0)*u,y0+(y1-y0)*t,(zf or (lambda x,y:.08*noise.noise(Vector((x*.3,y*.3,1)))))(x0+(x1-x0)*u,y0+(y1-y0)*t)),120,160,tx('ziemia',c,'#7a6040',sc=.8))
def traktor(loc,rot=0,c='#c8302f'):
    """Traktor z lat 70.: maska, duże tylne koła, siedzenie, rura wydechowa (przód w -y)."""
    P=D.objects.new('tr',None); bpy.context.collection.objects.link(P); P.location=loc; P.rotation_euler=(0,0,rot)
    b=mat(c,.35,coat=.5); g=mat('#1c1c1e',.85); fe=mat('#d8d4cc',.4,.6)
    box((0,-.6,1.05),(.8,1.9,.75),b,.08,par=P); box((0,-1.58,1.0),(.84,.1,.6),mat('#2a2a2a',.6,.4),.02,par=P)
    for k in range(6): box((0,-1.64,.78+k*.09),(.7,.03,.03),fe,0,par=P)
    box((0,.7,.95),(1.0,.8,.6),b,.06,par=P); box((0,.85,1.45),(.5,.4,.12),mat('#2a2a2a',.7),.03,par=P); box((0,1.05,1.75),(.5,.08,.5),mat('#2a2a2a',.7),.03,par=P)
    tube([(0,.3,1.3),(0,.05,1.75),(.05,-.05,1.9)],.025,mat('#2a2a2a',.4,.6),par=P); cyl((0,-.05,1.92),.18,.04,mat('#2a2a2a',.4,.6),seg=20,par=P)
    tube([(.3,-1.1,1.4),(.3,-1.1,2.3)],.04,mat('#3a3a3a',.4,.7),par=P)
    for sx in(-1,1):
        cyl((sx*.82,.75,.72),.72,.38,g,(0,math.pi/2,0),seg=36,par=P); cyl((sx*.95,.75,.72),.36,.06,mat(c,.4),(0,math.pi/2,0),seg=24,par=P)
        for k in range(14): a=k*math.pi/7; box((sx*.82,.75+.72*math.cos(a),.72+.72*math.sin(a)),(.4,.12,.06),g,.01,(a,0,0),par=P)
        box((sx*.82,.75,1.48),(.46,.9,.06),b,.02,par=P)
        cyl((sx*.6,-1.25,.4),.4,.22,g,(0,math.pi/2,0),seg=28,par=P); cyl((sx*.72,-1.25,.4),.2,.05,mat(c,.4),(0,math.pi/2,0),seg=20,par=P)
        ball((sx*.3,-1.62,1.2),.08,mat('#fff6d0',.2,emit=1.5),seg=12,par=P)
    return P
def autobus(loc,rot=0,c='#e8e2d0',pas='#c8302f'):
    P=D.objects.new('bus',None); bpy.context.collection.objects.link(P); P.location=loc; P.rotation_euler=(0,0,rot)
    b=mat(c,.35,coat=.6)
    box((0,0,1.75),(2.5,11.5,2.7),b,.18,par=P); box((0,0,1.25),(2.52,11.5,.3),mat(pas,.4,coat=.4),0,par=P)
    for k in range(7): box((1.26,-4.5+k*1.45,2.35),(.04,1.3,.9),mat('#3a4a5a',.05,coat=1),0,par=P); box((-1.26,-4.5+k*1.45,2.35),(.04,1.3,.9),mat('#3a4a5a',.05,coat=1),0,par=P)
    box((0,-5.76,2.3),(2.2,.04,1.1),mat('#4a5a6a',.05,coat=1),0,par=P); box((0,-5.78,3.0),(1.6,.03,.22),mat('#1a1a1a',.6),0,par=P)
    for sx in(-1,1): ball((sx*.9,-5.78,.85),.13,mat('#fff6d0',.2,emit=2),seg=14,par=P)
    box((0,-5.8,.65),(2.5,.12,.3),st,.03,par=P)
    for y in(-3.6,3.4):
        for sx in(-1,1): cyl((sx*1.15,y,.52),.52,.32,mat('#1e1e22',.8),(0,math.pi/2,0),seg=28,par=P); cyl((sx*1.3,y,.52),.25,.03,st,(0,math.pi/2,0),seg=18,par=P)
    return P
def maszt(x,y,h,flag,z=0,s=1.0):
    cyl((x,y,z+h/2),.03,h,mat('#cfd3d6',.3,.8),seg=10); ball((x,y,z+h+.03),.06,brass,seg=10)
    card(T+flag+'.png',(x+.6*s,y,z+h-.85*s),.8*s,emit=.15,rough=.9)
# ---------- 1. kuchnia, rano ----------
def kuchnia():
    world('#2a2228',.4); kaf=imgmat(T+'azulejo.png',rough=.4)
    for i in range(-6,7):
        for j in range(-2,9): box((i*.4,j*.4,-.02),(.395,.395,.04),mat('#b8442e' if (i+j)%2 else '#c9563a',.6,var=.15,bscale=6),0)
    box((0,3.0,1.6),(5,.2,3.2),TYNK('#f2ead8'),0); box((0,1.0,3.1),(5,5,.1),TYNK('#efe6d2'),0)
    for z in(0,.4,.8):   # pas kafli
        for x in(-1.6,-.8,0,.8,1.6): card(T+'azulejo.png',(x,2.88,z),.4,m=kaf)
    for sx in(-1,1): box((sx*2.2,1,1.6),(.2,5,3.2),TYNK('#eee4cc'),0)
    # okno na ulicę
    box((.55,2.9,1.75),(1.2,.06,1.1),mat('#fff4dc',.3,emit=4),0); [box((.55+q*.6,2.86,1.75),(.06,.05,1.15),tx('drewno','#2f6a4a',ax='z'),.01) for q in(-1,0,1)]; [box((.55,2.86,1.75+q*.55),(1.24,.05,.06),tx('drewno','#2f6a4a'),.01) for q in(-1,0,1)]
    doniczki(.12,2.82,1.24,3)
    # półka z talerzami i garnki
    box((-1.2,2.82,2.05),(1.3,.3,.05),tx('drewno','#7a5a3a'),.01)
    for k in range(5): cyl((-1.7+k*.24,2.8,2.24),.11,.02,mat(random.choice(['#f3efe4','#2f6aa8','#e0a020']),.3,coat=.6),(math.pi/2-.2,0,0),seg=24)
    for k in range(3): cyl((-1.6+k*.38,2.86,1.55),.13-.02*k,.09,mat('#8a8e94',.3,.8),(math.pi/2,0,0),seg=24); tube([(-1.6+k*.38,2.9,1.7),(-1.6+k*.38,2.9,1.85)],.01,mat('#3a3a3a',.4,.6))
    # kuchenka i butla gazowa (pomarańczowa, jak w Hiszpanii)
    box((1.55,2.55,.45),(.7,.6,.9),mat('#ece8dc',.3,coat=.4),.03); [cyl((1.4+q*.3,2.45,.92),.08,.03,mat('#2a2a2a',.5),seg=16) for q in(0,1)]
    cyl((1.95,2.2,.32),.17,.6,mat('#e87a20',.4,coat=.5),seg=24); cyl((1.95,2.2,.66),.05,.1,mat('#8a8e94',.3,.8),seg=12)
    box((-1.75,2.5,.45),(.6,.6,.9),tx('drewno','#7a5a3a',ax='z'),.02); box((-1.75,2.5,.92),(.64,.64,.05),mat('#d9d2c2',.3),.01)
    box((-1.2,2.86,1.3),(.3,.02,.4),mat('#f6f0dc',.7),0); box((-1.2,2.85,1.42),(.3,.02,.12),mat('#c8302f',.6),0)   # kalendarz
    box((1.4,2.7,1.15),(.3,.18,.2),mat('#7a4a2a',.5,coat=.3),.03); cyl((1.32,2.6,1.15),.05,.02,mat('#c9ced2',.3,.8),(math.pi/2,0,0),seg=12)   # radio
    # stół z ceratą
    box((0,1.35,.76),(1.5,.9,.05),mat('#e8e0c8',.5,var=.2,bscale=20),.02)
    for i in range(10):
        for j in range(6): box((-.675+i*.15,.95+j*.15+.0,.79),(.15,.15,.004),_ceratka(i,j),0)
    for sx in(-1,1):
        for sy in(-1,1): box((sx*.68,1.35+sy*.38,.37),(.05,.05,.74),tx('drewno','#6a4a2a',ax='z'),.01)
    cyl((.3,1.3,.8),.12,.02,mat('#f3efe4',.3,coat=.6),seg=24); box((.3,1.3,.83),(.14,.1,.03),mat('#d9a050',.8,bump=.5),.01)
    cyl((-.3,1.45,.85),.045,.1,mat('#f3efe4',.3,coat=.6),seg=16); cyl((0,1.6,.88),.035,.16,mat('#c9b030',.1,trans=.6),seg=14)
    box((-.1,1.2,.81),(.25,.1,.06),mat('#e8c070',.8,bump=.5),.02)
    for x in(-.9,.9): box((x,1.7,.45),(.42,.42,.05),tx('drewno','#6a4a2a'),.01); box((x,1.9,.75),(.42,.05,.6),tx('drewno','#6a4a2a',ax='z'),.01)
    lathe([(.02,.25),(.2,0)],mat('#e8e2d0',.4),(0,1.3,2.95)); ball((0,1.3,2.96),.06,mat('#ffe2a8',1,emit=12),seg=12)
    light('AREA',(.55,3.4,1.8),(0,0,.8),'#ffe6c0',260,1.2); light('AREA',(-2,-1,2.5),(0,2,.8),'#ffe0c0',80,2)
    s.view_settings.exposure=.5; cam((0,-1.5,1.25),(0,3,.95),54)
_ck={}
def _ceratka(i,j):
    k=(i+j)%2
    if k not in _ck: _ck[k]=_mat('#c8302f' if k else '#f6f0e2',.4,coat=.3)
    return _ck[k]
# ---------- 2. miasteczko z góry o świcie ----------
def miasteczko():
    dawn=name.endswith('dawn'); dwor('dawn' if dawn else 'day'); ziemia(-120,120,-30,260)
    miasto(140,-60,60,0,90,omin=lambda x,y:abs(x-4)<9 and abs(y-38)<12)
    wieza_kosciola(2,36,1.0)
    oliwki(160,-90,90,95,140,sc=(.9,1.3)); oliwki(80,-90,-45,-25,95,sc=(.9,1.3)); oliwki(80,45,90,-25,95,sc=(.9,1.3))
    for k in range(40): box((random.uniform(-100,100),random.uniform(100,150),.04),(random.uniform(8,20),random.uniform(5,12),.04),tx('ziemia',random.choice(['#c9a46a','#a8884a','#8a9a4a']),sc=.5),0,(0,0,random.uniform(-.3,.3)))
    sierra(230,h=55,mg=('#efc9b0',50,330,.75) if dawn else ('#d9d6cc',60,330,.55))
    s.view_settings.exposure=1.0 if dawn else .3; cam((0,-30,24),(2,60,10),50)
# ---------- 3. podwórko z traktorem ----------
def podworko():
    dwor('day'); zf=lambda x,y:.04*noise.noise(Vector((x*.5,y*.5,2)))
    ziemia(-30,30,-8,60,'#bfa070',zf)
    box((-4.2,4,1.4),(.4,20,2.8),TYNK(),.03); box((-4.2,4,2.85),(.6,20,.12),TYNK('#e6dcc8'),.02)
    d=capture(lambda:dom('#f4f1e8',9,6,3.2,3,True,False,True)); [setattr(o,'location',o.location) for o in d]
    for o in d: o.matrix_world=Matrix.Translation((-1.5,12.5,0))@o.matrix_world
    box((4.5,9,1.1),(.3,12,2.2),TYNK('#efe6d2'),.03); doniczki(-4.0,1.5,2.98,6)
    for k in range(5): cyl((-3.6,-.5+k*.4,.15),.18,.3,mat('#b85a32',.8),r2=.22,seg=16)
    traktor((1.3,5.2,0),-.5,'#c8302f')
    for i,(x,y) in enumerate([(3.2,8.5),(3.9,7.4),(3.5,9.6)]): box((x,y,.35+.0*i),(1.0,.55,.55),mat('#d9b860',.95,bump=.8,bscale=30,var=.15),.06,(0,0,random.uniform(-.3,.3)))
    box((3.6,8.4,.95),(1.0,.55,.55),mat('#d9b860',.95,bump=.8,bscale=30,var=.15),.06,(0,0,.2))
    cyl((-2.8,6.5,.45),.55,.9,tx('beton','#c9c0b0',sc=2),seg=28); cyl((-2.8,6.5,.92),.6,.06,tx('beton','#a8a090'),seg=28)   # studnia
    for sx in(-1,1): cyl((-2.8+sx*.5,6.5,1.4),.04,1.0,tx('drewno','#5a3a24',ax='z'),seg=8)
    cyl((-2.8,6.5,1.9),.04,1.2,tx('drewno','#5a3a24'),(0,math.pi/2,0),seg=8)
    cyl((-3.9,9.8,.6),.6,.08,tx('drewno','#6a4a2a'),(0,math.pi/2,0),seg=24)   # koło od wozu
    for k in range(3): box((2.2+k*.5,11.2,.3),(.4,.4,.6),tx('drewno','#7a5a3a',ax='z'),.02)
    oliwki(3,-3,3,18,24,sc=(.9,1.1)); las(16,-30,30,26,40,sc=(1.2,1.6),iglaste=.2,odstep=2.5)
    trawa(400,-4,4.3,-6,11,zf,sc=(.5,1.0),kol=('#9a9a4a','#b0a85a','#7a7a3a'),omin=lambda x,y:(x-1.3)**2+(y-5.2)**2<6); kamyki(300,-4,4.3,-6,11,zf)
    sierra(95,h=40)
    s.view_settings.exposure=.3; cam((0,-4.5,1.55),(.8,6,1.25),54)
# ---------- 4. pole z siedmioma traktorami ----------
TRAKT=[(-2.7,11),(0,11),(2.7,11),(-4.4,18),(-1.5,18),(1.5,18),(4.4,18)]
def pole():
    dwor('day'); zf=lambda x,y:.06*noise.noise(Vector((x*.3,y*.3,3)))
    ziemia(-80,80,-10,220,'#a8805a',zf)
    for k in range(70): box((0,-6+k*.9,.05),(30,.32,.12),tx('ziemia','#8a6444','#5a4030',sc=1.4),.04)   # bruzdy
    C7=['#c8302f','#d8562a','#2f6aa8','#c8302f','#3a8a4a','#d8a02a','#c8302f']
    for i,(x,y) in enumerate(TRAKT): traktor((x,y,0),-.12,C7[i])
    oliwki(70,-60,-9,4,70,sc=(.8,1.1)); oliwki(70,9,60,4,70,sc=(.8,1.1)); oliwki(60,-40,40,72,95,sc=(.9,1.2))
    trawa(500,-6,6,-6,3.5,zf,sc=(.5,1.0),kol=('#9a9a4a','#b0a85a','#7a7a3a')); kamyki(300,-5,5,-6,4,zf)
    sierra(120,h=46)
    s.view_settings.exposure=.3; cam((0,-5,3.3),(0,18,1.6),54)
# ---------- 5. sala rady (rada = 1981 wieczorem, rada_1809 = świece, rada_pokoj = podpisanie pokoju) ----------
def rada():
    v=name.rsplit('_',1)[-1]; old=v=='1809'; pk=v=='pokoj'
    world('#2a2228',.35); pan=tx('drewno','#6a3e22',ax='z')
    for i in range(-7,8):
        for j in range(-2,14): box((i*.5,j*.5,-.02),(.49,.49,.04),mat('#c9a27a' if (i+j)%2 else '#8a5a3a',.4,coat=.2),0)
    box((0,6.2,1.9),(9,.2,3.8),TYNK('#efe2c8') if not old else TYNK('#d9c9a8'),0); box((0,6.08,.6),(9,.06,1.2),pan,0)
    for sx in(-1,1): box((sx*3.6,3,1.9),(.2,10,3.8),TYNK('#e6d8bc'),0)
    box((0,3,3.8),(9,10,.1),tx('drewno','#5a3420'),0)
    for k in range(8): box((-3.2+k*.9,3,3.7),(.18,10,.18),tx('drewno','#4a2a16'),.01)   # belki stropu
    # okna wysokie
    for x in(-2.4,2.4): box((x,6.08,2.1),(1.0,.06,1.8),mat('#2a3a6a' if not pk else '#bfe0f0',.1,emit=.6 if not pk else 1.5),0); [box((x,6.03,2.1+q*.6),(1.04,.04,.05),tx('drewno','#4a2a16'),0) for q in(-1,0,1)]
    # herb miasta i obraz
    box((0,6.08,2.6),(1.2,.05,1.0),tx('drewno','#c9a24a'),.02); box((0,6.04,2.6),(1.0,.04,.8),mat('#5a6a4a',.7,var=.3,bscale=4),0)
    cyl((0,6.0,2.6),.25,.05,mat('#c8302f',.5),(math.pi/2,0,0),seg=6)
    # stół z zielonym suknem
    box((0,4.0,.78),(3.6,1.1,.06),mat('#2f5a3a',.9,sheen=.4,var=.1,bscale=8),.02); box((0,4.0,.4),(3.5,1.0,.74),pan,.02)
    for x in(-1.2,-.4,.4,1.2): box((x,4.85,.55),(.5,.5,.06),tx('drewno','#5a3420'),.01); box((x,5.1,1.05),(.5,.06,1.0),mat('#7a2a2a',.6,sheen=.3),.02)
    for k in range(5): box((-1.2+k*.5+random.uniform(-.05,.05),3.8,.82+k*0),(.3,.22,.01),mat('#f3efe4',.7),.002,(0,0,random.uniform(-.3,.3)))
    if old:
        for x in(-1.0,0,1.0): cyl((x,4.1,.86),.06,.08,brass,seg=16); cyl((x,4.1,1.0),.025,.22,mat('#f6f0dc',.6),seg=12); ball((x,4.1,1.14),.03,mat('#ffcf73',.3,emit=30),(1,1,1.6),seg=10); light('POINT',(x,4.0,1.2),None,'#ffb85a',30,.05)
        cyl((.5,3.75,.84),.05,.06,mat('#1a1a2a',.2,coat=1),seg=14); tube([(.5,3.75,.86),(.55,3.7,1.05),(.62,3.66,1.15)],.008,mat('#f4f1e6',.6))
        light('AREA',(-2,-1,2.5),(0,4,1),'#ffb070',35,2)
        s.view_settings.exposure=.7
    else:
        for x in(-1.0,1.0): cyl((x,3.9,.95),.012,.3,mat('#2a2a2e',.5,.5),seg=8); ball((x,3.9,1.12),.03,mat('#2a2a2e',.5,.5),seg=10)   # mikrofony
        maszt(-2.0,5.6,3.1,'flaga_es'); None if pk else maszt(.85,5.6,3.1,'flaga_and')
        if pk: maszt(.85,5.6,3.1,'flaga_dk'); box((0,4.0,.86),(.9,.6,.08),mat('#7a2a22',.5),.01); box((0,3.95,.91),(.84,.55,.02),mat('#f6f0dc',.6),.002)
        cyl((0,3,3.4),.04,.6,mat('#3a3a3a',.4,.6),seg=8); [box((math.cos(a)*.45,3+math.sin(a)*.45,3.1),(.8,.12,.02),tx('drewno','#6a4a2a'),.01,(0,0,a)) for a in(0,1.05,2.1)]   # wentylator
        for x in(-1.6,1.6): lathe([(.02,.2),(.25,0)],mat('#d9a441',.4),(x,3.2,3.5)); ball((x,3.2,3.52),.07,mat('#ffe2a8',1,emit=18),seg=12)
        light('AREA',(-2,-1,3),(0,4,1),'#ffe2c0',180 if pk else 110,2); light('AREA',(0,3,3.5),(0,3,0),'#ffe9cc',140 if pk else 90,3)
        s.view_settings.exposure=.55 if pk else .45
    cam((0,-2.2,1.6),(0,5,1.3),54)
# ---------- 6. wjazd do miasteczka z tablicą (wjazd_mgla, wjazd, wjazd_bus) ----------
def wjazd():
    v=name.rsplit('_',1)[-1]; mg=v=='mgla'; bus=v=='bus'
    dwor('mgla' if mg else 'day'); zf=lambda x,y:.08*noise.noise(Vector((x*.3,y*.3,4)))
    ziemia(-60,60,-10,200,'#b8966a',zf)
    box((0,60,.03),(5.2,140,.06),tx('asfalt','#6a6a6e','#3a3a40'),0)
    for k in range(30): box((0,-6+k*4,.065),(.12,2,.01),mat('#f2f2ea',.7),0)
    for sx in(-1,1): box((sx*2.6,60,.05),(.25,140,.1),tx('beton','#c9c4ba'),.02)
    # tablica na dwóch słupach, przodem do przyjezdnych
    for q in(-1,1): cyl((2.0+q*1.0,6.17,1.4),.06,2.8,mat('#8a8e94',.4,.7),seg=10)
    box((2.0,6.05,2.15),(2.6,.08,1.6),mat('#d9d2c2',.6),.02)
    card(T+('tablica.png' if mg else 'tablica_dk.png'),(2.0,6.0,1.4),1.5,emit=.15)
    miasto(40,-44,44,46,82,omin=lambda x,y:abs(x)<5.5 or (-26<x<-5 and y>46))
    wieza_kosciola(-17,58,.85)
    oliwki(60,-60,-4,0,46,zf,sc=(.7,1.0)); oliwki(60,6,60,10,46,zf,sc=(.7,1.0))
    trawa(500,-6,-2.8,-6,20,zf,sc=(.5,1.0),kol=('#9a9a4a','#b0a85a','#7a7a3a')); trawa(400,2.8,6,-6,20,zf,sc=(.5,1.0),kol=('#9a9a4a','#b0a85a','#7a7a3a'),omin=lambda x,y:abs(y-6)<.5)
    kamyki(300,-6,6,-6,20,zf,omin=lambda x,y:abs(x)<2.6)
    if not mg:   # stoły z jedzeniem dla gości po lewej
        for y in(9,12.5):
            box((3.6,y+1,.76),(1.0,3.0,.05),mat('#f6f0e2',.6),.01); [box((3.6+sx*.45,y+1+sy*1.3,.38),(.05,.05,.76),tx('drewno','#5a3a24',ax='z'),0) for sx in(-1,1) for sy in(-1,1)]
            for k in range(6): cyl((3.6+random.uniform(-.3,.3),y-.2+k*.45,.82),.12,.05,mat(random.choice(['#d9a050','#c8302f','#e8c070','#7a9a3a']),.6),seg=16)
            for k in range(4): cyl((3.4+k*.15,y+2.1,.9),.035,.22,mat('#3a5a2a',.1,coat=1,trans=.4),seg=12)
        for k in range(9): ball((-4.2,7.2+k*.9,2.4+.25*math.sin(k)),.08,mat(['#c8102e','#ffc400','#ffffff'][k%3],.6),seg=8)
        tube([(-4.2,7,2.6),(-4.2,11,2.2),(-4.2,15,2.6)],.008,mat('#3a3a3a',.6))
    if bus:
        for k in range(6): autobus((-1.3,17+k*13,0),0,['#e8e2d0','#d9c9a0','#e8e2d0','#c9d9e0','#e8e2d0','#d9c9a0'][k],['#c8302f','#2f6aa8','#c8302f','#3a8a4a','#c8302f','#2f6aa8'][k])
    sierra(125,h=50,mg=('#ccced1',4,90,.92) if mg else ('#d9d6cc',30,230,.55))
    s.view_settings.exposure=.45 if mg else .3; cam((-.2,-5,1.6),(.6,14,1.5),54)
# ---------- 7. biała uliczka ----------
def uliczka():
    dwor('day')
    grid(lambda u,t:(-2.4+4.8*u,-6+40*t,.02*noise.fractal(Vector((u*9,t*40,1)),1,2,5)),60,300,tx('gont','#cdbfa2',sc=1.5))
    for sx in(-1,1):
        for i in range(5):
            y=-2+i*6.5+(1.5 if sx>0 else 0); P=capture(lambda c=['#f4f1e8','#efe6d2','#f6f3ea','#ece2c8','#f4f1e8'][i]:dom(c,6.5,5,3.2,2,True,False,i%2==0))
            for o in P: o.matrix_world=Matrix.Translation((sx*4.6,y,0))@Matrix.Rotation(-sx*math.pi/2,4,'Z')@o.matrix_world
    for k in range(4): doniczki(-2.05,1+k*3.7,1.7,1); doniczki(1.95,2.5+k*3.7,1.85,1)
    for y in(12,): tube([(-2.1,y,3.6),(-1.7,y,3.8),(-1.5,y,3.6)],.03,mat('#1e1c1c',.5,.6)); ball((-1.5,y,3.45),.14,mat('#ffe3a8',.3,emit=.5),seg=12)
    wieza_kosciola(1,40,1.0)
    for k in range(3): box((0,14+k*.35,.08+k*.16),(3.8,.35,.16),tx('beton','#c9c0b0'),.02)
    s.view_settings.exposure=.35; cam((-.2,-5,1.55),(0,12,2.4),54)
# ---------- 8. miejski areszt ----------
def areszt():
    world('#2a2a32',.4)
    box((0,2,-.02),(6,8,.04),tx('beton','#8a8a84','#5a5a54'),0)
    box((0,4.6,1.6),(6,.2,3.2),TYNK('#e8e4d6'),0); box((0,4.48,.5),(6,.04,1.0),tx('tynk','#6a8a7a','#4a6a5a'),0)
    for sx in(-1,1): box((sx*2.4,2,1.6),(.2,8,3.2),TYNK('#e2dccc'),0)
    box((0,2,3.15),(6,8,.1),TYNK('#e8e4d6'),0)
    # cela z kratą po prawej
    for k in range(9): cyl((.4+k*.2,3.0,1.2),.022,2.4,mat('#2a2a2a',.4,.7),seg=8)
    for z in(.15,1.2,2.35): box((1.2,3.0,z),(1.7,.05,.06),mat('#2a2a2a',.4,.7),.005)
    box((1.5,4.1,.4),(1.4,.5,.06),tx('drewno','#6a4a2a'),.01); [box((1.5+q*.6,4.1,.2),(.06,.4,.4),tx('drewno','#5a3a24'),0) for q in(-1,1)]
    box((1.2,4.48,2.4),(.5,.06,.4),mat('#bfe0f0',.1,emit=2),0); [cyl((1.05+q*.1,4.44,2.4),.012,.42,mat('#2a2a2a',.4,.7),seg=6) for q in range(4)]
    # biurko strażników po lewej
    box((-1.4,3.6,.75),(1.4,.7,.05),tx('drewno','#7a4a2a'),.01); box((-1.4,3.6,.37),(1.3,.6,.72),tx('drewno','#6a3e22',ax='z'),.02)
    box((-1.4,3.5,.86),(.42,.32,.16),mat('#3a3a3e',.5,.3),.03); box((-1.4,3.62,.98),(.36,.05,.12),mat('#3a3a3e',.5,.3),.01)   # maszyna do pisania
    box((-1.8,3.45,.79),(.3,.22,.02),mat('#f3efe4',.7),.002,(0,0,.2)); cyl((-.95,3.5,.82),.05,.1,mat('#f3efe4',.4),seg=14)
    box((-1.9,4.47,1.8),(.3,.04,.3),tx('drewno','#5a3a24'),.01); [tube([(-1.98+q*.08,4.44,1.75),(-1.98+q*.08,4.42,1.62)],.008,brass) for q in range(3)]   # klucze
    box((-.6,4.47,1.9),(.5,.03,.6),mat('#f6f0dc',.7),0); box((-.6,4.46,2.12),(.4,.02,.08),mat('#c8302f',.6),0)   # ogłoszenie
    box((-2.0,4.2,.5),(.5,.5,1.0),mat('#7a8288',.4,.5),.02)
    cyl((0,2,2.9),.01,.5,mat('#2a2a2a',.5),seg=6); ball((0,2,2.62),.07,mat('#ffe2a8',1,emit=25),seg=12); light('POINT',(0,2,2.55),None,'#ffd08a',120,.08)
    light('AREA',(-1.5,-1,2.4),(0,3,1),'#fff0dc',60,2)
    s.view_settings.exposure=.5; cam((0,-1.6,1.45),(0,4.6,1.25),54)
# ---------- 9. archiwum ----------
def archiwum():
    world('#1e1a1e',.3); pan=tx('drewno','#6a4428',ax='z')
    box((0,2,-.02),(6,8,.04),tx('drewno','#5a3a24'),0); box((0,5.0,1.7),(6,.2,3.4),TYNK('#e2d6bc'),0); box((0,2,3.4),(6,8,.1),TYNK('#dcd0b6'),0)
    for sx in(-1,1): box((sx*2.4,2,1.7),(.2,8,3.4),TYNK('#d9ccb0'),0)
    def regal(x,y,rot=0):
        P=D.objects.new('rg',None); bpy.context.collection.objects.link(P); P.location=(x,y,0); P.rotation_euler=(0,0,rot)
        for z in(.05,.6,1.15,1.7,2.25,2.8): box((0,0,z),(1.6,.42,.04),pan,.005,par=P)
        for q in(-1,1): box((q*.8,0,1.45),(.05,.44,2.9),pan,.005,par=P)
        for z in(.07,.62,1.17,1.72,2.27):
            x0=-.75
            while x0<.7:
                w=random.uniform(.12,.22); h=random.uniform(.32,.45); c=random.choice(['#e8dcc0','#d9c9a0','#c9b48a','#b8a47a','#e0d0b0'])
                box((x0+w/2,0,z+h/2+.02),(w,.34,h),mat(c,.85,bump=.4,bscale=30,var=.1),.01,par=P); box((x0+w/2,-.172,z+h*.5),(w*.4,.005,.012),mat('#8a3a2a',.6),0,par=P); x0+=w+.01
    for x in(-1.5,1.5): regal(x,4.6)
    regal(-2.05,2.4,math.pi/2); regal(2.05,2.4,-math.pi/2)
    box((0,4.92,2.4),(.9,.05,1.0),mat('#fff4dc',.3,emit=4),0); [box((q*.45,4.9,2.4),(.05,.04,1.04),tx('drewno','#4a2a16'),0) for q in(-1,0,1)]
    light('SPOT',(0,5.6,2.9),(0,1.4,0),'#ffe2b0',900,.2,spread=None);
    # stół z papierami
    box((0,2.2,.76),(1.6,.8,.05),tx('drewno','#7a4a2a'),.01); [box((sx*.72,2.2+sy*.32,.37),(.06,.06,.74),pan,0) for sx in(-1,1) for sy in(-1,1)]
    for k in range(7): box((random.uniform(-.6,.6),2.2+random.uniform(-.25,.25),.8+k*.004),(.3,.22,.004),mat(random.choice(['#efe6cc','#e2d6b4','#f3ecd8']),.8),0,(0,0,random.uniform(-.5,.5)))
    box((.4,2.3,.86),(.36,.26,.14),mat('#c9b48a',.85),.01); tube([(.22,2.17,.9),(.58,2.17,.9)],.006,mat('#8a3a2a',.6))
    cyl((-.5,2.1,.84),.04,.06,mat('#1a1a2a',.2,coat=1),seg=12)
    for k in range(4): box((-1.2+k*.12,1.0,.15+k*.0),(.4,.3,.3),mat('#b8a47a',.85),.01,(0,0,random.uniform(-.2,.2)))   # pudła na podłodze
    tube([(1.0,3.6,0),(1.2,4.2,2.9)],.025,pan); tube([(1.4,3.6,0),(1.6,4.2,2.9)],.025,pan)
    for k in range(7): tube([(1.0+k*.03,3.6+k*.086,k*.41),(1.4+k*.03,3.6+k*.086,k*.41)],.015,pan)   # drabina
    lathe([(.02,.2),(.22,0)],mat('#2f5f3a',.4),(0,2.2,3.3)); ball((0,2.2,3.32),.06,mat('#ffe2a8',1,emit=10),seg=12)
    light('AREA',(-1.5,-1,2.4),(0,3,1),'#ffd8b0',40,2)
    s.view_settings.exposure=.6; cam((0,-.9,1.45),(0,4.6,1.15),54)
# ---------- 10. szczyt wieży kościoła: widok na dachy ----------
def wieza():
    dwor('day'); ziemia(-200,200,-40,400)
    kam=tx('beton','#d9c09a','#a88f6a',sc=1.4)
    box((0,-2.2,27),(6,4,.4),kam,.03)
    box((0,-.1,27.55),(6,.35,.7),kam,.03)   # balustrada
    for k in range(11): cyl((-2.5+k*.5,-.1,27.85),.09,.6,kam,seg=12)
    box((0,-.1,28.2),(6,.45,.12),kam,.02)
    for sx in(-1,1): box((sx*1.55,-.3,29.6),(.5,.5,5),kam,.03)
    box((0,-.3,32.2),(3.6,.6,.5),kam,.03)
    lathe([(.0,.9),(.18,.88),(.3,.6),(.38,.1),(.48,0)],mat('#8a6a3a',.3,.9),(-1.05,-.6,31.0))   # dzwon
    miasto(200,-90,90,8,110)
    oliwki(260,-180,180,115,190,sc=(1.0,1.4))
    for k in range(60): box((random.uniform(-180,180),random.uniform(110,240),.04),(random.uniform(10,24),random.uniform(6,14),.04),tx('ziemia',random.choice(['#c9a46a','#a8884a','#8a9a4a']),sc=.5),0,(0,0,random.uniform(-.3,.3)))
    sierra(260,h=70,mg=('#d9d6cc',60,380,.6))
    s.view_settings.exposure=.3; cam((0,-2.0,30.2),(0,60,8),54)
# ---------- 11. warsztat Niño Martillo ----------
def warsztat():
    world('#2a2228',.4)
    box((0,2,-.02),(6,8,.04),tx('beton','#6a6660','#3a3834'),0)
    box((0,4.6,1.7),(6,.2,3.4),tx('tynk','#c9c0a8','#9a907a'),0); box((0,2,3.4),(6,8,.1),tx('blacha','#8a8e94','#5a5e64'),0)
    for sx in(-1,1): box((sx*2.4,2,1.7),(.2,8,3.4),tx('tynk','#bfb59a','#8f866e'),0)
    card(T+'szyld_martillo.png',(0,4.48,2.55),.42,emit=.3)
    box((0,4.47,1.55),(2.6,.04,1.2),tx('drewno','#a8885a'),.01)   # tablica z narzędziami
    for k in range(9):
        x=-1.1+k*.27; tube([(x,4.43,1.95),(x,4.43,1.95-random.uniform(.3,.6))],.018,mat(random.choice(['#8a8e94','#c8302f','#3a3a3a']),.4,.6))
        box((x,4.42,1.95-random.uniform(.5,.7)),(.08,.03,.1),mat('#2a2a2a',.5,.5),.01)
    box((0,3.7,.85),(2.6,.8,.08),tx('drewno','#7a5a3a'),.02); [box((sx*1.2,3.7,.42),(.08,.7,.84),tx('drewno','#5a3a24',ax='z'),.01) for sx in(-1,1)]
    box((.9,3.5,1.0),(.25,.2,.2),mat('#3a6a8a',.4,.5),.02); box((.9,3.38,1.12),(.3,.06,.08),mat('#3a6a8a',.4,.5),.01)   # imadło
    cyl((-1.9,3.6,.5),.18,1.0,mat('#c8302f',.4,coat=.4),seg=20); cyl((-1.55,3.7,.5),.18,1.0,mat('#2f6a4a',.4,coat=.4),seg=20)
    box((-.9,2.4,.35),(.3,.3,.7),tx('beton','#5a5a5a'),.02); box((-.9,2.4,.78),(.55,.22,.16),mat('#3a3a3e',.3,.8),.03)   # kowadło
    for k in range(4): cyl((2.0,3.2+k*.25,.32),.32,.12,mat('#1e1e22',.8),(0,math.pi/2,0),seg=24)
    for x in(-1.35,1.35): tube([(x,3.2,3.35),(x+.05,3.2,2.6),(x,3.2,2.2)],.012,mat('#5a5a5a',.4,.7))
    for k in range(6): box((random.uniform(-.8,.6),3.7+random.uniform(-.2,.2),.91),(random.uniform(.1,.3),.05,.03),mat('#8a8e94',.4,.7),.005,(0,0,random.uniform(-1,1)))
    box((2.35,2.0,1.2),(.04,1.2,2.4),mat('#fff4dc',.3,emit=3),0)   # otwarte drzwi z prawej
    lathe([(.02,.2),(.25,0)],mat('#3a3a3a',.4,.6),(0,2.6,3.3)); ball((0,2.6,3.32),.07,mat('#ffe2a8',1,emit=20),seg=12); light('POINT',(0,2.6,3.1),None,'#ffd08a',100,.1)
    light('AREA',(3,2,1.6),(0,2.5,1),'#ffe6c0',320,1.5); light('AREA',(-1.5,-1,2.4),(0,3,1),'#ffe8d0',120,2)

    s.view_settings.exposure=.75; cam((0,-1.6,1.45),(0,4.6,1.25),54)
# ---------- 12. plac z kadziami wina ----------
def plac():
    dwor('day')
    for i in range(-10,11):
        for j in range(-4,26): box((i*.8,j*.8,-.02),(.79,.79,.04),mat('#c9b898' if (i+j)%2 else '#b8a47a',.8,bump=.3,bscale=10,var=.1),0)
    # ratusz z podcieniami i balkonem z flagami
    kam=tx('beton','#e0caa0','#b09a70',sc=.8)
    box((0,16,4),(14,4,8),kam,.05); box((0,16,8.3),(14.4,4.4,.6),DACH(),.03)
    for k in range(5):
        x=-5.2+k*2.6; box((x,13.9,1.4),(.5,.5,2.8),kam,.03)
    box((0,13.9,3.0),(14,.5,.5),kam,.03); box((0,13.96,1.4),(14,.1,2.8),tx('beton','#c9b088','#a08a62',sc=.8),0); [box((-3.9+k*2.6,13.86,1.15),(1.3,.1,2.3),tx('drewno','#7a4a2a',ax='z'),.02) for k in range(4)]
    for k in range(4): okno(-3.9+k*2.6,13.86,5.2,1.0,1.6,False)
    box((0,13.3,4.1),(6,.8,.12),kam,.02); [cyl((-2.8+k*.35,12.95,4.5),.015,.7,mat('#1e1c1c',.5,.6),seg=6) for k in range(17)]
    for x,f in((-2.2,'flaga_es'),(0,'flaga_and'),(2.2,'flaga_dk')): card(T+f+'.png',(x,12.9,4.8),1.1,emit=.15,roll=0)
    for sx in(-1,1):
        for i in range(3):
            P=capture(lambda c=['#f4f1e8','#efe6d2','#f6f3ea'][i]:dom(c,6,5,3.2,2,True,False,i!=1))
            for o in P: o.matrix_world=Matrix.Translation((sx*8.5,1+i*5.6,0))@Matrix.Rotation(-sx*math.pi/2,4,'Z')@o.matrix_world
    # fontanna
    cyl((0,8,.3),1.3,.6,tx('beton','#d9cfb8'),seg=40); cyl((0,8,.62),1.15,.05,mat('#5a9ab8',.1,coat=1),seg=40); cyl((0,8,1.1),.15,1.2,tx('beton','#d9cfb8'),seg=16); cyl((0,8,1.7),.5,.15,tx('beton','#d9cfb8'),seg=24)
    # dwie wielkie gliniane kadzie (tinajas)
    for x in(-2.0,2.0):
        lathe([(.0,0)]+[(.36+.47*math.sin(math.pi*(q/24)**.85)**.8+.06*(q/24),1.88*q/24) for q in range(25)]+[(.48,1.92),(.48,2.0),(.36,2.0),(.34,1.8),(.0,1.8)],tx('ziemia','#b8643a','#8a4428',sc=3),(x,4.6,0))
        box((x,4.6,.06),(1.0,1.0,.12),tx('drewno','#5a3a24'),.02)
    # girlandy z chorągiewkami
    for y in(4.5,9.5):
        pts=[(-7,y,4.6),(-3.5,y,3.6),(0,y,3.4),(3.5,y,3.6),(7,y,4.6)]; tube(pts,.008,mat('#3a3a3a',.6))
        for k in range(22):
            q=k/21; x=-7+14*q; z=4.6-1.2*math.sin(q*math.pi)-.12; box((x,y,z),(.25,.01,.3),mat(['#c8102e','#ffc400','#ffffff','#007a3d'][k%4],.7),0,(0,0,0))
    for k in range(3): box((-5+k*5,6.5,.75),(1.2,.7,.05),mat('#f6f0e2',.6),.01) if k!=1 else None
    for x in(-5,5): [box((x+sx*.5,6.5+sy*.28,.37),(.04,.04,.74),tx('drewno','#5a3a24',ax='z'),0) for sx in(-1,1) for sy in(-1,1)]; [cyl((x-.4+q*.2,6.4,.86),.035,.18,mat('#7a1a2a',.1,coat=1,trans=.3),seg=12) for q in range(5)]
    las(6,-6,6,19,24,sc=(1.0,1.3),iglaste=0); wieza_kosciola(-9,30,.9)
    s.view_settings.exposure=.3; cam((0,-5.5,1.7),(0,10,2.6),54)
