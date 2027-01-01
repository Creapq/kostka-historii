"""Plan dźwięku: /tmp/swiat3d/grosz/info.json dla swiat3d/dzwiek.py. usage: python projects/grosz/dzwieki.py"""
import json,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/grosz';u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=0:F.append(dict(type=n,t=round(t,3),gain=g,**({'dur':round(d,2)} if d else {})))
def grad(a,b,co,g,n=('dzyn','click','brzdek')):
    t=a;i=0
    while t<b:s(n[i%len(n)],t,g-(i*5%4));t+=co*(.7+.3*((i*7)%5)/2);i+=1
s('dzyn',0,-1);s('brzdek',.02,-5);s('dzyn',.45,-5);s('dzyn',.8,-8);s('lup',.12,-5);s('money',at(0,1)-.05,-2)
s('swisz',U['grosz'],-5);s('dzyn',at(0,7)-.03,-1);[s('pop_b',U['dwoi']+.25+.2*q,-5) for q in range(7)];grad(U['dwoi']+.5,K['dwoi'],.09,-8)
s('swisz',U['bierze'],-5);s('blask',at(1,1),-4);grad(U['tydzien'],U['tydzien']+.75,.07,-7,('click','dzyn'));s('plum',at(2,3)-.05,-4)
s('silnik',U['kabrio'],-7,K['kabrio']-U['kabrio']);s('klakson',at(3,6)-.15,-6);s('swisz',U['kabrio'],-5)
s('money',at(4,2)-.05,-1);grad(U['deszcz_'],K['deszcz_'],.05,-7);s('bum',U['deszcz_'],-6)
grad(U['wgroszach']+.35,K['wgroszach'],.10,-8);s('plum',at(5,4),-3)
s('transition',U['tona'],-5);s('lup',at(6,5),-2);s('dom',U['tona'],-12,K['tona']-U['tona'])
grad(U['czternascie'],K['czternascie'],.05,-8);s('dudnienie',U['czternascie'],-6);s('bum',at(7,3),-3)
s('skrzyp',U['strop']+.25,-1);s('zgrzyt',U['strop']+.8,-5);s('trzask',U['strop']+.45,-7);s('trzask',U['strop']+1.1,-4);s('riser',U['trzask']-1.84,-7)
s('trzask',U['trzask'],2);s('bum',U['trzask'],2);s('cios',U['trzask']+.03,0);grad(U['trzask']+.1,K['trzask'],.035,-5);s('krysztal',U['trzask']+.3,-5)
s('plask',U['rosol'],2);s('lup',U['rosol'],0);s('plum',at(9,4),-3);grad(U['rosol']+.1,K['rosol'],.13,-9)
s('blask',U['wygrana'],-4);s('money',at(10,4)-.05,0);grad(U['wygrana'],K['wygrana'],.05,-8);s('pop_b',at(10,2)+.35,-4)
s('swisz',U['bank'],-5);s('kroki',U['bank'],-7,.8);s('dzyn',at(11,3),-6)
[s('stuk',U['liczy']+1.05+2.09*q,-3) for q in range(2)];[s('click',U['liczy']+.1+.5*q,-9) for q in range(4)]
s('transition',U['lata'],-4);[s('clock_tick',U['lata']+.10*q,-8) for q in range(14)];s('plum',at(12,2),-4)
s('puls',U['problem'],-3);s('dzyn',U['problem']+.5,-1);s('puls',U['problem']+1.1,-2)
T0=U['konczy'];dl=K['konczy']-T0;s('dzyn',T0+.1,-4);[s('brzdek' if q<3 else 'dzyn',T0+dl*(.22+.066*q),-6+q*.4) for q in range(11)];s('riser',K['konczy']-1.84,-6);grad(T0+dl*.5,K['konczy'],.05,-8)
s('bum',U['palac'],0);s('dudnienie',U['palac'],-2);grad(U['palac'],K['palac'],.05,-8);s('dudnienie',U['palac']+1.9,-4)
s('bum',U['polska'],-2);s('wiatr',U['polska'],-8,K['polska']-U['polska']);grad(U['polska'],U['polska']+1.5,.06,-8)
s('puls',U['pas'],-1);s('dudnienie',U['pas']+.5,-1);grad(U['pas']+.5,U['pas']+2.0,.05,-7);s('brzdek',at(17,4)+.35,1);s('dzyn',at(17,4)+.37,0);s('plum',at(17,4)+1.0,-3)
M=[['a_wybor',0,0],['b_bogaty',U['wygrana'],0],['c_koniec',U['problem'],0]]
json.dump(dict(N=u['N'],sfx=F,muzyka=M),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',max(f['t'] for f in F),u['N']/30)
