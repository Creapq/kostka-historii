"""Plakietki nad kadrem: gdzie patrzysz i co się dzieje."""
import math
ZOL,CZE,NIE='#ffd92e','#ff5a4d','#7fe3ff'
KCIUK=lambda at:(at(4)+.25,790,560)
BLYSKI=lambda at:[(at(5,2)+.10,.35),(at(7)-.12,.6),(at(11,6)+.43,.35),(at(16,3)+.25,.4)]
def licznik(f,t,UJ,at):
    n=next(k for k,(a,b) in UJ.items() if a<=f<b);a,b=UJ[n];s=(f-a)/30
    if n=='slizg':return ('POŚLIZG!','',CZE,int(6*math.sin(t*47)*max(0,1-s/.5)))
    if n in('rece','slyszy'):return ('PATRZYSZ: DRZEWO','',ZOL)
    if n=='przestan':return ('PATRZYSZ: DRZEWO','',ZOL) if s<.55 else ('PATRZYSZ: DROGA','',NIE)
    if n in('droga','spokoj'):return ('PATRZYSZ: DROGA','',NIE)
    if n=='dziura':return ('PATRZYSZ: DZIURA','',ZOL)
    if n=='gaz':return ('NOGA Z GAZU','',NIE)
    if n=='mija' and s>.45:return ('1 METR','OD DRZEWA',NIE)
    if n=='widzisz' and s>.5:return ('PATRZYSZ: DZIURA','',ZOL,int(5*math.sin(t*50)*max(0,1-(s-.5)/.4)))
