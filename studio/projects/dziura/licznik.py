"""Plakietki: kwota, minuta lotu, prędkość, temperatura, wysokość n.p.m."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(14,3)+.10,800,1130)
BLYSKI=lambda at:[(at(5,3)+.02,.5),(at(2,2)+.0,.2)]
def drg(s,a=6,d=.4): return int(a*math.sin(s*50)*max(0,1-s/d))
def tys(x): return f'{int(x):,}'.replace(',',' ')
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];s=(f-a)/30;u=(f-a)/max(1,b-a-1)
    if n=='oferta':return ('10 000 000 ZŁ','',ZOL) if t>=at(0,1)-.08 else None
    if n=='zulawy':return ('ŻUŁAWY','WEJŚCIE',ZOL)
    if n=='predkosc':return (f'{tys(35.3*int(5+55*min(1,u*1.35)))} KM/H',f'{int(5+55*min(1,u*1.35))} SEKUND' if u<.74 else '1 MINUTA',NIE)
    if n=='zar' and t>=at(4,2)-.1:return (f'{tys(50*int(100*min(1,(t-at(4,2)+.1)/.5)))}°C','',CZE)
    if n=='przekroj':return (f'{int(2+17*min(1,u*1.1))} MIN','',ZOL)
    if n=='srodek':return ('19 MIN','ŚRODEK ZIEMI',ZOL,drg(s))
    if n=='wolniej':return (f'{tys(50*int(180-90*u))} KM/H','',NIE)
    if n=='koniec8' and t>=at(8,7)-.55:return ('1 SEKUNDA','',CZE,drg(t-at(8,7)+.55))
    if n=='reka':return ('38 MIN','',ZOL)
    if n=='zywy' and t>=at(14,5)-.1:return ('10 000 000 ZŁ','',ZOL,drg(t-at(14,5)+.1))
    if n=='ponizej' and t>=at(15,4)-.08:return ('-1,8 METRA','POD POZIOMEM MORZA',CZE,drg(t-at(15,4)+.08))
