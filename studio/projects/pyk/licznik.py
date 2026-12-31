"""Plakietki nad kadrem: słuch człowieka i psa, odliczanie, godzina po cofnięciu zegara, pytanie na koniec."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(13)+.35,300,640)
BLYSKI=lambda at:[(at(1,3)+.10,.35),(at(8,6)-.04,.55),(at(11)-.12,.45)]
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];u=(f-a)/max(1,b-a-1)
    if n=='slyszy':return ('20 000 Hz','TY',NIE) if t<at(2,6)-.05 else ('45 000 Hz','PIES',ZOL,int(5*math.sin(t*50)*max(0,1-(t-at(2,6))/.4)))
    if n=='balkon' and t>=at(8,4)-.03:return ('3' if t<at(8,5)-.03 else '2','',ZOL)
    if n=='polnoc':return ('0:00','NOWY ROK',ZOL)
    if n=='zegar':
        k=max(0,min(1,(u-.09)/.72));k=k*k*(3-2*k);m=int(24*60-9*60*k);m-=m%5 if k<1 else 0;return (f'{m//60%24}:{m%60:02d}','',NIE)
    if n in('spacer','smycz'):return ('15:00','',NIE)
    if n in('zaslony','tv'):return ('16:00','',NIE)
    if n=='obok':return ('0:00','',NIE)
    if n=='koniec' and t>at(16,6)+.45:return ('JAK MA NA IMIĘ TWÓJ PIES?','',ZOL)
