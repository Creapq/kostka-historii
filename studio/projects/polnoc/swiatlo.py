"""Światła filmu „polnoc”: podwórko kamienic w sylwestrową noc (granatowe niebo, ciepłe okna i latarnie), żeby fioletowy wir
i liczniki świeciły (zasady-shorts §19), a twarze zostały jasne. FIOLET: kadry w świetle wiru, DZIEN: styczeń w okrągłej ramce,
WSP: wspomnienie z poprzedniego razu, ZLOTO: złota fala i rok 2027."""
def L(top,hor,haze,cl,cd,cover,fog,dens,hs,hg,hi,kc,ki,frm,bloom=0.1,seed=7,gain=(1,1,1.0),sat=1.15,thr=1.0,vig=0.22):
    return {"sky":{"top":top,"horizon":hor,"gradientHeight":0.5,"haze":haze,"hazeHeight":0.06,"cloudLight":cl,"cloudDark":cd,"cloudCover":cover,"cloudScale":1.3,"cloudSeed":seed},"fog":{"color":fog,"density":dens},"lights":{"hemi":{"sky":hs,"ground":hg,"intensity":hi},"key":{"color":kc,"intensity":ki,"from":list(frm),"shadow":True}},"post":{"toneMapping":"none","exposure":1,"bloom":{"strength":bloom,"radius":0.75,"threshold":thr},"ao":{"radius":1.4,"intensity":0.9},"grade":{"saturation":sat,"contrast":1.05,"lift":[0,0,0],"gain":list(gain),"gamma":1,"vignette":vig}}}
NOC=L("#0e1a5a","#5a4aa0","#6a5ab0","#7a70c0","#18205a",0.3,"#3a3a7a",0.0024,"#9aa8f4","#b8a8c8",1.0,"#ffc890",1.5,(-0.5,0.45,0.75),bloom=0.36,thr=0.9)
FIOLET=L("#1a0e5a","#7a3ab0","#8a4ac0","#a070d8","#221050",0.35,"#4a2a8a",0.0026,"#b49af8","#c0a0d8",1.0,"#e8c0ff",1.45,(-0.5,0.45,0.75),bloom=0.42,gain=(1.02,0.96,1.08),thr=0.88)
DZIEN=L("#4a8ee0","#cfe6ff","#e0eeff","#ffffff","#b8c8e0",0.35,"#c8d8f0",0.0022,"#dfe8ff","#a8a0b8",0.85,"#fff0dc",1.9,(-0.55,0.55,0.7),bloom=0.1,gain=(1.0,0.96,1.06),sat=1.0,vig=0.6)
WSP=L("#1a1450","#5a3a9a","#6a4ab0","#7a60c0","#1a1450",0.3,"#3a2a7a",0.0026,"#a898f0","#a898c0",1.0,"#e0c8ff",1.4,(-0.5,0.45,0.75),bloom=0.36,gain=(1.0,0.92,1.12),sat=0.55,thr=0.9,vig=0.6)
ZLOTO=L("#2a2a80","#ffa860","#ffc078","#ffe0a8","#5a4a90",0.3,"#a07a80",0.0022,"#b8b8f8","#f0d0b0",0.95,"#ffcc80",1.7,(-0.5,0.45,0.75),bloom=0.38,gain=(1.06,1.01,0.95),thr=0.9)
