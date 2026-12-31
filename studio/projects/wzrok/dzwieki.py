"""Plan dźwięku filmu wzrok."""
import json,math,os
P=os.path.dirname(os.path.abspath(__file__));R='/tmp/swiat3d/'+os.path.basename(P);u=json.load(open(R+'/uj.json'));U={k:a/30 for k,(a,b) in u['uj'].items()};K={k:b/30 for k,(a,b) in u['uj'].items()};W=json.load(open(R+'/words.json'))['words'];L=[l.split() for l in open(P+'/script.txt') if l.strip()];S=[0]
for l in L:S.append(S[-1]+len(l))
at=lambda l,k=0:W[S[l]+k]['t']
F=[]
def s(n,t,g=0,d=None):
    if t>=-.2:F.append(dict(type=n,t=round(max(0,t),3),gain=g,**({'dur':round(d,2)} if d else {})))
s('poslizg',0,1);s('bum',0,-9);s('silnik',0,-12,U['rower']);s('wiatr',0,-15,U['rower']);s('riser_fear',U['drzewo']+.3,-13);s('poslizg',U['drzewo']+.7,-8)
s('puls',U['trafisz']+.1,-3);s('puls',U['trafisz']+.85,-3);s('poslizg',U['lod']+.1,-3);s('swisz',U['lod']+.15,-6);s('blask',U['oczy']+.42,-6);s('oko',U['oczy']+.42,-6);s('zgrzyt',U['rece']+.65,-13)
s('dzyn',U['rower']+.15,-7);s('blask',at(4,4),-8);s('swisz',U['dziura'],-10)
s('lup',at(5,2)+.10,2);s('brzdek',at(5,2)+.12,-2);s('whoosh_air',at(5,2)+.15,-5);s('pac',at(5,2)+.66,0);s('gruz',at(5,2)+.12,-9)
s('samolot',U['samolot'],-3);s('bum',U['cel']-.02,5);s('gruz',U['cel'],-5);s('brzdek',U['cel']+.35,-6);[s('plum',U['cel']+.7+.35*q,-12) for q in range(3)]
s('silnik',U['masz'],-11,U['gaz']-U['masz']);s('wiatr',U['masz'],-15,K['mija']-U['masz']);s('poslizg',U['masz']+.05,-6);s('klakson',U['masz']+.9,-16)
s('puls',U['krzyczy'],-2);s('puls',U['krzyczy']+.7,-2);s('puls',U['krzyczy']+1.4,-2);s('poslizg',U['krzyczy']+.3,-9);s('zgrzyt',U['slyszy']+.3,-13);s('riser_fear',U['slyszy']+.4,-10)
s('swisz',U['zrob'],-10);s('whoosh_quick',U['przestan']+.50,-3);s('blask',U['przestan']+.75,-3);s('click',U['gaz']+.40,-1);s('stuk',U['gaz']+.55,-6)
s('silnik',U['spokoj'],-16,U['koniec']+.2-U['spokoj']);s('poslizg',U['prostuje'],-10);s('przelot',U['mija']-.02,2);s('szelest_sniegu' if 0 else 'pac',U['mija']+1.0,-10)
s('dzyn',U['dumny']+.1,-9);s('oko',U['widzisz']+.45,-4);s('riser_fear',U['widzisz']+.1,-10)
h=at(16,3)+.25;s('lup',h,4);s('bum',h,1);s('gruz',h,-5);s('kolpak',h+.15,-3);s('brzdek',h+.05,-4)
json.dump(dict(N=u['N'],sfx=F,muzyka=[['a_poslizg',0,-.5],['b_rower',U['rower'],0],['a_poslizg',U['masz'],0],['c_ulga',U['przestan']+.55,.5]]),open(R+'/info.json','w'),ensure_ascii=False);print(len(F),'efektów',u['N']/30)
