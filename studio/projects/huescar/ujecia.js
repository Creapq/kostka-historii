// Ujęcia filmu „huescar”: hiszpańskie miasteczko odkrywa, że od 1809 roku jest w stanie wojny z Danią (Huéscar, 1981).
import {C,PROP,rnd,person,K} from '/silnik/puppet.js';
import {O,W,H,txt,G,pencil,eraser,plateScreen} from '/silnik/engine.js';
import {globus,obrot} from '/silnik/seria.js';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),sm=x=>{x=cl(x);return x*x*(3-2*x);},lerp=(a,b,k)=>a+(b-a)*k,back=x=>{x=cl(x);const c=1.9;return 1+(c+1)*(x-1)**3+c*(x-1)**2;};
const blinkAt=(t,...a)=>a.some(b=>t>=b&&t<b+.12)?1:0;
const WARM=[1,.95,.88],DAWN=[1,.9,.84],FOG=[.93,.94,.97],OLD=[1,.88,.72];
// postacie (wygląd umowny, stały przez cały film)
const HERO={skin:'#f6d4b4',hair:['mess','#6a4428'],top:'#e8892f',stripe:'#f2b63d',pants:'#8a6a42',shoes:'#5a3a28',collar:1,browC:'#5a3a24'};
const TATA={skin:'#d9a27a',hair:['hat','#e2c46a'],top:'#4f7fb8',pants:'#4a4a3a',shoes:'#3a2a20',collar:1,browC:'#2a2020'};
const ARCH={skin:'#f1cdb0',hair:['short','#a8a8b0'],top:'#efe6d2',suit:'#7a5232',pants:'#6a4a2a',shoes:'#3a2a20',glasses:1,browC:'#8a8a90'};
const STR1={skin:'#e8b48c',hair:['cap','#24305a'],top:'#24305a',pants:'#24305a',shoes:'#1a1a22',collar:1,buttons:1,browC:'#2a2020'};
const STR2={...STR1,skin:'#d9a27a',browC:'#3a2a20'};
const DZIEN={skin:'#f6dcc4',hair:['short','#e8d28a'],top:'#d9c9a0',pants:'#6a5a4a',shoes:'#3a2a20',collar:1,buttons:1,browC:'#c9a860'};
const BURM={skin:'#d9a27a',hair:['short','#2e2430'],top:'#8a8e94',suit:'#8a1f32',pants:'#7a7e84',shoes:'#22202c',browC:'#2e2430'};
const AMB={skin:'#f1cdb0',hair:['short','#dcdce4'],top:'#24305a',suit:'#3a4a7a',pants:'#24305a',shoes:'#111',browC:'#b8b8c0'};
const RAD=[{...BURM,top:'#5a4a3a',suit:'#2a3a5a'},{...BURM,skin:'#e8b48c',hair:['bald','#5a4a3a'],top:'#3a4a5a',suit:'#c8302f',glasses:1},{...BURM},{...BURM,skin:'#c98d62',hair:['short','#8a8a90'],top:'#6a5a3a',suit:'#2f5a3a'}];
const R1809=[{skin:'#f1cdb0',hair:['short','#e6e6ea'],top:'#3a2a4a',suit:'#f4efe0',pants:'#3a2a4a',shoes:'#111',browC:'#aaa'},{skin:'#e8b48c',hair:['short','#4a3a2a'],top:'#4a2a22',suit:'#f4efe0',pants:'#2a2a2a',shoes:'#111'}];
const KOWAL={skin:'#c98d62',hair:['short','#2a2020'],top:'#7a8a9a',overall:'#3a4a5a',pants:'#3a4a5a',shoes:'#2a2020',browC:'#2a2020'};
const DUN=[{...C.dad,skin:'#f6dcc4',hair:['short','#e8d28a'],top:'#c8302f'},{...C.mom,skin:'#f6dcc4',hair:['long','#f0dc9a'],top:'#3a74c9'},{...C.dad,skin:'#f1cdb0',hair:['curly','#d9a860'],top:'#4f9a3c'},{...C.mom,skin:'#f6dcc4',hair:['pony','#e8c070'],top:'#e8a02a'},{...C.dad,skin:'#f6dcc4',hair:['short','#c9a860'],top:'#8a5a9a',beard:'#d9b860'}];
const SAS=[{...C.mom,skin:'#d9a27a',hair:['bun','#2a2020'],top:'#c8302f'},{...C.dad,skin:'#c98d62',hair:['short','#2a2020'],top:'#f4efe0'},{...C.gran,skin:'#e8b48c'},{...C.kid,skin:'#d9a27a',hair:['curly','#2a2020'],top:'#3a8a4a'},{...C.mom,skin:'#e8b48c',hair:['long','#3a2420'],top:'#6a4a9a'}];
// rekwizyty i znaki
const pose=(o={})=>({L:[215,930],R:[635,930],...o,face:{look:[0,0],mouth:'flat',...(o.face||{})}});
const wasy=g=>g.P('M352 462 Q425 432 498 462 Q484 494 425 478 Q366 494 352 462Z','#1e1a1a',8);
const plaster=g=>{g.E(330,1262,40,26,HERO.skin,7);g.at(330,1262,-.3,1,1,()=>{g.R(-40,-16,80,32,8,'#f2d2a8',7);g.S('M-16 -8 v16 M0 -8 v16 M16 -8 v16',4,'#c9a070');});};
const notes=(g,x,y,r=0,s=1,napis)=>g.at(x,y,r,s,s,()=>{g.R(-70,-95,140,190,10,'#f6f0dc',11);g.S('M-70 -95 h140',14,'#3a74c9');if(napis){const c=g.ctx;c.fillStyle='#c8302f';c.font='700 34px Pop';c.textAlign='center';c.fillText(napis,0,-30);g.S('M-46 10 h92 M-46 44 h70',7,'#8a8e98');}else g.S('M-46 -50 h92 M-46 -10 h92 M-46 30 h70',7,'#8a8e98');});
const kajdanki=(g,x1,y1,x2,y2,cut=0)=>{for(const[x,y]of[[x1,y1],[x2,y2]]){g.E(x,y,44,30,null,18,K);g.E(x,y,44,30,null,9,'#c9ced2');}if(!cut){g.S(`M${x1+36} ${y1+8} Q${(x1+x2)/2} ${Math.max(y1,y2)+50} ${x2-36} ${y2+8}`,14,K);g.S(`M${x1+36} ${y1+8} Q${(x1+x2)/2} ${Math.max(y1,y2)+50} ${x2-36} ${y2+8}`,6,'#c9ced2');}};
const helm=(g,k=1)=>{g.P('M196 250 Q196 70 425 66 Q654 70 654 250 Q425 216 196 250Z','#9aa0aa',13);g.S('M425 70 V236',9,'#6a707a');g.P('M196 250 Q425 210 654 250 L654 274 Q425 236 196 274Z','#c9a24a',10);
  for(const s of[-1,1])g.P(`M${425+s*220} 200 Q${425+s*330} 170 ${425+s*350} ${40-50*k} Q${425+s*300} 110 ${425+s*215} 150Z`,'#f4ead0',11);};
const kapelusz=g=>{g.P('M262 232 Q250 60 330 50 Q425 78 520 50 Q600 60 588 232Z','#e2c46a',13);g.P('M140 240 Q425 200 710 240 Q700 290 425 276 Q150 290 140 240Z','#e2c46a',13);};
const miecz=(g,x,y,r)=>g.at(x,y,r,1,1,()=>{g.R(-16,-330,32,300,8,'#c9a46a',9);g.R(-60,-40,120,26,8,'#7a5a3a',9);g.R(-14,-20,28,90,8,'#5a3a24',9);});
const star=(x,y,r,col='#ffd23f')=>{O.beginPath();for(let i=0;i<10;i++){const a=i*.628-1.57,q=i%2?r*.45:r;O[i?'lineTo':'moveTo'](x+Math.cos(a)*q,y+Math.sin(a)*q);}O.closePath();O.fillStyle=col;O.strokeStyle=K;O.lineWidth=9;O.stroke();O.fill();};
const flagaDK=(x,y,s,k=1)=>{O.save();O.translate(x,y);O.scale(s*k,s*k);O.fillStyle='#c8102e';O.fillRect(-120,-90,240,180);O.fillStyle='#fff';O.fillRect(-50,-90,30,180);O.fillRect(-120,-15,240,30);O.strokeStyle=K;O.lineWidth=10;O.strokeRect(-120,-90,240,180);O.restore();};
const flesz=(t,ts)=>{for(const a of ts){const k=t-a;if(k>=0&&k<.15){O.fillStyle=`rgba(255,255,255,${.75*(1-k/.15)})`;O.fillRect(0,0,W,H);}}};
const mgla=(a)=>{if(a<=0)return;const g=O.createLinearGradient(0,0,0,H);g.addColorStop(0,`rgba(236,238,242,${a})`);g.addColorStop(.7,`rgba(236,238,242,${a*.8})`);g.addColorStop(1,`rgba(236,238,242,${a*.3})`);O.fillStyle=g;O.fillRect(0,0,W,H);};
const kurz=(t,a=.35)=>{for(let i=0;i<18;i++){const x=rnd(i)*W+Math.sin(t+i)*30,y=(rnd(i,2)*H+t*30*(1+rnd(i,3)))%H;O.globalAlpha=a*rnd(i,4);O.fillStyle='#ffe9b8';O.beginPath();O.arc(x,y,4+5*rnd(i,5),0,7);O.fill();}O.globalAlpha=1;};
const iskry=(t,x,y)=>{for(let i=0;i<16;i++){const q=(t*2.2+i/16)%1,a=-2.4+rnd(i)*1.6;O.globalAlpha=1-q;O.strokeStyle=i%2?'#ffd23f':'#ff8a2a';O.lineWidth=7;O.beginPath();O.moveTo(x+Math.cos(a)*q*260,y+Math.sin(a)*q*260+q*q*200);O.lineTo(x+Math.cos(a)*(q*260+40),y+Math.sin(a)*(q*260+40)+q*q*200);O.stroke();}O.globalAlpha=1;};
const dym=(t,x,y,k=1)=>{for(let i=0;i<4;i++){const q=(t*.9+i/4)%1;O.globalAlpha=Math.min(1,(1-q)*2)*k;O.fillStyle='#c9c5be';O.strokeStyle=K;O.lineWidth=7;O.beginPath();O.arc(x+Math.sin(i*2+t)*20,y-q*260,30+q*60,0,7);O.fill();O.stroke();}O.globalAlpha=1;};
const strzalka=(x0,y0,x1,y1,q,col='#e2322f',w=24)=>{const x=lerp(x0,x1,q),y=lerp(y0,y1,q);O.lineCap='round';for(const[c,l]of[[K,w+16],[col,w]]){O.strokeStyle=c;O.lineWidth=l;O.beginPath();O.moveTo(x0,y0);O.lineTo(x,y);O.stroke();}const an=Math.atan2(y1-y0,x1-x0);O.save();O.translate(x,y);O.rotate(an);O.beginPath();O.moveTo(40,0);O.lineTo(-30,-44);O.lineTo(-30,44);O.closePath();O.strokeStyle=K;O.lineWidth=14;O.stroke();O.fillStyle=col;O.fill();O.restore();};
export const MUZYKA=(at,END)=>[['a_sniadanie',0],['b_traktory',at(3)],['c_tablica',at(6)],['d_uchwala',at(11)],['e_zart',at(16)],['f_wikingowie',at(18)],['g_pokoj',at(20)]];
export const LAJK=at=>at(14)+.15;
export const LAJK_GDZIE=[210,330];
export function build(at,END){
const S=[];const shot=(t0,plate,o)=>S.push({t0,plate,...o});
const L=(l,w=0)=>at(l,w);
// ---- 0. globus: Hiszpania ----
const CEL=[-2.54,37.81];
shot(0,'gabinet',{id:'globus',cam:(t,u)=>({z:-.35*u,zoom:1.02}),actors:[{u:.5,v:.70,H:.56,custom:(g,t)=>globus(g,{...obrot(t,CEL,.8),cel:CEL,pin:(t-.8)/.25,kraj:'Spain'})}],sfx:[[0,'whoosh_air',-2],[.95,'pop_b',0]]});
// ---- 1. śniadanie w środku wojny ----
shot(L(0,5),'kuchnia',{id:'sniadanie',tint:WARM,cam:(t,u)=>({z:-.3*sm(u),zoom:1.06,v:.52}),
  actors:[{who:HERO,u:.5,v:.74,H:.34,d:3.6,bias:1,z:-2,pose:t=>{const b=Math.max(0,Math.sin(t*5));return pose({R:[600,lerp(760,560,b),-.8,0],L:[250,900],over:g=>g.at(600,lerp(700,500,b),-.3,1,1,()=>{g.R(-50,-36,100,72,14,'#e8b860',9);g.R(-40,-26,80,52,10,'#f6dca0',0);}),face:{look:[.1,-.2],mouth:b>.5?'talk':'smile',blink:blinkAt(t,.6,1.4)}});}}],
  sfx:[[0,'whoosh_quick',-6],[.3,'pop_soft',-8],[.9,'pop_soft',-10]]});
// ---- 2. Huéscar z góry ----
shot(L(1),'miasteczko_dawn',{id:'huescar',tint:DAWN,szyld:['HUÉSCAR','Hiszpania, koło Granady, 1981',.05],cam:(t,u)=>({z:-.9*sm(u),zoom:1.08-.04*u}),sfx:[[0,'whoosh_air',-4],[.05,'bell_pop',-6],[.3,'dzyn',-12]]});
const wr=L(1,9)-L(1,5);
shot(L(1,5),'miasteczko_dawn',{id:'linia_na_polnoc',tint:DAWN,cam:(t,u)=>({zoom:1.12,u:.5,v:lerp(.55,.40,sm(u)),z:-.3*u}),
  over:(t)=>{const q=cl(t/(wr+.1));const[x0,y0]=plateScreen(.5,.62);const y1=200;O.save();O.lineCap='round';O.setLineDash([44,30]);for(const[c,w]of[[K,28],['#fff',14]]){O.strokeStyle=c;O.lineWidth=w;O.beginPath();O.moveTo(x0,y0);O.lineTo(x0+Math.sin(q*3)*30,lerp(y0,y1,q));O.stroke();}O.restore();if(q<1)pencil(x0+Math.sin(q*3)*30,lerp(y0,y1,q),1,Math.sin(t*40));
    else{const k=back((t-wr-.1)/.3);txt('?',x0,y1+20,200*k,{fill:'#e2322f',lw:.16});}
    const n=Math.round(2000*sm(t/(wr+.1)));txt(n+' km',x0,lerp(y0,y1,q*.5)+20,92,{fill:'#ffd23f',lw:.2,alpha:cl(t*4)});},
  sfx:[[0,'olowek',2,wr+.1],[wr+.15,'pop_b',-2]]});
// ---- 3. rok 1981, dziesięć lat, tata i traktor ----
const lat=L(2,6)-L(2);
shot(L(2),'podworko',{id:'podworko',cam:(t,u)=>({z:-.3*sm(u),zoom:1.04,v:.55}),
  actors:[{who:HERO,u:.32,v:.90,H:.44,pose:t=>pose({R:t>lat?[650,480+Math.sin(t*12)*30,-.2,1]:[635,930],over:plaster,face:{look:[.2,0],mouth:t>lat?'grin':'smile',blink:blinkAt(t,.5)}})}],
  over:(t,u,s)=>{if(t>.2){const k=back((t-.2)/.3);txt('1981',W/2,420,170,{fill:'#ffd23f',lw:.16,scale:k,rot:-.04});}if(t>lat){const e=s.actors[0]._scr(425,60);const k=back((t-lat)/.3);txt('10',e[0]+150,e[1]-40,130,{fill:'#fff',lw:.2,scale:k,rot:.1});}},
  sfx:[[.2,'pop_b',-2],[lat,'olowek',0,.3],[lat+.1,'pop_c',-4]]});
const pat=L(2,9)-L(2,8);
shot(L(2,8),'podworko',{id:'tata_traktor',cam:(t,u)=>({zoom:1.3,u:.56,v:.58,x:.1*u}),
  actors:[{who:TATA,u:.40,v:.90,H:.38,pose:t=>pose({R:[650,lerp(700,640,Math.abs(Math.sin(t*9)))],top:wasy,face:{look:[.6,0],mouth:'grin',brow:.3,blink:blinkAt(t,1)}})}],
  over:(t)=>{if(t>pat+.4){const[x,y]=plateScreen(.66,.36);dym(t-pat-.4,x,y,1);}},
  sfx:[[pat,'stuk',0],[pat+.2,'stuk',-2],[pat+.4,'silnik',-6,1.2]]});
// ---- 4. gazety liczą wojsko ----
const gz=.15;
shot(L(3),'kuchnia',{id:'gazeta',tint:WARM,cam:(t,u)=>({zoom:lerp(1.1,1.45,sm((t-.7)/1)),u:.5,v:lerp(.52,.62,sm((t-.7)/1))}),
  over:(t)=>{const k=sm((t-gz)/.35);const[x,y]=plateScreen(.5,.55);O.save();O.translate(x,lerp(-300,y,k));O.rotate(lerp(-.6,-.05,k));O.scale(1.5,1.5);const G_=G();G_.R(-260,-180,520,360,10,'#f4efe0',12);const c=O;c.fillStyle=K;c.fillRect(-220,-150,440,44);c.fillStyle='#8a8e98';for(let i=0;i<4;i++)c.fillRect(-220,-80+i*26,180,12);
    c.strokeStyle=K;c.lineWidth=6;c.strokeRect(-20,-90,240,150);for(let i=0;i<7;i++){c.fillStyle='#c8302f';c.fillRect(-4+i*32,10,22,16);c.beginPath();c.arc(4+i*32,30,8,0,7);c.fillStyle=K;c.fill();}O.restore();},
  sfx:[[gz,'whoosh_quick',-4],[gz+.35,'plask',-6],[.8,'kartka',-2]]});
const dw=L(3,8)-L(3,5);
const TRP=[[.155,.505],[.385,.505],[.62,.505],[.85,.505],[.19,.60],[.5,.60],[.81,.60]];
shot(L(3,5),'pole',{id:'siedem_traktorow',cam:(t,u)=>({z:-.4*sm(u),zoom:1.04,v:.55}),
  actors:[{who:STR1,u:.36,v:.985,H:.245,draw:t=>(t-dw)/.45,from:dw-.05,pose:t=>pose({R:[640,430,-.2,1],face:{look:[.4,0],mouth:'flat',brow:.4}})},{who:STR2,u:.60,v:.985,H:.18,draw:t=>(t-dw-.15)/.45,from:dw+.1,pose:t=>pose({L:[200,430,.2,1],face:{look:[-.4,0],mouth:'smile',brow:.3}})}],
  over:(t)=>{TRP.forEach(([u,v],i)=>{const a=i*(dw-.2)/7;if(t<a)return;const[x,y]=plateScreen(u,v);const k=back((t-a)/.18);txt(String(i+1),x,y,i<4?84:110,{fill:'#ffd23f',lw:.2,scale:k});});},
  sfx:[...Array.from({length:7},(_,i)=>[i*(dw-.2)/7,['pop_c','pop_soft','pop_b'][i%3],-6]),[dw,'olowek',0,.6]]});
// ---- 5. wojska pancerne ----
const sal=L(4,5)-L(4);
shot(L(4),'pole',{id:'pancerne',cam:(t,u)=>({zoom:1.35,u:.38,v:.62}),
  actors:[{who:TATA,u:.46,v:.86,H:.33,pose:t=>pose({R:t>sal?[560,330,-.9,1]:[635,930],top:wasy,face:{look:[0,0],mouth:t>sal?'flat':'smile',brow:t>sal?.6:.2,lid:t>sal?.2:0}})}],
  over:(t)=>{if(t>sal+.6){const[x,y]=plateScreen(.205,.545);dym(t-sal-.6,x,y,cl((t-sal-.6)*3));}},
  sfx:[[0,'silnik',-6,sal+.6],[sal,'whoosh_quick',-4],[sal+.6,'psss',-2],[sal+.65,'pac',-6]]});
// ---- 6. druga strona ma czołgi i samoloty ----
const cz=L(5,3)-L(5),sa=L(5,5)-L(5);
shot(L(5),'pole',{id:'czolgi',grade:(t)=>{const k=sm(t/1.2);return[1-.25*k,1-.25*k,1-.15*k,1-.4*k];},cam:(t,u)=>({zoom:1.12,u:.5,v:.56,z:-.2*u}),
  actors:[{who:TATA,u:.5,v:.90,H:.38,pose:t=>pose({R:[635,930],top:g=>{wasy(g);},hy:t>sa?20:0,face:{look:[.6,-.6],mouth:'wob',wide:1.2,brow:-.6,sweat:t>cz?1:0}})}],
  over:(t)=>{const q=(t-cz+.25)/.35;if(q<=0)return;O.save();O.translate(W/2,520);O.scale(back(q),back(q));
    const el=[[-250,20,130],[-90,-70,160],[120,-60,165],[270,30,130],[80,80,150],[-110,85,150]];for(const[c,d]of[[K,14],['#fff',0]]){O.fillStyle=c;for(const[a,b,r]of el){O.beginPath();O.arc(a,b,r+d,0,7);O.fill();}for(const[a,b,r]of[[-40,285,34],[-20,360,20]]){O.beginPath();O.arc(a,b,r+d*.7,0,7);O.fill();}}
    O.save();O.translate(-20+Math.sin(t*3)*10,95);O.strokeStyle=K;O.lineWidth=11;O.lineJoin='round';const bx=(x,y,w,h,r,c)=>{O.beginPath();O.roundRect(x,y,w,h,r);O.fillStyle=c;O.stroke();O.fill();};
    bx(60,-78,230,24,8,'#5a6a4a');bx(-80,-105,170,75,26,'#6f8258');bx(-190,-40,380,62,20,'#5a6a4a');bx(-205,10,410,64,32,'#3a3a3a');for(let i=0;i<5;i++){O.beginPath();O.arc(-150+i*75,42,20,0,7);O.fillStyle='#8a8e94';O.fill();}O.restore();
    for(let i=0;i<2;i++){const p=cl((t-sa+.15-i*.15)/.5);if(p<=0)continue;O.save();O.translate(lerp(420,-120+i*230,sm(p)),-125+i*30);O.scale(.8,.8);O.strokeStyle=K;O.lineWidth=11;O.lineJoin='round';O.fillStyle='#9aa6b4';O.beginPath();O.moveTo(-120,0);O.quadraticCurveTo(-40,-34,90,-16);O.lineTo(130,-62);O.lineTo(140,10);O.quadraticCurveTo(0,34,-120,0);O.closePath();O.stroke();O.fill();O.fillStyle='#7a8694';O.beginPath();O.moveTo(-20,4);O.lineTo(70,62);O.lineTo(92,60);O.lineTo(48,2);O.closePath();O.stroke();O.fill();O.restore();}
    O.restore();},
  sfx:[[cz-.2,'dudnienie',-2,1.8],[sa-.1,'swisz',-2],[sa+.1,'swisz',-4],[sa+.3,'swisz',-6]]});
// ---- 7. lipiec: radni potwierdzają ----
const rp=L(6,4)-L(6);
shot(L(6),'rada',{id:'radni',tint:WARM,cam:(t,u)=>({z:-.25*sm(u),zoom:1.08,v:.52}),
  actors:RAD.map((w,i)=>({who:w,u:.17+i*.22,v:.66,H:.29,d:6.9,bias:1,z:-5+i,pose:t=>{const up=t>rp+i*.05;return pose({R:up?[690,90,-.1,1]:[635,930],face:{look:[i<2?.4:-.4,0],mouth:i===2&&up?'wob':'flat',blush:i===2&&up?1:0,brow:.3,lid:.2,blink:blinkAt(t,.5+i*.3)}});}}))
  ,over:(t)=>{if(t>.15){const k=back((t-.15)/.3);txt('LIPIEC 1981',W/2,360,96,{fill:'#ffd23f',lw:.2,scale:k});}},
  sfx:[[0,'whoosh_quick',-6],[.15,'pop_soft',-4],[rp,'pop_c',-4],[rp+.1,'stuk',-2]]});
// ---- 8. tablica w listopadzie ----
const tb=L(7,5)-L(7),rz=L(7,9)-L(7);
shot(L(7),'wjazd_mgla',{id:'tablica',tint:FOG,cam:(t,u)=>({z:-.3*sm(u),zoom:1.02,u:.52,v:.53}),
  actors:[{who:HERO,u:.30,v:.93,H:.42,pose:t=>pose({over:plaster,tilt:t>rz?(Math.sin((t-rz)*5)>0?-.12:.12):0,face:{look:[.8,-.5],mouth:t>tb?'o':'flat',brow:t>rz?-.4:0,blink:blinkAt(t,.4)}})}],
  over:(t)=>{mgla(.6*(1-sm((t-tb+.4)/1.0))+.08);if(t>.1){const k=back((t-.1)/.3);txt('LISTOPAD',W/2,360,96,{fill:'#ffd23f',lw:.2,scale:k,alpha:1});}},
  sfx:[[0,'wiatr',-4,3],[.1,'pop_soft',-6],[tb,'puls',-6],[rz,'pop_soft',-6],[rz+.25,'pop_soft',-8]]});
const ty=L(8,5)-L(8);
shot(L(8),'wjazd_mgla',{id:'wrog_to_ty',tint:FOG,cam:(t,u)=>({zoom:1.04+.06*sm(u),u:.48,v:.58}),
  actors:[{who:HERO,u:.33,v:.93,H:.42,pose:t=>pose({over:plaster,L:t>ty?[250,700,.3,0]:[215,930],R:t>ty?[600,700,-.3,0]:[635,930],face:{look:[0,0],mouth:t>ty?'grin':'flat',brow:t>ty?.8:0,wide:t>ty?.85:1,blink:blinkAt(t,.6)}})}],
  over:(t,u,s)=>{mgla(.18);if(t>ty-.1){const e=s.actors[0]._scr(425,100);const q=cl((t-ty+.1)/.3);strzalka(e[0],e[1]-300,e[0],e[1]-70,q);if(q>=1)txt('WRÓG',e[0],e[1]-370,110,{fill:'#e2322f',stroke:'#fff7e2',lw:.2,scale:back((t-ty-.2)/.25),rot:.08});}},
  sfx:[[0,'wiatr',-6,3],[ty-.1,'olowek',0,.3],[ty+.2,'bum',-4]]});
// ---- 9. jeniec ----
shot(L(9),'uliczka',{id:'jeniec',cam:(t,u)=>({z:-.3*sm(u),zoom:1.06,v:.55}),
  actors:[[STR1,.22,.42],[DZIEN,.51,.37],[STR2,.79,.31]].map(([w,uu,h],i)=>({who:w,u:uu,v:t=>lerp(.74,.92,sm(t/2.6)),H:t=>lerp(h*.62,h,sm(t/2.6)),z:i,pose:t=>pose({walk:1,wf:1.6,handsTop:i===1,L:i===1?[300,800]:[215,930],R:i===1?[560,780,-.3,1]:[635,930],mid:i===1?g=>notes(g,430,790,-.1):null,face:{look:i===1?[0,.3]:[i?-.3:.3,0],mouth:i===1?'grin':'flat',brow:i===1?.5:.3}})}))
  ,sfx:[[0,'kroki',-2,2.6],[.2,'psss',-14],[.9,'psss',-16]]});
// ---- 10. kajdanki ----
const kl=L(10,3)-L(10);
shot(L(10),'areszt',{id:'kajdanki',cam:(t,u)=>({zoom:1.08+.03*sm(u),u:.5,v:.62}),
  actors:[{who:STR1,u:.18,v:.91,H:.47,z:0,pose:t=>pose({R:t>kl+.2?[700,560,-.4,1]:[640,760,-.3,1],face:{look:[.6,0],mouth:t>kl?'grin':'flat',brow:.4}})},
    {who:DZIEN,u:.52,v:.90,H:.42,z:3,pose:t=>pose({handsTop:1,L:[350,650],R:[500,650],top:g=>kajdanki(g,350,672,500,672),face:{look:[0,0],mouth:'grin',brow:.5,blink:blinkAt(t,.8)}})},
    {who:STR2,u:.84,v:.92,H:.34,z:0,pose:t=>pose({L:t>kl+.2?[150,600,.4,1]:[215,930],face:{look:[-.6,0],mouth:t>kl?'grin':'flat',brow:.3}})}],
  sfx:[[kl,'click',2],[kl+.05,'klucze',-6],[kl+.2,'pac',-4]]});
shot(L(10,4),'areszt',{id:'nie_umieja',cam:(t,u)=>({zoom:1.12,u:.5,v:.60,shake:Math.sin(t*20)>.7?.3:0}),
  actors:[{who:STR1,u:.19,v:.92,H:.47,z:0,pose:t=>pose({tilt:.12,lean:.05,R:[720,700,-.4,1],face:{look:[.7,.6],mouth:'o',brow:-.4,wide:1.1}})},
    {who:DZIEN,u:.51,v:.91,H:.43,z:3,pose:t=>pose({handsTop:1,L:[350+Math.sin(t*14)*20,680],R:[500+Math.sin(t*14)*20,680],top:g=>{kajdanki(g,350+Math.sin(t*14)*20,702,500+Math.sin(t*14)*20,702);notes(g,425,520,.08,.62);},face:{look:[0,-.3],mouth:'flat',brow:.6,blink:blinkAt(t,.9)}})},
    {who:STR2,u:.83,v:.93,H:.34,z:0,pose:t=>pose({L:[120+Math.sin(t*14)*30,620,.2,1],R:[635,930],lean:-.06,face:{look:[-.8,.5],mouth:'wob',sweat:1,brow:-.5}})}],
  sfx:[[0,'zgrzyt',-4],[.5,'klucze',-4],[.9,'zgrzyt',-6]]});
// ---- 11. kilka miesięcy wcześniej: archiwista ----
shot(L(11),'areszt',{id:'wczesniej',revealPlate:'archiwum',reveal:t=>cl((t-.1)/1.3),pencilS:1.6,cam:(t,u)=>({zoom:1.05}),
  over:(t)=>{if(t>.5){const k=back((t-.5)/.3);txt('KILKA MIESIĘCY',W/2,360,88,{fill:'#ffd23f',lw:.2,scale:k});txt('WCZEŚNIEJ',W/2,460,88,{fill:'#ffd23f',lw:.2,scale:k});}},
  sfx:[[.1,'olowek',3,1.3],[.5,'pop_b',-4]]});
const zn=L(11,9)-L(11,5);
shot(L(11,5),'archiwum',{id:'uchwala',tint:WARM,cam:(t,u)=>({z:-.3*sm(u),zoom:1.08,v:.55}),
  actors:[{who:ARCH,u:.5,v:.80,H:.44,d:3.8,bias:1,z:-2,pose:t=>pose({dy:t>zn?260*back((t-zn)/.3):0,handsTop:1,L:[300,760],R:[560,760],mid:g=>{g.R(240,640,370,250,10,'#efe2c0',11);g.S('M280 700 h290 M280 740 h290 M280 780 h200',8,'#8a6a4a');},face:{look:[0,.6],mouth:t>zn?'o':'flat',wide:t>zn?1.3:1,brow:t>zn?-.5:.2,lid:t<zn?.3:0}})}],
  over:(t)=>{kurz(t);if(t>zn){const k=back((t-zn)/.3);txt('1809',W/2,380,190,{fill:'#ffd23f',lw:.15,scale:k,rot:-.05});}},
  sfx:[[0,'kartka',0],[.5,'kartka',-4],[zn,'bum',-4],[zn,'pop_b',-2]]});
// ---- 12. 1809: wypowiedzenie wojny Danii ----
const dn=L(12,6)-L(12);
shot(L(12),'rada_1809',{id:'wypowiedzenie',tint:OLD,grade:()=>[1.05,.95,.8,.75],cam:(t,u)=>({z:-.3*sm(u),zoom:1.08,v:.52}),
  actors:[{who:R1809[0],u:.40,v:.66,H:.31,d:6.9,bias:1,z:-5,pose:t=>pose({R:[600+Math.sin(t*16)*(t<dn?30:0),880,-.6,1],top:g=>{if(t<dn)g.L(`M${600+Math.sin(t*16)*30} 870 L${640+Math.sin(t*16)*30} 760`,'#f4f1e6',10);},face:{look:[.3,.9],mouth:'flat',brow:.5,lid:.4}})},{who:R1809[1],u:.64,v:.66,H:.30,d:6.9,bias:1,z:-4,pose:t=>pose({face:{look:[-.6,.3],mouth:t>dn?'grin':'flat',brow:.4}})}],
  over:(t)=>{if(t>.1){const k=back((t-.1)/.3);txt('1809',W/2,360,150,{fill:'#ffd23f',lw:.15,scale:k});}if(t>dn-.3){const q=cl((t-dn+.3)/.5);const[x,y]=plateScreen(.78,.36);flagaDK(x,y,.9,back(q));if(q<1)pencil(x+120,y+60,1,Math.sin(t*40));}},
  sfx:[[0,'olowek',-8,dn],[.1,'pop_soft',-4],[dn-.3,'olowek',2,.5],[dn+.2,'bum',-2]]});
// ---- 13. Dania z Napoleonem ----
const EU=[6,47],np=L(13,6)-L(13);
const proj=(a,b,c)=>{const D=Math.PI/180,sl=Math.sin(c[1]*D),co=Math.cos(c[1]*D),l=(a-c[0])*D,f=b*D,cf=Math.cos(f);return[425+500*cf*Math.sin(l),700-500*(co*Math.sin(f)-sl*cf*Math.cos(l))];};
const kap=(x,y,s)=>{O.save();O.translate(x,y);O.scale(s,s);O.fillStyle='#1c1a26';O.strokeStyle=K;O.lineWidth=8;O.beginPath();O.moveTo(-115,22);O.quadraticCurveTo(-70,-4,-62,-44);O.quadraticCurveTo(0,-112,62,-44);O.quadraticCurveTo(70,-4,115,22);O.quadraticCurveTo(0,-8,-115,22);O.closePath();O.stroke();O.fill();O.fillStyle='#c8302f';O.beginPath();O.arc(0,-30,14,0,7);O.fill();O.restore();};
shot(L(13),'gabinet',{id:'napoleon',cam:(t,u)=>({zoom:lerp(1.25,1.9,sm(t/.8)),v:lerp(.42,.44,sm(t/.8))}),
  actors:[{u:.5,v:.70,H:.56,custom:(g,t)=>{const c=t<.6?{lon:lerp(-2.5,EU[0],sm(t/.6)),lat:lerp(45,EU[1]+8,sm(t/.6))}:{lon:EU[0],lat:EU[1]+8};globus(g,{...c,kraj:'Denmark'});}}],
  over:(t,u,s)=>{const c={0:EU[0],1:EU[1]+8};const A=s.actors[0];const fr=A._scr(...proj(2.3,47,[EU[0],EU[1]+8])),es=A._scr(...proj(-4,40,[EU[0],EU[1]+8])),dk=A._scr(...proj(9.5,56,[EU[0],EU[1]+8]));
    if(t>.3){const k=back((t-.3)/.3);txt('DANIA',dk[0]+40,dk[1]-90,80,{fill:'#c8102e',stroke:'#fff7e2',lw:.2,scale:k});}
    if(t>np-.6){const q=cl((t-np+.6)/.7);const hx=200,hy=790;kap(hx,hy,1.5*back((t-np+.6)/.3));if(t>np-.3)strzalka(hx+60,hy+60,es[0]-20,es[1]-40,cl((t-np+.3)/.4),'#e2322f',18);}
    if(t>np+.3){const k=back((t-np-.3)/.3);txt('NAPOLEON',205,650,62,{fill:'#fff',lw:.2,scale:k});}},
  sfx:[[0,'whoosh_air',-4],[.3,'pop_b',-4],[np-.6,'olowek',0,.7],[np+.1,'bum',-6],[np+.3,'pop_c',-4]]});
// ---- 14. 1814: państwa się godzą, Huéscar zapomina ----
const chmurka=(x,y,sc,t,hs)=>{O.save();O.translate(x,y);O.scale(sc,sc);const g=G();const p=new Path2D();for(const[a,b,r]of[[-170,10,110],[-60,-60,130],[80,-50,120],[180,20,100],[60,70,120],[-80,70,120]]){p.moveTo(a+r,b);p.arc(a,b,r,0,7);}O.fillStyle='#fff';O.fill(p);O.strokeStyle=K;O.lineWidth=14;O.stroke(p);O.fillStyle='#fff';O.fill(p);
  const r=sm(hs);for(const[w,dx,fl]of[[AMB,-95,0],[RAD[0],95,1]]){O.save();O.translate(dx,150);O.scale(.2*(fl?-1:1),.2);O.translate(-425,-1500);person(g,w,{t,shadow:0,R:[lerp(635,700,r),lerp(930,700,r),-.3,1],face:{mouth:'smile',look:[.6,0]}});O.restore();}
  O.restore();};
shot(L(14),'wieza',{id:'pokoj_1814',cam:(t,u)=>({zoom:1.05+.12*sm(u),u:.5,v:.5}),
  over:(t)=>{if(t>.1){const k=back((t-.1)/.3);txt('1814',W/2+180,380,150,{fill:'#ffd23f',lw:.15,scale:k});}const k=back((t-.2)/.35);if(k>0)chmurka(W/2,850,1.25*k,t,(t-.7)/.4);if(t>1.1){star(W/2,790,46*back((t-1.1)/.25));}},
  sfx:[[0,'wiatr',-6,2],[.1,'pop_b',-4],[.2,'bell_pop',-6],[1.1,'dzyn',-6]]});
const zp=L(14,8)-L(14,6);
shot(L(14,6),'wieza',{id:'luneta',cam:(t,u)=>({zoom:1.05,u:.5,v:.5}),
  actors:[{who:R1809[1],u:.62,v:.90,H:.42,d:2.4,bias:1,z:2,pose:t=>pose({handsTop:1,L:[150,380],R:[250,390],top:g=>g.at(150,360,.25,1,1,()=>{g.R(-260,-34,260,68,14,'#c9a24a',11);g.R(-320,-44,70,88,12,'#8a6a3a',11);}),face:{look:[-.9,-.1],mouth:'flat',brow:.4,lid:.2}})}],
  over:(t)=>{chmurka(W*.74,520,.62,t+2,1);if(t>zp){const k=back((t-zp)/.3);txt('POKÓJ',W*.74,372,70,{fill:'#fff',stroke:'#3a8a4a',lw:.22,scale:k});}},
  sfx:[[0,'wiatr',-6,2],[zp,'pop_soft',-4]]});
// ---- 15. sto siedemdziesiąt dwa lata ----
const lk=L(15,4)-L(15);
shot(L(15),'archiwum',{id:'172',tint:WARM,grade:()=>[1.02,.96,.86,.85],cam:(t,u)=>({zoom:1.3,u:.40,v:.56,z:-.1*u}),
  over:(t)=>{kurz(t,.5);const[x,y]=plateScreen(.36,.665);for(let i=0;i<7;i++){const q=cl((t-i*.22)/.2);if(q<=0)continue;O.save();O.translate(x+(rnd(i)-.5)*40,lerp(y-500,y-30-i*36,sm(q)));O.rotate((rnd(i,2)-.5)*.2);G().R(-170,-26,340,52,6,['#e8dcc0','#d9c9a0','#c9b48a'][i%3],9);O.restore();}
    const n=Math.round(lerp(1809,1981,sm((t-.1)/(lk+.4))));txt(String(n),W/2,600,150,{fill:'#ffd23f',lw:.15});
    if(t>lk+.6){const k=back((t-lk-.6)/.3);txt('172 LATA',W/2,420,140,{fill:'#fff',stroke:'#c8302f',lw:.2,scale:k});}},
  sfx:[[0,'clock_tick',-2,lk+.6],...Array.from({length:7},(_,i)=>[i*.22+.2,'pac',-10]),[lk+.6,'dzyn',-2]]});
// ---- 16. miasteczko zaprasza wroga, tablica to żart ----
const zr=L(16,11)-L(16);
shot(L(16),'wjazd',{id:'zaproszenie',mixPlate:'wjazd_mgla',mix:t=>1-sm(t/1.2),cam:(t,u)=>({z:-.5*sm(u),zoom:1.05,v:.55}),
  actors:[{who:BURM,u:.72,v:.88,H:.37,pose:t=>pose({R:t<1.6?[480,lerp(700,640,Math.abs(Math.sin(t*8))),-.6,1]:[635,930],face:{look:[-.4,0],mouth:'smile',brow:.3,blink:blinkAt(t,1.2)}})},
    {who:HERO,u:.30,v:.93,H:.42,pose:t=>pose({over:plaster,face:{look:[.6,-.4],mouth:'smile'}})}],
  over:(t)=>{if(t>.2){const k=back((t-.2)/.3);txt('11 LISTOPADA 1981',W/2,360,80,{fill:'#ffd23f',lw:.2,scale:k});}},
  sfx:[[0,'wiatr',-6,1.2],[.2,'pop_soft',-4],[1.3,'pop_c',-6]]});
shot(L(16,8),'wjazd',{id:'zart',cam:(t,u)=>({zoom:1.42,u:.66,v:.42}),
  actors:[{who:HERO,u:.55,v:.64,H:.30,pose:t=>{const p=t>zr-L(16,8)+L(16);return pose({handsTop:p,L:p?[300,250]:[215,930],R:p?[560,250]:[635,930],dy:p?-Math.abs(Math.sin(t*9))*20:0,face:{look:[.6,-.5],mouth:p?'grin':'o',brow:p?.6:0,wide:p?1:1.2,blink:p?blinkAt(t,1.4):0}});}}],
  over:(t)=>{const a=zr-L(16,8)+L(16);if(t>a){const[x,y]=plateScreen(.66,.28);txt('HA HA',x,y-60,90,{fill:'#fff',lw:.2,scale:back((t-a)/.25),rot:Math.sin(t*12)*.06});}},
  sfx:[[0,'whoosh_quick',-4],[zr-L(16,8)+L(16),'smiech_tlum',-10,1.4],[zr-L(16,8)+L(16),'pop_b',-4]]});
// ---- 17. piła ----
const pi=L(17,10)-L(17);
shot(L(17),'warsztat',{id:'pila',tint:WARM,cam:(t,u)=>({z:-.25*sm(u),zoom:1.06,v:.55}),
  actors:[{who:STR1,u:.12,v:.84,H:.36,z:-1,pose:t=>pose({face:{look:[0,-.9],mouth:'flat',brow:.6,lid:.2}})},
    {who:DZIEN,u:.36,v:.92,H:.44,z:2,pose:t=>pose({handsTop:1,L:[350,680],R:[500,680],top:g=>{kajdanki(g,350,702,500,702,t>pi+.3);g.R(250,790,120,60,8,'#fff',7);const c=g.ctx;c.fillStyle='#c8302f';c.font='700 34px Pop';c.textAlign='center';c.fillText('PRASA',310,832);},face:{look:[.4,.4],mouth:'grin',brow:.5}})},
    {who:KOWAL,u:.70,v:.91,H:.44,z:1,pose:t=>{const s_=Math.sin(t*14);return pose({handsTop:1,L:[lerp(80,160,(s_+1)/2),720],R:[lerp(150,230,(s_+1)/2),700],top:g=>g.at(lerp(60,140,(s_+1)/2),710,-.1,1,1,()=>{g.R(-230,-14,240,28,6,'#c9ced2',8);g.S('M-230 14 l15 12 l15 -12 l15 12 l15 -12 l15 12 l15 -12 l15 12 l15 -12',5);g.R(10,-40,60,80,14,'#8a3a2a',9);}),face:{look:[-.6,.6],mouth:'flat',brow:-.3}});}},
    {who:STR2,u:.92,v:.84,H:.27,z:-1,pose:t=>pose({face:{look:[0,-.9],mouth:'flat',brow:.6}})}],
  over:(t,u,s)=>{const e=s.actors[1]._scr(425,710);if(t>.3&&t<pi+.3)iskry(t,e[0],e[1]);},
  sfx:[[.3,'zgrzyt',-2],[.8,'zgrzyt',-2],[1.3,'zgrzyt',-2],[1.8,'zgrzyt',-2],[pi+.3,'trzask',-2],[pi+.4,'pop_b',-4]]});
// ---- 18. autobusy i wikingowie ----
const st=L(18,4)-L(18);
shot(L(18),'wjazd_bus',{id:'autobusy',cam:(t,u)=>({z:-.5*sm(u),zoom:1.04,v:.53}),
  actors:[0,1,2,3,4].map(i=>({who:DUN[i],u:.16+i*.17,v:.82+(i%2)*.03,H:.27,z:i%2,draw:t=>(t-st-i*.08)/.35,from:st-.05,pose:t=>pose({R:[640,430+Math.sin(t*10+i)*40,-.2,1],top:i%2?g=>helm(g):null,face:{mouth:'grin'}})})),
  sfx:[[0,'silnik',-4,st+.5],[.6,'klakson',-14],[st,'olowek',0,.6],[st+.2,'pop_c',-6],[st+.4,'pop_soft',-6]]});
const rg=.55;
shot(L(18,6),'wjazd_bus',{id:'wikingowie',cam:(t,u)=>({zoom:1.08,u:.5,v:.55}),
  actors:[[DUN[0],.19],[DUN[2],.50],[DUN[4],.81]].map(([w,uu],i)=>({who:w,u:uu,v:t=>lerp(1.25,.96,back((t-.1-i*.12)/rg)),H:.40,z:i,pose:t=>pose({R:i===1?[620,lerp(700,380,Math.abs(Math.sin(t*6))),-.4,1]:[635,930],top:g=>{helm(g);if(i===1)miecz(g,640,lerp(700,380,Math.abs(Math.sin(t*6))),-.2);},face:{mouth:'grin',look:[i===0?.4:-.3,0],brow:.4,blink:blinkAt(t,.9+i*.2)}})})),
  sfx:[[.1,'whoosh_quick',-4],[.3,'okrzyk_hej',-8],[.6,'smiech_tlum',-10,1.4]]});
// ---- 19. plac: tłum i kadzie wina ----
const kd=L(19,7)-L(19);
shot(L(19),'plac',{id:'plac',cam:(t,u)=>({z:-.4*sm(u),zoom:1.05,v:.56}),
  actors:[...SAS.map((w,i)=>({who:w,u:[.36,.64,.43,.57,.5][i],v:[.70,.70,.725,.725,.69][i],H:.20,z:[-4,-4,-3,-3,-5][i],draw:t=>(t-.3-i*.08)/.35,pose:t=>pose({R:i%2?[640,450+Math.sin(t*9+i)*40,-.2,1]:[635,930],face:{mouth:'grin',look:[Math.sin(i),0],blink:blinkAt(t,.9+i*.1)}})})),
    {who:HERO,u:.5,v:.985,H:.235,z:5,pose:t=>pose({over:plaster,face:{look:[0,0],mouth:'grin',blink:blinkAt(t,1.4)}})}],
  over:(t)=>{if(t>kd){for(const uu of[.15,.85]){const[x,y]=plateScreen(uu,.62);const k=back((t-kd)/.3);O.save();O.translate(x,y-280);O.scale(k,k);strzalka(0,-120,0,0,1,'#ffd23f',18);O.restore();}txt('WINO',W/2,420,110,{fill:'#c8302f',stroke:'#fff7e2',lw:.2,scale:back((t-kd-.1)/.3)});}},
  sfx:[[0,'whoosh_quick',-6],[0,'jarmark',-10,3.4],[.3,'olowek',-4,.8],[kd,'pop_b',-2],[kd+.1,'plum',-6]]});
// hełm wikinga opada widzowi na nos (dopowiedziane w obrazie)
shot(L(19,9),'plac',{id:'helm',cam:(t,u)=>({zoom:1.15,u:.5,v:.60}),
  actors:[{who:DUN[4],u:.69,v:.93,H:.50,z:1,pose:t=>pose({R:t<.4?[560,250,-.2,1]:[635,930],top:g=>{if(t>.4)helm(g);},face:{mouth:'grin',look:[-.7,.3]}})},
    {who:HERO,u:.30,v:.95,H:.40,z:3,pose:t=>pose({top:g=>{if(t>.4){g.at(0,lerp(-200,90,sm((t-.4)/.3)),0,1,1,()=>helm(g));}},face:{look:[.4,-.3],mouth:'grin',blink:t>.7?1:0}})}],
  sfx:[[.4,'whoosh_quick',-4],[.7,'pac',-2],[.75,'smiech_tlum',-10,1.2]]});
// ---- 20. podpisanie pokoju ----
const pod=L(20,4)-L(20);
shot(L(20),'rada_pokoj',{id:'podpisanie',tint:WARM,cam:(t,u)=>({z:-.25*sm(u),zoom:1.08,v:.52}),
  actors:[{who:BURM,u:.40,v:.66,H:.31,d:6.9,bias:1,z:-5,pose:t=>pose({R:[600+Math.sin(t*16)*(t>pod?30:0),880,-.6,1],face:{look:[.3,.9],mouth:'smile',brow:.3}})},{who:AMB,u:.60,v:.66,H:.31,d:6.9,bias:1,z:-4,pose:t=>pose({R:t>pod+.6?[640,520,-.3,1]:[635,930],top:g=>g.R(470,720,60,40,6,'#c8302f',7),face:{look:[-.6,.3],mouth:'smile',brow:.3,blink:blinkAt(t,.9)}})}],
  over:(t)=>flesz(t,[.3,pod,pod+.6,pod+1.1]),
  sfx:[[.3,'camera_shutter',-4],[pod,'camera_shutter',-4],[pod,'olowek',-6,.6],[pod+.6,'oklaski',-8,1.6],[pod+1.1,'camera_shutter',-6]]});
const rc=L(20,8)-L(20,6);
shot(L(20,6),'rada_pokoj',{id:'rocznica',tint:WARM,cam:(t,u)=>({zoom:1.2,u:.5,v:.50}),
  actors:[{who:BURM,u:.40,v:.66,H:.31,d:6.9,bias:1,z:-5,pose:t=>pose({R:[640,520,-.3,1],face:{mouth:'grin'}})},{who:AMB,u:.60,v:.66,H:.31,d:6.9,bias:1,z:-4,pose:t=>pose({L:[200,520,.3,1],top:g=>g.R(470,720,60,40,6,'#c8302f',7),face:{mouth:'grin'}})}],
  over:(t)=>{const x=W/2,y=330;O.save();O.translate(x,y);const k=back(t/.3)*.8;O.scale(k,k);G().R(-200,-170,400,330,20,'#fff',12);O.fillStyle='#c8302f';O.fillRect(-194,-164,388,80);O.fillStyle='#fff';O.font='700 50px Pop';O.textAlign='center';O.textBaseline='middle';O.fillText('LISTOPAD',0,-124);O.fillStyle=K;O.font='700 150px Pop';O.fillText('11',0,10);
    const old=t>rc&&t<rc+.7;O.fillStyle=old?'#c8302f':K;O.font='700 56px Pop';O.fillText(old?'1809':'1981',0,118);O.restore();},
  sfx:[[0,'pop_b',-4],[rc,'kartka',0],[rc+.7,'kartka',-2]]});
// ---- 21. bilans wojny ----
const zo=L(21,3)-L(21),pk=L(21,6)-L(21);
shot(L(21),'archiwum',{id:'bilans',tint:WARM,cam:(t,u)=>({z:-.3*sm(u),zoom:1.08,v:.55}),
  actors:[{who:ARCH,u:.5,v:.80,H:.44,d:3.8,bias:1,z:-2,pose:t=>pose({handsTop:1,L:[300,760],R:[560,760],mid:g=>{g.R(240,640,370,250,10,'#efe2c0',11);g.S('M280 700 h290 M280 740 h290',8,'#8a6a4a');if(t>pk)g.at(425,620,0,1,1,()=>kajdanki(g,-60,0,60,0,1));},face:{look:[0,.7],mouth:'smile',lid:.35}})}],
  over:(t)=>{kurz(t);if(t>zo){txt('0 OFIAR',W/2,380,120,{fill:'#fff',stroke:'#3a8a4a',lw:.2,scale:back((t-zo)/.3)});}if(t>pk){txt('1 PARA KAJDANEK',W/2,520,84,{fill:'#ffd23f',lw:.2,scale:back((t-pk)/.3)});}},
  sfx:[[0,'kartka',-2],[zo,'pop_b',-4],[pk,'klucze',-2],[pk+.1,'pop_c',-4]]});
// ---- 22. Nie wierzysz? Wpisz… ----
const t22=L(22),fin=END-t22;
shot(t22,'archiwum',{id:'haslo',tint:WARM,cam:(t,u)=>({zoom:1.08+.08*u,v:.55}),grade:(t)=>{const k=sm((t-.5)/.6);return[1-.25*k,1-.25*k,1-.2*k,1-.4*k];},
  actors:[{who:ARCH,u:.5,v:.80,H:.44,d:3.8,bias:1,z:-2,pose:t=>pose({handsTop:1,L:[330,560],R:[520,560],face:{look:[0,0],mouth:t<.5?'o':'smile',lid:.3,blink:blinkAt(t,1.6)}})}],
  over:(t)=>{kurz(t,.4);if(t<.8){for(let i=0;i<14;i++){const q=t/.8;O.globalAlpha=(1-q)*.7;O.fillStyle='#e8dcc0';O.beginPath();O.arc(W/2+(rnd(i)-.5)*q*900,700+(rnd(i,2)-.5)*q*500,20+q*50,0,7);O.fill();}O.globalAlpha=1;}},
  haslo:['Huéscar Dinamarca guerra',L(22,3)-t22,1.3,480],sfx:[[0,'psss',-6],[L(22,3)-t22,'click',-6],[L(22,3)-t22+1.3,'pop_soft',-4]]});
return S;}
