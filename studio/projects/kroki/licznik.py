"""Plakietki: godzina, odległość do domu, 112."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(5)+.05,300,620)
BLYSKI=lambda at:[(at(14)-.12,.25),(at(15)-.12,.55)]
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];s=(f-a)/30
    if n in('ktos','zatoba'):return ('23:00','',ZOL)
    if n=='dom':return ('200 m','DO DOMU',NIE)
    if n=='wie' and s>.55:return ('TWOJE OKNO','',CZE,int(5*math.sin(t*50)*max(0,1-(s-.55)/.4)))
    if n=='park' and t>=at(7,5)-.05:return ('NIE TĘDY','',CZE)
    if n=='telefon' and t>=at(9,2)-.08:return ('112','',ZOL,int(5*math.sin(t*50)*max(0,1-(t-at(9,2)+.08)/.4)))
    if n=='wypadla':return ('23:00','',NIE)
