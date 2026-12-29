// Ujęcia filmu „vulcan”: miasteczko odcięte od świata prosi o most Związek Radziecki (Vulcan, Wirginia Zachodnia, 1975–1980).
import {C,PROP,rnd,person,K} from '/silnik/puppet.js';
import {O,W,H,txt,G,pencil,eraser,plateScreen} from '/silnik/engine.js';
import {globus,obrot} from '/silnik/seria.js';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=cl(x);return x*x*(3-2*x);},lerp=(a,b,k)=>a+(b-a)*k,back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2;};
const blinkAt=(t,...a)=>a.some(b=>t>=b&&t<b+.12)?1:0;
const DAWN=[1,.9,.84],WARM=[1,.95,.88],NIGHT=[.86,.88,1],GREY=[.93,.94,.97];
// postacie (wygląd umowny, stały przez cały film)
const HERO={skin:'#f8d9b8',hair:['mess','#7a4a2a'],top:'#f2b63d',pants:'#5d78b0',shoes:'#6b3f28',pack:'#3a6a9a',collar:1};
const HERO2={...HERO,top:'#3a74c9',pack:0}; // starszy widz w lipcu 1980 (żółta kurtka w pasie)
const JOHN={skin:'#e8b48c',hair:['short','#2e2430'],top:'#c8302f',stripe:'#8a1f22',pants:'#3a5a8a',shoes:'#3f2f28',browC:'#2e2430'};
const RUS={skin:'#f1cdb0',hair:['short','#7a6a5a'],top:'#7a7e86',suit:'#5a5e66',pants:'#4a4e5a',shoes:'#22202c',browC:'#5a4a3a'};
const KOL={skin:'#e9b48d',hair:['cap','#24305a'],top:'#24305a',pants:'#24305a',shoes:'#22202c',beard:'#d6d6de',browC:'#b8b8c0'};
const URZ={skin:'#e8b48c',hair:['bald','#8a7a6a'],top:'#d9c9a0',suit:'#7a4a22',pants:'#b8a47a',shoes:'#4a3020',glasses:1};
const URZ2={...URZ,hair:['short','#9a9aa0'],top:'#a8a090',suit:'#3a4a7a',glasses:0};
const URZ3={...URZ,hair:['short','#4a3a30'],top:'#8a9aa8',suit:'#7a2a2a',glasses:0};
const SEDZIA={skin:'#f1cdb0',hair:['short','#d9d6de'],top:'#1a1a22',pants:'#1a1a22',shoes:'#111',glasses:1};
const KIER={skin:'#c98d62',hair:['cap','#3f6f4a'],top:'#6a8a5a',pants:'#4a4030',shoes:'#3a2a20'};
const SASIAD={skin:'#f1cdb0',hair:['short','#a8472e'],top:'#3f8f86',pants:'#5a4a3a',shoes:'#3f2f28'};
const POCZT={skin:'#c98d62',hair:['bun','#3a2430'],top:'#3a5a8a',pants:'#c98d62',shoes:'#22202c',skirt:1,lash:1,glasses:1};
const DZ=[{...C.kid,top:'#4f9a3c'},{...C.kid2,top:'#3a74c9'},{...C.kid,hair:['curly','#5a3424'],top:'#e8892f',lash:0}];
const REP={...C.dad,top:'#b8a47a'};
// rekwizyty
const scierka=(g,x=560,y=600)=>g.at(x,y,.2,1,1,()=>{g.P('M-40 -20 Q0 -36 40 -20 L52 160 Q20 172 -6 160 L-30 40Z','#f4f1e6',10);g.S('M-30 20 H40 M-24 60 H44 M-18 100 H46',7,'#3a74c9');});
const notes=(g,x,y,r=0)=>g.at(x,y,r,1,1,()=>{g.R(-70,-95,140,190,10,'#f6f0dc',11);g.S('M-46 -50 h92 M-46 -10 h92 M-46 30 h70',7,'#8a8e98');g.S('M-70 -95 h140',14,'#c8302f');});
const koperta=(g,x,y,r=0,s=1)=>g.at(x,y,r,s,s,()=>{g.R(-150,-95,300,190,12,'#f6efdc',11);g.S('M-150 -95 L0 20 L150 -95',8);g.S('M-60 40 h120 M-60 66 h90',7,'#2f4f8a');});
const wodka=(g,x,y,r=0)=>g.at(x,y,r,1,1,()=>{g.P('M-34 0 V-190 Q-34 -230 -14 -250 V-300 H14 V-250 Q34 -230 34 -190 V0Z','#e8f2f4',10);g.R(-30,-160,60,70,4,'#c8302f',6);g.R(-16,-316,32,22,4,'#c8302f',7);});
const kartka=(g,x,y,r=0,s=1)=>g.at(x,y,r,s,s,()=>{g.R(-170,-120,340,240,8,'#f6f3e8',10);g.S('M-120 40 Q0 80 120 40',14,'#3a74c9');g.S('M-130 -10 H130 M-90 -10 V40 M0 -10 V55 M90 -10 V40',10,'#2a3550');});
const kurtka=g=>{g.P('M285 960 Q425 1010 565 960 L580 1030 Q425 1080 270 1030Z','#f2b63d',10);g.P('M400 1010 L360 1150 L420 1140 L440 1020Z','#f2b63d',9);};
const pose=(o={})=>({L:[215,930],R:[635,930],...o,face:{look:[0,0],mouth:'flat',...(o.face||{})}});
const star=(x,y,r,col='#d5322f')=>{O.beginPath();for(let i=0;i<10;i++){const a=i*.628-1.57,q=i%2?r*.42:r;O[i?'lineTo':'moveTo'](x+Math.cos(a)*q,y+Math.sin(a)*q);}O.closePath();O.fillStyle=col;O.strokeStyle=K;O.lineWidth=10;O.stroke();O.fill();};
// przerywany zarys mostu na ekranie (od brzegu do brzegu)
const dashedBridge=(t,q,a=1,P=[[.08,.50],[.92,.50]],col='#fff')=>{const[x0,y0]=plateScreen(...P[0]),[x1,y1]=plateScreen(...P[1]);O.save();O.globalAlpha=a;O.lineCap='round';O.setLineDash([46,34]);for(const[c,w]of[[K,30],[col,16]]){O.strokeStyle=c;O.lineWidth=w;O.beginPath();const n=40*q;for(let i=0;i<=n;i++){const k=i/40,x=lerp(x0,x1,k),y=lerp(y0,y1,k)-Math.sin(k*Math.PI)*70;O[i?'lineTo':'moveTo'](x,y);}O.stroke();}O.setLineDash([]);O.restore();return[lerp(x0,x1,q),lerp(y0,y1,q)-Math.sin(q*Math.PI)*70];};
const flagaRys=(x,y,s,k=1)=>{O.save();O.translate(x,y);O.scale(s*k,s*k);for(let i=0;i<7;i++){O.fillStyle=i%2?'#fff':'#b22234';O.fillRect(-120,-75+i*150/7,240,150/7+.5);}O.fillStyle='#3c3b6e';O.fillRect(-120,-75,100,80);O.fillStyle='#fff';for(let i=0;i<12;i++){O.beginPath();O.arc(-105+(i%4)*24,-60+Math.floor(i/4)*24,5,0,7);O.fill();}O.strokeStyle=K;O.lineWidth=10;O.strokeRect(-120,-75,240,150);O.restore();};
const banknoty=(t,x0,y0)=>{for(let i=0;i<18;i++){const q=(t*1.1+i/18)%1,a=-1.57+(rnd(i)-.5)*2.2,r=q*700;const x=x0+Math.cos(a)*r,y=y0+Math.sin(a)*r+q*q*500;O.save();O.globalAlpha=1-q*.6;O.translate(x,y);O.rotate(i+t*4);const s=.9;O.scale(s,s);O.fillStyle='#7fce86';O.strokeStyle=K;O.lineWidth=9;O.beginPath();O.roundRect(-80,-40,160,80,8);O.fill();O.stroke();O.fillStyle='#2c6b3b';O.font='700 46px Pop';O.textAlign='center';O.textBaseline='middle';O.fillText('$',0,2);O.restore();}};
const flesz=(t,ts)=>{for(const a of ts){const k=t-a;if(k>=0&&k<.15){O.fillStyle=`rgba(255,255,255,${.75*(1-k/.15)})`;O.fillRect(0,0,W,H);}}};
const snieg=(t,a=1)=>{O.fillStyle='#fff';for(let i=0;i<70;i++){const x=(rnd(i)*W+Math.sin(t*1.3+i)*30)%W,y=(rnd(i,2)*H+t*(160+90*rnd(i,3)))%H;O.globalAlpha=a*(.5+.5*rnd(i,4));O.beginPath();O.arc(x,y,5+6*rnd(i,5),0,7);O.fill();}O.globalAlpha=1;};
const liscie=(t,a=1)=>{for(let i=0;i<26;i++){const x=(rnd(i)*W+Math.sin(t*2+i)*60)%W,y=(rnd(i,2)*H+t*(220+90*rnd(i,3)))%H;O.save();O.globalAlpha=a;O.translate(x,y);O.rotate(i+t*3);O.fillStyle=i%2?'#e8a02a':'#c8562f';O.strokeStyle=K;O.lineWidth=5;O.beginPath();O.ellipse(0,0,22,9,0,0,7);O.fill();O.stroke();O.restore();}};
const deszcz=(t,a)=>{O.save();O.globalAlpha=a;O.strokeStyle='#cfe4ff';O.lineWidth=5;for(let i=0;i<40;i++){const x=(rnd(i)*W+t*120)%W,y=(rnd(i,2)*H+t*1500)%H;O.beginPath();O.moveTo(x,y);O.lineTo(x-14,y+50);O.stroke();}O.restore();};
export const MUZYKA=(at,END)=>[['a_odcieci',0],['b_wagony',at(4)],['c_barman',at(6)],['d_sowieci',at(10)],['e_czekanie',at(15)],['f_most',at(19)]];
export const LAJK=at=>at(10,1);
export const LAJK_GDZIE=[200,330];
export function build(at,END){
const S=[];const shot=(t0,plate,o)=>S.push({t0,plate,...o});
const L=(l,w=0)=>at(l,w);
// ---- 0. globus: Wirginia Zachodnia ----
const CEL=[-82.126,37.552];
shot(0,'gabinet',{id:'globus',cam:(t,u)=>({z:-.35*u,zoom:1.02}),actors:[{u:.5,v:.70,H:.56,custom:(g,t)=>globus(g,{...obrot(t,CEL,.75),cel:CEL,pin:(t-.7)/.25,kraj:'United States of America'})}],sfx:[[0,'whoosh_air',-2],[.85,'pop_b',0]]});
// ---- 1. most leży w rzece ----
const stop=L(0,7)-L(0,4);
shot(L(0,4),'brzeg_dawn',{id:'most_w_rzece',tint:DAWN,cam:(t,u)=>({z:-.6*sm(u),zoom:1.05,v:.55}),
  actors:[{who:HERO,u:t=>lerp(.18,.32,sm(t/stop)),v:.92,H:.44,pose:t=>pose({walk:t<stop?1:0,wf:1.7,L:[215,930],R:[640,700,-.2,1],tilt:t<stop?-.04:.05,dy:t>stop&&t<stop+.15?-18:0,face:{look:t<stop?[.2,-.1]:[0,-.6],mouth:t<stop?'o':'o',lid:t<stop*.6?.45:0,wide:t>stop?1.3:1,brow:t>stop?-.5:.2,blink:blinkAt(t,.2)}})}],
  sfx:[[0,'kroki',-4,stop],[0,'las',-8,3],[stop,'plum',-2],[stop+.05,'pop_soft',-4]]});
// ---- 2. Vulcan z góry ----
shot(L(1),'osada',{id:'vulcan_z_gory',szyld:['VULCAN','Wirginia Zachodnia, USA, lata 70.',.05],cam:(t,u)=>({z:.9*sm(u),y:.6*sm(u),zoom:1.12-.08*u}),
  sfx:[[0,'whoosh_air',-4],[0,'las',-8,2],[.05,'bell_pop',-6]]});
const lg=L(1,9)-L(1,4);
shot(L(1,4),'uliczka',{id:'walizka',tint:GREY,cam:(t,u)=>({z:-.3*sm(u),zoom:1.25,u:.56,v:.58}),
  actors:[{who:SASIAD,u:.34,v:.88,H:.46,flip:0,pose:t=>pose({R:t<lg+.3?[650,930]:[650,930],over:g=>{if(t<lg+.3)PROP.suitcase(g,665,1010,'#8c5a3c',1.2);},face:{look:t<.6?[0,0]:t<1.0?[-.95,0]:t<1.4?[.95,0]:[.2,.3],mouth:t>lg?'sad':'flat',brow:t>lg?-.6:0}})}],
  over:(t)=>{const q=cl((t-lg)/.45);if(q<=0)return;const[x,y]=plateScreen(.70,.62);O.lineCap='round';for(const[c,w]of[[K,40],['#e2322f',22]]){O.strokeStyle=c;O.lineWidth=w;O.beginPath();O.arc(x,y,230,-1.57,-1.57+q*Math.PI*2);O.stroke();if(q>.6){O.beginPath();O.moveTo(x-160,y+160);O.lineTo(lerp(x-160,x+160,cl((q-.6)/.4)),lerp(y+160,y-160,cl((q-.6)/.4)));O.stroke();}}},
  sfx:[[0,'whoosh_quick',-4],[.6,'pop_soft',-6],[1.0,'pop_soft',-6],[lg,'olowek',0,.45],[lg+.45,'pop_c',-2]]});
// ---- 3. jedna droga przy torach, należy do kolei ----
const kd=L(2,10)-L(2);
shot(L(2),'droga',{id:'droga_kolei',cam:(t,u)=>({z:-1.2*sm(u),zoom:1.06,v:.55}),
  actors:[{who:KOL,u:.62,v:.80,H:.30,draw:t=>(t-kd)/.5,from:kd-.05,pose:t=>pose({R:t>kd+.5?[640,420,-.2,1]:[635,930],face:{mouth:'flat',brow:.6,look:[-.5,0],blink:blinkAt(t,kd+.9)}})}],
  sfx:[[0,'wiatr',-8,4],[.3,'silnik',-12,3],[kd,'olowek',0,.55],[kd+.55,'pop_b',-4]]});
// ---- 4. kogo przyłapie: gwizdek, sąd ----
const gw=L(3,4)-L(3);
shot(L(3),'droga',{id:'gwizdek',cam:(t,u)=>({zoom:1.7,u:.56,v:.62,shake:t>gw&&t<gw+.25?.8:0}),
  actors:[{who:KOL,u:.66,v:.86,H:.48,d:6.5,pose:t=>pose({handsTop:1,L:[330,560,0,0],R:t>gw?[640,420,-.2,1]:[635,930],top:g=>{g.S('M330 560 L380 520',8);g.R(300,520,60,40,10,'#c9ced2',8);},face:{mouth:t>gw?'o':'flat',brow:t>gw?.8:.4,look:[-.6,0],wide:t>gw?1.2:1}})}],
  sfx:[[gw,'gwizdek',0],[gw,'pisk',-10]]});
shot(L(3,5),'sad',{id:'sad',tint:WARM,cam:(t,u)=>({z:-.3*sm(u),zoom:1.05}),
  actors:[{who:SEDZIA,u:.5,v:.60,H:.36,d:7.85,bias:1,z:-5,pose:t=>pose({R:t>.6?[640,300+(t>1.0?160:0),-.4,0]:[635,930],handsTop:1,top:g=>{if(t>.6)g.at(650,300+(t>1.0?160:0),-.6,1,1,()=>{g.L('M0 0 L-90 -90','#6a3e22',22);g.R(-160,-160,110,70,16,'#7a4a2a',10);});},face:{mouth:'flat',brow:.8,look:[.2,.9],lid:.3}})},
    {who:KIER,u:.30,v:.97,H:.40,z:5,pose:t=>pose({handsTop:1,L:[360,800],R:[490,800],mid:g=>{g.E(425,780,95,40,'#3f6f4a',10);},tilt:.05,face:{mouth:'wob',look:[.3,-.8],brow:-.6,sweat:1}})}],
  sfx:[[0,'whoosh_quick',-4],[1.0,'stuk',4]]});
// ---- 5. czołgacie się pod wagonami ----
const glowa=(g,who,t,x,y,k,face)=>{const c=g.ctx;c.save();c.translate(x,y);c.scale(k,k);c.translate(-425,-590);c.beginPath();c.rect(60,-40,730,640);c.clip();person(g,{...who,pack:0},{t,shadow:0,armsBack:1,L:[425,900],R:[425,900],face});c.restore();};
// na czworakach, twarzą do widza, w lewo
const czolg=(g,who,t,ph,face,mv=1)=>{const X=g.ctx;X.save();X.translate(425,1500);X.scale(.88,.88);X.translate(-480,-1500);const a=Math.sin(t*10+ph)*mv,b=-a,bob=Math.abs(Math.cos(t*10+ph))*14*mv;
  const noga=q=>{g.L(`M860 ${1250+bob} Q${800+q*40} 1370 ${830+q*70} 1450 L${1030+q*60} 1462`,who.pants,84);g.P(`M${1020+q*60} 1420 h70 q34 8 30 76 h-104 q-14 -40 4 -76Z`,who.shoes,11);};
  const reka=q=>{g.L(`M430 ${1230+bob} Q${400+q*30} 1350 ${380+q*80} 1452`,who.top,72);g.E(372+q*80,1468,44,30,who.skin,11);};
  noga(b);reka(b);
  g.P(`M380 ${1110+bob} Q640 ${1040+bob} 880 ${1110+bob} Q960 ${1190+bob} 900 ${1310+bob} Q640 ${1370+bob} 400 ${1310+bob} Q330 ${1210+bob} 380 ${1110+bob}Z`,who.top,13);
  if(who.pack)g.P(`M520 ${1075+bob} Q540 ${960+bob} 680 ${965+bob} Q820 ${970+bob} 820 ${1085+bob} Q670 ${1120+bob} 520 ${1075+bob}Z`,who.pack,12);
  noga(a);reka(a);glowa(g,who,t,330,1290+bob,.92,face);X.restore();};
const pelz=(who,u0,ph)=>({u:t=>.5+(u0-t*.022-.5)*2.45,v:.593,H:.404,d:8.0,bias:1,z:-3,custom:(g,t)=>czolg(g,who,t,ph,{look:[-.8,.1],mouth:'flat',brow:-.4,blink:blinkAt(t,.7+ph*.2)})});
shot(L(4),'wagony_blisko',{id:'pod_wagonami',tint:DAWN,cam:(t,u)=>({zoom:1+.05*u,u:.5,v:.5}),
  actors:[pelz(DZ[0],.405,0),pelz(DZ[1],.545,1.7),{who:HERO,u:.806,v:1.083,H:.66,z:5,pose:t=>pose({handsTop:1,L:[300,760],R:[560,760],dy:t>1.4?8:0,face:{look:[-.9,.0],mouth:t>1.4?'wob':'flat',brow:-.5,sweat:t>1.4?1:0,blink:blinkAt(t,.8)}})}],
  sfx:[[0,'wiatr',-6,3],[0,'trawa',-4],[.6,'trawa',-4],[1.2,'trawa',-4]]});
const zr=L(5,3)-L(5);
shot(L(5),'wagony_blisko',{id:'kolo',tint:DAWN,grade:(t,u)=>[1-.05*u,1-.05*u,1,1],cam:(t,u)=>({zoom:1.14+.1*u,u:.40,v:.497,shake:t>zr&&t<zr+.35?.4:0}),
  actors:[{who:HERO,u:t=>t<zr+.5?.50-Math.min(t,zr)*.03:lerp(.50-zr*.03,-.13,sm((t-zr-.5)/.75)),v:.593,H:.453,d:8.0,bias:1,z:-2,custom:(g,t)=>czolg(g,HERO,t,0,{look:t<zr?[-.6,-.1]:t<zr+.5?[.2,-1]:[-.9,0],mouth:t<zr?'flat':'o',wide:t>zr?1.35:1,brow:t>zr?-.8:-.2,sweat:t>zr?1:0},t<zr?1:t<zr+.5?0:1.6)}],
  sfx:[[zr,'skrzyp',2],[zr,'puls',-4],[zr+.5,'whoosh_quick',-4]]});
// ---- 6. John, barman i burmistrz ----
const bu=L(6,9)-L(6);
shot(L(6),'bar',{id:'john_barman',tint:WARM,cam:(t,u)=>({z:-.3*sm(u),zoom:1.1,v:.5}),
  actors:[{who:JOHN,u:.5,v:.80,H:.56,d:3.0,bias:1,z:-5,pose:t=>pose({R:t<bu-.3?[600+Math.sin(t*9)*70,980,-1,1]:[635,900],L:t<bu-.3?[215,930]:[215,930],top:g=>{scierka(g,560,610);if(t>bu-.05){const k=cl((t-bu+.05)/.45);g.ctx.save();g.ctx.globalAlpha=1;g.at(425,800,-.55,1,1,()=>{g.R(-330,-50,660*k,100,10,'#f2e8c8',10);if(k>=1){const c=g.ctx;c.fillStyle='#c8302f';c.font='700 64px Pop';c.textAlign='center';c.textBaseline='middle';c.fillText('BURMISTRZ',0,4);}});g.ctx.restore();}},lean:t>bu-.3?-.02:.03,face:{mouth:t>bu-.3?'grin':'smile',look:t>bu-.3?[0,0]:[.3,.9],brow:t>bu-.3?.4:0,blink:blinkAt(t,.9,2.3)}})}],
  sfx:[[0,'whoosh_quick',-4],[0,'brzdek',-12],[bu-.05,'olowek',2,.45],[bu+.5,'bell_pop',-4]]});
// ---- 7. błaga urzędników: nie ma pieniędzy ----
const nm=L(7,8)-L(7);
const szuflada=(g,t,a,pelna)=>{const o=cl((t-a)/.25)*120;g.R(250+o*.0,1010,340,120+o*0,10,'#6a4a2a',10);g.R(260,1000-o*.2,320,90,8,'#8a5a32',9);g.E(420,1050-o*.2,18,12,'#d8a648',6);};
shot(L(7),'urzad',{id:'urzednik',cam:(t,u)=>({z:-.35*sm(u),zoom:1.08}),
  actors:[{who:URZ,u:.5,v:.71,H:.42,d:4.2,bias:1,z:-5,pose:t=>pose({R:t>nm?[700,520,-.3,1]:[600,880],L:t>nm?[150,520,.3,1]:[215,880],face:{mouth:t>nm?'sad':'flat',brow:t>nm?.7:.2,look:[0,.4],lid:.3}})},
    {who:JOHN,u:.22,v:.97,H:.52,z:5,pose:t=>pose({handsTop:1,L:[250,640],R:[620,640],mid:g=>kartka(g,435,640,.05,1.25),face:{look:[.6,-.4],mouth:t>nm?'sad':'smile',brow:t>nm?-.6:.3}})}],
  sfx:[[0,'kartka',0],[nm,'brzdek',-6],[nm,'pac',-6]]});
shot(L(7,8),'urzad',{id:'gumka_most',cam:(t,u)=>({zoom:1.3,u:.5,v:.66}),
  actors:[{u:.5,v:.86,H:.42,d:2.0,bias:1,z:9,erase:t=>(t-.25)/.9,custom:(g,t)=>{kartka(g,425,700,.05,2.3);}}],eraserS:.9,
  sfx:[[.25,'gumka',2,.9]]});
// ---- 8. list do ZSRR ----
shot(L(8),'przyczepa',{id:'przyczepa',tint:NIGHT,lineC:'#f2f4ff',cam:(t,u)=>({z:-1.6*sm(u),zoom:1.05,v:.55}),sfx:[[0,'wiatr',-6,2],[0,'bzyk',-14,2]]});
const zs=L(8,10)-L(8,5);
shot(L(8,5),'wnetrze',{id:'list',tint:WARM,cam:(t,u)=>({z:-.2*sm(u),zoom:1.08,v:.55}),
  actors:[{who:JOHN,u:.5,v:.80,H:.58,d:3.0,bias:1,z:-5,pose:t=>pose({handsTop:1,L:[330,980],R:[560+Math.sin(t*14)*(t<zs?24:0),990,-.6,1],tilt:.08,face:{look:[.1,.95],mouth:t<zs?'wob':'grin',brow:.3,lid:.3}})},
    {u:.5,v:.66,H:.30,d:2.4,bias:1,z:9,from:zs-.05,draw:t=>(t-zs+.05)/.4,custom:(g,t)=>{koperta(g,425,1250,-.05,2.2);}}],
  over:(t)=>{if(t<zs+.35)return;const k=back((t-zs-.35)/.25);txt('AMBASADA ZSRR',W/2,980,80,{fill:'#c8302f',stroke:'#fff7e2',lw:.22,rot:-.05,scale:k});},
  sfx:[[0,'olowek',-6,zs],[zs,'olowek',2,.4],[zs+.35,'pop_b',-2]]});
// ---- 9. zawstydzić urzędników: poczta ----
shot(L(9),'poczta',{id:'poczta',cam:(t,u)=>({z:-.25*sm(u),zoom:1.06}),
  actors:[{who:POCZT,u:.62,v:.70,H:.40,d:3.6,bias:1,z:-5,pose:t=>pose({handsTop:1,L:[330,900],R:[520,900],face:{look:t<.9?[-.3,.9]:[-.6,-.2],mouth:t<.9?'flat':'o',brow:t<.9?0:.8,wide:t>.9?1.3:1}})},
    {who:JOHN,u:.32,v:.95,H:.56,z:4,pose:t=>pose({R:[630,880],L:[215,930],face:{look:[.8,0],mouth:'grin',lid:t>.4&&t<.7?.9:0,brow:.5}})},
    {who:HERO,u:.78,v:1.0,H:.40,z:6,pose:t=>pose({dy:-20-Math.abs(Math.sin(t*5))*16,R:[640,620,-.2,1],face:{look:[-.4,-.6],mouth:'o'}})}],
  sfx:[[0,'whoosh_quick',-4],[.4,'pop_soft',-4],[.9,'oko',-2]]});
// ---- 10. radziecki dziennikarz naprawdę przyjeżdża ----
const nap=L(10,4)-L(10);
shot(L(10),'uliczka',{id:'dziennikarz',tint:GREY,cam:(t,u)=>({z:-.5*sm(u),zoom:1.06,v:.55}),
  actors:[{who:RUS,u:.56,v:.82,H:.40,draw:t=>(t-nap+.3)/.5,from:nap-.35,pose:t=>pose({handsTop:1,L:[300,800],R:[560,780,-.3,1],mid:g=>notes(g,430,790,-.1),face:{look:[-.4,.5],mouth:'flat',brow:.3,lid:.25,blink:blinkAt(t,2)}})},
    {who:JOHN,u:.27,v:.93,H:.48,z:3,pose:t=>pose({over:g=>scierka(g,560,lerp(610,1100,sm((t-nap-.6)/.5))),face:{look:[.9,0],mouth:t>nap+.4?'o':'flat',wide:t>nap+.4?1.3:1,brow:t>nap+.4?-.5:0}})},
    {who:HERO,u:.80,v:.96,H:.40,z:4,pose:t=>pose({handsTop:1,L:[230,760],R:[620,760],face:{look:[-.9,0],mouth:'o',brow:-.3}})}],
  sfx:[[0,'wiatr',-6,3],[nap-.35,'olowek',0,.5],[nap+.2,'puls',-2],[nap+.6,'whoosh_quick',-6]]});
// ---- 11. zbudujemy my ----
shot(L(11),'brzeg',{id:'oglada_brzeg',tint:GREY,grade:()=>[.92,.93,.98,.8],cam:(t,u)=>({z:-.3*sm(u),x:.15*u,zoom:1.6,u:.5,v:.66}),
  actors:[{who:RUS,u:t=>lerp(.30,.62,t/2.4),v:.90,H:.50,d:2.6,bias:1,pose:t=>pose({walk:1,wf:1.2,handsTop:1,L:[300,800],R:[560+Math.sin(t*10)*14,780,-.3,1],mid:g=>notes(g,430,790,-.1),face:{look:[.6,.8],mouth:'flat',brow:.4,lid:.3}})}],
  sfx:[[0,'kroki',-4,2.4],[0,'wiatr',-8,3],[.5,'olowek',-10,1.4]]});
const my=L(11,9)-L(11,5);
shot(L(11,5),'brzeg',{id:'zbudujemy_my',tint:GREY,grade:()=>[.92,.93,.98,.8],cam:(t,u)=>({z:-.5*sm(u),zoom:1.05,v:.56}),
  actors:[{who:RUS,u:.50,v:.88,H:.46,pose:t=>pose({walk:0,wf:1.4,handsTop:1,L:t<my?[300,800]:[160,560,.2,1],R:[560,780,-.3,1],mid:g=>notes(g,430,790,-.1),face:{look:t<my?[.2,.6]:[-.8,-.3],mouth:t>my?'talk':'flat',brow:.4,lid:.25}})},
    {who:HERO,u:.86,v:.97,H:.42,z:4,pose:t=>pose({face:{look:t<my+.6?[-.9,-.3]:[-.9,.2],mouth:t>my+.5?'o':'flat',wide:t>my+.5?1.25:1}})}],
  over:(t)=>{const q=cl((t-my+.25)/.9);if(q<=0)return;const p=dashedBridge(t,q,1,[[.10,.36],[.90,.36]],'#ffb3b3');if(q<1)pencil(p[0],p[1],1.0,Math.sin(t*40));else{const[x,y]=plateScreen(.5,.36);star(x,y-150,70*back((t-my+.25-.9)/.25));}},
  sfx:[[0,'wiatr',-8,4],[my-.25,'olowek',2,.9],[my+.65,'pop_b',0],[my+.65,'dudnienie',-6,1]]});
// ---- 12. John jęczy ----
shot(L(12),'bar',{id:'jek',tint:WARM,cam:(t,u)=>({z:-.25*sm(u),zoom:1.1,v:.5}),
  actors:[{who:JOHN,u:.5,v:t=>lerp(.80,.98,sm((t-.6)/2.2)),H:.56,d:3.0,bias:1,z:-5,pose:t=>pose({handsTop:1,L:[385,720,0,1],R:[465,720,0,1],top:g=>{g.at(425,120,0,1,1,()=>{g.P('M-220 0 Q-200 -120 0 -130 Q200 -120 220 0 L200 160 Q0 190 -200 160Z','#f4f1e6',12);g.S('M-180 60 H180 M-170 110 H170',8,'#3a74c9');});},face:{look:[0,-.4],mouth:'wob',brow:-.8,lid:.5}})}],
  sfx:[[0,'whoosh_quick',-6],[.3,'zjazd',-6]]});
// ---- 13. tego samego dnia pieniądze się znajdują ----
const zn=L(13,7)-L(13);
shot(L(13),'konferencja',{id:'pieniadze',cam:(t,u)=>({z:-.3*sm(u),zoom:1.06,shake:t>zn&&t<zn+.3?.6:0}),
  actors:[{who:URZ,u:.5,v:.79,H:.44,d:4.3,bias:1,z:-5,pose:t=>pose({R:t>zn-.2?[640,940,-.5,1]:[635,930],face:{mouth:t>zn?'grin':'flat',look:[0,0],brow:.4,blink:blinkAt(t,.7)}})}],
  over:(t,u,s)=>{flesz(t,[.15,.7,zn+.05,zn+.5]);if(t>zn){const e=s.actors[0]._scr(660,960);banknoty(t-zn,e[0],e[1]);}},
  sfx:[[.15,'camera_shutter',-4],[.7,'camera_shutter',-6],[zn,'money',2],[zn,'bum',-4],[zn+.5,'camera_shutter',-6]]});
shot(L(13,8),'konferencja',{id:'plansza',cam:(t,u)=>({zoom:1.75+.12*u,u:.78,v:.455}),
  over:(t)=>{const[x,y]=plateScreen(.68,.47);const e=cl((t-.1)/.55);if(e<1)star(x,y-40,80);
    if(e<1){O.save();O.globalAlpha=e;O.fillStyle='#eef1f4';O.beginPath();O.arc(x,y-40,110,0,7);O.fill();O.restore();eraser(x+lerp(-60,60,(e*3)%1),y-20,.8,Math.sin(t*36),t);}
    else{const k=cl((t-.75)/.5);flagaRys(x,y-40,.8,back(k));if(k<1)pencil(x+150,y+20,.9,Math.sin(t*40));}},
  sfx:[[.1,'gumka',2,.55],[.75,'olowek',2,.5],[1.25,'pop_c',-2]]});
// ---- 14. planowali od dawna ----
shot(L(14),'konferencja',{id:'od_dawna',cam:(t,u)=>({zoom:1.25,u:.5,v:.52}),
  actors:[[URZ2,.30],[URZ,.5],[URZ3,.70]].map(([w,uu],i)=>({who:w,u:uu,v:.79,H:.44,d:4.3,bias:1,z:-5+i,pose:t=>pose({handsTop:i===1,L:i===1?[300,990]:[215,930],R:i===1?[560,990]:[635,930],mid:i===1?g=>{g.R(250,940,350,120,12,'#c9a24a',10);const c=g.ctx;c.fillStyle='#5a3a1a';c.font='700 60px Pop';c.textAlign='center';c.textBaseline='middle';c.fillText('MOST',425,1002);}:null,dy:Math.sin(t*6)>.6?14:0,face:{mouth:'flat',look:[0,.1],lid:.35,brow:.3}})})),
  sfx:[[0,'whoosh_quick',-6],[.4,'stuk',-2],[.8,'pop_soft',-6]]});
// ---- 15. obiecują w rok ----
shot(L(15),'brzeg',{id:'obietnica',cam:(t,u)=>({z:-.25*sm(u),zoom:1.05,v:.56}),
  actors:[{who:HERO,u:.28,v:.93,H:.40,d:2.9,bias:1,pose:t=>pose({dy:120,L:[260,1000],R:[600,1000],face:{look:[.6,-.5],mouth:'smile',blink:blinkAt(t,.6)}})}],
  over:(t)=>{const q=cl(t/.8);const p=dashedBridge(t,q,1,[[.20,.47],[.85,.47]]);if(q<1)pencil(p[0],p[1],1.0,Math.sin(t*40));},
  sfx:[[0,'olowek',0,.8],[.85,'pop_soft',-4]]});
// ---- 16. mija rok, mija drugi ----
const pory=t=>{const k=(t*1.4)%4;return k<1?0:k<2?1:k<3?2:3;};
shot(L(16),'brzeg',{id:'czekanie',grade:(t)=>{const p=pory(t);return p===0?[1.02,1.04,1.12,.45]:p===1?[1,1.04,.92,1.1]:p===2?[1.1,.95,.8,1.0]:[1.04,1.06,1.14,.4];},
  cam:(t,u)=>({zoom:1.05,v:.56}),
  actors:[{who:HERO,u:.30,v:.93,H:t=>.40+.04*sm(t/3),d:2.9,bias:1,pose:t=>pose({dy:120,L:[300,1000],R:[560,1000],face:{look:[.6,-.5],mouth:t>1.6?'sad':'flat',brow:t>1.6?-.5:0,lid:t>2?.3:0}})}],
  over:(t)=>{const p=pory(t);if(p===0||p===3)snieg(t);else if(p===2)liscie(t);dashedBridge(t,1,cl(1-t/3.2),[[.20,.47],[.85,.47]]);},
  sfx:[[0,'clock_tick',-4,3],[0,'wiatr',-6,3]]});
// ---- 17. leją beton (ołówek rysuje budowę) ----
shot(L(17),'brzeg',{id:'beton',revealPlate:'brzeg_budowa',reveal:t=>cl((t-.1)/1.5),cam:(t,u)=>({z:-.3*sm(u),zoom:1.05,v:.56}),pencilS:1.6,
  actors:[{who:HERO,u:.30,v:t=>t<1.3?.93:.91,H:.44,d:2.9,bias:1,pose:t=>t<1.3?pose({dy:120,L:[300,1000],R:[560,1000],face:{look:[.6,-.5],mouth:'sad',brow:-.5}}):pose({dy:-Math.abs(Math.sin((t-1.3)*9))*40,L:[200,480,.3,1],R:[650,480,-.3,1],face:{look:[.6,-.3],mouth:'grin',wide:1.25,brow:.5}})}],
  sfx:[[.1,'olowek',3,1.5],[1.3,'pop_b',0],[1.4,'zgrzyt',-10]]});
// ---- 18. John płacze na poboczu ----
const pl=L(18,9)-L(18);
shot(L(18),'szosa',{id:'placz',cam:(t,u)=>({z:-.35*sm(u),zoom:1.1,v:.58}),
  actors:[{who:JOHN,u:.38,v:.80,H:.40,pose:t=>t<pl-.4?pose({face:{look:[.8,.6],mouth:'flat',brow:-.2,lid:.2}}):pose({handsTop:1,L:[330,380],R:[520,380],top:g=>g.at(425,380,0,1,1,()=>{g.P('M-150 -50 Q0 -80 150 -50 L140 60 Q0 80 -140 60Z','#f4f1e6',10);g.S('M-120 0 H120',7,'#3a74c9');}),tilt:.08,dy:Math.sin(t*12)*5,face:{mouth:'wob',brow:-.9}})}],
  over:(t,u,s)=>{if(t<pl)return;const e=s.actors[0]._scr(425,470);for(let i=0;i<3;i++){const q=((t-pl)*1.6+i/3)%1;O.globalAlpha=1-q;O.fillStyle='#8fd0ff';O.strokeStyle=K;O.lineWidth=5;for(const sx of[-1,1]){O.beginPath();O.ellipse(e[0]+sx*80,e[1]+q*160,9,14,0,0,7);O.fill();O.stroke();}}O.globalAlpha=1;},
  sfx:[[0,'silnik',-8,.8],[.9,'klakson',-20],[pl,'pop_soft',-6]]});
// ---- 19. 4 lipca: przebiegasz nowym mostem ----
const bieg=L(19,5)-L(19);
shot(L(19),'most',{id:'bieg',cam:(t,u)=>({z:-1.5*sm(u),zoom:1.04,v:.55}),
  actors:[{who:HERO2,u:.5,v:t=>t<bieg?.95:lerp(.95,.70,sm((t-bieg)/1.8)),H:t=>t<bieg?.50:lerp(.50,.16,sm((t-bieg)/1.8)),pose:t=>t<bieg?pose({dy:t>.5&&t<.7?-30:0,face:{look:[0,.7],mouth:'smile',brow:.3}}):pose({mid:kurtka,walk:1,wf:2.6,L:[180,620,.3,1],R:[680,620,-.3,1],face:{mouth:'grin'}})}],
  over:(t)=>{for(let i=0;i<22;i++){const q=(t*.6+i/22)%1,x=rnd(i)*W,y=q*H*.8;O.save();O.translate(x,y);O.rotate(i+t*5);O.fillStyle=['#e2322f','#fff','#3a74c9','#ffd23f'][i%4];O.fillRect(-12,-6,24,12);O.restore();}},
  sfx:[[.55,'stuk',2],[bieg,'kroki',0,2],[bieg,'smiech_tlum',-10,2],[0,'oklaski',-12,2]]});
// ---- 20. dziennikarz wraca, wódka ----
shot(L(20),'most',{id:'powrot',cam:(t,u)=>({z:-.4*sm(u),zoom:1.08,v:.56}),
  actors:[{who:RUS,u:t=>lerp(.50,.40,sm(t/1.2)),v:t=>lerp(.80,.90,sm(t/1.2)),H:t=>lerp(.34,.50,sm(t/1.2)),draw:t=>t/.45,pose:t=>pose({walk:t<1.2?1:0,wf:1.4,face:{look:[.6,0],mouth:'smile',brow:.3}})},
    {who:JOHN,u:.70,v:.93,H:.56,pose:t=>pose({R:t>1.1?[600,820,-.4,1]:[635,930],face:{look:[-.7,0],mouth:t>.6?'grin':'o',wide:t<.6?1.25:1,brow:.5}})}],
  sfx:[[0,'olowek',0,.45],[.4,'oklaski',-8,1.6],[.5,'kroki',-6,.7]]});
const wd=L(20,8)-L(20,6);
shot(L(20,6),'most',{id:'wodka',cam:(t,u)=>({z:-.3*sm(u),zoom:1.12,v:.58}),
  actors:[{who:RUS,u:.22,v:.92,H:.54,pose:t=>pose({R:t<wd?[600,820,-.4,1]:[635,930],L:[215,930],face:{look:[.7,0],mouth:'smile',brow:.3}})},
    {who:JOHN,u:.50,v:.93,H:.56,flip:0,pose:t=>pose({R:t<wd?[600,820,-.4,1]:[690,lerp(900,720,sm((t-wd)/.35)),-.4,1],L:t<wd?[215,820,.4,1]:[215,930],over:g=>{if(t>wd)wodka(g,720,lerp(910,730,sm((t-wd)/.35)),t>wd+.4?2.3:.3);},face:{look:[-.7,0],mouth:'grin',brow:.5,blink:blinkAt(t,.8)}})}],
  over:(t,u,s)=>{if(t<wd+.4)return;const e=s.actors[1]._scr(900,860);for(let i=0;i<12;i++){const q=((t-wd)*1.8+i/12)%1;O.fillStyle='#d8f0ff';O.strokeStyle=K;O.lineWidth=4;O.globalAlpha=1-q;O.beginPath();O.arc(e[0]+Math.sin(i)*14,e[1]+q*420,10,0,7);O.fill();O.stroke();}O.globalAlpha=1;},
  sfx:[[0,'whoosh_quick',-6],[wd,'pop_c',-2],[wd+.4,'plask',-6],[wd+.6,'smiech_tlum',-8,1.6]]});
// ---- 21. Nie wierzysz? ----
shot(L(21),'brzeg_nowy',{id:'nie_wierzysz',cam:(t,u)=>({zoom:1.05,v:.56}),
  actors:[{who:HERO2,u:.32,v:.93,H:.44,d:2.9,bias:1,pose:t=>pose({mid:kurtka,dy:110,L:[300,1000],R:[560,1000],face:{look:[0,0],mouth:'smile',brow:t>.2?.9:0}})},
    {who:JOHN,u:.48,v:.50,H:.10,d:10,bias:1,pose:t=>pose({R:[640,420,-.2,1]})},{who:RUS,u:.55,v:.50,H:.10,d:10,bias:1,pose:t=>pose({L:[200,420,.2,1]})}],
  sfx:[[.15,'pop_soft',-4]]});
// ---- 22. Wpisz… ----
const t22=L(22),fin=END-t22;
shot(t22,'brzeg_nowy',{id:'haslo',cam:(t,u)=>({zoom:1.05+.1*u,v:.56}),grade:(t)=>{const k=sm((t-.2)/.5);return[1-.25*k,1-.25*k,1-.2*k,1-.4*k];},
  actors:[{who:HERO2,u:.32,v:.93,H:.44,d:2.9,bias:1,pose:t=>pose({mid:kurtka,dy:110,L:[300,1000],R:[560,1000],face:{look:[0,0],mouth:'smile',brow:.4,blink:blinkAt(t,1.2)}})},
    {who:JOHN,u:.48,v:.50,H:.10,d:10,bias:1,pose:t=>pose({R:[640,420,-.2,1]})},{who:RUS,u:.55,v:.50,H:.10,d:10,bias:1,pose:t=>pose({L:[200,420,.2,1]})}],
  over:(t)=>flesz(t,[.05]),
  haslo:['Vulcan West Virginia Soviet bridge',L(22,1)-t22,1.6,480],sfx:[[.05,'camera_shutter',-2],[L(22,1)-t22,'click',-6],[L(22,1)-t22+1.6,'pop_soft',-4]]});
return S;}
