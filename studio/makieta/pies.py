"""Pluszowy kundelek z prawdziwym futrem (Blender, włosy = hair_curves). Długość ok. 1, wysokość ok. .95, pysk w stronę +X.
Części są sztywne i podpięte pod puste obiekty, więc futro liczy się raz. poza(...) ustawia psa w danej chwili. Wczytywać po ludzik.py i modele.py."""
def mat_futro(kol,jasny):
    k='futro'+kol
    if k in _m: return _m[k]
    m=D.materials.new('futro'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); L=nt.links.new
    h=_wezel(nt,'ShaderNodeHairInfo'); r=rampa(nt,h.outputs['Random'],[(0,kol),(1,jasny)]); g=rampa(nt,h.outputs['Intercept'],[(0,'#b8b8b8'),(.6,'#ffffff')])
    mx=_wezel(nt,'ShaderNodeMix',data_type='RGBA',blend_type='MULTIPLY'); mx.inputs[0].default_value=1; c=[i for i in mx.inputs if i.type=='RGBA']; L(r,c[0]); L(g,c[1]); L([o for o in mx.outputs if o.type=='RGBA'][0],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=.55; b.inputs['Sheen Weight'].default_value=.3; b.inputs['Specular IOR Level'].default_value=.35; _m[k]=m; return m
FRG=np.random.default_rng(11)
def futro(o,gest,dl,kier,m,par,opad=.55,maska=None,gr=.0017):
    """włosy na siatce o (sztywnej); kier = kierunek układania sierści w układzie części"""
    dg=bpy.context.evaluated_depsgraph_get(); dg.update(); me=o.evaluated_get(dg).to_mesh(); M=np.array(o.matrix_basis); V=np.array([v.co[:] for v in me.vertices])@M[:3,:3].T+M[:3,3]
    me.calc_loop_triangles(); T=np.array([t.vertices[:] for t in me.loop_triangles]); A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; X=np.cross(B-A,C-A); ar=np.linalg.norm(X,axis=1)/2
    N=int(ar.sum()*gest); i=FRG.choice(len(T),N,p=ar/ar.sum()); u,v=FRG.random((2,N)); q=u+v>1; u[q],v[q]=1-u[q],1-v[q]; P=A[i]+(B[i]-A[i])*u[:,None]+(C[i]-A[i])*v[:,None]
    c=V.mean(0); n=X[i]/(2*ar[i][:,None]+1e-12); n*=np.sign((n*(P-c)).sum(1))[:,None]
    if maska is not None: k=maska(P); P,n=P[k],n[k]; N=len(P)
    k=np.asarray(kier,float); k/=np.linalg.norm(k); st=k-n*(n@k)[:,None]; st/=np.linalg.norm(st,axis=1)[:,None]+1e-6; st+=FRG.normal(0,.16,(N,3)); l=dl*FRG.uniform(.65,1.15,N)[:,None]
    kk=n*(1-opad)+st*opad; kk/=np.linalg.norm(kk,axis=1)[:,None]; k2=n*(.6-opad*.6)+st; k2/=np.linalg.norm(k2,axis=1)[:,None]
    pts=np.stack([P-n*.004,P+kk*l*.38,P+kk*l*.62+k2*l*.10,P+kk*l*.72+k2*l*.32],1); hc=D.hair_curves.new('f'); hc.add_curves([4]*N); hc.attributes['position'].data.foreach_set('vector',pts.astype(np.float32).ravel())
    ra=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); ra.data.foreach_set('value',np.tile(np.array([1,.85,.6,.12],np.float32)*gr,N)); hc.materials.append(m)
    f=D.objects.new('f',hc); bpy.context.collection.objects.link(f); f.parent=par; o.evaluated_get(dg).to_mesh_clear(); return f
class Pies:
    def __init__(z,loc=(0,0,0),yaw=0,skala=.62,gest=1.0,kol=('#b5702c','#dc9a4c'),jasne=('#f0dfc0','#fff8e8'),ciemne=('#5d3418','#8a5226')):
        z.r=pusty(None,loc); z.r.rotation_euler=(0,0,yaw); z.r.scale=(skala,)*3; G=38000*gest
        F,J,C=mat_futro(*kol),mat_futro(*jasne),mat_futro(*ciemne); S=mat(kol[0],.8); SJ=mat(jasne[0],.8); SC=mat(ciemne[0],.8)
        def cz(c,r,sc,par,m,sk,kier,dl=.05,g=1,rot=(0,0,0),opad=.6,maska=None): o=ball(c,r,sk,sc=sc,rot=rot,par=par,seg=40); futro(o,G*g,dl,kier,m,par,opad,maska); return o
        # tułów
        z.bio=pusty(z.r,(0,0,.44)); cz((-.02,0,0),.20,(1.75,.90,.95),z.bio,F,S,(-1,0,-.5),.055); cz((.20,0,.02),.205,(1,.94,1.05),z.bio,F,S,(-1,0,-.6),.055); cz((-.27,0,.005),.185,(1,.98,1.0),z.bio,F,S,(-1,0,-.5),.055)
        cz((.285,0,-.045),.150,(.85,.85,1.2),z.bio,J,SJ,(-.1,0,-1),.075)     # jasna pierś
        # głowa
        z.gl=pusty(z.bio,(.33,0,.22)); cz((-.045,0,-.02),.135,(.95,.95,1.15),z.gl,F,S,(-.6,0,-1),.055,rot=(0,.5,0))
        cz((.05,0,.13),.205,(.98,1.0,.95),z.gl,F,S,(-1,0,.15),.036); cz((.225,0,.065),.105,(1.12,1.02,.80),z.gl,J,SJ,(-1,0,-.3),.026,1.5,opad=.75)
        for b in(1,-1): cz((.13,b*.105,.045),.095,(1,.9,.95),z.gl,J,SJ,(-1,b*.4,-.8),.050)
        cz((.185,0,.18),.050,(1.0,.62,1.5),z.gl,J,SJ,(-.6,0,1),.026,1.6,rot=(0,-.5,0),opad=.8)   # strzałka na czole
        N=mat('#17110f',.28,coat=.9,bump=.35,bscale=60); ball((.338,0,.098),.040,N,sc=(.72,1.12,.82),par=z.gl); [ball((.362,b*.018,.090),.010,mat('#050303',.6),sc=(.6,1,1),par=z.gl) for b in(1,-1)]
        z.usta=[tube([(0,0,0)]*4,.0058,mat('#3a211a',.5),par=z.gl) for _ in(0,1)]; z.zuch=pusty(z.gl,(.135,0,.02)); cz((.085,0,-.020),.066,(1.25,.85,.45),z.zuch,J,SJ,(-1,0,-.4),.022,1.6); z.jez=ball((.10,0,.004),.044,mat('#e8778a',.35,coat=.6,sss=.4),sc=(1.5,.75,.22),par=z.zuch)
        z.oko=[];z.zr=[];z.pow=[];z.brwi=[]
        for b in(1,-1):
            e=pusty(z.gl,(.180,b*.094,.166)); e.scale=(1.32,)*3; ball((0,0,0),.046,mat('#fbf6ee',.12,coat=1),par=e); q=pusty(e); ball((.0145,0,0),.0365,mat('#4a2611',.08,coat=1),sc=(.95,1,1),par=q); ball((.0275,0,0),.0255,mat('#080404',.05,coat=1),sc=(.95,1,1),par=q); ball((.0415,-.012,.015),.0078,mat('#ffffff',.2,emit=2.2),par=q); ball((.0465,.010,-.010),.0038,mat('#ffffff',.2,emit=1.4),par=q)
            pw=pusty(e); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0565,segments=40,ring_count=24); p=bpy.context.object; bm=bmesh.new(); bm.from_mesh(p.data); bmesh.ops.delete(bm,geom=[g for g in bm.verts if g.co.z<-.001],context='VERTS'); bm.to_mesh(p.data); bm.free(); fin(p,mat('#a5672b',.7,bump=.6,bscale=90),True,pw); futro(p,G*2.2,.017,(-.2,0,1),F,pw,.8,maska=lambda P:P[:,0]>-.02,gr=.0015); tube([(.0585*math.cos(q),.0585*math.sin(q),-.002) for q in np.linspace(-1.35,1.35,9)],.0048,mat('#2a1710',.5),radii=[.3,.8,1,1,1,1,1,.8,.3],par=pw)
            br=pusty(z.gl,(.178,b*.088,.232)); cz((0,0,0),.024,(.9,1.5,.75),br,J,SJ,(-.5,b,.6),.026,2.4); z.oko.append(e); z.zr.append(q); z.pow.append(pw); z.brwi.append(br)
        # uszy: dwa człony, opadające
        z.ucho=[];z.ucho2=[]
        for b in(1,-1):
            u=pusty(z.gl,(.015,b*.150,.255)); cz((0,b*.028,-.060),.085,(.80,.42,1.05),u,C,SC,(-.2,0,-1),.045,1.3); v=pusty(u,(0,b*.045,-.120)); cz((0,b*.004,-.055),.080,(.82,.36,1.15),v,C,SC,(-.2,0,-1),.055,1.3); z.ucho.append(u); z.ucho2.append(v)
        # obroża z zawieszką
        z.obr=pusty(z.gl,(-.055,0,-.055)); z.obr.rotation_euler=(0,.55,0); tube([(.170*math.cos(a),.170*math.sin(a),0) for a in np.linspace(0,2*math.pi,17)[:-1]],.020,mat('#d8262b',.45,coat=.4,bump=.2),par=z.obr,cyc=True); cyl((.205,0,-.050),.036,.010,mat('#f0c040',.2,metal=1),rot=(0,math.pi/2-.5,0),par=z.obr)
        # ogon: łańcuch
        z.og=[]; p=pusty(z.bio,(-.435,0,.07)); 
        for q in range(4): z.og.append(p); cz((-.055,0,0),.052-.006*q,(1.5,.9,.9),p,F if q<3 else J,S,(-1,0,-.5),.075-.008*q,1.3); p=pusty(p,(-.095,0,0))
        # nogi: udo, podudzie, łapa
        z.LA,z.LB=.205,.200; z.nog=[]
        for (x,y) in((.215,.105),(.215,-.105),(-.27,.110),(-.27,-.110)):
            tyl=x<0; a=pusty(z.r); b=pusty(z.r); c=pusty(z.r); cz((0,0,-z.LA/2),.075 if not tyl else .098,(.95,.80,1.65 if not tyl else 1.35),a,F,S,(0,0,-1),.045); cz((0,0,-z.LB/2+.005),.054,(.95,.9,2.05),b,F if tyl else J,S if tyl else SJ,(0,0,-1),.034,1.3)
            cz((.026,0,.038),.056,(1.35,1.05,.74),c,J,SJ,(1,0,-.2),.024,1.6,opad=.8); [ball((.088,yy,.022),.0105,mat('#3a2a22',.4,coat=.5),sc=(1.3,.7,.8),par=c) for yy in(-.030,0,.030)]
            z.nog.append((x,y,a,b,c))
        z.poza()
    def poza(z,biodra=(0,0,.44),pochyl=(0,0,0),glowa=(0,0,0),patrz=(0,0),powieki=(.2,.2),buzia=0,usmiech=0,brwi=(0,0),uszy=0,ucho_bok=0,ogon=(.5,0),lapy=((0,0,0),)*4,drz=0,t=0,oczy_do=None,uszy2=None):
        """pochyl/glowa=(bok, w dół+, obrót); uszy -1 położone do tyłu .. 0 zwis .. 1 postawione; ogon=(wysokość -1..1, machanie);
        lapy=przesunięcia (x,y,z) PL,PP,TL,TP od miejsca pod barkiem; drz=drżenie; brwi=(wysokość, smutek)"""
        d=lambda k,s=1:drz*.006*s*math.sin(t*(83+k*7)+k*2.1)
        B=Vector(biodra)+Vector((d(1),d(2),d(3,.5))); z.bio.location=B; z.bio.rotation_euler=(pochyl[0]+d(4,1.5),pochyl[1],pochyl[2]); z.gl.rotation_euler=(glowa[0]+d(5,3),glowa[1]+d(6,2),glowa[2]+d(7,3))
        bpy.context.view_layer.update(); M=Matrix.Translation(B)@Euler(z.bio.rotation_euler).to_matrix().to_4x4()
        for i,(x,y,a,b,c) in enumerate(z.nog):
            s=M@Vector((x,y,-.045)); q=Vector((x+lapy[i][0],y*1.05+lapy[i][1],lapy[i][2]+.045)); v=q-s
            if v.length>(z.LA+z.LB)*.995: q=s+v.normalized()*(z.LA+z.LB)*.995
            k,q2=lokiec(s,q,z.LA,z.LB,(-1,0,.1) if i<2 else (1,(1 if y>0 else -1)*.25,.1))
            for o,p0,p1 in((a,s,k),(b,k,q2)): o.location=p0; o.rotation_mode='QUATERNION'; o.rotation_quaternion=(p0-p1).to_track_quat('Z','Y')@Matrix.Rotation(-math.pi/2,3,'Z').to_quaternion() if False else (Vector((0,0,1))).rotation_difference(p0-p1)
            c.location=q2-Vector((0,0,.045)); c.rotation_euler=(0,min(.9,max(0,lapy[i][2]*3)),0)
        for i,b in enumerate((1,-1)):
            if oczy_do is not None:
                bpy.context.view_layer.update(); W=z.r.matrix_basis@M@Matrix.Translation(z.gl.location)@Euler(z.gl.rotation_euler).to_matrix().to_4x4(); v=W.inverted()@Vector(oczy_do)-z.oko[i].location; yw=max(-.6,min(.6,math.atan2(v.y,v.x))); pt=max(-.5,min(.5,math.atan2(v.z,math.hypot(v.x,v.y))))
            else: yw,pt=patrz
            z.zr[i].rotation_euler=(0,-pt,yw+b*.10); z.pow[i].rotation_euler=(-b*(.22+.30*brwi[1]),math.radians(-58+92*powieki[i]),b*.12)
            z.brwi[i].location=(.176+.004*brwi[0],b*(.088-.014*max(0,brwi[1])),.232+.018*brwi[0]); z.brwi[i].rotation_euler=(-b*brwi[1]*.75,0,b*.3)
            us=uszy if uszy2 is None else uszy2[i]; g_=max(0,-us); h_=max(0,us); z.ucho[i].rotation_euler=(b*(.18+1.25*h_+.55*g_+ucho_bok*b*.2+d(8+i,4)),1.0*g_+.10*h_,b*.35*g_); z.ucho2[i].rotation_euler=(b*(-.20-1.5*h_*(1-.4*h_)-.25*g_),.35*g_,0)
            w=.055; z_=lambda y:(-.034-.020*(1-(abs(y)/w-1)**2)*(1) +(usmiech if usmiech>0 else usmiech*.55)*.046*(abs(y)/w)**1.5)
            px=lambda y,zz:.227+.1176*math.sqrt(max(.02,1-(y/.107)**2-((zz-.065)/.086)**2))+.010
            ustaw(z.usta[i],[(px(y,.065+z_(y)),b*abs(y),.065+z_(y)) for y in(.0,.018,.036,.054)])
        z.zuch.rotation_euler=(0,.10+.42*buzia,0); z.zuch.location=(.135,0,.028-.012*buzia); z.jez.hide_render=buzia<.12; z.jez.location=(.10+.03*buzia,0,.004)
        for q,o in enumerate(z.og): o.rotation_euler=(0,(.55*ogon[0] if q else .75*ogon[0])*1.0+.0,ogon[1]*(.35+.12*q)*math.sin(t*15-q*.7))
    def chod(z,t,v=1.0,krok=.17,bieg=0,**k):
        """ruch łap po linii prostej: v = prędkość w jednostkach psa na sekundę"""
        f=t*v/(krok*2)*math.pi; L_=[]
        for i,fa in enumerate((0,math.pi,math.pi,0) if not bieg else (0,.5,math.pi,math.pi+.5)): s_,c_=math.sin(f+fa),math.cos(f+fa); L_.append((krok*s_,0,max(0,c_)*(.075+.06*bieg)))
        d=dict(lapy=L_,biodra=(0,0,.43+.012*abs(math.cos(f))+.03*bieg*math.sin(f*1)),pochyl=(.02*math.sin(f),.03+.07*bieg*math.cos(f),0),glowa=(0,.02*math.sin(f*2),0),t=t); d.update(k); z.poza(**d); return f
