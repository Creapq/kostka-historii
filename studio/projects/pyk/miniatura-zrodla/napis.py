"""usage: napis.py <render.jpg> <wyj.png>"""
import sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../kreska/fonty/Poppins-ExtraBold.ttf')
im=ImageEnhance.Color(Image.open(sys.argv[1]).convert('RGB').resize((1080,1920),Image.LANCZOS)).enhance(1.12).convert('RGBA');o=Image.new('RGBA',im.size);D=ImageDraw.Draw(o)
def t(s,y,sz,k):D.text((540,y),s,font=ImageFont.truetype(F,sz),fill=k,stroke_width=20,stroke_fill='#0c0f18',anchor='mm')
t('ON NIE WIE,',215,140,'#ffffff');t('ŻE TO SYLWESTER',1590,112,'#ffd92e')
c=Image.new('RGBA',im.size,(0,0,0,0));c.putalpha(o.getchannel('A').point(lambda v:int(v*.6)));im.alpha_composite(c.filter(ImageFilter.GaussianBlur(18)),(0,10));im.alpha_composite(o);im.convert('RGB').save(sys.argv[2])
