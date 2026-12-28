"""Dramaturgia: dłuższe pauzy między częściami historii i podniesione szepty.
usage: pauzy.py <narration.wav> <words.json> <script.txt> <wyj.wav> <wyj.json>"""
import json,sys,wave,numpy as np
w=wave.open(sys.argv[1]);sr=w.getframerate();x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32).reshape(-1,w.getnchannels()).mean(1)/32768
d=json.load(open(sys.argv[2]));W=d['words'];L=[l.split() for l in open(sys.argv[3]) if l.strip()]
PO={0:.12,1:.1,4:.15,5:.45,6:.25,8:.15,10:.2,12:.45,14:.2,15:.55,16:.3,17:.2,19:.15,21:.15,22:.35,23:.45,24:.35,25:.3,26:.55,27:.3}   # po linii
SLOWO={(9,0):.28,(9,1):.18,(3,3):.1,(19,2):.25,(5,2):.22}                                        # po słowie w linii
ends=[];k=0
for l in L: k+=len(l);ends.append(k-1)
cut={ends[a]:b for a,b in PO.items()};st=0
for i,l in enumerate(L):
    for (a,b),v in SLOWO.items():
        if a==i: cut[st+b]=v
    st+=len(l)
# wyrównanie głośności linii: szept do ok. -25 dB, krzyk bez zmian
g=np.ones(len(x),np.float32);s=0
for l in L:
    a,b=W[s]['t'],W[s+len(l)-1]['end'];seg=x[int(a*sr):int(b*sr)];db=20*np.log10(np.sqrt((seg**2).mean())+1e-9);up=float(np.clip((-23.0-db)*.75,-3,8));g[max(0,int((a-.08)*sr)):int((b+.08)*sr)]=10**(up/20);s+=len(l)
kk=int(.05*sr);g=np.convolve(g,np.ones(kk)/kk,'same');x=x*g
out=[];pos=0;add=0;new=[]
for i,q in enumerate(W):
    new.append({**q,'t':round(q['t']+add,3),'end':round(q['end']+add,3)})
    if i in cut and i+1<len(W):
        lo,hi=int(q['end']*sr),int(W[i+1]['t']*sr);hi=max(hi,lo+int(.03*sr));n=int(.02*sr);e=[(np.sqrt((x[j:j+n]**2).mean()),j+n//2) for j in range(max(0,lo-n),hi+n,n//4)];m=min(e)[1]
        f=int(.012*sr);a=x[pos:m].copy();a[-f:]*=np.linspace(1,0,f);out+=[a,np.zeros(int(cut[i]*sr),np.float32)];x[m:m+f]*=np.linspace(0,1,f);pos=m;add+=cut[i]
out.append(x[pos:]);y=np.concatenate(out);y/=max(1,abs(y).max()/.97)
o=wave.open(sys.argv[4],'wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((y*32767).astype(np.int16).tobytes());o.close()
json.dump({'speech_end':round(d['speech_end']+add,3),'tail':1.8,'words':new},open(sys.argv[5],'w'),ensure_ascii=False);print('dodane',round(add,2),'koniec',d['speech_end']+add)
