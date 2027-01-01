"""Film „dziura”: 10 milionów za skok do dziury na wylot Ziemi. Użycie: patrz makieta/wspolne.py"""
import os
BAZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../makieta'); PROJ='dziura'
for q_ in('wspolne','auto','otchlan'): exec(open(f'{BAZA}/{q_}.py').read())
LOOK='AgX - Punchy'; EKSP=.6
KOL=[('oferta',0),('krawedz',at(0,3)-.08),('zulawy',at(1)-.14),('swiat',at(1,4)-.10),('podpis',at(2)-.14),('skok',at(2,1)-.10),('predkosc',at(3)-.14),('zar',at(4)-.14),('skafander_',at(4,5)-.10),('przekroj',at(5)-.14),('srodek',at(5,3)-.08),('wgore',at(6)-.14),('wolniej',at(7)-.12),('koniec8',at(8)-.14),('wahadlo',at(9)-.14),('reka',at(10)-.14),('brak',at(11)-.16),('pacyfik',at(12)-.14),('znalazl',at(12,3)-.10),('ucieczka',at(13)-.12),('wypada',at(14)-.14),('zywy',at(14,3)-.10),('ponizej',at(15)-.14),('fontanna',at(16)-.16)]
PRZES=dict(oferta=.0,skok=.0,brak=.0,reka=.0)
OR='#f0641a'
def bohater(): l=Ludzik(bluza=OR,spodnie=OR,wlosy='#4a2c1a',kaptur=False); l.helm=skafander(l); return l
def agent(): 
    l=Ludzik(bluza='#1b1e25',spodnie='#14161b',wlosy='#15120f',okulary=True,kaptur=False); box((.108,0,.19),(.02,.06,.14),mat('#f6f6f2',.6),.006,rot=(0,-.18,0),par=l.bio); box((.122,0,.17),(.012,.022,.13),mat('#c8232c',.5),.004,rot=(0,-.18,0),par=l.bio); return l
LEK=dict(powieki=(-.05,-.05),brwi=(.7,-.8),usmiech=-.5,buzia=.5); KRZYK=dict(powieki=(-.05,-.05),brwi=(1,-.7),usmiech=-.3,buzia=1)
def dzien(): niebo('#2f86e6','#cfe8fb',.9,.5,3); slonce(-.8,.75,'#ffe6b8',4.2)
def kielbasa(): pass
def okolica(mlyn=(-6.2,2.6,0),tab=1):
    ziemia_z_dziura(); w,S=wiatrak(mlyn,1.25,.25); rg=np.random.default_rng(4); pts=[(rg.uniform(-15,-8),rg.uniform(-11,11),0) for _ in range(46)]+[(-4.5,-3.6,0),(-5.6,-4.4,0),(-3.6,4.9,0)]; drzewa(pts,rg.uniform(1.2,2.2,len(pts)),kol=('#5c9a3c','#79ad48','#4a8a3a'),iglaste=False)
    for y in(-2.9,): box((-4,y,.012),(20,.55,.02),mat('#2f86c9',.06,coat=1),0); box((-4,y+.34,.03),(20,.14,.09),mat('#6f8a45',.9,bump=.6),.03)
    chata(-7.2,-5.6,1.3,math.pi/2,snieg=0,seed=2)
    if tab: tablica((-1.55,-1.15,0),'ŻUŁAWY',.35)
    return S
def szyb(kol=None,g=12,d=-12): return Tunel(.93,d,-4.6,ile=150,wiel=(.07,.17)) if 0 else Tunel(.93,d,-Tunel.OKR*2+.0,ile=190,wiel=(.07,.17))
# ---------- na powierzchni ----------
def u_oferta():
    """z wnętrza dziury w górę: twarz nad krawędzią, walizka z pieniędzmi, kamyk leci w dół"""
    dzien(); ziemia_z_dziura(trawa=3000); T=Tunel(.93,-8,-8,ile=190,wiel=(.07,.16)); l=bohater(); a=agent(); w=Walizka((0,0,0),0,.50); banknoty(w.r); light('AREA',(0,0,-3.0),(0,0,0),'#ffd9a8',150,1.3); light('POINT',(.1,.1,-.6),None,'#fff0d8',14,.3); K=Roj(26,('#7d5a3a','#8a7a66','#6b4a30'),matkol(.9,.5,12)); rg=np.random.default_rng(3); k0=np.stack([rg.uniform(-.75,-.35,26),rg.uniform(-.25,.45,26),rg.uniform(-.1,1.0,26)],1)
    def f(t,u):
        d=.05*math.sin(t*12)*max(0,1-t/1.2); l.r.location=(-.98,-.20,.02); l.r.rotation_euler=(0,0,.15); l.poza(**LEK,pochyl=(0,.62+d,0),glowa=(0,.42-d,0),patrz=(0,-.35),L=(.16,.32,.56+2*d),R=(.16,-.32,.56-2*d),lokL=(0,1,0),lokP=(0,-1,0),biodra=(-.06,0,.29))
        a.r.location=(-.72,.72,.02); a.r.rotation_euler=(0,0,-.75); a.poza(pochyl=(0,.50,0),glowa=(0,.30,0),L=(.34,.17,.30),R=(.34,-.17,.30),usmiech=.8,biodra=(-.06,0,.29)); w.r.location=(-.30,.30,.34); w.r.rotation_euler=(0,2.05,-.75); w.otworz(1)
        z=k0[:,2]-.2-2.2*np.clip(t+.05,0,9)**2; K.ustaw(np.stack([k0[:,0],k0[:,1],z],1),.02+.03*k0[:,2:3]); kam((.40,-.02,-1.72+.15*u),(-.42,.12,.25),54,2.0,6,drg=.004,t=t)
    return f
def u_krawedz():
    dzien(); ziemia_z_dziura(trawa=6000); T=Tunel(.93,-20,-8,ile=190,wiel=(.07,.16)); e,_=emit('#ff8a2a',3.5); cyl((0,0,-9.5),1.0,.02,e,bev=0); light('POINT',(0,0,-7.5),None,'#ff7a2a',500,.5); light('POINT',(0,0,-1.9),None,'#ff6a1a',150,.3); l=bohater()
    def f(t,u):
        l.r.location=(-.93,0,.03); l.poza(**LEK,pochyl=(0,.30,0),glowa=(0,.35,0),L=(.10,.34,.50+.04*math.sin(t*11)),R=(.10,-.34,.50-.04*math.sin(t*11)),lokL=(0,1,0),lokP=(0,-1,0)); kam((-2.5+.25*u,.95,2.75-.1*u),(-.05,-.05,-.15),50,None,7)
    return f
def u_zulawy():
    dzien(); S=okolica(); Tunel(.93,-12,-8,ile=190,wiel=(.07,.16)); l=bohater(); a=agent(); w=Walizka((-.95,1.05,.0),-.2,.42); w.otworz(0)
    def f(t,u):
        S.rotation_euler=(t*1.1,0,0); l.r.location=(-1.08,-.05,.03); l.poza(powieki=(.2,.2),brwi=(.5,-.4),usmiech=.2,glowa=(0,.2,0),patrz=(0,-.3)); a.r.location=(-1.25,.62,.02); a.r.rotation_euler=(0,0,-.5); a.poza(usmiech=.6,R=(.25,-.12,.46),glowa=(0,0,-.1)); kam((4.0-.5*u,-.5,1.75-.15*u),(-1.1,.05,.52),45,None,9)
    return f
def glob_scena(): niebo('#04060f','#0a1230',.35); gwiazdy(); slonce(.3,.5,'#fff0d8',3.0); light('AREA',(3,-2,2),(0,0,0),'#9fc4ff',90,2); return globus()
def u_swiat():
    e,k=glob_scena(); ZN=mat('#ffe14a',.4,emit=.8); a=napis('START',(.15,.40,1.10),.17,ZN); b=napis('META',(.15,.38,-1.12),.17,ZN)
    def f(t,u): k.location=(.13,0,1.05); e.rotation_euler=(0,0,.35*(1-e3(u*1.3))); b.hide_render=t<chw('swiat',1,6)-.1; kam((4.9-.3*u,.35,lerp(.75,-.25,e3((t-.1)/1.0))),(0,0,lerp(.45,-.25,e3((t-.1)/1.0))),40,None,20)
    return f
def u_podpis():
    dzien(); ziemia_z_dziura(trawa=100); box((0,0,.30),(.52,.38,.02),mat('#7a4a28',.5,bump=.3),.01); box((.0,0,.313),(.47,.33,.006),mat('#fbf8ef',.8),.002); INK=mat('#1a1d24',.6); napis('UMOWA',(-.15,0,.318),.055,INK,rot=(0,0,math.pi/2),gl_=.0008); napis('10 000 000 ZŁ',(-.07,0,.318),.034,mat('#c8232c',.6),rot=(0,0,math.pi/2),gl_=.0008); [box((.0+.03*i,0,.317),(.006,.26,.001),mat('#9aa0a8',.8),0) for i in range(3)]; box((.17,.03,.317),(.003,.20,.001),INK,0)
    pts=[(.155+.022*math.sin(i*1.9),-.055+.0115*i,.3185) for i in range(16)]; P_=[tube(pts[:i+2],.0028,mat('#1b3fa8',.4)) for i in range(0,14)]; d=pusty(); ball((0,0,0),.055,mat('#f0b88f',.42,coat=.25,sss=.25),sc=(1.1,.9,.8),par=d); tube([(.05,.03,-.02),(.13,.09,-.01),(.25,.2,.05)],.05,mat(OR,.62,sheen=.3),par=d); tube([(-.045,-.02,-.045),(.01,.0,.03),(.06,.025,.12)],.009,mat('#14161b',.3,coat=1),par=d)
    def f(t,u): k=min(13,int(t/.42*13)); [setattr(o,'hide_render',i>k) for i,o in enumerate(P_)]; q=pts[min(15,k+1)]; d.location=(q[0]+.05,q[1]+.02,.366); kam((.62,.06,.78),(.05,.02,.31),36,None,5)
    return f
def spadaj(l,t,x=0,y=0,z=0,yaw=0,pit=1.35,roll=0,am=1,**k):
    """swobodny spadek brzuchem w dół: twarz w stronę -Z"""
    M=Matrix.Rotation(yaw,3,'Z')@Matrix.Rotation(pit,3,'Y')@Matrix.Rotation(roll,3,'X'); l.r.rotation_euler=M.to_euler(); c=M@Vector((0,0,.45)); l.r.location=Vector((x,y,z))-c; w=math.sin(t*13)*.05*am; q=math.cos(t*10)*.05*am
    d=dict(L=(-.02,.33,.66+w),R=(-.02,-.33,.66-w),lokL=(-.4,1,0),lokP=(-.4,-1,0),stopaL=(-.10+q,.15,.06),stopaP=(-.10-q,-.15,.06),biodra=(0,0,.30),glowa=(0,-.35,0)); d.update(k); l.poza(**d)
def u_skok():
    dzien(); ziemia_z_dziura(trawa=2500); Tunel(.93,-8,-8,ile=190,wiel=(.07,.16)); l=bohater(); a=agent(); light('AREA',(0,0,-3.2),(0,0,0),'#ffd9a8',170,1.3); light('POINT',(.1,.1,-1.2),None,'#fff0d8',16,.3)
    def f(t,u):
        z=.55+1.1*t-2.6*t*t; spadaj(l,t,-.25+.25*min(1,t*2),0,z,pit=lerp(.9,1.5,e3(t/.5)),**KRZYK); a.r.location=(-1.05,.35,.02); a.r.rotation_euler=(0,0,-.3); a.poza(pochyl=(0,.45,0),glowa=(0,.35,0),usmiech=.9,L=(.16,.25,.62+.05*math.sin(t*14)),lokL=(0,1,.3)); kam((.28,-.05,-1.75-.4*u),(-.12,.02,.30),56,None,6,drg=.006,t=t)
    return f
ZIEM=('#6b4a30','#7d5a3a','#5a3d28','#8a6a48'); SKAL=('#5d6068','#74767d','#4a4c54','#86807a'); LAW=('#4a1f18','#5f2a1c','#38160f','#70351f')
def lot(kol,zar,v,n=1,gl='#ffb060',sl=70,tlo=None,sila=.5,sm='#fff3d0',zn=1,smn=90,smd=.55):
    """tunel wokół skoczka: on w zerze, ściany przesuwają się w górę z prędkością v"""
    s.view_settings.exposure=EKSP+.1; world('#1a0f08' if zar else '#10131a',.5); T=Tunel(1.3,-20,16,kol,zar,sila=sila,tlo=tlo); S=smugi(smn,1.3,sm,1.5) if smn else None; l=bohater(); light('AREA',(.9,-.7,-1.5),(0,0,0),'#fff0dc',34,.6); light('AREA',(-.6,.8,1.4),(0,0,0),gl,sl,.7); light('POINT',(0,0,-5),None,gl,sl*3.5,.4); light('POINT',(0,0,4),None,gl,sl*1.5,.4)
    def ust(t,x): T.przesun(zn*x); (smug_ust(S,t,v,1.3,smd,-10,6,zn) if S else None)
    return l,T,ust
def u_predkosc():
    l,T,U=lot(SKAL,None,15,gl='#9fc8ff',sl=60,sm='#dff0ff'); e,_=emit('#bfe2ff',3); cyl((0,0,13.8),1.5,.02,e,bev=0)
    def f(t,u): U(t,lerp(7,17,u)*t); spadaj(l,t,.0,0,.05*math.sin(t*5),yaw=.25*math.sin(t*1.7),roll=.15*math.sin(t*2.3),**KRZYK); kam((.40,-.25,-1.75+.15*u),(-.05,.0,.18),62,None,5,drg=.010,t=t,roll=.12*math.sin(t*1.5))
    return f
def u_zar():
    l,T,U=lot(LAW,'#ff3000',17,gl='#ff8a3a',sl=80,tlo='#3a120a',sm='#ffc46a')
    def f(t,u): U(t,16*t); spadaj(l,t,-.05,.0,0,yaw=-1.2+.3*u,pit=1.25,**LEK); kam((.20,-.84,-.55+.13*u),(-.05,.05,.05),80,None,5,drg=.009,t=t)
    return f
def u_skafander_():
    l,T,U=lot(LAW,'#ff7a00',17,gl='#ff9a3a',sl=80,tlo='#4a160a',sm='#ffd88a',sila=.7)
    def f(t,u):
        U(t,17*t); spadaj(l,t,0,0,0,am=.6,yaw=.1*math.sin(t*3),powieki=(.30,.30),brwi=(.5,.2),usmiech=.9,patrz=(.35*math.sin(t*3),0),L=(.10,.30,.60),R=(.17,-.215,.62+.02*math.sin(t*9)),lokP=(-.3,-1,-.4)); H=Vector((.66*1,0,0)); kam((.52,-.20,-1.12+.06*u),(.33,.0,-.05),46,None,4,drg=.006,t=t)
    return f
def u_przekroj():
    e,k=glob_scena(); c=napis('19 MIN',(.16,.47,.02),.17,mat('#ffffff',.4,emit=1))
    def f(t,u): k.location=(.13,0,lerp(.80,.0,e3(u*1.05))); e.rotation_euler=(0,0,.12*math.sin(t)); c.hide_render=True; kam((lerp(3.9,2.6,u),.15,lerp(.5,.15,u)),(0,.0,lerp(.35,.03,u)),42,None,20)
    return f
def u_srodek():
    s.view_settings.exposure=EKSP; l,T,U=lot(('#a5541a','#c26a20','#8a3f12','#d98a2a'),'#fff0a0',20,gl='#ffe08a',sl=130,tlo='#b5521a',sm='#ffffff',sila=2.4,smn=130,smd=.9)
    def f(t,u): U(t,22*t); spadaj(l,t,0,0,0,yaw=2.4*u,roll=.5*math.sin(t*3),**{**KRZYK,'usmiech':.6}); kam((.35,-.30,-1.7),(0,0,.1),62,None,5,drg=.014,t=t,roll=.8*u)
    return f
def u_wgore():
    """kamera obraca się o 180 stopni: spadanie w dół staje się spadaniem w górę"""
    l,T,U=lot(LAW,'#ff3000',12,gl='#ff8a3a',sl=80,tlo='#3a120a',sm='#ffc46a'); T0=chw('wgore',6,2)-.15
    def f(t,u):
        k=e3((t-T0)/.8); U(t,13*t); spadaj(l,t,0,0,0,yaw=-1.3,pit=1.15,powieki=(0,0),brwi=(1,0),usmiech=0,buzia=.6,patrz=(.3,.3*k)); kam((.18,-.84,-.42),(0,.05,.02),84,None,5,roll=math.pi*k,drg=.006,t=t)
    return f
def u_wolniej():
    l,T,U=lot(SKAL,None,3,gl='#9fc8ff',sl=60,smn=0)
    def f(t,u): U(t,-(5.0*t-1.5*t*t)); spadaj(l,t*.6,0,0,0,am=.5,yaw=-1.1,pit=-.20,powieki=(.3,.3),brwi=(.4,-.3),usmiech=.2,patrz=(0,.45),glowa=(0,-.35,0)); kam((.34,-.78,.42),(-.0,.05,.06),82,None,5)
    return f
def u_koniec8():
    e,k=glob_scena(); w=pusty(e,(.14,0,0)); R_=obrecz(.12,.012,mat('#ffe14a',.4,emit=2),w,'x')
    def f(t,u): z=-1.02*math.sin(min(1,t/1.35)*math.pi/2); k.location=(.13,0,z); R_.location=(0,0,z); q=max(0,t-1.35); R_.scale=(1+.5*math.sin(q*7)*(q>0),)*3; R_.hide_render=q<=0; kam((lerp(3.3,1.9,e3(t/1.4)),.25,lerp(-.3,-.95,e3(t/1.4))),(0,0,lerp(-.4,-.95,e3(t/1.4))),42,None,20)
    return f
def u_wahadlo():
    e,k=glob_scena(); N=7; G=[ball((.125,0,0),.05,mat('#ff7a1f',.5,emit=.6,alpha=.10+.03*i),par=e) for i in range(N)]
    def f(t,u):
        pz=lambda t:-1.02*math.cos(t*4.2); k.location=(.14,0,pz(t)); [setattr(o,'location',(.125,0,pz(max(0,t-.035*(N-i))))) for i,o in enumerate(G)]; kam((5.0-.3*u,.4,.35),(0,0,0),36,None,20)
    return f
# ---------- drugi koniec ----------
def tafla_w(r): return Woda(.0,r,46,90,'#39b8ee','#0f6fb8')
def swiatlo_wody(): world('#0a2030',.5); light('AREA',(0,0,2.6),(0,0,0),'#8fe0ff',150,1.4); light('AREA',(.8,-.6,-1.6),(0,0,0),'#ffe8d0',40,.6)
def u_reka():
    """z góry: skoczek leci do nas z wyciągniętą ręką"""
    s.view_settings.exposure=EKSP; swiatlo_wody(); T=Tunel(1.3,-20,0,SKAL); l=bohater()
    def f(t,u):
        T.przesun(-(2.6*t-.6*t*t)); q=e3(t/1.4); w=.03*math.sin(t*9); spadaj(l,t*.5,-.05,0,lerp(-.9,-.02,q),am=.5,yaw=.0,pit=-.55,powieki=(0,0),brwi=(.8,0),usmiech=.8,buzia=.45,patrz=(0,.35),glowa=(0,-.42,0),R=lv((.05,-.25,.55),(.27,-.13,.86+w),e3((t-chw('reka',10,3)+.15)/.35)),lokP=(-.2,-1,-.2),L=(.02,.32,.50)); kam((.62,-.10,1.28),(.02,-.02,-.10),58,1.4,4.5)
    return f
def bez(l): [setattr(o,'hide_render',True) for o in l.butle]
def u_brak():
    """jego oczami: w górze zamiast brzegu drży woda, przepływa cień wieloryba"""
    s.view_settings.exposure=EKSP; world('#0a2030',.6); Tunel(1.3,-8,-4,SKAL); W=tafla_w(1.5); W.o.location.z=2.2; W.o.data.materials[0]; em=D.materials.new('e'); em.use_nodes=True; nt=em.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); a_=_wezel(nt,'ShaderNodeAttribute',attribute_name='kol'); nt.links.new(a_.outputs['Color'],b.inputs['Base Color']); nt.links.new(a_.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.1; b.inputs['Roughness'].default_value=.08; W.o.data.materials[0]=em
    wl=wieloryb(.50); l=bohater(); bez(l); light('POINT',(0,0,1.2),None,'#8fe0ff',60,.5); light('AREA',(.5,-.4,-2.2),(0,0,0),'#ffe8d0',22,.5); RB=[ryba(k,.075) for k in('#ff8a2a','#ffd23a')]
    def f(t,u):
        W.ustaw(lambda X,Y,R,TH:(.07*np.sin(R*9-t*7)+.05*np.sin(X*6+t*4)*np.cos(Y*5-t*3)-.12*(1-(R/1.5)**2)+0*TH,.8*np.clip(np.sin(R*9-t*7+.8*np.sin(TH*3)*np.clip(R,0,1))-.72,0,1)*3)); wl.location=(-.25+.45*u,lerp(-.9,.55,u),1.93); wl.rotation_euler=(0,.75,1.2); [setattr(r,'location',(.35-.5*i+.2*math.sin(t*2+i),-.35+.5*i+.25*t,1.90)) for i,r in enumerate(RB)]; [setattr(r,'rotation_euler',(0,.5,1.1+.3*i)) for i,r in enumerate(RB)]
        spadaj(l,t*.5,-.30,-.05,-.50+.10*t,am=.5,yaw=.2,pit=-.30,powieki=(-.05,-.05),brwi=(1.1,-.3),usmiech=-.3,buzia=.6,glowa=(0,-.75,0),patrz=(0,.4),R=(.16,-.18,.92),lokP=(-.2,-1,0),L=(.05,.30,.5)); kam((.62,-.12,-1.62),(-.10,.0,.55),62,None,7)
    return f
def u_pacyfik():
    s.view_settings.exposure=.15; niebo('#2f86e6','#bfe0fb',.8,.6,4); slonce(2.0,.6,'#fff0cf',3.6); W=Woda(.22,26,190,240,'#0f86cc','#021f4e'); K=Roj(500,('#ffffff','#dff6ff'),matkol(.3,0,10)); rg=np.random.default_rng(3); a0=rg.uniform(0,6.28,500); r0=rg.uniform(.6,4.5,500); wl=wieloryb(1.0); K.o.visible_shadow=False
    def leje(R): return -5.0*np.exp(-R/1.0)
    def f(t,u):
        def fz(X,Y,R,TH): sp=np.sin(TH*3+5.5*np.log(R+.3)+t*6); return leje(R)+.10*np.sin(X*1.1+t*2)*np.cos(Y*.9-t)+.05*np.sin(X*2.7-Y*2+t*3)+.09*sp*np.exp(-R/4),np.clip(sp-.72,0,1)*2.6*np.exp(-R/4.5)*(R>.6)
        W.ustaw(fz); a=a0-t*2.6/(r0**.6); K.ustaw(np.stack([r0*np.cos(a),r0*np.sin(a),leje(r0)+.16+.06*np.sin(a0*9+t*8)],1),(.012+.03*rg.uniform(0,0,500)+.02*(np.arange(500)%3)).reshape(-1,1)); b=1.3-t*.9; wl.location=(3.1*math.cos(b),3.1*math.sin(b),-.02); wl.rotation_euler=(.25,-.1,b-math.pi/2); kam((6.2-.8*u,-1.2,5.4-.5*u),(-.1,0,-.45),46,None,14)
    return f
def czolo(W,t,z,A=.30):
    """czoło wody lecącej szybem w dół, widziane od spodu"""
    W.ustaw(lambda X,Y,R,TH:(z-A*(1-(R/1.35)**2)+.10*np.sin(X*7+t*13)*np.cos(Y*6-t*11)+.06*np.sin(TH*7+t*17)*R*(R>.0)*np.clip(R,0,1),.02+.75*np.clip(np.sin(X*9+t*15)*np.cos(Y*8-t*12)+np.sin(TH*5-t*9)*.5*np.clip(R*1.2,0,1)-.25,0,1)+.8*(R>1.1)))
class Bryzgi:
    def __init__(z,N=420): z.N=N; z.K=Roj(N,('#ffffff','#bfeaff','#6fcaf2'),matkol(.15,0,10,coat=1)); rg=np.random.default_rng(5); z.a=rg.uniform(0,6.28,N); z.r=np.sqrt(rg.uniform(.02,1,N))*1.15; z.f=rg.uniform(0,1,N); z.s=rg.uniform(.012,.045,N)
    def ust(z,t,zc,dl=1.0,v=1.6): q=(z.f+t*v)%1; z.K.ustaw(np.stack([z.r*np.cos(z.a),z.r*np.sin(z.a),zc-.2-dl*q*(.4+.6*np.sin(z.a*7)**2)],1),(z.s*(1-.6*q)).reshape(-1,1))
def u_znalazl():
    s.view_settings.exposure=EKSP; swiatlo_wody(); Tunel(1.3,-12,-4,SKAL); W=Woda(.0,1.36,46,90,'#1493dc','#06489a'); B=Bryzgi(500); l=bohater(); bez(l); light('POINT',(.3,-.3,.3),None,'#dff4ff',30,.4); RB=[ryba(k,.085) for k in('#ff8a2a','#ffd23a','#ff5a4d')]
    def f(t,u):
        k=min(1,t/1.5)**1.8; zc=lerp(2.1,.75,k); czolo(W,t,zc,.30+.3*k); B.ust(t,zc,.9); spadaj(l,t,-.22,0,-.42,yaw=.2,pit=-.15,**LEK,glowa=(0,-.70+.9*e3((t-1.1)/.3),0),patrz=(0,.4*(1-e3((t-1.1)/.2))),L=(.10,.30,.60),R=(.10,-.30,.60)); [setattr(r,'location',(.5*math.sin(i*2.2),.5*math.cos(i*2.2),zc-.35-.1*i-.3*((t*1.3+i*.3)%1))) for i,r in enumerate(RB)]; [setattr(r,'rotation_euler',(t*5+i,1.2,i)) for i,r in enumerate(RB)]; kam((.80,-.20,-1.50),(-.14,.0,.30),64,None,6,drg=.004+.012*k,t=t)
    return f
def u_ucieczka():
    """spada na nas, a za nim ściana wody z wielorybem"""
    s.view_settings.exposure=EKSP; world('#0a2030',.5); T=Tunel(1.3,-20,16,SKAL); W=Woda(.0,1.40,50,100,'#1493dc','#06489a'); B=Bryzgi(700); l=bohater(); wl=wieloryb(.62); S=smugi(70,1.3,'#dff6ff',1.3); light('AREA',(.9,-.7,-1.6),(0,0,.3),'#fff0dc',55,.7); light('POINT',(-.5,.5,.35),None,'#8fe0ff',45,.4); light('POINT',(0,0,-5),None,'#9fc8ff',150,.4); RB=[ryba(k,.085) for k in('#ff8a2a','#ffd23a','#ff5a4d','#7fe08a')]
    def f(t,u):
        zc=lerp(2.3,1.15,e3(u)); T.przesun(15*t); smug_ust(S,t,15,1.3,.5,-10,1,1); czolo(W,t,zc,.35); B.ust(t,zc,1.3,2.2); spadaj(l,t,-.06,-.08,-.12+.05*math.sin(t*6),yaw=.2*math.sin(t*2),**KRZYK,L=(.02,.30,.72+.12*math.sin(t*16)),R=(.02,-.30,.72-.12*math.sin(t*16))); wl.location=(.10+.05*math.sin(t*5),.42,zc-.42); wl.rotation_euler=(.15*math.sin(t*4),1.25,-.6); [setattr(r,'location',(.85*math.sin(i*1.7+.5),.85*math.cos(i*1.7+.5),zc-.5-.15*i+.15*math.sin(t*5+i))) for i,r in enumerate(RB)]; [setattr(r,'rotation_euler',(t*4+i,1.1,i*2)) for i,r in enumerate(RB)]; kam((.42,-.22,-1.85),(-.02,.04,.35),62,None,6,drg=.014,t=t,roll=.10*math.sin(t*2))
    return f
# ---------- z powrotem na Żuławach ----------
def u_wypada():
    dzien(); S=okolica(); Tunel(.93,-12,-8,ile=190,wiel=(.07,.16)); l=bohater(); a=agent(); K=Roj(160,('#7d5a3a','#8fd4f5','#ffffff'),matkol(.5,.3,10)); rg=np.random.default_rng(3); v0=np.stack([rg.normal(0,.7,160),rg.normal(0,.7,160),rg.uniform(2,5.2,160)],1)
    def f(t,u):
        S.rotation_euler=(t*1.1,0,0); q=max(0,t-.12); z=-1.4+5.2*q-3.4*q*q; k=e3((t-.5)/.7); l.r.location=(lerp(0,-.35,k),lerp(0,-.3,k),z); l.r.rotation_euler=(.3*math.sin(t*5),-.25+.3*k,.1); l.poza(**KRZYK,L=(.02,.34,.80+.06*math.sin(t*17)),R=(.02,-.34,.80-.06*math.sin(t*17)),lokL=(0,1,.1),lokP=(0,-1,.1),stopaL=(.10,.13,.06+.05*math.sin(t*12)),stopaP=(-.06,-.13,.06)); a.r.location=(-1.35,.70,.02); a.r.rotation_euler=(0,0,-.4); a.poza(buzia=.8,usmiech=-.3,brwi=(1,0),glowa=(0,-.3*k,0),L=(.1,.3,.5),R=(.1,-.3,.5)); P_=v0*q; P_[:,2]-=3.6*q*q+.2; K.ustaw(P_,(.015+.03*((np.arange(160)%5)/5)).reshape(-1,1)); kam((3.9-.3*u,-.75,1.05),(-.5,0,.98),48,None,8,drg=.01*(t<.5),t=t)
    return f
def u_zywy():
    dzien(); S=okolica(tab=0); Tunel(.93,-12,-8,ile=190,wiel=(.07,.16)); l=bohater(); w=Walizka((0,0,0),0,.52); banknoty(w.r); w.otworz(1)
    def f(t,u):
        S.rotation_euler=(t*1.1,0,0); h=abs(math.sin(t*6))*.10; l.r.location=(1.25,-.02,.03+h); l.poza(powieki=(.25,.25),brwi=(.8,.1),usmiech=1.1,buzia=.8,L=(.03,.31,.86),R=(.03,-.31,.86),lokL=(0,1,.2),lokP=(0,-1,.2),glowa=(.1*math.sin(t*6),-.1,0)); w.r.location=(1.62,.34,.03); w.r.rotation_euler=(0,0,-.25); kam((3.35-.2*u,-.35,.86),(1.2,.13,.62),54,None,5)
    return f
def u_ponizej():
    dzien(); S=okolica(tab=0); Tunel(.93,-12,-8,ile=190,wiel=(.07,.16)); tablica((1.20,-.46,0),'ŻUŁAWY',.12,'-1,8 m',.80,.78); l=bohater(); B=Woda(.0,.97,40,90,'#2fa6e0','#0c5fa6'); K=Roj(260,('#ffffff','#9fdcf7'),matkol(.15,0,10,coat=1)); rg=np.random.default_rng(3); a0=rg.uniform(0,6.28,260); f0=rg.uniform(0,1,260)
    def f(t,u):
        S.rotation_euler=(t*1.1,0,0); dl=(UJ['ponizej'][1]-UJ['ponizej'][0])/FPS; g=e3((t-dl*.35)/(dl*.6)); B.ustaw(lambda X,Y,R,TH:(lerp(-1.6,.10,g)+.06*np.sin(X*7+t*9)*np.cos(Y*6-t*8)+.10*g*(1-R/.97),.5*np.clip(np.sin(X*9+t*11)*np.cos(Y*8-t*9),0,1)+.9*(R>.85))); q=(f0+t*1.2)%1; h=(4*q*(1-q))*.55*g; K.ustaw(np.stack([.7*np.cos(a0)*(.4+.6*q),.7*np.sin(a0)*(.4+.6*q),lerp(-1.6,.1,g)+h],1),(.012+.02*(np.arange(260)%4)/3).reshape(-1,1))
        k=e3((t-dl*.55)/.35); l.r.location=(1.15,.33,.03); l.r.rotation_euler=(0,0,-.25); l.poza(powieki=(lerp(.3,-.05,k),)*2,brwi=(lerp(.5,.9,k),-.7*k),usmiech=lerp(.9,-.6,k),buzia=.3*k,glowa=(0,0,-.3-.55*k),patrz=(-.5,-.05),pochyl=(0,0,-.35*k),L=(.05,.2,.32),R=(.05,-.2,.32)); kam((3.75-.35*u,-.06,1.06),(.9,-.03,.64),48,2.0,5,drg=.006*g,t=t)
    return f
def u_fontanna():
    dzien(); w,S=wiatrak((-5.6,2.3,-.9),1.25,.25); rg=np.random.default_rng(4); pts=[(rg.uniform(-15,-8),rg.uniform(-11,11),-.5) for _ in range(46)]; drzewa(pts,rg.uniform(1.2,2.2,46),kol=('#5c9a3c','#79ad48'),iglaste=False); chata(-6.6,-4.6,1.3,math.pi/2,snieg=0,seed=2).location.z=-.55
    W=Woda(.15,24,130,160,'#2b9fd8','#0d5c9e'); N=5200; K=Roj(N,('#ffffff','#bfeaff','#7fd0f2','#eafaff'),matkol(.25,0,10,coat=.6)); a0=rg.uniform(0,6.28,N); f0=rg.uniform(0,1,N); r0=np.abs(rg.normal(0,1,N)); sz=rg.uniform(.012,.060,N); kol_=lathe([(.62,-.2),(.50,.5),(.46,1.5),(.50,2.5),(.72,3.1),(.9,3.25),(.4,3.5),(0,3.55)],matkol(.12,.6,7,coat=1)); kol_.data.materials[0]=mat('#8fd6f5',.1,coat=1,bump=1,bscale=5); wl=wieloryb(.8); l=bohater(); l.helm.hide_render=False; q_=Walizka((0,0,0),0,.95); q_.otworz(1); a=agent(); tablica((-1.9,-1.35,-.32),'ŻUŁAWY',.25,'-1,8 m'); wio=pusty(); RB=[ryba(k,.10) for k in('#ff8a2a','#ffd23a','#ff5a4d')]; bn=pusty(); banknoty(bn); [setattr(o,'hide_render',True) for o in bn.children_recursive]
    def f(t,u):
        S.rotation_euler=(t*1.1,0,0); W.ustaw(lambda X,Y,R,TH:(.07*np.sin(R*3-t*7)*np.exp(-R/6)+.04*np.sin(X*2+t*3)*np.cos(Y*2.3-t*2)+.25*np.exp(-(R/.8)**2),np.exp(-((R-.95)/.5)**2)+.9*np.clip(np.sin(R*3-t*7+.5*np.sin(TH*5))-.82,0,1)*4*np.exp(-R/5))); kol_.rotation_euler=(0,0,t*3); kol_.scale=(.9+.05*math.sin(t*14),.9+.05*math.cos(t*13),.83+.03*math.sin(t*9))
        p=(f0+t*.75)%1; up=p<.42; h=np.where(up,2.9*(p/.42)**.75,2.9-3.1*((p-.42)/.58)**2); rr=np.where(up,.50+.10*r0,.55+.10*r0+(.75+.45*r0)*((p-.42)/.58)); K.ustaw(np.stack([rr*np.cos(a0+t),rr*np.sin(a0+t),np.maximum(h,.05)],1),(sz*(1-.45*p)).reshape(-1,1)); wl.location=(.05,.05,3.12+.10*math.sin(t*6)); wl.rotation_euler=(.12*math.sin(t*5),.10*math.sin(t*4),-.55+.25*math.sin(t*1.3))
        b=.05*math.sin(t*3.2); q_.r.location=(2.15-.15*u,-.42,.02+.5*b); q_.r.rotation_euler=(b*.8,b,-.35); M=Matrix.Translation(q_.r.location)@q_.r.rotation_euler.to_matrix().to_4x4(); l.r.location=M@Vector((.02,0,.04)); l.r.rotation_euler=(b*.8,b,-.30); l.poza(biodra=(0,0,.12),stopaL=(.25,.10,.03),stopaP=(.25,-.10,.03),kolL=(.2,.2,1),kolP=(.2,-.2,1),powieki=(.45,.45),brwi=(.1,-.5),usmiech=-.55,glowa=(.06*math.sin(t*2),.02,-.15),patrz=(.25*math.sin(t*1.5),0),L=(.20,.10,.28),R=(.20,-.10,.28)); a.r.location=(-.7,1.75,-.52+b); a.r.rotation_euler=(0,0,-.5); a.poza(L=(.05,.30,.78+.08*math.sin(t*12)),R=(.05,-.30,.78-.08*math.sin(t*12)),lokL=(0,1,.1),lokP=(0,-1,.1),buzia=.7,usmiech=-.4); [setattr(r,'location',(1.2*math.sin(i*2.1+t*.8),1.3*math.cos(i*2.1+t*.8),.4+1.6*abs(math.sin(t*2+i*1.3)))) for i,r in enumerate(RB)]; [setattr(r,'rotation_euler',(t*3+i,.5,i*2)) for i,r in enumerate(RB)]
        kam((5.7-.4*u,-1.0,1.25+.1*u),(.15,-.02,1.90),55,None,9,drg=.006,t=t)
    return f
if __name__=='__main__': uruchom()
