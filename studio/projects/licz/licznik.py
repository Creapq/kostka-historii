"""Plakietki: liczba, do której doszedłeś, i dzień."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(13,2)+.15,300,620)
BLYSKI=lambda at:[(at(5)+.02,.7),(at(13,1)-.05,.3)]
def f_(n): return f'{n:,}'.replace(',',' ')
def drg(s,a=6,d=.4): return int(a*math.sin(s*50)*max(0,1-s/d))
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];s=(f-a)/30;u=(f-a)/max(1,b-a-1)
    if n=='oferta':return ('1 000 000 ZŁ','ZA LICZENIE',ZOL) if t>=at(0,1)-.05 else None
    if n=='setka':return (f_(min(100,int(1+99*min(1,u*1.6)))),'2 MINUTY',ZOL)
    if n=='kocha':return (f_(29990+int(s*4)),'DZIEŃ 2',ZOL)
    if n=='siedem':return (('30 007','DZIEŃ 2',ZOL) if t>=at(4,3) else (f_(30000+int(s*4)),'DZIEŃ 2',ZOL))
    if n=='szef':return (f_(99996+int(s*3)),'DZIEŃ 7',ZOL)
    if n=='dwa':return ('100 002','DZIEŃ 7',ZOL)
    if n=='pudlo':return (f_(100340+int(s*5)),'DZIEŃ 8',ZOL)
    if n=='dentysta':return (f_(214500+int(s*4)),'DZIEŃ 17',ZOL)
    if n=='kapiel':return (f_(305118+int(s*4)),'DZIEŃ 25',ZOL)
    if n=='noc':return (f_(388020+int(s*4)),'DZIEŃ 33',ZOL)
    if n=='zima':return (f_(520444+int(s*4)),'DZIEŃ 45',NIE)
    if n=='wiosna':return (f_(940070+int(s*4)),'DZIEŃ 84',ZOL)
    if n in('broda_','oddech'):return (('999 999','DZIEŃ 89',ZOL if n=='broda_' else CZE) if n=='oddech' or t>=at(12,2) else (f_(999990+min(9,int(s*8))),'DZIEŃ 89',ZOL))
    if n=='milion':return ('1 000 000 ZŁ','',ZOL)
    if n=='halo':
        T=at(15,1)+.55;return ('999 999','DZIEŃ 89',CZE) if t<T else ('0','',CZE,drg(t-T,10,.5))
    if n=='odnowa':return ('0','',CZE)
    if n=='jeden':
        k=sum(t>=at(17,i)-.03 for i in range(3));return (str(k),'DZIEŃ 1',ZOL)
