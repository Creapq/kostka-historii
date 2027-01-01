"""Plakietki: odliczanie, procenty, wynik."""
import math
ZOL,CZE,NIE,BIA='#ffd92e','#ff5a4d','#7fc4ff','#ffffff'
KCIUK=lambda at:(at(15,1)+.35,540,560)
BLYSKI=lambda at:[(0,.5),(at(5,2)+.02,.35),(at(14,2)+.07,.35)]
def drg(s,a=6,d=.4): return int(a*math.sin(s*50)*max(0,1-s/d))
def czas(t,at):
    K=[(0,60),(at(11),10),(at(14,2)+.05,1)]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<=b: v=x+(y-x)*(t-a)/(b-a);break
    else: v=1
    v=max(0,math.ceil(v));return f'{v//60}:{v%60:02d}'
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];s=(f-a)/30;u=(f-a)/max(1,b-a-1)
    if n in('spada','wies','blok','klik','babcia_'):return (czas(t,at),'',ZOL)
    if n=='czerwony':return ('CZERWONY','TY PRZEŻYJESZ',CZE)
    if n=='niebieski':return ('NIEBIESKI','WSZYSCY ŻYJĄ',NIE)
    if n=='waga_':return ('NIEBIESKI','JEŚLI PONAD 50%',NIE)
    if n=='znikaja' and u>.5:return ('NIEBIESKI','PONIŻEJ 50%',NIE)
    if n=='siodmy':return ('58%','',NIE) if t<at(10,5)-.05 else ('49,6%','',CZE,drg(t-at(10,5)+.05,10))
    if n in('sekund','brak','twoj','zmienia'):return (czas(t,at),'',CZE,drg(s%.5,3,.2))
    if n=='polowa':return ('50% : 50%','',BIA,drg(s))
    if n=='uratowani':return ('PONAD 50%','',NIE)
    if n=='znowu' and u>.35:return ('50% : 50%','',CZE,drg(s-.55))
