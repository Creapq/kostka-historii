// Kreska: kukiełka człowieka i pies. Osoba stoi stopami w (0,0), głowa ok. y=-446, wysokość ok. 640 (plus nogi).
function limb(g,p,w,c,o=8,line=LN){g.lineCap='round';g.lineJoin='round';for(const[a,b]of[[w+o*2,line],[w,c]]){g.strokeStyle=b;g.lineWidth=a;blob(g,p,0);g.stroke()}}
function hand(g,x,y,a,k,c,open){g.save();g.translate(x,y);g.rotate(a);g.scale(k,k);const F=open?[[-15,-27,-.38],[-3,-33,-.06],[10,-30,.24]]:[[-11,-17,-.2],[0,-20,0],[11,-17,.2]];for(const pass of[0,1]){for(const[fx,fy,r]of F){g.strokeStyle=pass?c:LN;g.lineWidth=pass?13:25;g.lineCap='round';g.beginPath();g.moveTo(fx*.35,fy*.2);g.lineTo(fx,fy);g.stroke()}g.beginPath();g.moveTo(0,0);g.lineTo(open?24:19,open?-8:-3);g.stroke();g.fillStyle=pass?c:LN;g.beginPath();g.arc(0,0,pass?18:24,0,7);g.fill()}g.restore()}

// ---------- MINY (twarz) i GESTY (ręce, ciało). Miesza je mixP, więc przejścia są płynne.
const MINY={
 spokoj:{op:.95,lid:0,low:0,pr:20,lx:0,ly:0,bi:0,bo:0,by:0,mw:24,mc:.35,mo:0,blush:.4,wet:0,k:0,hr:0,hy:0},
 radosc:{op:1,lid:0,low:.17,pr:21,lx:.15,ly:-.1,bi:-2,bo:0,by:-3,mw:46,mc:1,mo:44,blush:1,wet:0,k:0,hr:-.05,hy:0},
 usmiech:{op:.95,lid:0,low:.08,pr:20,lx:.1,ly:0,bi:-2,bo:0,by:0,mw:36,mc:1,mo:0,blush:.8,wet:0,k:0,hr:-.03,hy:0},
 smutek:{op:.8,lid:.3,low:0,pr:20,lx:.05,ly:.55,bi:-16,bo:9,by:4,mw:25,mc:-.95,mo:0,blush:.3,wet:0,k:0,hr:.07,hy:18},
 placz:{op:.8,lid:.3,low:0,pr:20,lx:.05,ly:.55,bi:-16,bo:9,by:4,mw:30,mc:-1,mo:14,blush:.35,wet:1,k:0,hr:.07,hy:20},
 strach:{op:1.16,lid:0,low:0,pr:8,lx:.3,ly:-.2,bi:-14,bo:2,by:-8,mw:34,mc:-.55,mo:30,blush:0,wet:0,k:1,hr:-.04,hy:10},
 zlosc:{op:.8,lid:.18,low:.1,pr:15,lx:0,ly:.1,bi:18,bo:-8,by:6,mw:32,mc:-.8,mo:16,blush:.5,wet:0,k:.12,hr:.02,hy:8},
 zdziwienie:{op:1.14,lid:0,low:0,pr:14,lx:0,ly:-.1,bi:-6,bo:-4,by:-14,mw:17,mc:-.1,mo:34,blush:.3,wet:0,k:0,hr:-.04,hy:-6},
 znudzenie:{op:.72,lid:.42,low:0,pr:18,lx:.4,ly:.2,bi:2,bo:2,by:2,mw:26,mc:-.25,mo:0,blush:.2,wet:0,k:0,hr:.08,hy:14},
 determinacja:{op:.86,lid:.12,low:.08,pr:18,lx:0,ly:-.05,bi:12,bo:-5,by:2,mw:26,mc:-.2,mo:0,blush:.3,wet:0,k:0,hr:0,hy:2},
 spryt:{op:.8,lid:.25,low:.12,pr:17,lx:.5,ly:0,bi:6,bo:-9,by:-2,mw:36,mc:.9,mo:0,blush:.4,wet:0,k:0,hr:.06,hy:2},
 niepokoj:{op:1,lid:0,low:0,pr:15,lx:.45,ly:-.1,bi:-13,bo:5,by:-2,mw:24,mc:-.6,mo:0,blush:.1,wet:0,k:.12,hr:.03,hy:4},
 sen:{op:.05,lid:0,low:0,pr:18,lx:0,ly:0,bi:-3,bo:4,by:4,mw:20,mc:.4,mo:8,blush:.6,wet:0,k:0,hr:.12,hy:10}};
const GESTY={ // aL/aR: łokieć x,y i dłoń x,y; oL/oR: dłoń otwarta
 stoi:{aL:[-116,-226,-106,-150],aR:[116,-226,106,-150],oL:0,oR:0,sh:0,lean:0,bob:0},
 wiwat:{aL:[-150,-360,-196,-498],aR:[142,-300,186,-470],oL:1,oR:1,sh:0,lean:0,bob:1},
 macha:{aL:[-116,-226,-106,-150],aR:[150,-330,190,-470],oL:0,oR:1,sh:0,lean:0,bob:0,fala:1},
 opuszczone:{aL:[-112,-232,-100,-146],aR:[112,-232,102,-146],oL:0,oR:0,sh:16,lean:.02,bob:0},
 boi:{aL:[-132,-236,-52,-292],aR:[132,-236,52,-288],oL:1,oR:1,sh:-12,lean:-.03,bob:0},
 wskazuje:{aL:[-116,-226,-106,-150],aR:[150,-282,246,-316],oL:0,oR:1,sh:0,lean:.03,bob:0},
 biodra:{aL:[-158,-226,-88,-172],aR:[158,-226,88,-172],oL:0,oR:0,sh:-4,lean:0,bob:0},
 mysli:{aL:[-126,-206,20,-206],aR:[128,-226,58,-318],oL:0,oR:0,sh:2,lean:.02,bob:0},
 glowa:{aL:[-190,-356,-118,-470],aR:[190,-356,118,-470],oL:1,oR:1,sh:4,lean:0,bob:0},
 trzyma:{aL:[-118,-214,-58,-214],aR:[118,-214,58,-214],oL:0,oR:0,sh:0,lean:0,bob:0},
 podaje:{aL:[-116,-226,-106,-150],aR:[136,-236,206,-260],oL:0,oR:1,sh:0,lean:.04,bob:0},
 rozklada:{aL:[-160,-246,-214,-300],aR:[160,-246,214,-300],oL:1,oR:1,sh:-6,lean:0,bob:0},
 grozi:{aL:[-150,-240,-120,-170],aR:[160,-330,120,-440],oL:0,oR:0,sh:-6,lean:.05,bob:0}};
const mixP=(a,b,t)=>{const o={};for(const k in a)o[k]=Array.isArray(a[k])?a[k].map((v,i)=>lp(v,b[k][i],t)):lp(a[k],b[k]??a[k],t);return o};
const poza=(mina='spokoj',gest='stoi')=>{if(!MINY[mina])throw Error('nie ma miny '+mina);if(!GESTY[gest])throw Error('nie ma gestu '+gest);return{fala:0,...MINY[mina],...GESTY[gest]}};
const ciemniej=(c,k=.22)=>mx(c,LN,k),jasniej=(c,k=.25)=>mx(c,'#ffffff',k);
// ---------- WYGLĄD: brakujące pola biorą się stąd
const WYGLAD={skora:'#ffcda4',wlosy:'loki',kolorWlosow:'#5b3524',gora:'kurtka',kolorGory:'#f2a81d',kolorGory2:'#fff2dc',dol:'#33456e',buty:'#f7f7f2',nogi:0,tusza:1,czapka:null,kolorCzapki:'#394a63',broda:null,wasy:null,okulary:null,rzesy:0,zmarszczki:0,bezReki:null,szalik:null};
const WLOSY={ // obrys fryzury w układzie głowy (środek 0,0, twarz ok. 128x122)
 loki:(u,w)=>[[-128,6],[-146,-50],[-128,-104],[-112,-132-u],[-78,-140],[-58,-176-u*1.3+w],[-20,-158],[14,-190-u*1.5+w],[40,-160],[84,-168-u*1.2+w],[100,-130],[142,-112-u*.5],[138,-52],[130,4],[112,-22],[104,-58],[74,-52-u*.3],[58,-84],[24,-56-u*.3],[-4,-88],[-40,-54-u*.3],[-62,-84],[-94,-46],[-108,-20]],
 krotkie:(u,w)=>[[-126,2],[-140,-50],[-122,-112],[-70,-148-u],[0,-160-u],[72,-148-u],[124,-110],[140,-50],[128,2],[114,-34],[98,-74],[40,-92],[-10,-84],[-60,-96],[-100,-70],[-114,-34]],
 przedzialek:(u,w)=>[[-128,8],[-142,-46],[-126,-108],[-80,-146-u],[-30,-150-u],[-14,-138],[30,-164-u],[96,-140-u],[138,-84],[142,-26],[128,8],[116,-30],[104,-66],[60,-60],[10,-82],[-26,-114],[-52,-78],[-96,-52],[-112,-24]],
 dlugie:(u,w)=>[[-122,150],[-166,110],[-160,0],[-146,-84],[-92,-146-u],[0,-164-u],[92,-146-u],[146,-84],[160,0],[166,110],[122,150],[108,70],[112,-10],[92,-62],[40,-84],[0,-98],[-40,-80],[-92,-58],[-112,-10],[-108,70]],
 bob:(u,w)=>[[-110,92],[-156,84],[-158,-10],[-144,-84],[-92,-144-u],[0,-160-u],[92,-144-u],[144,-84],[158,-10],[156,84],[110,92],[108,10],[96,-42],[40,-54],[0,-50],[-40,-54],[-96,-42],[-108,10]],
 kok:(u,w)=>[[-126,4],[-140,-54],[-118,-112],[-66,-146-u],[0,-156-u],[66,-146-u],[118,-112],[140,-54],[126,4],[112,-36],[84,-76],[34,-104],[0,-112],[-34,-104],[-84,-76],[-112,-36]],
 lysy:null};
function osoba(g,W0,P,t,o={}){const L={...WYGLAD,...W0},blink=o.mruga,idzie=o.idzie||0;P={...P};
 const tr=P.k*2.6,qx=tr*Math.sin(t*61),qy=tr*Math.sin(t*53+1),ph=(t*2.05)%1,cyk=t*2*PI*1.7,hop=P.bob*Math.max(0,Math.sin(ph*2*PI-.6))*34+idzie*Math.abs(Math.sin(cyk))*9,sq=1-P.bob*.045*Math.max(0,-Math.sin(ph*2*PI-.6)),br=Math.sin(t*2.6)*3*(1-P.bob),NG=L.nogi,T=L.tusza;
 if(o.mowi){const m=o.glosnosc??(.5+.5*Math.sin(t*19)*Math.sin(t*7.3+1));P.mo=Math.max(P.mo*.35,6+26*m);if(P.mw<28)P.mw=28}
 g.save();g.translate(qx,-hop);g.scale(1+(1-sq)*.8,sq);
 const SK=L.skora,JK=L.kolorGory,JK2=ciemniej(JK),HD=L.kolorGory2,PT=L.dol,HR=L.kolorWlosow,suk=L.gora=='sukienka',pl=L.gora=='plaszcz',SKC=mx(SK,'#8a3c1e',.42);
 // nogi i buty
 for(const s of[-1,1]){const f=idzie*Math.sin(cyk+(s<0?0:PI)),up=idzie*Math.max(0,Math.cos(cyk+(s<0?0:PI)))*26,kn=[s*46*T+f*30-P.k*s*10,-78-NG*.5],ft=[s*50*T+f*58-P.k*s*6,-22-up-P.bob*(s<0?0:hop*.15)];limb(g,[[s*38*T,-150-NG],kn,ft],suk?30:46,suk?SK:PT);
  g.beginPath();g.moveTo(ft[0]-33,ft[1]+22);g.quadraticCurveTo(ft[0]-38,ft[1]-20,ft[0]-4,ft[1]-20);g.quadraticCurveTo(ft[0]+22+(idzie?14:s*14),ft[1]-18,ft[0]+34+(idzie?14:s*14),ft[1]+22);g.closePath();st(g,L.buty)}
 g.save();g.translate(0,-150-NG);g.rotate(P.lean+idzie*.04);g.translate(0,150);
 const sy=P.sh+br;
 // ręce za ciałem przy marszu
 const A0=idzie?[0,1].map(q=>{const s=q?1:-1,f=idzie*Math.sin(cyk+(s<0?PI:0));return[s*112+f*34,-226,s*92+f*96,-160-Math.abs(f)*16]}):null;
 const reka=s=>{if(L.bezReki==(s<0?'L':'R')){const S=[s*84*T,-292+sy];limb(g,[S,[s*112*T,-250+sy],[s*106*T,-214+sy]],44,JK);g.strokeStyle=LN;g.lineWidth=6;g.beginPath();g.moveTo(s*106*T-16,-206+sy);g.lineTo(s*106*T+14,-200+sy);g.stroke();return}
  let A=(s<0?P.aL:P.aR).slice();if(A0&&(o.receWolne??1))A=A0[s<0?0:1].slice();A=A.map((v,i)=>i%2?v:v*(1+(T-1)*.8));if(P.bob){const w=P.bob;A[2]+=w*18*Math.sin(t*13+s);A[3]+=w*12*Math.cos(t*12.9+s)}if(P.fala&&s>0){A[2]+=P.fala*46*Math.sin(t*12);A[3]+=P.fala*8*Math.cos(t*24)}
  const S=[s*78*T,-296+sy],h=[A[2]+qx*.8,A[3]+sy*.6];limb(g,[S,[A[0],A[1]+sy*.6],h],suk?38:47,JK);const an=Math.atan2(h[1]-A[1],h[0]-A[0]);g.save();g.translate(h[0],h[1]);g.rotate(an);g.fillStyle=HD;g.strokeStyle=LN;g.lineWidth=7;g.beginPath();g.roundRect(-8,suk?-24:-29,21,suk?48:58,8);g.fill();g.stroke();g.restore();hand(g,h[0]+Math.cos(an)*30,h[1]+Math.sin(an)*30,an+PI/2,1.18,SK,(s<0?P.oL:P.oR)>.5);(osoba.dlonie[s<0?0:1])=[g.getTransform(),h[0]+Math.cos(an)*34,h[1]+Math.sin(an)*34]};
 if(o.receZaCialem){reka(-1);reka(1)}
 if(L.wlosy=='dlugie'){blob(g,[[-150*1,-520+sy],[0,-560+sy],[150,-520+sy],[168,-380+sy],[120,-296+sy],[-120,-296+sy],[-168,-380+sy]]);st(g,ciemniej(HR,.3),8)}
 if(L.gora=='kurtka'){g.beginPath();g.ellipse(0,-338+P.hy*.6+sy,104,56,0,0,7);st(g,HD)}else limb(g,[[0,-300+sy],[0,-352+sy]],44,SK,8);
 // tułów
 const dl=suk?-70:pl?-84:-126,sz=suk?40:pl?16:0;blob(g,[[-74*T,-322+sy],[0,-342+sy],[74*T,-322+sy],[98*T,-250+sy*.5],[(90+sz)*T,dl-12],[0,dl],[-(90+sz)*T,dl-12],[-98*T,-250+sy*.5]]);st(g,JK);g.save();g.clip();
 if(L.gora=='kurtka'){g.fillStyle=HD;poly(g,[[-30,-350],[30,-350],[21,-120],[-21,-120]]);g.fill();g.strokeStyle=LN;g.lineWidth=6;g.beginPath();g.moveTo(-32,-350+sy);g.quadraticCurveTo(-18,-230,-23,-120);g.moveTo(32,-350+sy);g.quadraticCurveTo(18,-230,23,-120);g.stroke()}
 if(L.gora=='sweter'){g.strokeStyle=HD;g.lineWidth=11;for(const y of[-262,-236]){g.beginPath();for(let x=-110*T;x<=110*T;x+=14)g[x==-110*T?'moveTo':'lineTo'](x,y+sy*.5+(((x+110*T)/14|0)%2?-7:7));g.stroke()}g.strokeStyle=JK2;g.lineWidth=16;g.beginPath();g.moveTo(-60,-334+sy);g.quadraticCurveTo(0,-300+sy,60,-334+sy);g.stroke()}
 if(L.gora=='marynarka'||L.gora=='mundur'||pl){g.fillStyle=pl?HD:'#fbfaf4';poly(g,[[-34,-352+sy],[34,-352+sy],[0,-214]]);g.fill();if(L.gora=='marynarka'){g.fillStyle=HD;poly(g,[[-10,-330+sy],[10,-330+sy],[13,-240],[0,-222],[-13,-240]]);g.fill()}g.strokeStyle=LN;g.lineWidth=6;g.beginPath();g.moveTo(-38,-350+sy);g.lineTo(0,-212);g.lineTo(38,-350+sy);g.moveTo(0,-212);g.lineTo(0,dl);g.stroke();g.fillStyle=L.gora=='mundur'?'#ffd24a':LN;for(const y of[-192,-160])for(const x of L.gora=='marynarka'?[13]:[-20,20]){g.beginPath();g.arc(x,y,6,0,7);g.fill()}}
 if(suk){g.fillStyle=HD;g.beginPath();g.ellipse(0,-334+sy,52,28,0,0,7);g.fill();if(L.fartuch){g.fillStyle=L.fartuch;g.beginPath();g.roundRect(-52,-246,104,190,18);g.fill();g.strokeStyle=LN;g.lineWidth=5;g.stroke()}g.strokeStyle=JK2;g.lineWidth=12;g.beginPath();g.moveTo(-120,-240);g.lineTo(120,-240);g.stroke()}
 if(!suk&&!pl){g.strokeStyle=JK2;g.lineWidth=17;g.beginPath();g.moveTo(-124*T,-146);g.lineTo(124*T,-146);g.stroke()}g.restore();
 if(L.szalik){limb(g,[[-60,-338+sy],[0,-318+sy],[60,-338+sy]],34,L.szalik,7);limb(g,[[34,-326+sy],[44,-280],[38+8*Math.sin(t*3),-226]],28,L.szalik,7)}
 // głowa
 g.save();g.translate(qx*.6,-446+P.hy+br*1.4+qy*.5);g.rotate(P.hr+P.bob*.05*Math.sin(t*2*PI*1.025)+idzie*.03*Math.sin(cyk)+(o.kiwa||0)*Math.sin(t*7)*.05);
 if(L.wlosy=='kok'){g.beginPath();g.ellipse(0,-166,54,44,0,0,7);st(g,HR,8)}
 for(const s of[-1,1]){g.beginPath();g.ellipse(s*122,14,23,29,0,0,7);st(g,SK);g.beginPath();g.arc(s*122,16,10,-1.2*s+(s<0?PI:0),1.4*s+(s<0?PI:0),s<0);g.strokeStyle=SKC;g.lineWidth=5;g.stroke()}
 blob(g,[[-96,-104],[0,-128],[96,-104],[128,-10],[106,88],[0,122],[-106,88],[-128,-10]]);st(g,SK,9);g.save();g.clip();
 g.fillStyle=mx(SK,'#a0401c',.45,.30);g.beginPath();g.ellipse(74,62,120,110,0,0,7);g.ellipse(-22,22,130,104,0,0,7);g.fill('evenodd');
 if(P.blush&&hex(L.skora)[0]>60){g.fillStyle=`rgba(255,112,104,${.42*P.blush})`;for(const s of[-1,1]){g.beginPath();g.ellipse(s*80,52,25,16,0,0,7);g.fill()}}
 if(L.zmarszczki){g.strokeStyle=SKC;g.lineWidth=5;g.lineCap='round';for(const s of[-1,1]){g.beginPath();g.moveTo(s*56,46);g.quadraticCurveTo(s*62,66,s*54,84);g.moveTo(s*92,-6);g.lineTo(s*106,-14);g.moveTo(s*92,6);g.lineTo(s*108,6);g.stroke()}}
 if(P.k>.3){g.fillStyle=`rgba(120,150,190,${.35*P.k})`;g.fillRect(-140,-140,280,120);g.strokeStyle=`rgba(70,95,140,${.55*P.k})`;g.lineWidth=4;for(let i=0;i<6;i++){g.beginPath();g.moveTo(-26+i*10,-70);g.lineTo(-28+i*10,-40-(i%2)*10);g.stroke()}}
 if(L.broda){g.fillStyle=L.broda;blob(g,[[-134,10],[-112,34],[-70,40],[-46,30],[0,36],[46,30],[70,40],[112,34],[134,10],[130,100],[0,150],[-130,100]]);g.fill();g.strokeStyle=ciemniej(L.broda,.3);g.lineWidth=5;for(let i=-3;i<4;i++){g.beginPath();g.moveTo(i*28,92);g.lineTo(i*26,110);g.stroke()}}
 g.restore();if(L.broda){blob(g,[[-96,-104],[0,-128],[96,-104],[128,-10],[106,88],[0,122],[-106,88],[-128,-10]]);g.strokeStyle=LN;g.lineWidth=9;g.stroke()}
 // oczy
 const op=P.op*(blink?.06:1);osoba.oczy=[];for(const s of[-1,1]){const ex=s*47,ey=-8,rx=36,ryy=43*op;if(op<.12){g.strokeStyle=LN;g.lineWidth=8;g.lineCap='round';g.beginPath();g.moveTo(ex-30,ey);g.quadraticCurveTo(ex,ey+(P.op<.1?18:6),ex+30,ey);g.stroke();continue}
  g.save();g.beginPath();g.ellipse(ex,ey,rx,ryy,0,0,7);st(g,'#ffffff',7);g.clip();
  const px=ex+P.lx*14,py=ey+P.ly*17;g.fillStyle='#1a1626';g.beginPath();g.arc(px,py,P.pr,0,7);g.fill();if(P.pr>12){g.fillStyle=L.oczy||'#6b4327';g.beginPath();g.arc(px,py+P.pr*.25,P.pr*.62,0,7);g.fill();g.fillStyle='#1a1626';g.beginPath();g.arc(px,py,P.pr*.55,0,7);g.fill()}g.fillStyle='#fff';g.beginPath();g.arc(px-P.pr*.36,py-P.pr*.4,P.pr*.34,0,7);g.fill();g.beginPath();g.arc(px+P.pr*.4,py+P.pr*.38,P.pr*.17,0,7);g.fill();
  if(P.wet>.2){g.fillStyle=`rgba(150,205,240,${.75*P.wet})`;g.beginPath();g.ellipse(ex,ey+ryy*.95,rx,9,0,0,7);g.fill()}
  if(P.lid>.02){g.save();g.translate(ex,ey-ryy);g.rotate(s*(P.bi>5?-.18:.20));g.fillStyle=ciemniej(SK,.1);g.fillRect(-60,-40,120,40+ryy*2*P.lid);g.strokeStyle=LN;g.lineWidth=7;g.beginPath();g.moveTo(-60,ryy*2*P.lid);g.lineTo(60,ryy*2*P.lid);g.stroke();g.restore()}
  if(P.low>.02){g.fillStyle=SK;g.beginPath();g.ellipse(ex,ey+ryy+38-ryy*2*P.low,56,40,0,0,7);g.fill();g.strokeStyle=SKC;g.lineWidth=5;g.stroke()}
  g.restore();g.beginPath();g.ellipse(ex,ey,rx,ryy,0,0,7);g.strokeStyle=LN;g.lineWidth=7;g.stroke();
  if(L.rzesy){g.lineCap='round';for(const q of[0,1]){g.beginPath();g.moveTo(ex+s*(28+q*6),ey-ryy*.66+q*12);g.lineTo(ex+s*(44+q*6),ey-ryy*.98+q*14);g.stroke()}}
  osoba.oczy.push([g.getTransform(),ex,ey,rx,ryy,px,py,P.pr,P.lid])}
 if(L.okulary){g.strokeStyle=L.okulary;g.lineWidth=8;for(const s of[-1,1]){g.beginPath();g.ellipse(s*47,-4,46,50,0,0,7);g.stroke()}g.beginPath();g.moveTo(-6,-10);g.lineTo(6,-10);g.moveTo(-92,-10);g.lineTo(-122,-16);g.moveTo(92,-10);g.lineTo(122,-16);g.stroke()}
 g.strokeStyle=SKC;g.lineWidth=7;g.lineCap='round';g.beginPath();g.moveTo(-6,30);g.quadraticCurveTo(10,40,8,24);g.stroke();
 // usta
 {const w=P.mw,c=P.mc,o2=P.mo*(1+.08*Math.sin(t*(P.k>.5?31:9))),y=62+P.k*4;const u=()=>{g.beginPath();g.moveTo(-w,y-c*9);g.quadraticCurveTo(0,y+c*13,w,y-c*9)};u();if(o2>4){const q=()=>{g.bezierCurveTo(w*.95,y+o2*1.05-(c<0?0:4),-w*.95,y+o2*1.05-(c<0?0:4),-w,y-c*9)};q();g.closePath();g.save();st(g,'#6d1526',7);g.clip();g.fillStyle='#ff7f8f';g.beginPath();g.ellipse(4,y+o2*.86,w*.62,o2*.34,0,0,7);g.fill();g.fillStyle='#fff';if(c>0){u();g.lineTo(w*.9,y+7);g.quadraticCurveTo(0,y+c*13+15,-w*.9,y+7);g.fill()}else g.fillRect(-w,y-4,w*2,11);g.restore();u();q()}g.strokeStyle=LN;g.lineWidth=7;g.stroke()}
 if(L.wasy){blob(g,[[-54,58],[-30,38],[0,44],[30,38],[54,58],[26,60],[0,54],[-26,60]]);st(g,L.wasy,6)}
 // włosy
 const u=P.k*16+Math.sin(t*3)*2,wv=P.bob*5*Math.sin(t*12.9-1),F=WLOSY[L.wlosy];if(F===undefined)throw Error('nie ma fryzury '+L.wlosy);if(F){blob(g,F(u,wv));st(g,HR,8);g.strokeStyle=jasniej(HR,.2);g.lineWidth=8;g.lineCap='round';for(const q of L.wlosy=='loki'?[[-84,-112,-52,-136],[-6,-128,20,-152],[62,-124,86,-140]]:[[-70,-112,-34,-130],[24,-120,60,-126]]){g.beginPath();g.moveTo(q[0],q[1]);g.quadraticCurveTo(q[0]+10,q[3],q[2],q[3]);g.stroke()}}
 if(L.wlosy=='lysy'&&L.boki){for(const s of[-1,1]){blob(g,[[s*118,-50],[s*146,-34],[s*144,8],[s*116,8]]);st(g,L.boki,7)}}
 const cz=L.czapka,CK=L.kolorCzapki;if(cz){ // czapki siedzą nad brwiami
  if(cz=='welniana'){blob(g,[[-142,-70],[-128,-150],[-60,-196],[0,-204],[60,-196],[128,-150],[142,-70],[0,-84]]);st(g,CK,8);g.beginPath();g.roundRect(-148,-104,296,40,18);st(g,jasniej(CK),8);el(g,0,-206,26,24,jasniej(CK))}
  if(cz=='kaszkiet'){blob(g,[[-140,-84],[-150,-132],[-80,-178],[20,-184],[120,-164],[156,-112],[140,-80],[0,-92]]);st(g,CK,8);blob(g,[[20,-96],[120,-96],[186,-70],[170,-58],[60,-68]]);st(g,ciemniej(CK),8)}
  if(cz=='kapelusz'){blob(g,[[-102,-96],[-92,-186],[-30,-204],[0,-192],[30,-204],[92,-186],[102,-96]]);st(g,CK,8);g.fillStyle=ciemniej(CK,.45);g.fillRect(-98,-122,196,24);g.beginPath();g.ellipse(0,-94,190,24,0,0,7);st(g,CK,8)}
  if(cz=='chustka'){blob(g,[[-146,40],[-160,-50],[-120,-140],[0,-176],[120,-140],[160,-50],[146,40],[122,30],[112,-50],[50,-92],[-50,-92],[-112,-50],[-122,30]]);st(g,CK,8);g.fillStyle=jasniej(CK,.5);for(const q of[[-110,-90],[-60,-136],[10,-130],[70,-128],[120,-76],[138,-10],[-136,-20]]){g.beginPath();g.arc(...q,7,0,7);g.fill()}}
  if(cz=='helm'){blob(g,[[-146,-62],[-138,-150],[-60,-196],[60,-196],[138,-150],[146,-62]]);st(g,CK,8);g.beginPath();g.roundRect(-164,-92,328,28,12);st(g,ciemniej(CK),8);el(g,0,-140,24,24,'#fff3b0')}
  if(cz=='policjant'){blob(g,[[-128,-80],[-120,-168],[-50,-226],[50,-226],[120,-168],[128,-80]]);st(g,CK,8);g.beginPath();g.roundRect(-146,-100,292,28,12);st(g,ciemniej(CK),8);el(g,0,-150,22,26,'#ffd24a')}}
 for(const s of[-1,1]){g.lineCap='round';const c1=HR=='#1b2133'?LN:HR;for(const[w,q]of[[20,L.wlosy=='lysy'?SK:c1],[12,ciemniej(HR,.5)]]){g.strokeStyle=q;g.lineWidth=w;g.beginPath();g.moveTo(s*20,-58+P.by+P.bi*.8);g.quadraticCurveTo(s*48,-74+P.by,s*78,-58+P.by+P.bo);if(w<20)g.stroke()}}
 if(P.wet>.3){const q=(t*.55)%1;for(const[s,o3]of[[-1,0],[1,.45]]){const u=(q+o3)%1,y=32+u*u*66,x=s*(62+u*16),a=P.wet*(u<.08?u/.08:u>.78?(1-u)/.22:1),r=9+3*Math.min(1,u*4);g.globalAlpha=a;g.beginPath();g.moveTo(x,y-r*2);g.quadraticCurveTo(x+r*1.2,y-r*.2,x+r,y+r*.35);g.arc(x,y+r*.35,r,0,PI);g.quadraticCurveTo(x-r*1.2,y-r*.2,x,y-r*2);st(g,'#c9ecff',4,'#3f6f99');g.globalAlpha=1}}
 osoba.glowa=g.getTransform();g.restore();
 if(!o.receZaCialem){reka(-1);reka(1)}
 if(o.trzyma)o.trzyma(g,osoba.dlonie,t);
 g.restore();g.restore()}
osoba.dlonie=[];osoba.oczy=[];
// stały bohater kanału: widz („ty”)
const TY={wlosy:'loki',gora:'kurtka'};
// ---------- pies: pies(g, DP.wesolo|DP.smutno|DP.strach, t, mruga)
const DP={wesolo:{x:712,lie:0,ear:0,tail:1,trem:0,hop:1,tong:1,hd:0,eye:1},smutno:{x:704,lie:1,ear:.75,tail:0,trem:0,hop:0,tong:0,hd:0,eye:.6},strach:{x:604,lie:.42,ear:1,tail:-1,trem:1,hop:0,tong:0,hd:1,eye:1.2}};
function pies(g,D,t,blink){const F='#e59a4c',F2='#fff3e0',L=D.lie,j=D.hop*Math.max(0,Math.sin(t*2*PI*2.05+1.2))*40,q=D.trem*2.4*Math.sin(t*57);
 g.save();g.translate(q,-j);const by=-104+L*62,hx=-74-L*36+D.hd*10,hy=lp(-186,-58,L)+D.hop*8*Math.sin(t*13);
 // tail
 const w=Math.sin(t*24)*D.hop,ta=D.tail;limb(g,[[92,by-8],[130,by-12-ta*30],[128+w*40+(ta<0?-36:18),by-14-Math.max(ta,-.4)*82-(ta==0?-34:0)]],21,F,7);
 // far legs, body, near legs
 const lg4=(x,d)=>{const f=[x+(L>.6?-34*(L):0)+d,-13];limb(g,[[x,by+22],[x+(L>.6?14:-2),(by-13)/2],f],25,x<0?F2:F,7);g.beginPath();g.ellipse(f[0]-6,-11,21,14,0,0,7);st(g,F2,7)};
 lg4(-30,6);lg4(78,4);blob(g,[[-66,by-34],[0,by-46],[86,by-38],[118,by],[96,by+38],[10,by+42],[-62,by+36],[-84,by]]);st(g,F);g.save();g.clip();g.fillStyle=F2;g.beginPath();g.ellipse(-30,by+46,86,38,0,0,7);g.fill();g.fillStyle='#c97a30';g.beginPath();g.ellipse(52,by-42,44,24,.1,0,7);g.fill();g.restore();lg4(-56,-2);lg4(98,0);
 // collar stays, neck, head
 limb(g,[[-48,by-12],[lp(-62,hx+20,.6),lp(by,hy,.5)],[hx+12,hy+26]],58,F2,7);g.strokeStyle='#2f7fc4';g.lineWidth=15;g.beginPath();g.moveTo(hx-18,hy+56);g.quadraticCurveTo(hx+14,hy+66,hx+44,hy+44);g.stroke();
 g.save();g.translate(hx,hy);g.rotate(D.hop*.08*Math.sin(t*6.5)+L*.04);
 const ear=s=>{const e=D.ear;g.save();g.translate(s*46,-38);g.rotate(s*(e*.9+D.hop*.22*Math.sin(t*26)));blob(g,[[-14,4],[s*4,-26],[s*34,-14],[s*46,30],[s*26,58],[s*2,36]]);st(g,'#b9692a',7);g.restore()};
 blob(g,[[-52,-46],[0,-62],[52,-46],[66,4],[40,46],[0,54],[-40,46],[-66,4]]);st(g,F);g.save();g.clip();g.fillStyle=F2;blob(g,[[-8,-70],[8,-70],[14,-10],[44,22],[34,64],[-34,64],[-44,22],[-14,-10]]);g.fill();g.restore();ear(-1);ear(1);
 for(const s of[-1,1]){const o=blink?.1:D.eye;g.beginPath();g.ellipse(s*28,-8,12.5,15*o,0,0,7);g.fillStyle=D.trem>.5?'#fff':'#1a1626';g.fill();if(D.trem>.5){g.strokeStyle=LN;g.lineWidth=5;g.stroke();g.fillStyle='#1a1626';g.beginPath();g.arc(s*28+4,-10,4.5,0,7);g.fill()}else if(!blink){g.fillStyle='#fff';g.beginPath();g.arc(s*28-4,-13,4.6,0,7);g.fill()}g.strokeStyle='#8a4c1e';g.lineWidth=6;g.beginPath();g.moveTo(s*17,-33-(L>.3||D.trem?9:0));g.lineTo(s*38,-33+(L>.3||D.trem?4:-3));g.stroke()}
 if(D.tong>.3){g.beginPath();g.moveTo(-17,24);g.quadraticCurveTo(-18,58,0,60+4*Math.sin(t*26));g.quadraticCurveTo(18,58,17,24);g.closePath();st(g,'#ff7f8f',6)}
 g.strokeStyle=LN;g.lineWidth=6;g.beginPath();if(D.tong>.3){g.moveTo(-26,16);g.quadraticCurveTo(-13,32,0,20);g.quadraticCurveTo(13,32,26,16)}else{g.moveTo(-20,30);g.quadraticCurveTo(0,18,20,30)}g.stroke();g.fillStyle='#231a26';g.beginPath();g.ellipse(0,8,15,11,0,0,7);g.fill();g.fillStyle='rgba(255,255,255,.7)';g.beginPath();g.ellipse(-5,4,4,2.6,0,0,7);g.fill();
 g.restore();g.restore()}
