"""Miks filmu: lektor + muzyka zmieniająca się z historią + efekty (studio/sfx i dźwięki liczone tutaj).
usage: dzwiek.py <projekt>   (najpierw pauzy.py i render.mjs info)
Zapisuje projects/<p>/audio/mix.wav i public/<p>/mix.wav."""
import json,os,shutil,subprocess,sys,wave,numpy as np
SR=48000;STUDIO=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));proj=sys.argv[1];P=f'{STUDIO}/projects/{proj}';ROB=f'/tmp/swiat3d/{proj}'
def load(p,ch=1):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac',str(ch),'-ar',str(SR),'-f','s16le','-'],capture_output=True,check=True).stdout;x=np.frombuffer(r,np.int16).astype(np.float32)/32768;return x.reshape(-1,ch) if ch>1 else x
rng=np.random.default_rng(7);rms=lambda x:float(np.sqrt((x**2).mean()+1e-12))
def band(d,lo,hi):
    n=int(d*SR);F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);F*=np.exp(-.5*(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/(.5*np.log(hi/lo)))**2);x=np.fft.irfft(F,n);return (x/abs(x).max()).astype(np.float32)
T=lambda d:np.arange(int(d*SR))/SR
def olowek(d):   # drapanie grafitu: krótkie pociągnięcia tam i z powrotem
    t=T(d);s=abs(np.sin(np.pi*t*8.5))**.7*(.65+.35*np.sin(t*13+np.sin(t*5)));return band(d,1800,7000)[:len(t)]*s+.35*band(d,350,900)[:len(t)]*s
def gumka(d):
    t=T(d);s=abs(np.sin(np.pi*t*8))**.8;sq=np.sin(2*np.pi*np.cumsum(420+160*np.sin(np.pi*t*8))/SR)*.10;return (band(d,250,1500)[:len(t)]+sq)*s
def odkurzacz(d,off=False):
    t=T(d);k=np.clip(t/.25,0,1) if not off else np.exp(-np.clip(t-.45,0,9)*2.6);f=118*(k if off else .5+.5*k);ph=2*np.pi*np.cumsum(f*(1+.012*np.sin(t*5)))/SR
    m=sum(np.sin(ph*h)/h**.8 for h in(1,2,3,4,6,9,13));return (.16*m+.55*band(d,500,5000)[:len(t)]*k+.35*band(d,150,500)[:len(t)]*k)*(k if off else np.clip(t/.05,0,1))
def trawa(d=.35): t=T(d);return band(d,2200,9000)*np.sin(np.pi*t/d)**1.5
def kartka(d=.5): t=T(d);return band(d,1500,8000)*(np.exp(-((t-.12)/.05)**2)+.7*np.exp(-((t-.3)/.08)**2))
def skrzyp(d=.75):
    t=T(d);f=300+160*np.sin(t*4)+60*np.sin(t*17);p=2*np.pi*np.cumsum(f)/SR;return np.sin(p+2*np.sin(p*.5))*(.5+.5*np.sign(np.sin(2*np.pi*(26+18*t)*t)))*np.sin(np.pi*t/d)**.6
def bek_nie(d=.42): t=T(d);return sum(np.sign(np.sin(2*np.pi*f*t))*.4 for f in(196,185))*((t<.15)|((t>.2)&(t<.42)))*.6
SYN=dict(olowek=olowek,gumka=gumka,trawa=trawa,kartka=kartka,skrzyp=skrzyp,bek_nie=bek_nie,odkurzacz=odkurzacz,odkurzacz_koniec=lambda d=1.6:odkurzacz(1.6,True))
info=json.load(open(ROB+'/info.json'));n=int(info['N']/30*SR)
v=load(ROB+'/nar.wav')[:n];v=np.pad(v,(0,n-len(v)));v*=.16/rms(v[abs(v)>.005]);v=np.tanh(v/.75)*.75
# muzyka: każda część historii ma swój utwór [nazwa, start, głośność dB]; powrót do utworu gra dalej, nie od początku
mus=np.zeros((n,2),np.float32);cz=info['muzyka'];grane={}
for q,(nm,a,*r) in enumerate(cz):
    b=cz[q+1][1] if q+1<len(cz) else n/SR
    m=load(f'{P}/audio/muzyka/{nm}.mp3',2);i,j=int(a*SR),min(n,int((b+.35)*SR));w=rms(m[:8*SR]);od=int(grane.get(nm,0)*SR);grane[nm]=grane.get(nm,0)+b-a
    m=np.take(m,np.arange(od,od+j-i)%len(m),0)*(.16*10**((-11.5+(r[0] if r else 0))/20)/w);f=min(len(m)//2,int(.35*SR));fi=int(.06*SR);m[:fi]*=np.linspace(0,1,fi)[:,None];m[-f:]*=np.linspace(1,0,f)[:,None];mus[i:j]+=m
k=SR//10;lev=np.sqrt(np.convolve(v**2,np.ones(k)/k,'same'));talk=np.clip(lev/.07,0,1);talk=np.convolve(talk[::48],np.ones(250)/250,'same');talk=np.interp(np.arange(n),np.arange(len(talk))*48,talk);mus*=(10**((3-5.5*talk)/20))[:,None]
fx=np.zeros((n,2),np.float32)
for e in info['sfx']:
    i=int(e['t']*SR);g=10**(e['gain']/20);d=e.get('dur');nm=e['type']
    if nm in SYN: x=SYN[nm](d) if d and nm in('olowek','gumka','odkurzacz') else SYN[nm]();x=np.asarray(x,np.float32);x=x/abs(x).max()*(.13 if nm!='odkurzacz' else .12)
    else:
        x=load(next(f for f in(f'{P}/audio/sfx/{nm}.wav',f'{STUDIO}/sfx/{nm}.wav') if os.path.exists(f) or f.startswith(STUDIO+'/sfx')))
        if d: q=int(d*SR);x=np.resize(x,q)*(.028/rms(x))
        else: x=x*(.22/abs(x).max())
    if d: f=min(len(x)//3,int(.06*SR));x=x.copy();x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    x=x[:max(0,n-i)]*g;fx[i:i+len(x)]+=x[:,None]
fx=np.tanh(fx/.5)*.5;y=v[:,None]+mus+fx;f=int(.05*SR);y[-f:]*=np.linspace(1,0,f)[:,None]
print('dB: lektor',round(20*np.log10(rms(v[abs(v)>.005])),1),'muzyka',round(20*np.log10(rms(mus)),1),'efekty',round(20*np.log10(rms(fx)),1),'szczyt',abs(y).max())
y=np.tanh(y/.95)*.95;w=wave.open(ROB+'/mix_raw.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes());w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',ROB+'/mix_raw.wav','-af','loudnorm=I=-14:TP=-1.2:LRA=9','-ar','48000',P+'/audio/mix.wav'],check=True)
os.makedirs(f'{STUDIO}/public/{proj}',exist_ok=True);shutil.copy(P+'/audio/mix.wav',f'{STUDIO}/public/{proj}/mix.wav')
