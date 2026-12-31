"""Montaż filmu z klatek 3D: skala do 1080x1920, lekka poświata, napisy, licznik, kciuk.
usage: montaz.py <projekt> <folder klatek> <wyj.mp4> [n1,n2,...]   (z numerami: zapisuje /tmp/m_<n>.jpg)
Projekt daje licznik.py z funkcjami licznik(f,t,uj,at) -> (tekst, podpis, kolor) albo None oraz KCIUK=(start,x,y) i BLYSKI=[(t,siła)]."""
import importlib.util,json,math,os,subprocess,sys
from functools import lru_cache
from multiprocessing import Pool
import numpy as np
from PIL import Image,ImageChops,ImageDraw,ImageEnhance,ImageFilter,ImageFont
ST=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));proj,KL,WYJ=sys.argv[1:4];P=f'{ST}/projects/{proj}';ROB=f'/tmp/swiat3d/{proj}'
d=json.load(open(ROB+'/words.json'));u=json.load(open(ROB+'/uj.json'));UJ=u['uj'];N=u['N'];FPS=30
W=[tuple(list(w.values())[:3]) if isinstance(w,dict) else tuple(w[:3]) for w in d['words']];EM=set(d['emfaza'])
L=[z.split() for z in open(P+'/script.txt') if z.strip()];ST_=np.cumsum([0]+[len(z) for z in L]);at=lambda l,k=0:W[int(ST_[l])+k][1]
sp=importlib.util.spec_from_file_location('licznik',P+'/licznik.py');LI=importlib.util.module_from_spec(sp);sp.loader.exec_module(LI)
F=ST+'/kreska/fonty/Poppins-ExtraBold.ttf'
@lru_cache(64)
def font(s):return ImageFont.truetype(F,s)
# grupy napisów: do 3 słów i 17 znaków, cięte na interpunkcji
PRZ={'w','z','i','a','na','po','za','nie','do','pod','ale'};GR=[];g=[]
for i,(w,a,b) in enumerate(W):
    if g and (i in ST_ or len(g)>=3 or len(' '.join(W[k][0] for k in g))+1+len(w)>17 or W[g[-1]][0][-1] in ',.?!' ):
        r=[g.pop()] if len(g)>1 and i not in ST_ and W[g[-1]][0].lower() in PRZ else []
        GR.append(g);g=r
    g.append(i)
GR.append(g)
CZ=[(W[g[0]][1],min(W[GR[q+1][0]][1] if q+1<len(GR) else 1e9,W[g[-1]][2]+.45)) for q,g in enumerate(GR)]
CI=sorted(a/FPS for a,b in UJ.values());CZ=[(a,min([b]+[c for c in CI if c>=W[GR[q][-1]][2]-.12])) for q,(a,b) in enumerate(CZ)]  # napis znika na cięciu po ostatnim słowie
def ease(x):x=max(0,min(1,x));return 1+2.2*(x-1)**3+1.2*(x-1)**2
@lru_cache(400)
def napis(q,akt):
    g=GR[q];s=92
    ws=[W[i][0].upper().strip(',.') if W[i][0][-1] in ',.' else W[i][0].upper() for i in g]
    while font(s).getlength(' '.join(ws))>930:s-=4
    f=font(s);sz=f.getlength(' ');tot=sum(f.getlength(x) for x in ws)+sz*(len(ws)-1);im=Image.new('RGBA',(1080,220));cien=Image.new('RGBA',im.size);D=ImageDraw.Draw(im);C=ImageDraw.Draw(cien);x=(1080-tot)/2
    for i,t in zip(g,ws):
        C.text((x,116),t,font=f,fill=(0,0,0,170),stroke_width=12,stroke_fill=(0,0,0,170),anchor='lm')
        D.text((x,108),t,font=f,fill='#ffd92e' if i in EM else '#ffffff',stroke_width=9,stroke_fill='#10131c',anchor='lm');x+=f.getlength(t)+sz
    cien=cien.filter(ImageFilter.GaussianBlur(8));cien.alpha_composite(im);return cien
@lru_cache(256)
def pigula(txt,pod,kol):
    f=font(82);f2=font(40);w=int(max(f.getlength(txt)+(f2.getlength(pod)+44 if pod else 0),200))+96;im=Image.new('RGBA',(w+60,190));sh=Image.new('RGBA',im.size)
    ImageDraw.Draw(sh).rounded_rectangle((30,34,w+30,166),62,fill=(0,0,0,150));sh=sh.filter(ImageFilter.GaussianBlur(12));D=ImageDraw.Draw(im);D.rounded_rectangle((30,24,w+30,156),62,fill=(16,20,30,225),outline=kol,width=5);x=78
    D.text((x,90) if pod else (30+w/2,90),txt,font=f,fill=kol,anchor='lm' if pod else 'mm')
    if pod:D.text((x+f.getlength(txt)+44,92),pod,font=f2,fill='#ffffff',anchor='lm')
    sh.alpha_composite(im);return sh
@lru_cache(1)
def kciuk():
    f=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109);e=Image.new('RGBA',(150,150));ImageDraw.Draw(e).text((8,8),'👍',font=f,embedded_color=True);e=e.crop(e.getbbox()).resize((190,190),Image.LANCZOS)
    im=Image.new('RGBA',(620,330));im.alpha_composite(e,(215,10));ImageDraw.Draw(im).text((310,265),'ZOSTAW LAJKA',font=font(58),fill='#ffffff',stroke_width=8,stroke_fill='#10131c',anchor='mm');return im
def wklej(im,o,cx,cy,sk=1,al=1,rot=0):
    if sk!=1:o=o.resize((max(1,int(o.width*sk)),max(1,int(o.height*sk))),Image.BICUBIC)
    if rot:o=o.rotate(rot,Image.BICUBIC,expand=True)
    if al<1:o=o.copy();o.putalpha(o.getchannel('A').point(lambda v:int(v*al)))
    x,y=int(cx-o.width/2),int(cy-o.height/2);t=Image.new('RGBA',im.size);t.paste(o,(x,y));return Image.alpha_composite(im,t)
def klatka(f):
    t=f/FPS;im=Image.open(f'{KL}/{f:05d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,55,2))
    m=im.resize((270,480),Image.BOX);m=m.point(lambda v:max(0,v-165)*2).filter(ImageFilter.GaussianBlur(9)).resize(im.size,Image.BICUBIC).point(lambda v:int(v*.16));im=ImageChops.screen(im,m);im=ImageEnhance.Color(im).enhance(1.08)
    for a,si in LI.BLYSKI(at):
        k=si*max(0,1-(t-a)/.13) if t>=a-.001 else 0
        if k>0:im=Image.blend(im,Image.new('RGB',im.size,'#fff6e0'),k)
    im=im.convert('RGBA');r=LI.licznik(f,t,UJ,at)
    if r:
        txt,pod,kol,*tr=r;pg=pigula(txt,pod,kol);im=wklej(im,pg,540+(tr[0] if tr else 0),272,min(1,1010/pg.width))
    a,x,y=LI.KCIUK(at)
    if a<=t<a+1.8:
        q=t-a;im=wklej(im,kciuk(),x,y,max(.02,ease(q/.28)*(1+.05*math.sin(q*9))),min(1,(1.8-q)/.2),8*math.sin(q*7)*max(0,1-q))
    for q,(a,b) in enumerate(CZ):
        if a-.03<=t<b:im=wklej(im,napis(q,0),540,1395,.86+.14*ease((t-a+.034)/.13));break
    return im.convert('RGB')
def robota(f):return klatka(f).tobytes()
if __name__=='__main__':
    if len(sys.argv)>4:
        for f in map(int,sys.argv[4].split(',')):klatka(f).save(f'/tmp/m_{f}.jpg',quality=90)
        sys.exit()
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',P+'/audio/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-vf','scale=out_color_matrix=bt709','-af','alimiter=limit=0.76:level=false','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',WYJ],stdin=subprocess.PIPE)
    with Pool(os.cpu_count()) as p:
        for b in p.imap(robota,range(N),4):e.stdin.write(b)
    e.stdin.close();sys.exit(e.wait())
