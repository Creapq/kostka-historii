"""Plan dźwięku: zapisuje /tmp/swiat3d/slimak/info.json dla swiat3d/dzwiek.py. usage: python projects/slimak/dzwieki.py"""
import json,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/slimak';u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=[w for w in json.load(open(R+'/words.json'))['words']];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:list(W[S[l]+k].values())[1]
F=[]
def s(n,t,g=0,d=None):
    if t>=0:F.append(dict(type=n,t=round(t,3),gain=g,**({'dur':round(d,2)} if d else {})))
s('money',0,-1);s('lup',0,-3)                                           # walizka z kasą od klatki 0
s('swisz',U['idzie'],-5);s('plask',U['idzie']+.7,-9);s('plask',U['idzie']+1.7,-9);s('plask',at(0,10),-3);s('las',U['idzie'],-9,K['dotyk']-U['idzie'])
s('riser',at(1,1)-1.84+.15,-9);s('bum',at(1,1)+.17,0);s('krysztal',at(1,1)+.2,-5);s('lup',at(1,5),-3)
s('swisz',at(2,2)-.16,-1);s('cios',at(2,2),1);s('brzdek',at(2,2)+.01,1);s('trzask',at(2,2)+.02,-2)
for q in range(4):s('click',at(2,2)+.35+.13*q,-9)
s('plum',U['mina']+1.2,-4)
s('stuk',U['sloik']+.02,-1);s('brzdek',U['sloik']+.05,-7);s('lup',at(3,6)-.55,-4);s('plask',at(3,6)-.1,0);s('pop_b',at(3,6)-.1,-5)
s('kroki',U['uciekasz'],-3,K['uciekasz']-U['uciekasz']);s('whoosh_air',U['uciekasz']+.1,-5)
s('transition',U['mapa'],-3);s('plask',U['mapa']+.35,-6);s('whoosh_air',at(4,4)-.2,-5);s('pop_b',at(4,7),-3)
s('las',U['droga'],-9,K['droga']-U['droga']);s('stuk',U['droga']+.08,-4);s('clock_tick',U['droga'],-10);s('bim',at(5,3),-4)
s('jarmark',U['krupowki'],-9,K['krupowki']-U['krupowki']);s('swisz',U['krupowki'],-7);[s('click',U['krupowki']+.12+.2*q,-7) for q in range(11)]
s('transition',U['krakow'],-4);s('dzyn',at(7,3),-6)
s('morze',U['basen'],-8,K['basen']-U['basen']);s('plum',U['basen']+.15,-3);s('pop_b',at(8,1)+.15,-7);s('dzyn',at(8,1)+.2,-7)
s('ulica',U['warszawa'],-8,K['warszawa']-U['warszawa']);s('klakson',U['warszawa']+.55,-9);s('swisz',U['warszawa'],-7)
s('swisz',U['nieje'],-6);s('plask',at(10,4),-7);s('wiatr',U['zima'],-6,K['zima']-U['zima']);s('swisz',U['niespi'],-7);s('swisz',U['zima'],-7)
s('bum',U['gdansk']+.02,-5);s('wiatr',U['gdansk'],-12,K['gdansk']-U['gdansk']);[s('plask',U['gdansk']+.5+.6*q,-7+q) for q in range(4)]
s('puls',U['drzwi'],-2);s('puls',U['drzwi']+1.2,0);s('riser_burst',at(12,2)-2.31+1.0,-9);s('plask',at(12,4)+.05,-2)
s('blask',at(13,2),-4);s('swisz',U['plan'],-5)
s('kartka',U['pakuje']+.05,-3);s('lup',U['pakuje']+.6,1);s('click',U['pakuje']+.66,-3)
s('silnik',U['pociag'],-9,K['pociag']-U['pociag']);[s('stuk',U['pociag']+.12+.2*q+.08*(q%2),-8) for q in range(4)];s('whoosh_air',U['pociag']-.1,-4)
s('dom',U['oscypek'],-12,K['oscypek']-U['oscypek']);s('mlask' if 0 else 'plask',at(14,8)+.1,-10)
s('swisz',U['powrot'],-5);s('clock_tick',U['powrot'],-6,K['powrot']-U['powrot'])
T=[at(16,q)-U['bilety'] for q in range(3)]
for q in range(3):x=U['bilety']+T[q]*.8+q*.16+.16;s('swisz',x-.15,-5);s('lup',x,0);s('stuk',x,-3)
s('dzyn',at(16,6),-6);s('dzyn',at(17),-3)
s('klucze',U['otwiera']+.05,-10);s('click',U['otwiera']+.2,0);s('click',U['otwiera']+.3,-2);s('skrzyp',U['otwiera']+.3,-7)
s('dudnienie',U['slad'],-3);s('plask',at(18,5),0);s('zgrzyt',at(18,6),-13)
s('bum',U['trasa'],-7);s('wiatr',U['trasa'],-10,K['trasa']-U['trasa'])
s('puls',U['koniec'],-1);s('riser_fear' if 0 else 'riser',at(20,4)-1.84,-4);s('bum',at(20,4),2);s('dudnienie',at(20,4),0);s('plask',at(20,4)+1.0,0);s('puls',at(20,4)+1.0,-2)
M=[['a_poscig',0,0],['b_basen',U['basen'],0],['a_poscig',U['warszawa'],0],['c_noc',U['gdansk'],0],['d_plan',U['plan'],0],['c_noc',U['otwiera'],-1.5]]
json.dump(dict(N=u['N'],sfx=F,muzyka=M),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',max(f['t'] for f in F),u['N']/30)
