"""Plan dźwięku: zapisuje /tmp/swiat3d/pyk/info.json dla swiat3d/dzwiek.py. usage: python projects/pyk/dzwieki.py"""
import json,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/pyk';u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=-.2:F.append(dict(type=n,t=round(max(0,t),3),gain=g,**({'dur':round(d,2)} if d else {})))
H=json.load(open(P+'/huki.json'));gdzie={'pyk':('pyk_czlowiek',-6),'balkon':('pyk_czlowiek',-5),'widzi':('huk_lazienka',-5),'pociebie':('huk_lazienka',-3),'wanna':('huk_lazienka',-2),'niema':('huk_lazienka',-6),'boisie':('huk_lazienka',1),'wychodzi':('huk_lazienka',-1),'obok':('huk_zaslona',-7),'przytul':('huk_zaslona',-9),'strach':('huk_zaslona',-9),'sen':('huk_zaslona',-10),'koniec':('huk_zaslona',-10),'nikt':('huk_pies',-8),'slyszy':('huk_pies',-9),'kanapa':('huk_pies',-4)}
i=0
for k,v in H.items():
    n,g=gdzie.get(k,('huk_pies',0))
    for t,si in v:
        i+=1;nn=n if n=='pyk_czlowiek' else f'{n}{1+i%(3 if n=="huk_pies" else 2)}';s(nn,t,g+(si-1)*4)
s('wiatr',0,-14,K['pyk']);s('gwizd',H['to'][0][0]-.88,-7);s('huk_pies1',H['to'][0][0],6);s('bum',H['to'][0][0],3);s('dzwonienie',H['to'][0][0]+.25,-9);s('skowyt',H['to'][1][0]+.55,-6)
s('riser_fear',U['slyszy']+.1,-14);[s('oko',U['slyszy']+.35+.55*q,-10) for q in range(4)]
s('skowyt_pyt',U['nikt']+.95,-6);s('swisz',U['nikt'],-10)
s('gwizd',U['atak']-.5,-10);s('dudnienie',U['atak'],-5);s('skowyt',U['atak']+1.2,-7)
s('pazury_bieg',U['ucieka'],-2);s('whoosh_air',U['ucieka'],-8)
s('drzenie',U['wanna'],-10);s('puls',U['wanna']+.3,-3);s('puls',U['wanna']+1.2,-3);s('skowyt',U['wanna']+1.75,-8)
s('skowyt_pyt',U['niema']+.5,-5);s('swisz',U['kanapa'],-8);s('bum',U['kanapa'],-7)
s('jarmark',U['balkon'],-8,K['polnoc']-U['balkon']);s('okrzyk_hej',U['polnoc']+.1,-6)
s('huk_pies2',U['polnoc'],2);s('bum',U['polnoc'],-1);s('drzenie',U['boisie'],-10);s('skowyt',U['boisie']+.8,-8);[s('puls',U['boisie']+.15+.62*q,-2) for q in range(4)]
x=at(9,10);s('zgrzyt' if 0 else 'pazury_chod',x-.8,-7);s('whoosh_short',x-.02,-5);s('krok',x+.40,-2);s('pac',x+.42,-5)
s('pazury_chod',U['huk'],-1);s('dudnienie',U['huk'],-4)
s('pazury_chod',U['pociebie']+.1,-10,);s('skowyt_pyt',U['pociebie']+.35,-3);s('blask',U['widzi']+.45,-12)
s('zegar_wstecz',U['zegar'],0);s('transition',U['zegar'],-6);s('dzyn',K['zegar']-.12,-7)
s('las',U['spacer'],-9,K['smycz']-U['spacer']);s('kroki',U['spacer'],-6,K['spacer']-U['spacer']);s('dyszenie',U['smycz']-.3,-7);s('dzyn',U['smycz']+.1,-12);s('szczek',U['spacer']+.35,-9)
s('szelest',U['zaslony'],-2);s('swisz',U['zaslony']+.1,-7);s('click',U['tv']+.02,-3);s('dom',U['tv'],-9,K['tv']-U['tv']);s('plum',U['tv']+.35,-13)
s('dom',U['obok'],-13,K['koniec']-U['obok']);s('dzyn',U['obok']+.1,-9);s('szelest',U['przytul']+.1,-11);s('szelest',U['strach']+.3,-15);s('westchnienie',at(16,6)+.75,-4)
json.dump(dict(N=u['N'],sfx=F,muzyka=[['a_strach',0,-1],['b_po_ciebie',at(9,7)-.1,2],['c_cieplo',K['zegar']-.15,1.5]]),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',u['N']/30)
