"""Licznik „ile ślimak ma do ciebie”. W pociągu rośnie z 1 m do 620 km, a w finale okazuje się kłamstwem: 0 m."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(8,1)+.15,540,560)
BLYSKI=lambda at:[(at(2,2)+.02,.75),(at(18,3),.0)]
def km(x):return f'{x:.1f} KM'.replace('.',',') if x%1 else f'{int(x)} KM'
def lat(n):n=int(n);return '1 ROK' if n==1 else f'{n} LATA' if n%10 in(2,3,4) and n%100 not in(12,13,14) else f'{n} LAT'
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];u=(f-a)/max(1,b-a-1);e=u*u*(3-2*u);m=lambda x,y,k=e:x+(y-x)*k
    if n in('kasa','idzie','dotyk','mlotek','mina','sloik','uciekasz','trasa'):return None
    if n=='mapa':return (f'{int(m(0,620,min(1,u*1.6)))} KM','DO CIEBIE',ZOL) if u>.12 else None
    if n=='droga':return (km(620.8 if u<.5 else 620.7),'DZIEŃ 1',ZOL)
    if n=='krupowki':return ('619,7 KM' if u>.85 else km(round(m(620.7,619.7,u),1)+1e-9) ,f'DZIEŃ {min(11,1+int(u*12))}',ZOL)
    if n=='krakow':return ('536 KM','2 LATA',ZOL)
    if n=='basen':return (f'{int(m(530,310,u))} KM',lat(m(2,8.4,u)),NIE)
    if n=='warszawa':return ('284 KM','9 LAT',ZOL)
    if n in('nieje','niespi','zima'):
        a,b=UJ['nieje'][0],UJ['zima'][1];v=(f-a)/(b-a);return (f'{int(m(280,2,v))} KM',lat(m(9,16.9,v)),ZOL)
    if n=='gdansk':return (f'{int(m(60,20,u))} M','17 LAT',CZE)
    if n=='drzwi':return ('1 M','17 LAT',CZE)
    if n in('plan','pakuje'):return ('1 M','17 LAT',CZE)
    if n=='pociag':return (f'{int(m(1,620,min(1,u*1.05)))} KM','17 LAT',NIE)
    if n=='oscypek':return ('620 KM','17 LAT',NIE)
    if n=='powrot':return (f'{int(m(620,1,u))} KM',lat(m(17,34,u)),ZOL)
    if n=='bilety':return ('620 KM',lat(m(34,51,min(1,u*1.3))),NIE)
    if n=='genialne':return ('620 KM','51 LAT',NIE)
    if n=='otwiera':return ('620 KM','51 LAT',NIE)
    if n=='slad':
        if t<at(18,5):return ('620 KM','51 LAT',NIE)
        return ('??? KM' if int(t*12)%2 else '620 KM','',CZE,int(9*math.sin(t*70)))
    if n=='koniec':
        x=at(20,4)
        return ('0 M','DO CIEBIE',CZE,int(14*math.sin(t*60)*max(0,1-(t-x)/.4))) if t>=x-.02 else None
