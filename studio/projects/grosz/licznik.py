"""Plakietki: dzień i kwota, masa monet, licznik w banku."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(10,2)+.35,540,560)
BLYSKI=lambda at:[(at(9)+.02,.75),(at(14,6)+.1,.25)]
def zl(n):
    gr=2**(n-1); a,b=divmod(gr,100); return f'{a:,}'.replace(',',' ')+f',{b:02d} ZŁ'
def drg(s,a=6,d=.4): return int(a*math.sin(s*50)*max(0,1-s/d))
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];s=(f-a)/30;u=(f-a)/max(1,b-a-1)
    if n=='milion':return ('1 000 000 ZŁ','OD RĘKI',NIE) if t>=at(0,1)-.05 else None
    if n=='grosz':return ('1 GROSZ','',ZOL)
    if n=='dwoi':d=min(7,1+int(u*7));return (zl(d),f'DZIEŃ {d}',ZOL)
    if n=='tydzien':return (zl(7),'DZIEŃ 7',ZOL)
    if n=='kabrio':return ('1 000 000 ZŁ','KUMPEL',NIE)
    if n=='deszcz_':
        d=min(20,8+int(s*14)) if t<at(4,2) else 20;return (zl(d),f'DZIEŃ {d}',ZOL)
    if n=='wgroszach':return ('524 288 MONET','DZIEŃ 20',ZOL)
    if n=='tona':return (f'{int(860*min(1,u*1.5))} KG','DZIEŃ 20',ZOL)
    if n=='czternascie':d=min(24,21+int(s*3.2));return ({21:'1,7 TONY',22:'3,4 TONY',23:'6,9 TONY',24:'14 TON'}[d],f'DZIEŃ {d}',ZOL if d<24 else CZE)
    if n=='strop':return ('14 TON','PODŁOGA: MAX 7 TON',CZE,drg(max(0,s-.3),6,2))
    if n=='wygrana':d=min(30,25+int(s*6.5));return (zl(d)[:-6]+' ZŁ',f'DZIEŃ {d}',ZOL)
    if n=='liczy':k=1+int(s*3/6.28*1.0);return (f'{k} GR','ZOSTAŁO 536 870 '+str(912-k),NIE)
    if n=='lata':y=min(17,1+int(s*13));return (f'{y} ROK' if y==1 else f'{y} LATA' if y<5 else f'{y} LAT','LICZENIA BEZ PRZERWY',CZE)
    if n=='konczy' and u>.22:return (f'DZIEŃ {min(47,31+int((u-.22)/.78*17))}','',CZE)
    if n=='palac':return ('DZIEŃ 48','',CZE,drg(s))
    if n=='polska':return ('DZIEŃ 60','',CZE,drg(s))
    if n=='pas':return ('DZIEŃ 61','',CZE,drg(s))
