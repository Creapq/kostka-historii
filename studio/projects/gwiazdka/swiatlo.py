"""Światła filmu „gwiazdka”: zimowy jarmark nocą (ciepłe lampki, śnieg), złoto od gwiazdy, ciemny jarmark, pole nocą, szara pauza."""
def L(top,hor,haze,cl,cd,cover,fog,dens,hs,hg,hi,kc,ki,frm,bloom=0.6,seed=5,gain=(1,1,1.03),sat=1.15):
    return {"sky":{"top":top,"horizon":hor,"gradientHeight":0.5,"haze":haze,"hazeHeight":0.06,"cloudLight":cl,"cloudDark":cd,"cloudCover":cover,"cloudScale":1.3,"cloudSeed":seed},"fog":{"color":fog,"density":dens},"lights":{"hemi":{"sky":hs,"ground":hg,"intensity":hi},"key":{"color":kc,"intensity":ki,"from":list(frm),"shadow":True}},"post":{"toneMapping":"none","exposure":1,"bloom":{"strength":bloom,"radius":0.75,"threshold":0.85},"ao":{"radius":1.4,"intensity":0.9},"grade":{"saturation":sat,"contrast":1.05,"lift":[0,0,0],"gain":list(gain),"gamma":1,"vignette":0.22}}}
MARKET=L("#0c1648","#4a4aa0","#7a6ac0","#8a88d0","#1a1e50",0.35,"#3a3a80",0.0028,"#a8b8ff","#d8c8b8",1.55,"#ffd8b0",2.2,(-0.4,0.7,0.8),gain=(1.04,1,1.0))
GOLD=L("#140c30","#6a4a70","#c08a50","#b08060","#20142c",0.4,"#4a3450",0.0026,"#d0b8e0","#e0c090",1.4,"#ffcc80",2.3,(-0.3,0.6,0.8),bloom=0.7,gain=(1.08,1.0,0.92))
DARKM=L("#05081e","#181c48","#2a2a60","#2a2a58","#0a0a20",0.4,"#141634",0.003,"#7080c8","#504060",1.0,"#ffcf88",1.9,(-0.3,0.55,0.8),bloom=0.75,gain=(1.05,1,0.95))
FIELD=L("#060c30","#2a3a7a","#4a5aa8","#6a78c0","#10143a",0.45,"#2a3470",0.0026,"#8ea0f0","#b8c4e8",1.45,"#cfdcff",2.0,(-0.5,0.7,0.75),gain=(0.98,1,1.06))
FIELDG=L("#100c34","#5a4a80","#b08a60","#a08870","#1a1438",0.4,"#3a3460",0.0024,"#c0b0e8","#e8d0a8",1.45,"#ffd8a0",2.1,(-0.4,0.7,0.75),bloom=0.7,gain=(1.06,1,0.94))
GREY={**MARKET,"post":{**MARKET["post"],"grade":{**MARKET["post"]["grade"],"saturation":0.1}}}
