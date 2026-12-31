"""Dźwięki własne filmów wzrok i kroki (uruchamiać z folderu studio)."""
import numpy as np,wave
SR=48000; rng=np.random.default_rng(3); T=lambda d:np.arange(int(d*SR))/SR
def band(d,lo,hi):
    n=int(d*SR);F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);F*=np.exp(-.5*(np.log(np.maximum(f,1)/np.sqrt(lo*hi))/(.5*np.log(hi/lo)))**2);x=np.fft.irfft(F,n);return x/abs(x).max()
def zap(p,x,g=.5): x=np.asarray(x)/abs(x).max()*g; w=wave.open(p,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
# poślizg: syk lodu + piszcząca guma
d=1.6; t=T(d); e=np.clip(t/.03,0,1)*np.exp(-t*.9); ph=2*np.pi*np.cumsum(880+120*np.sin(t*9)-190*t)/SR
zap('projects/wzrok/audio/sfx/poslizg.wav',e*(.8*band(d,900,6000)*(1+.4*np.sin(t*41))+.35*np.sin(ph+1.4*np.sin(ph*2.01))*(.6+.4*np.sin(t*57))),.6)
# samolot: silnik tłokowy nurkujący
d=3.8; t=T(d); f=62+16*(t/d)**2*3; ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*h+h)/h**.7 for h in(1,2,3,4,5,7,9,12)); s=2*np.pi*np.cumsum(700+240*t)/SR
zap('projects/wzrok/audio/sfx/samolot.wav',(x*(.75+.25*np.sin(ph/2))+.5*band(d,300,2500)+.8*np.sin(s)*(t/d)**2)*np.clip(t/.08,0,1),.5)
# przelot obok drzewa
d=.9; t=T(d); zap('projects/wzrok/audio/sfx/przelot.wav',band(d,200,2600)*np.exp(-((t-.38)/.16)**2)+.4*np.sin(2*np.pi*np.cumsum(150-45*np.tanh((t-.38)*12))/SR)*np.exp(-((t-.38)/.24)**2),.6)
# kołpak: dzwoniące, coraz szybsze kręcenie
d=1.8; t=T(d); x=np.zeros_like(t); a=.05; k=.20
while a<1.7:
    i=int(a*SR); q=t[:len(t)-i]; x[i:]+=np.exp(-q*22)*(np.sin(2*np.pi*1870*q)+.7*np.sin(2*np.pi*2930*q)+.4*np.sin(2*np.pi*4410*q))*(1-a/2.2); a+=k; k=max(.035,k*.86)
zap('projects/wzrok/audio/sfx/kolpak.wav',x,.5)
# krok w śniegu: trzy odmiany
for n in(1,2,3):
    d=.30; t=T(d); g=np.repeat(rng.uniform(.2,1,60),int(d*SR/60)+1)[:len(t)]; zap(f'projects/kroki/audio/sfx/snieg{n}.wav',band(d,700+90*n,5200)*g*(np.exp(-((t-.05)/.03)**2)+.8*np.exp(-((t-.15)/.045)**2))+.6*np.sin(2*np.pi*(75+6*n)*t)*np.exp(-t*32),.6)
# drzwi przesuwne
d=.95; t=T(d); zap('projects/kroki/audio/sfx/drzwi.wav',(band(d,180,1500)*np.sin(np.pi*np.clip(t/.8,0,1))**.7+.35*np.sin(2*np.pi*(118+30*t)*t)*np.sin(np.pi*np.clip(t/.8,0,1))+1.4*band(d,90,700)*np.exp(-((t-.80)/.02)**2)),.5)
# zdyszany oddech
d=2.4; t=T(d); q=(t*1.6)%1; zap('projects/kroki/audio/sfx/oddech.wav',band(d,500,2600)*np.exp(-((q-.25)/.13)**2)+.6*band(d,1200,4200)*np.exp(-((q-.72)/.11)**2),.4)
# brzęk latarni i sygnał telefonu
d=.9; t=T(d); zap('projects/kroki/audio/sfx/telefon.wav',np.sin(2*np.pi*425*t)*np.clip(t/.01,0,1)*(t<.8),.3)
