"""Plan dźwięku: /tmp/swiat3d/dziura/info.json dla swiat3d/dzwiek.py. usage: python projects/dziura/dzwieki.py"""
import json,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/dziura';u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=0:F.append(dict(type=n,t=round(t,3),gain=g,**({'dur':round(d,2)} if d else {})))
def tlo(n,uj,g):s(n,U[uj],g,K[uj]-U[uj])
s('trzask',0,-1);s('lup',.03,-2);[s('stuk',.12+.11*q,-5-q) for q in range(6)];s('money',at(0,1)-.05,-2);tlo('wiatr','oferta',-10)
tlo('wiatr','krawedz',-5);s('bum',U['krawedz'],-4);s('dudnienie',U['krawedz']+.3,-4);s('puls',at(0,8),-3)
tlo('las','zulawy',-7);s('swisz',U['zulawy'],-5);s('skrzyp',U['zulawy']+.4,-9);s('transition',U['swiat'],-3);s('blask',U['swiat']+.3,-7)
s('kartka',U['podpis'],-2);[s('click',U['podpis']+.08+.07*q,-9) for q in range(6)];s('whoosh_air',U['skok']-.05,1);s('swisz',U['skok'],0)
tlo('wiatr','predkosc',1);s('whoosh_air',U['predkosc'],0);s('dudnienie',U['predkosc'],-5);s('whoosh_air',at(3,5),-2)
s('bum',U['zar'],-3);tlo('wiatr','zar',-2);s('dudnienie',U['zar'],-2);s('dudnienie',U['zar']+1.2,-5);s('dzyn',U['skafander_']+.05,-5);tlo('wiatr','skafander_',-4)
s('transition',U['przekroj'],-3);s('riser',U['srodek']-1.84,-4);s('bum',U['srodek'],2);s('blask',U['srodek'],-2);tlo('wiatr','srodek',1);s('whoosh_air',U['srodek']+.2,0)
s('whoosh_air',at(6,2)-.15,1);tlo('wiatr','wgore',-5);s('plum',at(6,4),-5);tlo('wiatr','wolniej',-12);s('dom',U['wolniej'],-14,K['wolniej']-U['wolniej'])
s('swisz',U['koniec8'],-5);s('dzyn',U['koniec8']+1.35,-2);[s('clock_tick',U['koniec8']+.3*q,-7) for q in range(9)];[s('whoosh_air',U['wahadlo']+.1+.75*q,-4) for q in range(3)]
s('puls',U['reka'],-3);s('puls',U['reka']+1.1,-2);s('swisz',at(10,3),-5);s('plum',at(11,4)-.05,-2);tlo('morze','brak',-8);s('plask',U['brak']+.1,-6)
s('bum',U['pacyfik'],0);tlo('morze','pacyfik',0);s('dudnienie',U['pacyfik'],-3);tlo('morze','znalazl',-4);s('zgrzyt',U['znalazl']+.2,-6);s('riser',at(13)-1.9,-5);s('plask',at(12,7)-.1,0);s('dudnienie',U['znalazl']+1.2,-1)
s('bum',U['ucieczka'],2);tlo('morze','ucieczka',3);tlo('wiatr','ucieczka',0);[s('plask',U['ucieczka']+.3+.55*q,-3) for q in range(5)];s('dudnienie',U['ucieczka']+.2,0)
s('pop_b',U['wypada']+.12,3);s('whoosh_air',U['wypada']+.1,0);s('plask',U['wypada']+.2,-2);s('blask',at(14,3)-.05,-3);s('money',at(14,5)-.05,0);tlo('las','zywy',-8);s('lup',U['zywy'],-3)
s('plum',at(15,4),-4);s('dudnienie',U['ponizej']+1.1,-2);tlo('morze','ponizej',-8);s('plask',U['ponizej']+1.5,-2);s('plask',U['ponizej']+2.1,-1);s('riser',U['fontanna']-1.84,-6)
s('bum',U['fontanna'],3);tlo('morze','fontanna',4);s('plask',U['fontanna']+.05,2);[s('plask',U['fontanna']+.7+.8*q,-4) for q in range(4)];s('dudnienie',U['fontanna']+.1,0);s('dzyn',at(16,6)+.5,-3)
M=[['a_umowa',0,0],['b_lot',U['skok'],0],['c_ocean',U['brak'],0]]
json.dump(dict(N=u['N'],sfx=F,muzyka=M),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',max(f['t'] for f in F),u['N']/30)
