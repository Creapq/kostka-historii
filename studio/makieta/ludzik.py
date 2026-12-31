"""Ludzik-zabawka z winylu (Blender). Wysokość ok. 1.0, twarz w stronę +X. poza(...) ustawia go w danej chwili."""
def pusty(par=None,loc=(0,0,0)):
    o=D.objects.new('e',None); bpy.context.collection.objects.link(o); o.location=loc
    if par: o.parent=par
    return o
def ustaw(c,pts,radii=None):
    sp=c.data.splines[0]
    for i,p in enumerate(pts):
        sp.points[i].co=(*p,1)
        if radii: sp.points[i].radius=radii[i]
def lokiec(a,b,l1,l2,strona):
    """zgięcie kończyny: punkt między a i b, wygięty w stronę wektora strona"""
    a=Vector(a);b=Vector(b);d=b-a;L=min(d.length,(l1+l2)*.999);u=d.normalized();x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(l1*l1-x*x,0));s=Vector(strona);s=(s-u*s.dot(u)).normalized()
    return a+u*x+s*h,a+u*L
class Ludzik:
    def __init__(z,loc=(0,0,0),yaw=0,skala=1,bluza='#f2b705',spodnie='#2f4a73',skora='#f0b88f',wlosy='#4a2c1a',siwy=False,okulary=False,kapielowki=False,kaptur=True):
        z.r=pusty(None,loc); z.r.rotation_euler=(0,0,yaw); z.r.scale=(skala,)*3
        z.bio=pusty(z.r,(0,0,.30))
        S=mat(skora,.42,coat=.25,sss=.25); B=mat(bluza,.62,bump=.25,bscale=160,sheen=.3) if not kapielowki else S; P=mat(spodnie,.7,bump=.25,bscale=200); BU=mat('#f4f1ea',.4,coat=.3); W=mat(wlosy if not siwy else '#cfcac2',.5,bump=.5,bscale=25)
        z.S,z.B=S,B
        prof=[(.0,-.045),(.085,-.04),(.118,.0),(.128,.06),(.122,.13),(.108,.20),(.085,.255),(.05,.285),(0,.292)]
        z.tors=lathe(prof,B,par=z.bio); z.tors.scale=(.86,1.05,1); z.tors.modifiers.new('s','SUBSURF').levels=1; z.tors.modifiers[-1].render_levels=1
        pas=lathe([(.0,-.055),(.09,-.052),(.124,-.01),(.128,.035),(.122,.04)],P,par=z.bio); pas.scale=(.88,1.07,1)
        if not kapielowki:
            tube([(.082,-.05,.03),(.10,0,.022),(.082,.05,.03),(.082,.05,.085),(.092,0,.09),(.082,-.05,.085)],.0045,mat('#d79c00',.7),par=z.bio,cyc=True)
            if kaptur: k=lathe([(.075,.24),(.112,.25),(.118,.285),(.09,.31),(.07,.30)],B,par=z.bio); k.scale=(1,1.05,1); k.location=(-.02,0,-.012)
        z.gl=pusty(z.bio,(0,0,.30))
        ball((0,0,.165),.185,S,sc=(.95,1.0,.98),par=z.gl)
        for b in(1,-1): ball((-.01,b*.183,.15),.042,S,sc=(.6,.5,1),par=z.gl)
        z.nos=ball((.180,0,.145),.026,mat(skora,.42,coat=.25,sss=.4),sc=(.9,.85,.8),par=z.gl)
        # włosy: czapa z grzywką
        import bmesh
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.200,segments=64,ring_count=40); h=bpy.context.object
        bm=bmesh.new(); bm.from_mesh(h.data)
        for v in bm.verts:
            x,y,zz=v.co; a=math.atan2(y,x); linia=.055+.045*math.cos(a)+.012*math.sin(a*9)   # niżej z tyłu
            linia=.085+.018*math.sin(a*7) if abs(a)<1.15 else -.06+.01*math.sin(a*11)
            v.co.z=max(zz,linia-.0) if zz<linia else zz*1.04+.006*math.sin(a*8+zz*20)
            if zz<linia: k=.93; v.co.x*=k; v.co.y*=k
        bm.to_mesh(h.data); bm.free(); h.location=(-.012,0,.172); fin(h,W,True,z.gl); h.modifiers.new('s','SMOOTH').iterations=2
        for i,(yy,zz,rr) in enumerate([(.05,.315,.05),(-.01,.335,.055),(-.07,.315,.05)]): ball((.085,yy,zz),rr,W,sc=(1.25,.8,.55),rot=(0,.45,yy*4),par=z.gl)
        z.brwi=[tube([(0,-.028,0),(0,0,.006),(0,.028,0)],.0085,W,par=z.gl) for _ in(0,1)]
        z.oko=[];z.zr=[];z.pow=[]
        for b in(1,-1):
            e=pusty(z.gl,(.148,b*.066,.185)); ball((0,0,0),.043,mat('#fffdf8',.15,coat=1),par=e)
            q=pusty(e); ball((.030,0,0),.020,mat('#1a1310',.1,coat=1),sc=(.75,1,1),par=q); ball((.0445,-.007,.009),.0048,mat('#ffffff',.2,emit=1.5),par=q)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.0455,segments=40,ring_count=24); p=bpy.context.object; bm=bmesh.new(); bm.from_mesh(p.data); bmesh.ops.delete(bm,geom=[g for g in bm.verts if g.co.z<-.001],context='VERTS'); bm.to_mesh(p.data); bm.free(); fin(p,S,True,e)
            z.oko.append(e); z.zr.append(q); z.pow.append(p)
        z.usta=tube([(0,-.05,0),(0,-.025,0),(0,0,0),(0,.025,0),(0,.05,0)],.0072,mat('#7a3326',.5),par=z.gl)
        z.otw=ball((.168,0,.078),.03,mat('#5a1f1a',.6),sc=(.35,1,1),par=z.gl)
        if siwy:
            for b in(1,-1): tube([(.178,b*.004,.118),(.176,b*.035,.112),(.158,b*.066,.092)],.0155,W,radii=[1,.95,.4],par=z.gl)
        z.okulary=None
        if okulary:
            C=mat('#101014',.08,coat=1); z.okulary=pusty(z.gl)
            for b in(1,-1): ball((.182,b*.067,.183),.056,C,sc=(.28,1.05,.85),par=z.okulary); tube([(.175,b*.115,.195),(.09,b*.178,.195),(-.01,b*.192,.185)],.006,C,par=z.okulary)
            tube([(.196,-.02,.195),(.198,.02,.195)],.007,C,par=z.okulary)
        z.reka=[tube([(0,0,0)]*5,.034,B,radii=[1.12,1.05,1,.98,1.02],par=z.r,res=16) for _ in(0,1)]; z.dlon=[]
        for b in(1,-1):
            d=pusty(z.r); ball((0,0,0),.040,S,sc=(1,.8,1),par=d); ball((.016,-b*.026,.026),.0165,S,sc=(1,1,1.5),par=d); z.dlon.append(d)
        z.noga=[tube([(0,0,0)]*5,.045,P if not kapielowki else S,radii=[1.15,1.05,1,.95,.98],par=z.r,res=16) for _ in(0,1)]; z.but=[]
        for b in(1,-1):
            d=pusty(z.r); ball((.022,0,.028),.05,BU if not kapielowki else S,sc=(1.45,.95,.62),par=d)
            if not kapielowki: ball((.022,0,.010),.053,mat('#d9442b',.5),sc=(1.47,.97,.22),par=d)
            z.but.append(d)
        z.poza()
    def poza(z,L=(.05,.20,.30),R=(.05,-.20,.30),stopaL=(0,.065,0),stopaP=(0,-.065,0),biodra=(0,0,.30),pochyl=(0,0,0),glowa=(0,0,0),patrz=(0,0),powieki=(.25,.25),usmiech=.5,buzia=0,brwi=(0,0),obrL=(0,0,0),obrP=(0,0,0),butL=0,butP=0,lokL=(-.6,.7,-.4),lokP=(-.6,-.7,-.4),kolL=(1,.15,0),kolP=(1,-.15,0)):
        """dłonie i stopy w układzie ludzika; pochyl/glowa = (na bok, w przód, obrót) rad; brwi (wysokość, skos); buzia 0..1 otwarta"""
        z.bio.location=biodra; z.bio.rotation_euler=pochyl; z.gl.rotation_euler=glowa
        M=Matrix.Translation(biodra)@Euler(pochyl).to_matrix().to_4x4()
        for i,(cel,b,lk,ob) in enumerate(((L,1,lokL,obrL),(R,-1,lokP,obrP))):
            a=M@Vector((0,b*.098,.232)); k,c=lokiec(a,cel,.135,.135,lk); ustaw(z.reka[i],[a-(k-a)*.12,a.lerp(k,.5),k,k.lerp(c,.5),a+(c-a)*.93 if (c-a).length>.2 else k.lerp(c,.9)]); z.dlon[i].location=c; z.dlon[i].rotation_euler=ob
        for i,(cel,b,kl,ob) in enumerate(((stopaL,1,kolL,butL),(stopaP,-1,kolP,butP))):
            a=M@Vector((0,b*.062,-.01)); q=Vector(cel)+Vector((0,0,.045)); k,c=lokiec(a,q,.14,.14,kl); ustaw(z.noga[i],[a,a.lerp(k,.5),k,k.lerp(c,.5),c]); z.but[i].location=c-Vector((0,0,.045)); z.but[i].rotation_euler=(0,ob,0)
        for i in(0,1):
            z.zr[i].rotation_euler=(0,-patrz[1],patrz[0]); z.pow[i].rotation_euler=(0,math.radians(-62+97*powieki[i]),0)
            b=1-2*i; z.brwi[i].location=(.176,b*.066,.243+brwi[0]*.02); z.brwi[i].rotation_euler=(b*brwi[1]*.5,0,b*.30)
        u=[]
        for y in(-.05,-.025,0,.025,.05):
            w=1-.45*buzia; yy=y*w; u.append((.1765-1.9*yy*yy,yy,.082+usmiech*((yy/.05)**2-.5)*.026+(.030*buzia*(1-(yy/.05)**2))))
        ustaw(z.usta,u); z.otw.scale=(.35,.55+.5*buzia,max(.02,1.0*buzia)); z.otw.hide_render=buzia<.05
from mathutils import Euler
