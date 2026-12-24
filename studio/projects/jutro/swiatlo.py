"""Światła filmu „jutro”: rynek w zimowe popołudnie tuż przed zmierzchem (niebieskie niebo, pomarańczowy horyzont, niskie ciepłe słońce),
żeby aury i promienie świeciły (zasady-shorts §19), a twarze zostały jasne. ZMROK: mocniej świecące efekty, PAUZA: szaro, FINAL: złote światło po „mamy jutro”."""
def L(top,hor,haze,cl,cd,cover,fog,dens,hs,hg,hi,kc,ki,frm,bloom=0.1,seed=5,gain=(1,1,1.0),sat=1.15,thr=1.0):
    return {"sky":{"top":top,"horizon":hor,"gradientHeight":0.5,"haze":haze,"hazeHeight":0.06,"cloudLight":cl,"cloudDark":cd,"cloudCover":cover,"cloudScale":1.3,"cloudSeed":seed},"fog":{"color":fog,"density":dens},"lights":{"hemi":{"sky":hs,"ground":hg,"intensity":hi},"key":{"color":kc,"intensity":ki,"from":list(frm),"shadow":True}},"post":{"toneMapping":"none","exposure":1,"bloom":{"strength":bloom,"radius":0.75,"threshold":thr},"ao":{"radius":1.4,"intensity":0.9},"grade":{"saturation":sat,"contrast":1.05,"lift":[0,0,0],"gain":list(gain),"gamma":1,"vignette":0.2}}}
RYNEK=L("#2f6ad0","#ffc8a0","#ffe0c8","#ffe0d0","#8a7ab0",0.3,"#c8b0c8",0.0026,"#b8c8ff","#f0e0d4",0.9,"#ffcf9a",2.1,(-0.55,0.38,0.75),bloom=0.1)
ZMROK=L("#2448a8","#f8a080","#f0b8a0","#f8d0c0","#6a5aa0",0.3,"#b8a0c0",0.0028,"#b0bcf4","#e8d8cc",0.85,"#ffc890",2.0,(-0.55,0.32,0.75),bloom=0.12,gain=(1.02,1,1.02))
FINAL=L("#3a5ac0","#ffc078","#ffd8a0","#fff0d8","#a08ab8",0.25,"#e0c0b0",0.0022,"#c8d4ff","#f8e8d4",0.9,"#ffd8a0",2.2,(-0.5,0.42,0.75),bloom=0.1,gain=(1.04,1.01,0.97))
PAUZA={**RYNEK,"post":{**RYNEK["post"],"grade":{**RYNEK["post"]["grade"],"saturation":0.1}}}
