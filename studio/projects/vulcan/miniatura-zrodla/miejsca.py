def minimost():
    global FAR; FAR=150
    world('#d99a92',.75); light('SUN',(-60,28,17),(0,10,0),'#ffb070',3.6,.03); skycard('sky_dusk',1.05)
    # rzeka i brzegi
    box((0,9,-.35),(120,17,.5),mat('#2f7f93',.08,coat=1,bump=.5,bscale=1.6,var=.25),0)
    def bank(u,t):
        x=-40+80*u; y=-8+9.2*t; return (x,y,.9*max(0,1-max(0,(y+1.4)/2.4))**.7+.18*noise.fractal(Vector((x*.5,y*.5,3)),1,2,5)-.25*(y>0.6))
    grid(bank,160,40,mat('#5c8a3f',.95,var=.35,bscale=3,bump=.8))
    def far(u,t):
        x=-60+120*u; y=15.2+60*t; q=max(0,y-24); return (x,y,min(1,(y-15.2)/1.6)*1.3+(q*.26)**1.15*(.7+.5*abs(noise.fractal(Vector((x*.03,y*.03,2)),1,2,5)))+.2*noise.fractal(Vector((x*.4,y*.4,1)),1,2,4)-.2)
    grid(far,190,110,mat('#4c7d3c',.95,var=.35,bscale=1.2,bump=.7))
    rock=mat('#8b8178',.9,bump=.6,bscale=3)
    for i in range(70): ball((random.uniform(-14,14),random.choice([random.uniform(.6,2.2)]),-.05),random.uniform(.15,.5),rock,(1.2,1,.7),seg=12)
    # most: dwie bramy, zerwany pomost, zwisające liny
    dr=mat('#8a5a36',.85,var=.35,bscale=5,bump=.4); li=mat('#2a2630',.7); X=-1.5
    for y,z in((15.6,1.1),):
        for sx in(-1,1): box((X+sx*.95,y,z+1.75),(.24,.24,3.6),dr,.03)
        box((X,y,z+3.3),(2.5,.22,.24),dr,.03); box((X,y,z+2.8),(2.2,.16,.16),dr,.03)
    def plank(x,y,z,a,r=0,yaw=0): box((x,y,z),(1.55,.27,.07),dr,.012,(a,r,yaw))
    for i in range(13):  # dalszy koniec
        t=i/12; 
        if i in(7,10): continue
        plank(X+.1*math.sin(i),15.3-4.6*t,1.55-1.75*t**1.6,.25+.4*t,.35*math.sin(i*1.3)*t,.15*math.sin(i*2.1))
    for sx in(-1,1):
        x=X+sx*.85
        tube([(x,15.6,4.35),(x,14.0,2.9),(x-.1*sx,12.3,1.7),(x-.3*sx,10.9,.6),(x-.5*sx,10.2,-.15)],.04,li)
        for k in range(4): t=k/4; tube([(x,14.6-3.3*t,3.4-2.4*t),(x,14.6-3.3*t,1.35-1.2*t)],.018,li)
    for i in range(9): box((X+random.uniform(-1.2,2.6),random.uniform(4.6,9.8),-.07),(1.4,.26,.07),dr,.012,(random.uniform(-.15,.15),random.uniform(-.2,.2),random.uniform(0,3)))
    # miasteczko
    for (x,y,c,sc) in((-6.9,21,'#d9a05b',.62),(-1.5,22.5,'#7fae9b',.62),(3.4,21,'#b8664b',.62),(8.4,22.6,'#e6dcc0',.62),(-4.2,30,'#8fa9c9',.62),(1.4,31,'#c9b45e',.62),(6.6,31,'#d9a05b',.62)):
        h=capture(lambda:house(c)); z=1.05 if y<24 else 4.6; inst(h,(x,y,z),random.uniform(-.12,.12),sc); hide(h); light('POINT',(x-.9,y-2.4,z+1.3),None,'#ffb85a',45,.25)
    # wagony przed domami
    for i,c in enumerate(('#7a3b2c','#3f5566','#7a3b2c')):
        x=1.7+i*4.6; box((x,18.2,2.35),(4.2,1.5,1.7),mat(c,.7,var=.2,bscale=2),.05); box((x,17.42,2.35),(1.1,.06,1.4),mat('#4d2a22',.8),.02)
        for q in(-1.4,-.8,.8,1.4): cyl((x+q,17.6,1.35),.27,.16,mat('#22222a',.5,.5),(math.pi/2,0,0),seg=20)
    box((0,17.6,1.12),(60,.08,.1),st,0)
    f=capture(fir)
    for i in range(240):
        x=random.uniform(-34,34); y=random.uniform(26,68)
        if abs(x-1)<10 and y<34: continue
        inst(f,(x,y,far((x+60)/120,(y-15.2)/60)[2]-.2),i,random.uniform(.55,1.0))
    hide(f); mount(95,-160,160,30,'#5b4058',6.3,snow=2); mount(125,-190,190,46,'#7a5468',3.1,snow=2)
    light('SUN',(10,-40,26),(0,12,0),'#ffd9b8',1.6,.1); light('AREA',(3,-7,5),(-1,6,1),'#ffd9b0',420,3); s.view_settings.exposure=1.25; cam((-.1,-4.6,6.6),(-.1,13,2.6),58)
