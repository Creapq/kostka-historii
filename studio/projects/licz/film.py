"""Film „licz”: milion złotych za policzenie na głos do miliona. Użycie: patrz makieta/wspolne.py"""
import os
BAZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../makieta'); PROJ='licz'
for q_ in('wspolne','auto','otchlan','pieniadze','zycie'): exec(open(f'{BAZA}/{q_}.py').read())
LOOK='AgX - Punchy'; EKSP=.7
KOL=[('oferta',0),('regula',at(1)-.12),('setka',at(2)-.14),('kocha',at(3)-.14),('siedem',at(4)-.14),('trzask',at(5)-.10),('szef',at(6)-.14),('dwa',at(6,4)-.12),('pudlo',at(7)-.14),('dentysta',at(8)-.14),('kapiel',at(9)-.14),('noc',at(9,3)-.10),('ameryka',at(10)-.14),('kalendarz',at(10,6)-.14),('zima',at(11)-.14),('wiosna',at(11,2)-.10),('broda_',at(12)-.14),('milion',at(13)-.14),('oddech',at(14)-.14),('mama',at(14,3)-.12),('halo',at(15)-.12),('odnowa',at(16)-.14),('jeden',at(17)-.16)]
PRZES=dict(oferta=.0,jeden=.0)
Z='#2f9e5b'; WL='#4a2c1a'
def bohater(br=0,**k):
    l=Ludzik(bluza=Z,spodnie='#2f3f63',wlosy=WL,**k)
    if br: broda(l,WL,br)
    return l
def ona(): return kobieta('#e0567f','#3a3550','#a8481e')
def szef_(): return garnitur(Ludzik(bluza='#4a5468',spodnie='#22262e',skora='#e5805f',siwy=True,kaptur=False),'#2b62c0')
ZLY=dict(powieki=(.35,.35),brwi=(-.5,.95),usmiech=-.9); STR=dict(powieki=(-.05,-.05),brwi=(.9,-.9),usmiech=-.6)
def stolik(l,w,g=0): pass
# ---------- układ ----------
def scena_stol(br=0):
    pokoj(0,'#8a3d4a'); swiatlo_pokoj(1.1); stol(); m=mikrofon((.16,-.02,.44),.27); l=bohater(br); l.r.location=(-.58,0,.24); w=Walizka((.14,.58,.44),-.25,.55); banknoty(w.r); light('AREA',(1.3,-.5,1.5),(-.2,0,.8),'#fff3d6',28,.5); return l,m,w
def u_oferta():
    l,m,w=scena_stol(); a=agent(); 
    def f(t,u):
        k=e3(t/.16); m.location=(.16,-.02,.44+.10*(1-k)*0+.03*abs(math.sin(t*20))*max(0,1-t/.35)); w.otworz(tw(t,(.75,0),(1.05,1.06),(1.2,1))); a.r.location=(-.62,.78,.20); a.r.rotation_euler=(0,0,-.5); a.poza(usmiech=.8,R=(.27,-.20,.42),L=(.10,.2,.36),glowa=(0,.12,.1),pochyl=(0,.12,0))
        q=e3((t-.8)/.25); l.poza(powieki=(-.05,-.05),brwi=(1.1,.1),usmiech=.5,buzia=lerp(.75,.95,q),glowa=(0,.08,lerp(0,.35,q)),patrz=(lerp(0,.3,q),lerp(-.3,-.2,q)),L=(.20,.15,.37),R=(.20,-.15,.37),pochyl=(0,lerp(-.10,.10,e3(t/.5)),0)); kam((2.05-.30*u,-.10,1.12),(-.15,.24,.80),54,2.0,4,drg=.012*max(0,1-t/.4),t=t)
    return f
def u_regula():
    l,m,w=scena_stol(); a=agent(); l.r.location.y=-.55
    def f(t,u):
        T=chw('regula',1,4)-.1; w.r.location=(.16,-.02,.44); w.r.rotation_euler=(0,0,0); m.location=(.2,-.62,.44); w.otworz(1-e3((t-T)/.14)); a.r.location=(-.55,.02,.28); k=e3((t-.05)/.25); a.poza(usmiech=-.1,R=lv((.2,-.2,.5),(.205,-.03,.665),k),lokP=(-.1,-1,-.5),L=lerp_v((.2,.2,.42),(.30,.10,.36),e3((t-T+.2)/.2)),glowa=(0,.10,.0),brwi=(.5,.4)); l.poza(**STR,glowa=(0,.1,.5),patrz=(.3,0)); kam((1.55-.15*u,.12,1.12),(-.25,-.03,.90),44,1.6,4,drg=.014*max(0,1-abs(t-T-.15)/.12),t=t)
    return f
lerp_v=lv
def u_setka():
    pokoj(0,'#8a3d4a'); swiatlo_pokoj(1.15); l=bohater(); l.r.location=(-.1,2.10,.33); l.r.rotation_euler=(0,0,-math.pi/2); light('AREA',(.6,.2,1.9),(-.1,2.2,.6),'#fff3d6',40,.7); box((-.1,1.50,.17),(.55,.42,.30),mat('#e6b23c',.9,bump=.3,bscale=80,sheen=.4),.07)
    mi=pusty(None,(.50,2.05,.42)); lathe([(0,0),(.10,0),(.15,.11),(.14,.11),(.09,.015),(0,.015)],mat('#3f86c9',.25,coat=1),par=mi); kuleczki(60,(.40,.60),(1.95,2.15),(.50,.57),(.018,.028),('#fff3c4','#f2d98a'))
    def f(t,u):
        k=.5+.5*math.sin(t*9); d=t<chw('setka',2,4)-.1; spij(l,t,biodra=(0,0,.12),pochyl=(0,-.20,0),stopaL=(.30,.05,.02),stopaP=(.34,-.05,.10),kolL=(.1,.2,1),kolP=(.1,-.2,1),L=(-.02,.24,.62),lokL=(-.2,1,.5),R=lv((.20,-.20,.50),(.24,-.16,.58),k),powieki=(.5,.5),brwi=(.5,.3),usmiech=.9,**({} if d else dict(buzia=0)),glowa=(.06*math.sin(t*4),-.05,0)); kam((.45-.2*u,.55,1.02),(-.08,2.1,.66),46,None,4)
    return f
# ---------- dziewczyna ----------
def u_kocha():
    pokoj(0,'#8a3d4a'); swiatlo_pokoj(1.15); l=bohater(); g=ona(); S=serce(.20,mat('#e8203a',.12,coat=1)); NI=tube([(0,0,0),(0,0,.5)],.004,mat('#f6f6f6',.6)); light('AREA',(1.4,0,1.6),(0,0,.8),'#ffdfe8',30,.6)
    def f(t,u):
        l.r.location=(-.05,-.24,0); l.r.rotation_euler=(0,0,.75); g.r.location=(.02,.30,0); g.r.rotation_euler=(0,0,-.85); spij(l,t,powieki=(.2,.2),brwi=(.3,0),glowa=(0,0,.15),L=(.13,.15,.40),R=(.05,-.2,.33)); H=(.13,.29,.58); g.poza(powieki=(.15,.15),brwi=(.8,-.3),usmiech=1,buzia=.35*max(0,math.sin(t*11)),glowa=(.16*math.sin(t*2.2),0,-.1),L=H,R=(.19,-.04,.50),lokL=(-.3,1,-.3)); M=Matrix.Translation(g.r.location)@Matrix.Rotation(-.85,4,'Z'); h=M@Vector(H); q=h+Vector((-.03,.06+.02*math.sin(t*3),.62)); ustaw(NI,[h,q-Vector((0,0,.18))]); S.location=q; S.rotation_euler=(0,0,.3*math.sin(t*1.8)); kam((2.0-.2*u,.06,.98),(0,.14,.86),53,None,4.5)
    return f
def u_siedem():
    pokoj(0,'#8a3d4a'); swiatlo_pokoj(1.15); l=bohater(); g=ona(); light('AREA',(1.3,-.6,1.4),(0,0,.8),'#fff3d6',24,.5)
    def f(t,u):
        T=chw('siedem',4,3)+.25; k=e3((t-T)/.2); l.r.location=(0,-.10,0); l.r.rotation_euler=(0,0,.15); v=.35+.5*abs(math.sin(t*8)) if t<T+.15 else 0; l.poza(powieki=(.0,.0),brwi=(.9,-.7),usmiech=-.1-.3*k,buzia=v,glowa=(0,0,.05),patrz=(.45*(.4+.6*k),0),L=(.10,.2,.34),R=(.08,-.2,.34)); g.r.location=(-.42,.36,.02); g.r.rotation_euler=(0,0,-.55); g.poza(powieki=(lerp(.15,.35,k),)*2,brwi=(lerp(.7,-.5,k),lerp(-.2,1,k)),usmiech=lerp(.6,-1,k),glowa=(0,.05*k,-.05),L=(.10,.2,.33),R=(.10,-.2,.33)); kam((1.42-.12*u,-.16,.84),(-.06,.06,.76),44,1.3,5)
    return f
def u_trzask():
    pokoj(0,'#8a3d4a'); swiatlo_pokoj(1.15); d=drzwi(); l=bohater(); S=serce(.17,mat('#e8203a',.12,coat=1)); NI=tube([(0,0,0),(0,0,.5)],.004,mat('#f6f6f6',.6)); r=pusty(None,(-2.12,-.95,2.1)); light('AREA',(.6,-.4,2.3),(-1.6,-.2,.9),'#fff3d6',55,.7); K=Roj(70,('#f6f1e6','#d9cdb4'),matkol(.9,0,10)); rg=np.random.default_rng(3); y0=rg.choice([-.70,.34],70)+rg.normal(0,.04,70); z0=rg.uniform(.1,2.05,70); v=rg.uniform(.2,1,(70,3)); ob=pusty(None,(-2.10,.95,0)); 
    def f(t,u):
        d.rotation_euler=(0,0,1.15*(1-min(1,(t/.10)**2)) if t<.10 else .05*math.exp(-t*12)*abs(math.sin(t*40))); q=max(0,t-.10); K.ustaw(np.stack([-2.1+v[:,0]*q*.9,y0+(v[:,1]-.6)*q*.5,np.where(q>0,np.maximum(z0-1.8*q*q*v[:,2],.02),-5)],1),.010+.012*v[:,1:2]); l.r.location=(-.35,.25,0); k=e3((t-.15)/.3); l.r.rotation_euler=(0,0,lerp(2.6,.45,k)); l.poza(powieki=(.25,.25),brwi=(.9,-.8),usmiech=-.45,buzia=lerp(.3,.0,k),glowa=(.12*k,0,0),L=lv((.05,.2,.32),(.14,.28,.52),k),R=lv((.05,-.2,.32),(.14,-.28,.52),k),lokL=(0,1,-.6),lokP=(0,-1,-.6)); S.location=(-1.0+.05*math.sin(t*2),-.62,1.35+.25*t); S.rotation_euler=(0,0,.4*math.sin(t*2)+.3); ustaw(NI,[S.location-Vector((.03,0,.55)),S.location-Vector((0,0,.15))]); kam((1.9-.2*u,-.20,1.15),(-.9,-.02,.95),48,2.4,4.5,drg=.03*max(0,1-abs(t-.14)/.2),t=t)
    return f
# ---------- praca ----------
def u_szef():
    podloga(-3,3,-3,3,('#6b7078','#747a82','#646972')); box((-1.9,0,1.5),(.1,7,3),mat('#dfe3e6',.8),0)
    for y in(-1.5,-.3,.9): box((-1.84,y,1.35),(.04,1.0,1.5),mat('#9fd0ff',.3,emit=1.5),0); [box((-1.81,y-.35+.18*i,.9+.11*(i*7%4)),(.03,.14,.6+.22*(i*7%4)),mat('#5f7fa0',.6),0) for i in range(5)]
    K=mat('#4a2c1c',.3,coat=.6,bump=.2,bscale=8); box((.1,0,.40),(.7,1.9,.07),K,.02); box((.40,0,.19),(.05,1.7,.38),K,.01); n=szef_(); n.r.location=(-.45,0,.24); T=telefon('',tlo='#22252c'); box((.15,-.55,.52),(.03,.42,.28),mat('#20232a',.3),.01); box((.15,-.55,.45),(.16,.2,.02),mat('#20232a',.3),.01); [box((.12+.012*(i%2),.52,.45+.028*i),(.28,.36,.026),mat(('#f6f6f2','#eadfca')[i%2],.8),.003) for i in range(7)]; lathe([(0,0),(.05,0),(.055,.10),(.05,.10),(.045,.01),(0,.01)],mat('#c8232c',.3,coat=.6),(.25,-.12,.44)); light('AREA',(1.6,-1,2.1),(-.2,0,.7),'#fff0dc',80,1); light('AREA',(-.8,1.6,2),(0,0,.6),'#bfe0ff',40,1)
    def f(t,u):
        v=.3+.7*abs(math.sin(t*9)); R=(.06,-.225,.70); n.poza(**{**ZLY,'buzia':v},R=R,lokP=(-.3,-1,-.4),L=(.30,.14,.24+.10*abs(math.sin(t*7))),glowa=(-.05,.12+.05*math.sin(t*9),.1),pochyl=(0,.16,0)); T.location=Vector(n.r.location)+Vector((.10,-.215,.77)); T.rotation_euler=(0,.25,-1.45); T.scale=(.75,)*3; kam((1.55-.2*u,.20,.98),(-.20,-.03,.78),45,None,4.5,drg=.004,t=t)
    return f
def u_dwa():
    pokoj(1,'#8a3d4a'); light('AREA',(1.4,-.8,1.8),(0,0,.6),'#ffb56b',60,.8); light('AREA',(-1.3,1.4,2.2),(0,0,.4),'#8fb4ff',90,.8); l=bohater(); box((-.5,0,.16),(.9,1.5,.32),mat('#f4f4f2',.8,bump=.2,sheen=.3),.07); box((.05,0,.25),(1.0,1.45,.22),mat('#3f6fb0',.9,bump=.5,bscale=40,sheen=.5),.10); [ball((.1+.28*math.sin(i*2.1),-.6+.15*i,.34),.05,mat('#e6b23c',.9,sheen=.4),sc=(1,1,.15)) for i in range(9)]; T=telefon('SZEF',tlo='#d8452f')
    def f(t,u):
        l.r.location=(-.35,0,.16); R=(.20,-.20,.66); spij(l,t,biodra=(0,0,.24),stopaL=(.26,.08,.02),stopaP=(.26,-.08,.02),powieki=(.35,.35),brwi=(.3,.1),usmiech=.3,R=R,lokP=(-.2,-1,-.5),L=(.2,.18,.30),glowa=(0,0,-.35),patrz=(-.3,0)); T.location=Vector(l.r.location)+Vector(R)+Vector((.02,0,.08)); T.rotation_euler=(0,.1,-.10); T.scale=(.72,)*3; kam((1.25-.15*u,-.14,.96),(-.25,-.02,.80),44,None,4)
    return f
def ulica():
    niebo('#6f93c4','#dfe8f2',.9,.5,3); slonce(-.5,.6,'#ffe6c4',3.2); bruk(-2.4,2.6,-3,3,.15); [kamienica(-3.0,-3.4+1.55*i,1.5,2.5+.35*(i%3),k,math.pi/2,szczyt=i%2,seed=i+3) for i,k in enumerate(('#e8c27a','#9cc0b0','#d98a6a','#c9a6c4','#e6d6b0'))]; latarnia(-1.6,-1.15,1.9); latarnia(-1.6,1.6,1.9)
def u_pudlo():
    ulica(); l=bohater(); e=pusty(); C=mat('#b98a55',.85,bump=.3,bscale=40,var=.12); [box(c,s_,C,.006,par=e) for c,s_ in(((0,0,.01),(.30,.40,.02)),((.15,0,.12),(.015,.40,.24)),((-.15,0,.12),(.015,.40,.24)),((0,.2,.12),(.30,.015,.24)),((0,-.2,.12),(.30,.015,.24)))]; lathe([(0,.1),(.07,.1),(.09,.27),(.08,.27),(0,.25)],mat('#c9673f',.6),(0,.07,0),par=e); [tube([(0,.07,.25),(.06*math.cos(a),.07+.06*math.sin(a),.40),(.16*math.cos(a),.07+.16*math.sin(a),.43)],.015,mat('#3f7d3f',.5),radii=[.5,1.6,.2],par=e) for a in np.linspace(0,6.28,8)[:-1]]; box((0,-.10,.26),(.03,.16,.20),mat('#5b3a22',.4),.01,par=e,rot=(0,-.2,0)); box((.018,-.10,.262),(.006,.13,.17),mat('#f4ecd8',.7),0,par=e,rot=(0,-.2,0)); serce(.045,mat('#e8203a',.3),e,(.024,-.10,.265)); g=Roj(60,('#ffffff',),matkol(.6,0,10)); rg=np.random.default_rng(2); p0=rg.uniform((-1.5,-1.3,0),(1.6,1.3,2),(60,3))
    def f(t,u):
        spacer(l,t,.55,x0=-.55); l.r.location.y=0; z=l.bio.location.z-.30; spacer(l,t,.55,x0=-.55,L=(.24,.20,.27+z),R=(.24,-.20,.27+z),lokL=(-.5,1,-.3),lokP=(-.5,-1,-.3),powieki=(.45,.45),brwi=(.5,-.8),usmiech=-.5,buzia=max(0,.4*math.sin(t*14)),glowa=(.05*math.sin(t*3),.06,0)); e.location=(l.r.location.x+.27,0,.19+z); P_=p0.copy(); P_[:,2]=(P_[:,2]-.5*t)%2; g.ustaw(P_,.012); kam((2.0,-.42,.92),(l.r.location.x+.05,0,.66),45,None,4)
    return f
# ---------- dni ----------
def u_dentysta():
    plytki((-1.3,0,0),4,2.6,'x',('#bfe6dc','#d2efe7','#aedbd0'),.26); podloga(-1.3,2.6,-2,2,('#e6ebee','#dfe5e9')); K=mat('#2f9fb0',.35,coat=.5,bump=.1); box((-.10,0,.52),(.95,.52,.13),K,.06,rot=(0,.55,0)); box((.50,0,.28),(.55,.50,.12),K,.05); cyl((.1,0,.14),.09,.28,mat('#c9ced6',.25,metal=.9)); cyl((.1,0,.02),.30,.04,mat('#c9ced6',.25,metal=.9))
    l=bohater(); d=Ludzik(bluza='#eef6f8',spodnie='#dfeaee',wlosy='#2c2320',kaptur=False); m=ball((.150,0,.085),.085,mat('#8fd0e0',.8,bump=.2,bscale=90),sc=(.62,1.12,.72),par=d.gl); okulary_(d,mat('#e6a41f',.3)); LA=pusty(None,(.25,.10,1.72)); cyl((0,0,0),.20,.07,mat('#f2f4f5',.3,coat=.5),par=LA); cyl((0,0,-.04),.16,.02,mat('#fff6d8',.3,emit=6),par=LA,bev=0); tube([(0,0,.04),(-.3,0,.25),(-.9,.0,.3)],.03,mat('#c9ced6',.25,metal=.9),par=LA); W=tube([(0,0,0),(0,0,.1),(0,0,.2)],.009,mat('#d7dbe0',.15,metal=1)); light('AREA',(.5,-.2,1.9),(-.1,0,.8),'#fff6e6',55,.5); light('AREA',(1.6,1.2,1.8),(0,0,.6),'#cfeaff',50,1)
    def f(t,u):
        l.r.location=(.36,0,.42); l.r.rotation_euler=(0,-.95,0); v=.72+.28*math.sin(t*13); l.poza(biodra=(0,0,.10),stopaL=(.20,.09,-.12),stopaP=(.20,-.09,-.12),powieki=(-.05,-.05),brwi=(1,-.8),usmiech=0,buzia=v,glowa=(0,.35,0),patrz=(.25*math.sin(t*3),.1),L=(.10,.22,.16),R=(.10,-.22,.16)); d.r.location=(-.28,.60,.34); d.r.rotation_euler=(0,0,-.95); H=(.26,-.12+.01*math.sin(t*20),.62); d.poza(pochyl=(0,.22,0),glowa=(0,.28,-.1),patrz=(0,-.3),powieki=(.2,.2),brwi=(.1,.5),R=H,L=(.25,.16,.45)); M=Matrix.Translation(d.r.location)@Matrix.Rotation(-.95,4,'Z'); h=M@Vector(H); bpy.context.view_layer.update(); q=l.gl.matrix_world@Vector((.20,.02,.085)); ustaw(W,[h+(h-q)*.25,h,q]); kam((1.62-.15*u,-.55,1.42),(-.08,.10,.82),44,None,5)
    return f
def u_kapiel():
    plytki((-1.1,0,0),4.4,2.8,'x',('#f0c9a6','#f5d8bb','#eab98f'),.28); podloga(-1.1,2.6,-2.2,2.2,('#d9e2e6','#cfd9de')); W=wanna((0,0,0)); l=bohater(kapielowki=True); k_=kaczka(None,(.20,-.34,.42),1.2); kuleczki(420,(-.28,.30),(-.52,.52),(.41,.47),(.025,.06),('#ffffff','#f3fbff'),mat('#ffffff',.25,coat=.6,sss=.3),2); [ball((.02+.07*math.sin(i*2.3),.10*math.cos(i*1.9),.36+.022*(i%4)),.060-.004*(i%3),mat('#ffffff',.3,coat=.6,sss=.3),par=l.gl) for i in range(11)]; box((-1.02,-1.1,1.35),(.05,.7,.9),mat('#cfe6f2',.08,metal=.7),.01); tube([(-.05,.95,.3),(-.05,.95,.72),(-.03,.80,.76),(-.02,.72,.68)],.028,mat('#d8dde2',.1,metal=1)); light('AREA',(1.5,-.8,2.2),(0,0,.6),'#fff0dc',90,1); light('AREA',(.6,1.6,1.8),(0,0,.6),'#bfe6ff',45,.8); B=Roj(26,('#dff4ff','#ffe6f4'),mat('#dff4ff',.05,coat=1,alpha=.35)); rg=np.random.default_rng(3); p0=rg.uniform((-.5,-.8,.5),(.7,.8,1.9),(26,3))
    def f(t,u):
        l.r.location=(-.18,.06,.16); spij(l,t,biodra=(0,0,.24),stopaL=(.26,.08,.05),stopaP=(.26,-.08,.05),powieki=(.4,.4),brwi=(.4,0),usmiech=.5,L=(.22,.27,.36+.03*math.sin(t*9)),R=(.24,-.20,.50+.05*math.sin(t*9)),glowa=(.08*math.sin(t*4),0,-.1)); k_.location.z=.42+.01*math.sin(t*5); k_.rotation_euler=(.06*math.sin(t*4),0,.5+.2*t); P_=p0.copy(); P_[:,2]=.5+(P_[:,2]-.5+.25*t)%1.5; B.ustaw(P_,.03); kam((1.80-.2*u,-.40,1.15),(-.05,.0,.72),45,None,4.5)
    return f
def u_noc():
    pokoj(1,'#5a2c44'); light('AREA',(-1.5,1.4,2.4),(.1,0,.3),'#8fb4ff',120,.8); light('AREA',(1.6,-1.0,1.9),(0,0,.4),'#ffb56b',45,.9); l=bohater(); box((.1,0,.16),(1.7,1.2,.30),mat('#f4f4f2',.8,bump=.2,sheen=.3),.07); box((-.55,0,.36),(.34,.66,.15),mat('#dfe8f4',.8,bump=.2,sheen=.3),.07,rot=(0,-.25,0)); box((.62,0,.40),(1.0,1.15,.20),mat('#3f6fb0',.9,bump=.5,bscale=40,sheen=.5),.09)
    def f(t,u):
        l.r.rotation_euler=(0,-math.pi/2+.18,0); l.r.location=(.45,0,.36); spij(l,t,6.5,powieki=(.60,.60),brwi=(.1,-.5),usmiech=-.3,L=(.16,.08,.38),R=(.16,-.08,.38),glowa=(.10*math.sin(t*2),.15,0)); kam((1.05-.12*u,-.30,1.66-.08*u),(-.20,.0,.42),44,None,4)
    return f
def flaga_usa(loc):
    e=pusty(None,loc); [box((0,0,.065*i),(.02,1.1,.064),mat('#c8232c' if i%2==0 else '#f6f6f2',.7),0,par=e) for i in range(13)]; box((.004,-.30,.065*9),(.022,.50,.065*7),mat('#24408e',.7),0,par=e); [ball((.016,-.48+.09*(i%5),.065*6.4+.085*(i//5)),.016,mat('#ffffff',.6),sc=(.3,1,1),par=e) for i in range(25)]; return e
def u_ameryka():
    niebo('#3f8fe0','#ffe2bd',.9,.6,5); slonce(-.7,.6,'#ffe2b0',4.2); box((0,0,-.05),(30,30,.1),mat('#6f9a4a',.9,bump=.6,bscale=10,var=.2),0); W=mat('#f4f1e8',.7,bump=.1); [box((-2.4,0,.15+.18*i),(.3,4.6,.165),W,.015) for i in range(12)]; box((-2.2,1.35,.65),(.1,.66,1.3),mat('#b8342a',.5),.01); box((-2.2,-.9,1.1),(.1,.8,.8),mat('#31455c',.1,coat=1),.01); box((-2.0,0,2.35),(1.6,5.0,.12),mat('#5a6470',.8,bump=.4),.02); box((-1.5,0,.04),(1.5,4.6,.10),mat('#b98a5a',.6,bump=.3,bscale=9),.01); [box((-.85,y,1.2),(.10,.10,2.3),W,.01) for y in(-1.9,1.9)]; flaga_usa((-1.95,-.02,1.28)).scale=(1,.85,.85)
    drzewa([(-4.5+.3*i,-4.5+1.8*i,0) for i in range(6)],np.full(6,2.2),kol=('#5c9a3c','#79ad48'),iglaste=False); l=Ludzik(bluza='#c8452f',spodnie='#3f5f95',wlosy='#c99a4a',kaptur=False); m=mikrofon((.02,0,.0),.66); C=mat('#7a4a28',.5,bump=.3,bscale=9); box((-.62,0,.24),(.44,.56,.05),C,.01); box((-.84,0,.55),(.05,.56,.60),C,.01,rot=(0,-.12,0)); [box((-.62+a*.19,b*.24,.13),(.04,.04,.24),C,.005) for a in(1,-1) for b in(1,-1)]
    def f(t,u): l.r.location=(-.66,0,.06); spij(l,t,8,biodra=(0,0,.24),stopaL=(.26,.10,-.03),stopaP=(.26,-.10,-.03),powieki=(.3,.3),brwi=(.3,.1),usmiech=.4,R=lv((.22,-.16,.52),(.26,-.12,.60),.5+.5*math.sin(t*8)),L=(.20,.14,.30),glowa=(0,0,.05*math.sin(t*3))); kam((2.2-.3*u,-.75+.15*u,1.05),(-.6,.0,.86),47,None,5)
    return f
def u_kalendarz():
    pokoj(0,'#3a6f8c'); swiatlo_pokoj(1.0); light('AREA',(.8,-.6,1.9),(-2,0,1.3),'#fff3d6',55,.6); X=-2.16; box((X,-.15,1.25),(.05,.86,1.12),mat('#f8f5ec',.8),.01); box((X+.01,-.15,1.74),(.06,.90,.20),mat('#c8232c',.5,coat=.3),.015); napis('DZIEŃ',(X+.045,-.15,1.74),.12,mat('#ffffff',.5),gl_=.003); IN=mat('#1a1d24',.6); N=[1,7,15,26,38,51,64,77,89]; O=[napis(str(n),(X+.03,-.15,1.21),.52,IN if n<89 else mat('#c8232c',.5),gl_=.004) for n in N]; PA=mat('#fbf8ef',.8); K=[box((0,0,0),(.008,.74,.80),PA,.003) for _ in range(10)]; T1=chw('kalendarz',10,8)+.1
    def f(t,u):
        i=min(8,int(max(0,t)/T1*8)); [setattr(o,'hide_render',j!=i) for j,o in enumerate(O)]
        for j,o in enumerate(K): q=t-j*T1/8; z=max(0,q); o.hide_render=q<0 or j>7; o.location=(X+.06+1.5*z,-.15+.6*math.sin(j*2.1)*z,1.21-.1*z-1.6*z*z); o.rotation_euler=(1.5*z*math.sin(j),-2.6*z,1.2*z*math.cos(j*1.7))
        kam((lerp(.25,-.35,e3(u)),-.22,1.28),(X,-.15,1.27),48,None,5)
    return f
def spac(zi):
    pole(zi,ile=70,seed=6); l=bohater(0 if zi else .8); slonce(-.75,.5 if zi else .75,'#ffe6c4' if zi else '#ffe2a8',3.0 if zi else 4.2); return l
def u_zima():
    niebo('#8fb2dd','#eef3fa',.9,.6,3); l=spac(1); czapka(l); g=Roj(200,('#ffffff',),matkol(.6,0,10)); rg=np.random.default_rng(2); p0=rg.uniform((-1,-2.5,0),(2.5,1.5,2.4),(200,3)); PA=Roj(30,('#ffffff',),mat('#ffffff',.9,alpha=.10)); D1=(UJ['zima'][1]-UJ['zima'][0])/FPS
    def f(t,u):
        spacer(l,t,.5,x0=-.5*D1,usmiech=.3,buzia=max(0,.6*math.sin(t*13)),brwi=(.3,.1),L=(.12*math.sin(t*4.5),.2,.34),R=(-.12*math.sin(t*4.5),-.2,.34)); P_=p0.copy(); P_[:,2]=(P_[:,2]-.6*t)%2.4; g.ustaw(P_,.014); q=(t*1.1+np.arange(30)/30)%1; PA.ustaw(np.stack([l.r.location.x+.24+.3*q,.05*np.sin(np.arange(30)*2)*q,.70+.12*q+.03*np.cos(np.arange(30))*q],1),.02+.05*q[:,None]); kam((2.3,-2.05,1.0),(.05,.1,.72),42,None,5)
    return f
def motyl(k): 
    e=pusty(); M=mat(k,.5,coat=.3); return e,[ball((0,b*.035,0),.035,M,sc=(1,.9,.12),par=pusty(e)) for b in(1,-1)]
def u_wiosna():
    niebo('#2f86e6','#d4ecfb',.9,.5,4); l=spac(0); rg=np.random.default_rng(5); P_=np.stack([rg.uniform(-2.5,2.3,160),rg.choice([-1,1],160)*rg.uniform(.9,2,160),np.full(160,.13)],1); R_=Roj(160,('#ffd23a','#ffffff','#ff7ab0','#ff5a4d'),matkol(.5,0,10)); R_.ustaw(P_,np.array([[.035,.035,.02]]).repeat(160,0)); MO=[motyl(k) for k in('#ffb01f','#ff6aa8','#ffffff')]
    def f(t,u):
        spacer(l,t,.5,x0=.0,usmiech=-.2,powieki=(.5,.5),buzia=max(0,.5*math.sin(t*13)),brwi=(.1,-.4),L=(.12*math.sin(t*4.5),.2,.34),R=(-.12*math.sin(t*4.5),-.2,.34),glowa=(.06*math.sin(t*3),.10,0))
        for i,(e,w) in enumerate(MO): e.location=(.35+.3*math.sin(t*1.5+i*2),-.45+.25*i,1.05+.12*math.sin(t*4+i)); e.rotation_euler=(0,0,t+i); [setattr(o.parent,'rotation_euler',((1-2*j)*.9*math.sin(t*22+i),0,0)) for j,o in enumerate(w)]
        kam((2.3,-2.05,1.0),(.20,.1,.72),42,None,5)
    return f
# ---------- ostatnia liczba ----------
def balagan():
    C=[mat(k,.3,coat=.6) for k in('#f4f1ea','#e6b23c','#3f86c9','#c8452f')]
    for j,(x,y) in enumerate(((.36,-.62),(-.10,-.74),(.40,.86))):
        for i in range(5-j): lathe([(0,0),(.10,.0),(.14,.03),(.135,.035),(.09,.01),(0,.01)],C[(i+j)%4],(x+.012*math.sin(i*3),y+.012*math.cos(i*2),.44+.030*i))
    [cyl((.0+.1*i,-.44-.06*(i%2),.50),.042,.12,C[i%4],seg=24) for i in range(3)]
def u_broda_():
    l,m,w=scena_stol(1.0); balagan(); m.location=(.10,.0,.44)
    def f(t,u):
        T=chw('broda_',12,5)-.1; k=e3((t-T)/.25); spij(l,t,powieki=(lerp(.68,.1,k),)*2,brwi=(lerp(0,.8,k),lerp(-.7,-.3,k)),buzia=max(0,.35*math.sin(t*12))*(1-k),usmiech=lerp(-.5,.7,k),L=(.22,.17,.37),R=lv((.22,-.17,.37),(.24,-.13,.66),k),lokP=(-.1,-1,-.5),glowa=(lerp(.15,0,k),lerp(.14,0,k),0),pochyl=(0,.10*(1-k),0)); w.otworz(0); kam((1.55-.35*u,-.12,1.02),(-.30,.02,.86),45,None,4)
    return f
def u_milion():
    l,m,w=scena_stol(1.0); a=agent(); K=Konfetti(200,(-1.4,1),(-1.3,1.3)); m.location=(.18,-.50,.44)
    def f(t,u):
        K.ust(t); w.r.location=(.12,.10,.44); w.r.rotation_euler=(0,0,-.05); w.otworz(tw(t,(.05,0),(.32,1.08),(.5,1))); a.r.location=(-.60,.68,.24); a.r.rotation_euler=(0,0,-.35); a.poza(usmiech=1,L=(.10,.30,.62),R=(.30,-.12,.42),glowa=(0,.1,0)); l.r.location=(-.62,-.36,.24); l.r.rotation_euler=(0,0,.25); l.poza(powieki=(-.05,-.05),brwi=(1.1,0),usmiech=1.1,buzia=.4,L=(.24,.16,.46+.03*math.sin(t*12)),R=(.14,-.24,.50+.03*math.sin(t*12)),glowa=(0,.12,.15),patrz=(.2,-.3)); kam((2.15-.25*u,.02,1.32),(-.15,.12,.78),52,None,4.5)
    return f
def u_oddech():
    l,m,w=scena_stol(1.0); m.location=(.05,0,.44); w.otworz(1)
    def f(t,u): k=e3(t/(.9*(UJ['oddech'][1]-UJ['oddech'][0])/FPS)); l.poza(powieki=(lerp(.3,.75,k),)*2,brwi=(lerp(0,.9,k),.1),usmiech=.1,buzia=lerp(.1,.65,k),glowa=(0,lerp(.08,-.22,k),0),biodra=(0,0,.30+.03*k),pochyl=(0,-.12*k,0),L=(.20,.15,.37),R=(.20,-.15,.37)); l.tors.scale=(.86*(1+.14*k),1.05*(1+.12*k),1); kam((1.08-.18*u,-.10,.98),(-.42,.0,.98),44,None,4)
    return f
def u_mama():
    l,m,w=scena_stol(1.0); w.otworz(1); m.location=(-.12,-.34,.44); T=telefon('MAMA',sk=.95); light('AREA',(.9,-.2,1.2),(.2,0,.5),'#d8ffe6',10,.3); l.r.location.x=-.72
    def f(t,u):
        d=math.sin(t*75)*.006*(math.sin(t*9)>-.2); T.location=(.30+d,.02+d,.60); T.rotation_euler=(.03*math.sin(t*75),-.42,0); l.poza(powieki=(-.05,-.05),brwi=(1,-.3),usmiech=0,buzia=.6,glowa=(0,.22,0),patrz=(0,-.35),L=(.20,.15,.37),R=(.20,-.15,.37)); kam((1.22-.12*u,-.04,1.0),(.08,.01,.76),45,1.0,6)
    return f
def u_halo():
    l,m,w=scena_stol(1.0); T=telefon('MAMA',sk=.62); m.location=(.05,-.52,.44); w.r.location=(-.12,.50,.44); w.r.rotation_euler=(0,0,-.2); TT=chw('halo',15,1)+.55
    def f(t,u):
        k=e3((t+.05)/.28); z=e3((t-TT)/.18); R=lv((.24,-.16,.42),(.07,-.225,.72),k); l.poza(powieki=(lerp(.25,-.05,z),)*2,brwi=(lerp(.7,1.1,z),lerp(.1,-1,z)),usmiech=lerp(.8,-.7,z),buzia=(.75 if chw('halo',15,1)<=t<TT-.1 else .12)*(1-z)+.25*z,R=R,lokP=(-.2,-1,-.4),L=(.20,.15,.37),glowa=(-.10*(1-z),0,-.06),patrz=(.55*z,-.05*z)); T.location=Vector(l.r.location)+Vector(R)+Vector((.03,-.0,.06)); T.rotation_euler=(0,.2,-1.4); w.otworz(1-e3((t-TT-.35)/.12)); kam((lerp(1.25,1.0,e3((t-TT)/.5)),.02,1.06),(-.45,lerp(.06,.14,e3((t-TT)/.4)),.90),48,None,4,drg=.012*max(0,1-abs(t-TT-.5)/.12),t=t)
    return f
def u_odnowa():
    l,m,w=scena_stol(1.0); a=agent(); m.location=(.0,-.40,.44); w.r.parent=a.r; w.r.location=(.02,-.28,.42); w.r.rotation_euler=(0,-math.pi/2,-math.pi/2); w.r.scale=(.42,)*3; w.otworz(0)
    def f(t,u):
        spacer(a,t,.45,x0=-.9,R=(.02,-.19,.28),L=(.1*math.sin(t*4),.2,.34),usmiech=.9); a.r.rotation_euler=(0,0,1.15); q=.45*t; a.r.location=(-.80+q*.2,.36+q*.9,.24); k=e3(t/.35); l.poza(powieki=(.55,.55),brwi=(.2,-.9),usmiech=-.9,pochyl=(0,.55*k,0),glowa=(.10,.15*k,0),biodra=(-.05*k,0,.30),L=(.27,.20,.24),R=(.27,-.20,.24)); kam((1.75-.1*u,-.10,1.18),(-.28,.20,.78),49,None,4.5)
    return f
def u_jeden():
    l,m,w=scena_stol(1.0); w.otworz(0); w.r.location=(-9,0,0); m.location=(.16,-.02,.44); TT=[chw('jeden',17,i) for i in range(3)]
    def f(t,u):
        b=max([max(0,1-abs(t-x-.12)/.16) for x in TT]); l.poza(powieki=(.66,.66),brwi=(.1,-.7),usmiech=-.5,buzia=.55*b,glowa=(.05,.10,0),patrz=(0,-.05),L=(.20,.15,.37),R=(.20,-.15,.37),pochyl=(0,.05,0)); kam((1.95-.45*u,-.14,1.10),(-.15,.02,.84),48,None,4)
    return f
if __name__=='__main__': uruchom()
