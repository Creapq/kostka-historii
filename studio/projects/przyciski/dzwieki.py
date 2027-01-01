"""Plan dźwięku: /tmp/swiat3d/przyciski/info.json dla swiat3d/dzwiek.py. usage: python projects/przyciski/dzwieki.py"""
import json,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/przyciski';u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=0:F.append(dict(type=n,t=round(t,3),gain=g,**({'dur':round(d,2)} if d else {})))
def tlo(n,uj,g):s(n,U[uj],g,K[uj]-U[uj])
def co(n,uj,kr,g,a=0):
    t=U[uj]+a
    while t<K[uj]-.05:s(n,t,g);t+=kr
s('bum',0,-3);s('trzask',0,-4);s('lup',.02,-4);s('gruz',.05,-5);s('brzdek',.42,-4);s('stuk',.33,-3);co('clock_tick','spada',.5,-7,.5);s('puls',at(0,4),-3);s('puls',at(0,6),-3)
s('whoosh_air',U['wies']-.1,0);s('trzask',U['wies']+.16,-2);s('lup',U['wies']+.16,-2);s('klakson',U['wies']+.35,-5);s('lup',U['wies']+.40,-4);s('lup',U['wies']+.62,-5)
s('whoosh_air',U['blok'],-1);[s('whoosh_short',U['blok']+.2+.25*q,-5) for q in range(5)];[s('lup',U['blok']+.35+.3*q,-7) for q in range(4)]
s('puls',U['czerwony'],-2);s('dzyn',at(2,4),-4);s('swisz',U['czerwony'],-6);s('blask',U['niebieski'],-3);s('okrzyk_hej',U['niebieski']+.2,-9);s('swisz',U['waga_'],-6);s('zgrzyt',U['waga_']+.75,-8);s('bim',at(3,8),-3);s('lup',U['waga_']+1.3,-3)
s('puls',U['znikaja'],-2);T=at(4,5)-.10;[s('psss',T+d,-4) for d in(.02,.18,.34,.50)];[s('pop_b',T+d,-1) for d in(.02,.10,.18,.34,.50)];s('bum',T+.02,-4)
s('swisz',at(5,1)-.1,-4);s('bum',at(5,2)-.02,1);s('click',at(5,2)-.02,2);s('dzyn',at(5,2)+.05,-4)
s('telefon',U['babcia_'],0,.5);s('click',at(6,4)-.05,2);s('lup',at(6,4)-.05,-1);s('plum',at(6,5),-3)
s('blask',U['ladny'],-2);[s('pop_b',U['ladny']+.15+.25*q,-6) for q in range(4)]
s('transition',U['telefony'],-4);co('click','telefony',.12,-8);[s('pop_b',U['telefony']+.43*q,-6) for q in range(1,6)]
[s(('stuk','click','pop_b')[q%3],U['slupki']+.1+.06*q,-8) for q in range(20)];s('dzyn',U['slupki']+1.12,-1)
s('swisz',U['siodmy'],-7);s('puls',U['siodmy']+.3,-4);s('whoosh_short',at(10,5)-.2,0);s('pisk',at(10,5)-.15,-8);s('lup',at(10,5)+.25,-2);s('plum',at(10,5)+.3,-3)
co('clock_tick','sekund',.25,-2);s('puls',U['sekund'],0);s('puls',U['sekund']+.8,0);s('puls',U['sekund']+1.6,0)
s('bim',U['polowa'],-3);s('zgrzyt',U['polowa']+.3,-8);co('clock_tick','polowa',.25,-6);s('bum',at(12,5),-3)
co('puls','brak',.5,-1);co('clock_tick','brak',.25,-5);s('bum',U['twoj'],-2);co('puls','twoj',.4,0);co('clock_tick','twoj',.25,-3);s('riser',at(14,2)-1.84,-4)
s('bum',at(14,2)+.05,2);s('click',at(14,2)+.05,2);s('blask',at(14,2)+.1,-2)
s('oklaski',U['uratowani'],-3,K['uratowani']-U['uratowani']);s('okrzyk_hej',U['uratowani']+.1,-3);s('money',U['uratowani'],-6);s('pop_b',at(15)+.30,-4);s('smiech_tlum',U['uratowani']+.6,-9,1.6)
s('puls',U['babcia2'],-4);tlo('dom','babcia2',-9);co('clock_tick','babcia2',.5,-6);s('click',at(17,1)+.05,3);s('bum',at(17,1)+.05,0);s('blask',at(17,2),-7)
s('zgrzyt',U['znowu']+.1,-5);s('lup',U['znowu']+.6,0);s('bum',U['znowu']+.6,0);s('puls',U['puf']+.3,-1);s('puls',U['puf']+.7,-1);s('pop_b',U['puf']+.95,2);s('psss',U['puf']+.97,0);s('bum',U['puf']+.97,-2);co('clock_tick','puf',.5,-6,1.5)
M=[['a_wybor',0,0],['b_odliczanie',U['sekund'],0],['c_final',U['uratowani'],0]]
json.dump(dict(N=u['N'],sfx=F,muzyka=M),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',max(f['t'] for f in F),u['N']/30)
