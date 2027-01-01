"""Plan dźwięku: /tmp/swiat3d/licz/info.json dla swiat3d/dzwiek.py. usage: python projects/licz/dzwieki.py"""
import json,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/licz';u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=0:F.append(dict(type=n,t=round(t,3),gain=g,**({'dur':round(d,2)} if d else {})))
def tlo(n,uj,g):s(n,U[uj],g,K[uj]-U[uj])
def co(n,uj,kr,g,a=0):
    t=U[uj]+a
    while t<K[uj]-.05:s(n,t,g);t+=kr
s('lup',0,0);s('stuk',.12,-4);s('bim',.05,-8);s('swisz',.72,-5);s('money',.95,-1);s('blask',1.0,-6)
s('swisz',U['regula'],-6);s('bum',at(1,4),0);s('lup',at(1,4)+.02,0);s('puls',at(1,1),-4)
s('plum',U['setka'],-5);co('clock_tick','setka',.16,-9);s('dzyn',at(2,2)-.05,-1);s('pop_b',at(2,4),-4)
s('blask',U['kocha'],-4);s('pop_b',U['kocha']+.1,-4);s('blask',at(3,6),-5)
co('clock_tick','siedem',.4,-8);s('plum',at(4,3)+.35,-1);s('puls',at(4,3)+.3,-3)
s('trzask',U['trzask']+.08,3);s('drzwi',U['trzask']+.06,3);s('bum',U['trzask']+.10,-1);s('gruz',U['trzask']+.15,-6);s('dzwonienie',U['trzask']+.12,-9);s('westchnienie',at(5,2)+.3,-7)
s('telefon',U['szef'],-4,.5);s('okrzyk_hej',U['szef']+.15,-4);s('lup',U['szef']+.6,-4);s('swisz',U['dwa'],-6);s('plum',at(6,6),-2)
s('transition',U['pudlo'],-6);tlo('ulica','pudlo',-10);s('kroki',U['pudlo'],-5,1.2);s('lup',U['pudlo'],-3)
s('swisz',U['dentysta'],-6);s('zgrzyt',U['dentysta']+.5,-8);[s('brzdek',U['dentysta']+.35+.4*q,-9) for q in range(3)]
s('plask',U['kapiel'],-3);[s('pop_b',U['kapiel']+.2+.22*q,-7) for q in range(4)];s('swisz',U['noc'],-6);s('dom',U['noc'],-8,.9);co('clock_tick','noc',.3,-7)
s('transition',U['ameryka'],-5);tlo('las','ameryka',-9);s('gwizd',U['ameryka']+.1,-9);[s('kartka',U['kalendarz']+.02+.115*q,-3-q%3) for q in range(8)];s('bum',at(10,8)+.1,0);s('dzyn',at(10,8)+.12,-3)
s('swisz',U['zima'],-6);tlo('wiatr','zima',-5);s('szelest_sniegu',U['zima']+.1,-5);s('blask',U['wiosna'],-3);tlo('las','wiosna',-3);s('kroki',U['wiosna'],-8,1)
s('lup',U['broda_'],-5);co('clock_tick','broda_',.5,-7);s('riser',U['milion']-1.84,-7);s('dzyn',at(12,5),-1)
s('bum',U['milion'],-1);s('money',at(13,1),0);s('blask',U['milion']+.2,-3)
s('oddech',U['oddech'],3);s('puls',U['oddech']+.1,-2);s('puls',U['oddech']+.7,-2)
s('telefon',U['mama'],2,.7);s('drzenie',U['mama'],-3,1.2);s('telefon',U['mama']+.8,2,.6)
s('click',U['halo']+.15,-1);s('bum',at(15,1)+.6,-1);s('riser_burst',at(15,1)+.55,-6);s('trzask',at(15,1)+.92,-1);s('lup',at(15,1)+.94,0)
s('westchnienie',U['odnowa']+.1,-3);s('kroki',U['odnowa'],-3,1.8);s('plum',at(16,3),-3)
[s('stuk',at(17,i),-2) for i in range(3)];co('clock_tick','jeden',.5,-7)
M=[['a_liczenie',0,0],['b_dni',U['ameryka'],0],['c_odnowa',U['odnowa'],0]]
json.dump(dict(N=u['N'],sfx=F,muzyka=M),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',max(f['t'] for f in F),u['N']/30)
