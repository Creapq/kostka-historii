"""Światła filmu „jutro”: rynek w zimowe popołudnie tuż przed zmierzchem (niebieskie niebo, pomarańczowy horyzont, niskie ciepłe słońce),
żeby aury i promienie świeciły (zasady-shorts §19), a twarze zostały jasne. ZMROK: mocniej świecące efekty, PAUZA: szaro, FINAL: złote światło po „mamy jutro”."""
def L(top,hor,haze,cl,cd,cover,fog,dens,hs,hg,hi,kc,ki,frm,bloom=0.1,seed=5,gain=(1,1,1.0),sat=1.15,thr=1.0):
    return {"sky":{"top":top,"horizon":hor,"gradientHeight":0.5,"haze":haze,"hazeHeight":0.06,"cloudLight":cl,"cloudDark":cd,"cloudCover":cover,"cloudScale":1.3,"cloudSeed":seed},"fog":{"color":fog,"density":dens},"lights":{"hemi":{"sky":hs,"ground":hg,"intensity":hi},"key":{"color":kc,"intensity":ki,"from":list(frm),"shadow":True}},"post":{"toneMapping":"none","exposure":1,"bloom":{"strength":bloom,"radius":0.75,"threshold":thr},"ao":{"radius":1.4,"intensity":0.9},"grade":{"saturation":sat,"contrast":1.05,"lift":[0,0,0],"gain":list(gain),"gamma":1,"vignette":0.2}}}
# wersja 2 (24.12): ciemniejsze światło otoczenia, żeby fartuch i ratusz się nie przepalały, a promienie i lampiony świeciły; zmierzch -> granatowa noc -> złoty finał
RYNEK=L("#2a3f9c","#ff9a78","#f0a890","#ffc0a8","#4a4088",0.35,"#8a6a9c",0.0026,"#98a8f0","#c8a8b0",0.95,"#ffc48c",1.55,(-0.55,0.38,0.75),bloom=0.32,thr=0.9)
ZMROK=L("#101c58","#7a5aa8","#8a6ac0","#9a88d0","#1c1e50",0.35,"#4a4088",0.0028,"#8c9cf4","#a898b8",1.0,"#ffc48c",1.45,(-0.55,0.4,0.75),bloom=0.42,gain=(1.02,1,1.04),thr=0.88)
FINAL=L("#3a3a98","#ffb060","#ffc078","#ffe0a8","#7a5a90",0.3,"#c08a80",0.0022,"#b8b8f8","#f0d0b0",0.95,"#ffcc80",1.75,(-0.5,0.42,0.75),bloom=0.36,gain=(1.06,1.01,0.95),thr=0.9)
PAUZA={**RYNEK,"post":{**RYNEK["post"],"grade":{**RYNEK["post"]["grade"],"saturation":0.1}}}
