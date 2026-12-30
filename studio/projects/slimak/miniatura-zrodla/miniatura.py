"""Miniaturka „slimak”. usage: python miniatura.py <pct> <spp> <wyj.jpg> (Python z bpy); napis dokłada napis.py"""
import sys,os
TU=os.path.dirname(os.path.abspath(__file__));pct,spp,wyj=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
F=os.path.join(TU,'../film.py');g={'__name__':'film','__file__':F};sys.argv=['film.py'];exec(compile(open(F).read(),F,'exec'),g)
code='''
def u_mini():
    niebo('#2f7fdc','#cfe8fb',.8,.6,4); slonce(-.45,.7,'#ffe6b8',4.4); light('AREA',(2.6,-1.4,1.6),(0,0,.6),'#fff1d8',90,1.6); pole(ile=80,seed=7)
    l=Ludzik(); w=Walizka(sk=.46); z=Slimak((-1.95,-.62,.02),.36,2.2)
    def a(t,u):
        l.r.location=(.12,.37,-.0); l.poza(R=(.10,-.32,.62),L=(.10,.25,.34),lokL=(-.3,1,0),lokP=(-.2,-1,.2),stopaL=(.16,.07,.05),stopaP=(-.20,-.07,.12),pochyl=(0,.16,0),glowa=(.05,-.10,.0),powieki=(0,0),brwi=(1.3,.9),buzia=1,usmiech=-.6,patrz=(.0,.05))
        w.r.location=(.24,.66,.20); w.r.rotation_euler=(math.pi/2,-math.pi/2+.22,0)
        z.poza(faza=.3,powieki=(.42,.42),patrz=(0,-.10),usta=-.5,dlug=1.05,oczy_do=Vector((.35,.34,.55))); kam((2.15,-.02,.36),(-.1,.03,.80),53,2.0,6)
    return a
def licz_mini(pct,spp,wyj):
    global s,KAM
    KAM=None; s=reset(1080,1920,pct,spp); s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96; s.cycles.max_bounces=6
    s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.45; an=u_mini(); an(0,0); s.render.filepath=wyj; bpy.ops.render.render(write_still=True)
'''
exec(code,g);g['licz_mini'](pct,spp,wyj)
