"""Własne dźwięki filmu „pyk” (synteza): huk słyszany przez człowieka, przez psa i zza zasłony. usage: python synteza.py"""
import os,wave,numpy as np
SR=48000;O=os.path.dirname(os.path.abspath(__file__))+'/audio/sfx';os.makedirs(O,exist_ok=True);rg=np.random.default_rng(4);T=lambda d:np.arange(int(d*SR))/SR
def pasmo(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(F/(1+(np.maximum(f,1)/hi)**4)/(1+(lo/np.maximum(f,1))**4),len(x))
def szum(d,lo,hi):x=pasmo(rg.standard_normal(int(d*SR)),lo,hi);return x/abs(x).max()
def poglos(x,d=1.4,mix=.35,lo=120,hi=3500):
    r=szum(d,lo,hi)*np.exp(-T(d)*4.5);n=len(x)+len(r);y=np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(r,n),n);x=np.pad(x,(0,len(r)));return x+mix*y/abs(y).max()*abs(x).max()
def zapis(n,x):
    x=x/abs(x).max()*.95;f=int(.02*SR);x[-f:]*=np.linspace(1,0,f);w=wave.open(f'{O}/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
def trzaski(d,n,od=.15):
    x=np.zeros(int(d*SR))
    for t in rg.uniform(od,d-.05,n)**1.0:i=int(t*SR);k=szum(.012,1500,11000)*np.exp(-T(.012)*400);x[i:i+len(k)]+=k*rg.uniform(.2,1)*np.exp(-(t-od)*1.2)
    return x
t=T(.5);zapis('pyk_czlowiek',poglos(pasmo(np.sin(2*np.pi*(180*t-60*t*t))*np.exp(-t*38)+.5*szum(.5,300,1800)*np.exp(-t*60),120,1500),.7,.25,200,1200))
def huk(d=1.5,f0=95,ost=1):
    t=T(d);b=np.sin(2*np.pi*(38*t+(f0-38)/9*(1-np.exp(-9*t))))*np.exp(-t*4.2);u=szum(d,60,900)*np.exp(-t*7)*.9;k=szum(d,1200,12000)*np.exp(-t*55)*1.2*ost;return np.tanh((b+u+k)*2.2)
for q,(f0,n) in enumerate(((95,50),(120,80),(78,30))):x=huk(f0=f0);x=x+.35*trzaski(1.5,n);zapis(f'huk_pies{q+1}',poglos(x,1.6,.4))
for q in(1,2):x=pasmo(huk(1.2,80,.0),30,170);zapis(f'huk_zaslona{q}',poglos(x,.8,.25,40,220))
for q in(1,2):x=pasmo(huk(1.2,90+15*q,.2),40,480);zapis(f'huk_lazienka{q}',poglos(x,1.7,.7,150,1600))
t=T(.9);f=1500+1900*(t/.9)**1.4+60*np.sin(t*60);zapis('gwizd',(np.sin(2*np.pi*np.cumsum(f)/SR)+.25*szum(.9,2500,9000))*np.sin(np.pi*t/.9)**.7)
def skowyt(d,f0,f1):t=T(d);f=(f0+(f1-f0)*(t/d))*(1+.10*np.sin(np.pi*t/d))+18*np.sin(2*np.pi*11*t);p=2*np.pi*np.cumsum(f)/SR;return (np.sin(p)+.45*np.sin(2*p)+.18*np.sin(3*p)+.05*szum(d,1500,5000))*np.sin(np.pi*t/d)**.8
zapis('skowyt',np.concatenate([skowyt(.32,760,560),np.zeros(int(.09*SR)),skowyt(.42,820,500)*.8]));zapis('skowyt_pyt',skowyt(.45,480,820))
t=T(1.9);zapis('dzwonienie',(np.sin(2*np.pi*6200*t)+.6*np.sin(2*np.pi*6233*t))*np.exp(-t*1.7)*np.clip(t/.05,0,1))
def pazury(d,co):
    x=np.zeros(int(d*SR))
    for i,t0 in enumerate(np.arange(.02,d-.05,co)):k=(szum(.03,1800,7000)*np.exp(-T(.03)*170)+.4*np.sin(2*np.pi*170*T(.03))*np.exp(-T(.03)*90))*(.6+.4*(i%2));j=int((t0+rg.uniform(-.008,.008))*SR);x[j:j+len(k)]+=k
    return x
zapis('pazury_bieg',pazury(2.3,.075));zapis('pazury_chod',pazury(1.8,.21))
t=T(1.8);zapis('dyszenie',szum(1.8,900,4200)*np.clip(np.sin(2*np.pi*3.6*t),0,1)**1.3)
t=T(1.7);zapis('westchnienie',szum(1.7,300,1900)*np.exp(-((t-.45)/.30)**2)*.6+szum(1.7,250,1200)*np.exp(-((t-1.05)/.33)**2))
t=T(2.5);zapis('drzenie',pasmo(szum(2.5,300,2500)*np.clip(np.sin(2*np.pi*11*t),0,1)**2,200,2500))
t=T(1.3);zapis('szelest',szum(1.3,900,6000)*(np.exp(-((t-.25)/.14)**2)+.8*np.exp(-((t-.75)/.16)**2)))
t=T(1.5);f=9+34*np.sin(np.pi*np.clip(t/1.45,0,1));ph=np.cumsum(f)/SR;zapis('zegar_wstecz',szum(1.5,1500,7000)*np.exp(-(ph%1)*14)+.25*np.sin(2*np.pi*np.cumsum(700-380*t/1.5)/SR)*np.sin(np.pi*t/1.5))
