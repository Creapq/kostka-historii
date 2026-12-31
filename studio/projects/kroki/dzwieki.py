"""Plan dźwięku filmu kroki: kroki „twoje” (cicho) i cudze (głośniej, trochę później)."""
import json,math,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/'+os.path.basename(P);u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=-.2:F.append(dict(type=n,t=round(max(0,t),3),gain=g,**({'dur':round(d,2)} if d else {})))
i=0
def kr(a,b,tempo,g):   # kroki co 1/tempo sekundy
    global i
    t=a
    while t<b: i+=1;s(f'snieg{1+i%3}',t,g);t+=1/tempo
s('dudnienie',0,-6);s('wiatr',0,-12,U['wpada']);s('szelest' if 0 else 'swisz',.02,-12);s('pac',.42,-4)
kr(.10,K['zatoba'],2.3,-8);kr(.32,U['zatoba'],1.95,-5);kr(U['zatoba']+.1,K['zatoba'],1.97,2)
kr(U['szybciej'],K['szybciej'],3.5,-2);kr(U['tez'],K['tez'],3.02,3);s('riser_fear',U['tez'],-10)
kr(U['dom'],U['dom']+1.6,2.5,-7);s('puls',U['dom']+1.7,-2);s('puls',U['dom']+2.3,-2);s('click',U['wie']+.55,-1);s('blask',U['wie']+.55,-9);s('dudnienie',U['wie']+.6,-3)
kr(U['sprawdz'],K['sprawdz'],2.5,-7);kr(U['sprawdz']+.17,K['sprawdz'],2.2,-2);kr(U['przejdz'],K['przejdz'],3.0,-6);kr(U['przejdz']+.2,K['przejdz'],2.05,-3)
kr(U['przechodzi']+.05,K['przechodzi'],2.3,4);s('bum',U['przechodzi'],-7);s('wiatr',U['park'],-7,K['park']-U['park']);s('dudnienie',U['park']+.2,-6);s('swisz',at(7,5)-.05,-6);kr(at(7,5)+.3,K['park'],2.6,-6)
s('blask',U['swiatlo'],-9);kr(U['swiatlo'],K['swiatlo'],3.6,-4);s('ulica',U['swiatlo'],-14,K['telefon']-U['swiatlo']);s('telefon',at(9,2)-.05,-10);kr(U['telefon'],K['telefon'],3.3,-7);kr(U['telefon']+.15,K['telefon'],2.7,-2)
t=U['buty']
while t<K['buty']:   # coraz szybciej
    i+=1;s(f'snieg{1+i%3}',t,5);t+=1/(2.5+1.5*(t-U['buty']))
s('riser_fear',U['buty'],-5);[s('puls',U['buty']+.5*q,-3) for q in range(4)]
s('dzyn',U['wpada']+.15,-6);s('kroki',U['wpada'],-6,.8);s('sklep',U['wpada'],-13,U['wypadla']-U['wpada']);s('drzwi',U['zamyka']+.10,-1);s('puls',U['zamyka']+1.0,-3)
x=at(12,1)-.05;s('drzwi',x,1);s('dudnienie',x,-1);s('dzyn',x+.2,-9);s('wiatr',x+.2,-10,U['wypadla']-x);s('bum',U['on']-.02,-2);s('oddech',U['on']+.05,-1);s('oddech',U['reka']+.2,-7);s('blask',U['reka']+.45,-8)
s('transition',U['wypadla']-.1,-5);s('wiatr',U['wypadla'],-14,K['wypadla']-U['wypadla']);s('pac',U['wypadla']+.60,-4);kr(U['wypadla'],U['wypadla']+.7,2.1,-6);s('swisz',U['wypadla']+1.25,-10)
s('sklep',U['ulga'],-13,K['ulga']-U['ulga']);s('plum',U['ulga']+.4,-9);s('wiatr',U['koniec'],-13,K['koniec']-U['koniec']);kr(U['koniec']+.9,K['koniec']-.5,2.0,-9)
json.dump(dict(N=u['N'],sfx=F,muzyka=[['a_noc',0,0],['b_ucieczka',U['swiatlo'],0],['a_noc',U['otwiera'],0],['c_rekawiczka',U['reka']+.35,1]]),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',u['N']/30)
