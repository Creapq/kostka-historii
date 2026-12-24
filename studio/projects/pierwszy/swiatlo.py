"""Światła filmu „pierwszy” (jak w „zero”, plus fiolet, noc bez gwiazd i złoto spod ziemi): noc, czerwień Króla, błękit góry, świt."""
import json
def L(top,hor,haze,cl,cd,cover,fog,dens,hs,hg,hi,kc,ki,frm,bloom=0.75,seed=5,gain=(1,1,1.04),sat=1.15):
    return {"sky":{"top":top,"horizon":hor,"gradientHeight":0.5,"haze":haze,"hazeHeight":0.06,"cloudLight":cl,"cloudDark":cd,"cloudCover":cover,"cloudScale":1.3,"cloudSeed":seed},"fog":{"color":fog,"density":dens},"lights":{"hemi":{"sky":hs,"ground":hg,"intensity":hi},"key":{"color":kc,"intensity":ki,"from":list(frm),"shadow":True}},"post":{"toneMapping":"none","exposure":1,"bloom":{"strength":bloom,"radius":0.75,"threshold":0.85},"ao":{"radius":1.4,"intensity":0.9},"grade":{"saturation":sat,"contrast":1.06,"lift":[0,0,0],"gain":list(gain),"gamma":1,"vignette":0.28}}}
NIGHT=L("#0b1038","#4a3f8c","#6a5ab0","#7a78c8","#161a44",0.55,"#3a3a78",0.0032,"#8a96e8","#3a2c5c",1.4,"#d0daff",2.1,(-0.5,0.8,0.7))
RED=L("#1a0614","#8a1c30","#c83a34","#c84a4a","#220a1c",0.7,"#5a1a34",0.0034,"#c87a90","#4a1828",1.25,"#ffc0ac",2.0,(0.5,0.7,0.6),gain=(1.05,1,1))
BLUE=L("#040a2a","#1a4aa8","#3a86e0","#4a86d8","#081434",0.7,"#143a78",0.003,"#7ab0ff","#1c2450",1.25,"#c8e4ff",2.1,(-0.4,0.75,0.6),gain=(0.98,1,1.07))
DAWN=L("#241a5a","#d86a8a","#ffb07a","#ffa8a0","#4a2a6a",0.5,"#a05a88",0.0026,"#d0a8e8","#4a2c50",1.15,"#ffcfa0",1.9,(0.6,0.4,0.65))
# fiolet pożeracza, noc bez gwiazd, złoto spod ziemi
VIO=L("#0a0420","#3c1a7a","#7a3ad8","#6a3ab8","#140a30",0.72,"#2a1458",0.0032,"#a88af0","#2a1848",1.3,"#dcccff",2.1,(-0.4,0.75,0.6),gain=(1.0,0.98,1.05))
DARK=L("#04030c","#1c1440","#2e2260","#2a2250","#08061a",0.5,"#181238",0.0032,"#7a78c8","#241c40",1.15,"#c8c8ff",1.9,(-0.5,0.8,0.7))
GOLDN=L("#0a0410","#4a2410","#c8781e","#a8642a","#180a10",0.7,"#3a1c14",0.0024,"#b088a0","#6a3c10",1.1,"#ffdca0",1.5,(-0.4,0.8,0.5),gain=(1.05,1,0.95))
# „pierwszy”: kosmos bez chmur i krew księżyca
KOSMOS=L("#010208","#02040e","#03050f","#02030a","#010207",0.0,"#02040e",0.00002,"#8ab4ff","#1c3a6a",1.0,"#fff4e0",2.6,(-0.5,0.5,0.7),bloom=0.6)
KREW=L("#0a0210","#3a0a1c","#6a1420","#5a1a2a","#120410",0.5,"#2a0a18",0.0010,"#d07a8a","#3a1420",1.2,"#ffb0a0",1.9,(-0.3,0.8,0.5),gain=(1.05,0.97,0.98))
MGLA=L("#1a1a2c","#4a4660","#6a6480","#6a6888","#22203a",0.8,"#4a4660",0.0042,"#a0a0c8","#4a4458",1.2,"#e8dcff",1.4,(-0.3,0.8,0.5),bloom=0.6,sat=0.9)
