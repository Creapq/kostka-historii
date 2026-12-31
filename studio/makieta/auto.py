"""Pojazdy do filmów-makiet: Auto (hatchback, w środku widać kierowcę), Rower, Samolot oraz Wzrok (świecąca linia patrzenia). Wczytywać po wspolne.py. Przód w +X."""
def profil(pts,y0,y1,m,bev=.03,par=None,sub=0):
    """bryła z bocznego obrysu (x,z) wyciągnięta wzdłuż Y"""
    n=len(pts); V=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; F=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=D.meshes.new('pr'); me.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=D.objects.new('pr',me); bpy.context.collection.objects.link(o); fin(o,m,True,par)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.35; o.modifiers.new('wn','WEIGHTED_NORMAL')
    return o
def tafla(P4,m,par=None):
    me=D.meshes.new('t'); me.from_pydata([tuple(p) for p in P4],[],[(0,1,2,3)]); o=D.objects.new('t',me); bpy.context.collection.objects.link(o); fin(o,m,False,par); o.visible_shadow=False; return o
def obrecz(r,gr,m,par=None,os_='y',n=20):
    P_=[(r*math.cos(a),0,r*math.sin(a)) if os_=='y' else ((0,r*math.cos(a),r*math.sin(a)) if os_=='x' else (r*math.cos(a),r*math.sin(a),0)) for a in np.linspace(0,2*math.pi,n+1)[:-1]]; return tube(P_,gr,m,par=par,cyc=True)
class Auto:
    """długość ok. 2.35, szer. 1.1, wys. 1.27; kierowca: siedzenie w (KX,KY,KZ)"""
    KX,KY,KZ=-.14,.24,.36; SW=(.13,.24,.80)
    def __init__(z,loc=(0,0,0),yaw=0,kol='#d8382b',snieg=1,szyby=1):
        z.r=pusty(None,loc); z.r.rotation_euler=(0,0,yaw); z.b=pusty(z.r); b=z.b
        L=mat(kol,.28,coat=1); C=mat('#1a1c20',.6); CH=mat('#dfe4e8',.12,metal=1); S=mat('#bcd6e4',.05,coat=0,alpha=.035); W=.54
        # dół nadwozia z wnęką kabiny: boki, maska, bagażnik, podłoga
        for y0,y1 in((-W,-W+.09),(W-.09,W)): profil([(-1.12,.24),(-1.17,.46),(-1.10,.64),(-.98,.70),(.44,.70),(.98,.60),(1.13,.50),(1.16,.32),(1.10,.20),(-1.05,.20)],y0,y1,L,.035,b)
        profil([(.40,.24),(.36,.69),(.46,.70),(.98,.60),(1.13,.50),(1.16,.32),(1.10,.22)],-W+.05,W-.05,L,.04,b); profil([(-1.12,.24),(-1.17,.46),(-1.10,.64),(-.98,.70),(-.90,.68),(-.86,.24)],-W+.05,W-.05,L,.035,b)
        box((-.25,0,.24),(1.4,.98,.06),C,0,par=b)
        # dach i słupki
        profil([(-.82,1.17),(-.74,1.245),(-.30,1.275),(.02,1.255),(.13,1.20),(.08,1.18),(-.30,1.215),(-.74,1.18)],-.45,.45,L,.025,b)
        for y in(-1,1):
            tube([(.44,y*.50,.68),(.30,y*.475,.93),(.12,y*.43,1.20)],.026,L,par=b); tube([(-1.00,y*.49,.68),(-.92,y*.47,.95),(-.80,y*.43,1.18)],.045,L,par=b); tube([(-.36,y*.50,.68),(-.36,y*.475,.95),(-.36,y*.44,1.20)],.026,C,par=b)
            [box((x,y*(W+.006),.555),(.13,.02,.028),CH,.008,par=b) for x in(-.46,.02)]; box((-.0,y*(W+.004),.36),(1.7,.02,.05),C,.01,par=b)
            ball((.36,y*.64,.80),.075,L,sc=(.7,1,.75),par=b); tube([(.38,y*.50,.72),(.37,y*.60,.77)],.016,C,par=b)
            for x0,x1,xg0,xg1 in((-.33,.42,-.33,.12),(-.96,-.39,-.80,-.39)):
                if szyby: tafla([(x0,y*.505,.69),(x1,y*.505,.69),(xg1,y*.44,1.20),(xg0,y*.44,1.20)],S,b)
            for x in(-.70,.72): # nadkola
                tube([(x+.255*math.cos(a),y*(W+.004),.215+.255*math.sin(a)) for a in np.linspace(0,math.pi,9)],.022,C,par=b)
        z.szyba=tafla([(.45,-.49,.69),(.45,.49,.69),(.13,.43,1.20),(.13,-.43,1.20)],S,b) if szyby else None
        if szyby: tafla([(-1.01,-.47,.69),(-1.01,.47,.69),(-.82,.42,1.18),(-.82,-.42,1.18)],S,b)
        # przód i tył
        z.lam=[]
        for y in(-1,1):
            ball((1.10,y*.37,.50),.085,CH,sc=(.55,1.15,.9),par=b); ball((1.125,y*.37,.50),.068,mat('#fff4cf',.2,emit=6),sc=(.55,1.15,.9),par=b); box((-1.155,y*.42,.52),(.05,.14,.13),mat('#e0231c',.25,emit=1.6,coat=1),.02,par=b)
        box((1.15,0,.40),(.03,.46,.09),C,.015,par=b); [box((1.168,0,.37+.03*q),(.012,.44,.010),CH,.003,par=b) for q in range(3)]; box((1.165,0,.27),(.02,.34,.075),mat('#f4f4f0',.4),.008,par=b); napis('PO 1ZG',(1.178,0,.27),.062,mat('#16181c',.5),gl_=.002,par=b); box((-1.165,0,.40),(.02,.34,.075),mat('#f4f4f0',.4),.008,par=b)
        # kabina
        profil([(.20,.62),(.17,.76),(.24,.80),(.44,.72),(.44,.60)],-.46,.46,mat('#2b2f36',.7,bump=.2,bscale=60),.02,b)
        F=mat('#4a5058',.9,bump=.3,bscale=70,sheen=.4)
        for y in(-.24,.24): box((-.20,y,.36),(.40,.36,.12),F,.05,par=b); box((-.40,y,.66),(.12,.36,.56),F,.05,rot=(0,-.14,0),par=b); box((-.435,y,.98),(.08,.20,.13),F,.035,rot=(0,-.14,0),par=b)
        z.kier=pusty(b,z.SW); z.kier.rotation_euler=(0,-.42,0); z.krec=pusty(z.kier); obrecz(.135,.016,C,z.krec,'x'); [box((0,.065*math.cos(a),.065*math.sin(a)),(.014,.13,.024),C,.005,rot=(a,0,0),par=z.krec) for a in(0,math.pi,-math.pi/2)]; ball((-.006,0,0),.035,mat('#3a3f47',.5),sc=(.4,1,1),par=z.krec); cyl((.10,0,0),.018,.2,C,rot=(0,math.pi/2,0),par=z.kier)
        # koła
        z.kola=[]
        for x,y in((.72,.47),(.72,-.47),(-.70,.47),(-.70,-.47)):
            s_=pusty(z.r,(x,y,.21)); o_=pusty(s_); cyl((0,0,0),.21,.15,mat('#18191c',.8,bump=.6,bscale=50),rot=(math.pi/2,0,0),bev=.03,par=o_); q=1 if y>0 else -1; cyl((0,q*.07,0),.125,.03,CH,rot=(math.pi/2,0,0),par=o_); [box((.062*math.cos(a),q*.088,.062*math.sin(a)),(.11,.012,.03),mat('#8d949b',.3,metal=1),.004,rot=(0,-a,0),par=o_) for a in np.linspace(0,2*math.pi,6)[:-1]]; z.kola.append((s_,o_))
        if snieg:
            SN=mat('#f6faff',.6,bump=.4,bscale=8,sss=.3); o=ball((-.33,0,1.262),.42,SN,sc=(1.05,.98,.13),par=b); o.modifiers.new('s','SUBSURF').levels=1; ball((.62,.12,.672),.16,SN,sc=(1.3,1.7,.18),rot=(0,.18,0),par=b); ball((-1.03,-.1,.70),.10,SN,sc=(.8,3.2,.3),par=b)
        z.l=None
    def kierowca(z,l): z.l=l; l.r.parent=z.b; l.r.location=(z.KX,z.KY,z.KZ); l.r.rotation_euler=(0,0,0)
    def ustaw(z,x,y,yaw,skret=0,toczenie=0,przechyl=0,kier=None):
        """skret kół (rad, + w lewo), toczenie = obrót kół; kier = obrót kierownicy"""
        z.r.location=(x,y,z.r.location.z); z.r.rotation_euler=(0,0,yaw); z.b.rotation_euler=(przechyl,0,0)
        for i,(s_,o_) in enumerate(z.kola): s_.rotation_euler=(0,0,skret if i<2 else 0); o_.rotation_euler=(0,toczenie,0)
        z.kat=(skret*2.6 if kier is None else kier); z.krec.rotation_euler=(-z.kat,0,0)
    def rece(z,rozst=1.25):
        """dłonie na kierownicy w układzie ludzika"""
        o=[]; M=Matrix.Rotation(-.42,3,'Y'); C=Vector((z.SW[0]-z.KX-.02,0,z.SW[2]-z.KZ))
        for q in(1,-1): a=math.pi/2-q*rozst+z.kat; o.append(tuple(C+M@Vector((0,.135*math.cos(a),.135*math.sin(a)))))
        return dict(L=o[0],R=o[1],lokL=(-.2,.9,-.6),lokP=(-.2,-.9,-.6))
    SIAD=dict(biodra=(0,0,.115),stopaL=(.30,.09,-.10),stopaP=(.30,-.07,-.10),kolL=(.2,.2,1),kolP=(.2,-.2,1),pochyl=(0,.02,0))
class Rower:
    """długość ok. 1.15; siodło na z=.56; pedały kręcą się od kąta w ustaw"""
    def __init__(z,loc=(0,0,0),yaw=0,kol='#1f8a8c'):
        z.r=pusty(None,loc); z.r.rotation_euler=(0,0,yaw); L=mat(kol,.3,coat=1); C=mat('#1a1c20',.6); CH=mat('#dfe4e8',.15,metal=1); z.kola=[]
        for x in(-.36,.40):
            e=pusty(z.r,(x,0,.235)); obrecz(.215,.024,C,e); obrecz(.190,.008,CH,e); cyl((0,0,0),.022,.07,CH,rot=(math.pi/2,0,0),par=e); [box((0,0,0),(.38,.003,.003),CH,0,rot=(0,a,0),par=e) for a in np.linspace(0,math.pi,8)[:-1]]; z.kola.append(e)
        A,B,G,K=(-.36,0,.235),(-.02,0,.22),(.28,0,.60),(-.14,0,.53)
        for a,b in((A,B),(B,G),(G,K),(K,B),(K,A)): tube([a,tuple((p+q)/2 for p,q in zip(a,b)),b],.018,L,par=z.r)
        tube([(.40,0,.235),(.33,0,.48),(.27,0,.68)],.018,L,par=z.r); z.kie=[(.22,q*.17,.70) for q in(1,-1)]; tube([(.20,.21,.69),(.27,.12,.70),(.28,0,.70),(.27,-.12,.70),(.20,-.21,.69)],.013,CH,par=z.r); [tube([(.19,q*.23,.69),(.215,q*.19,.692),(.24,q*.15,.695)],.020,C,par=z.r) for q in(1,-1)]
        ball((-.15,0,.565),.07,C,sc=(1.35,.85,.35),par=z.r); ball((.34,0,.66),.034,mat('#fff2c8',.3,emit=2),par=z.r); z.ko=pusty(z.r,(-.02,0,.22)); cyl((0,0,0),.055,.012,CH,rot=(math.pi/2,0,0),par=z.ko)
        for q in(1,-1): tube([(0,q*.03,0),(0,q*.035,q*.04),(0,q*.04,q*.085)],.009,CH,par=z.ko); 
        z.l=None
    def jedz(z,obr): 
        z.ko.rotation_euler=(0,obr,0); [setattr(k,'rotation_euler',(0,obr*2.2,0)) for k in z.kola]; o=[]
        for q in(1,-1): o.append((-.02+q*.085*math.sin(obr),q*.085,.22+q*.085*math.cos(obr)-.0))
        return dict(biodra=(-.14,0,.625),stopaL=o[0],stopaP=o[1],L=z.kie[0],R=z.kie[1],pochyl=(0,.30,0),glowa=(0,-.20,0),lokL=(-.1,1,-.6),lokP=(-.1,-1,-.6),kolL=(1,.25,.2),kolP=(1,-.25,.2))
class Samolot:
    """zabawkowy dwupłatowo-prosty samolot, rozpiętość ok. 2.6; pilot = głowa ludzika w goglach"""
    def __init__(z,loc=(0,0,0),kol='#5f7f4a'):
        z.r=pusty(None,loc); L=mat(kol,.45,coat=.3,bump=.15,bscale=30,var=.08); J=mat('#e9dfc6',.6); C=mat('#1a1c20',.5); CH=mat('#dfe4e8',.15,metal=1); O=mat('#e6b23c',.4,coat=.4); b=z.r
        k=lathe([(0,-1.15),(.05,-1.13),(.13,-.75),(.235,-.1),(.26,.35),(.25,.62),(.20,.72),(0,.74)],L,par=b,rot=(0,math.pi/2,0)); lathe([(.262,.52),(.268,.56),(.262,.60)],O,par=b,rot=(0,math.pi/2,0)); lathe([(0,.94),(.05,.92),(.085,.82),(.09,.74),(0,.73)],O,par=b,rot=(0,math.pi/2,0))
        box((.22,0,-.08),(.52,2.7,.055),L,.027,par=b); [box((.22,q*1.05,-.049),(.52,.22,.012),J,.004,par=b) for q in(1,-1)]; box((-1.0,0,.05),(.28,.95,.04),L,.018,par=b); profil([(-1.16,.05),(-1.18,.42),(-1.02,.46),(-.80,.10)],-.02,.02,O,.012,b)
        [ (cyl((.35,q*.42,-.42),.12,.07,C,rot=(math.pi/2,0,0),par=b),tube([(.30,q*.40,-.10),(.33,q*.41,-.26),(.35,q*.42,-.42)],.022,CH,par=b)) for q in(1,-1)]
        z.smig=pusty(b,(.84,0,0)); [box((0,0,q*.24),(.025,.075,.46),mat('#5a3a22',.4,coat=.5),.012,rot=(0,0,.35*q),par=z.smig) for q in(1,-1)]
        ball((-.10,0,.20),.20,C,sc=(1.2,.8,.35),par=b); tafla([(.17,-.15,.22),(.17,.15,.22),(.08,.12,.42),(.08,-.12,.42)],mat('#bcd6e4',.03,coat=1,alpha=.18),b)
        z.l=Ludzik(bluza='#7a4a26',spodnie='#4b3a2a',wlosy='#5a3a22',kaptur=False); z.l.r.parent=b; z.l.r.location=(-.12,0,-.30)
        H=mat('#6d4123',.6,bump=.4,bscale=30); lathe([(.196,.02),(.204,.06),(.205,.12),(.17,.22),(.10,.285),(0,.30)],H,(-.018,0,.10),par=z.l.gl); [ball((-.02,q*.19,.13),.06,H,sc=(.8,.45,1.3),par=z.l.gl) for q in(1,-1)]
        for q in(1,-1): obrecz(.055,.012,CH,pusty(z.l.gl,(.186,q*.066,.185)),'x')
        tube([(.17,.12,.19),(.06,.20,.20),(-.10,.19,.20)],.012,C,par=z.l.gl); tube([(.17,-.12,.19),(.06,-.20,.20),(-.10,-.19,.20)],.012,C,par=z.l.gl); tube([(-.05,.10,.26),(-.18,.12,.30),(-.34,.10,.36),(-.50,.16,.38),(-.66,.08,.34)],.035,mat('#f4efe2',.8,sheen=.5),radii=[1,1.1,1.2,1.1,.8],par=z.l.r)
    def krec(z,t): z.smig.rotation_euler=(t*46,0,0)
class Wzrok:
    """świecąca linia od oczu do celu z pierścieniem na celu"""
    def __init__(z,kol='#ffd21f',gr=.014,pier=.16,sila=1.7):
        z.m,z.e=emit(kol,sila); z.sila=sila; z.o=cyl((0,0,0),1,1,z.m,seg=16,bev=0); z.gr=gr; z.p=pusty(None); obrecz(pier,.014,z.m,z.p,'x'); obrecz(pier*.55,.010,z.m,z.p,'x'); z.kr=[ball((0,0,0),gr*2.1,z.m,seg=12) for _ in range(7)]
        for q in[z.o]+z.kr: q.visible_shadow=False
    def ustaw(z,a,b,t=0,k=1,widac=1,sk=1,drga=0):
        """k = jak daleko sięga (0..1)"""
        a=Vector(a); b=Vector(b); c=a.lerp(b,max(.001,k)); d=c-a; z.o.location=(a+c)/2; z.o.rotation_mode='QUATERNION'; z.o.rotation_quaternion=d.to_track_quat('Z','Y'); g=z.gr*(1+drga*math.sin(t*70)); z.o.scale=(g,g,max(.001,d.length))
        z.p.location=c; z.p.rotation_mode='QUATERNION'; z.p.rotation_quaternion=(a-b).to_track_quat('X','Z'); s_=sk*(1+.10*math.sin(t*14)); z.p.scale=(s_,)*3
        for i,q in enumerate(z.kr): q.location=a.lerp(c,((t*1.3+i/7)%1)); q.hide_render=not widac
        z.o.hide_render=not widac; [setattr(q,'hide_render',not(widac and k>.97)) for q in z.p.children]
    @staticmethod
    def oczy(l): bpy.context.view_layer.update(); return l.gl.matrix_world@Vector((.19,0,.19))
