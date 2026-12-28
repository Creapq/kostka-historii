// Rysunkowe postacie: Canvas 2D, układ 860 x 1560 (stopy na y=1500)
// Moduł: postacie i rekwizyty filmu.
export const K='#17131c';
export function mk(ctx,line,LC='#3a3f55'){ // line = sam kontur (faza ołówka)
  const g={ctx,line};
  g.P=(d,fill,w=12,stroke=K)=>{const p=d instanceof Path2D?d:new Path2D(d); if(fill&&!line){ctx.fillStyle=fill;ctx.fill(p);} if(w){ctx.strokeStyle=line?LC:stroke;ctx.lineWidth=line?Math.max(6,w*.72):w;ctx.lineCap='round';ctx.lineJoin='round';ctx.stroke(p);} if(fill===K&&line&&!w){ctx.fillStyle=LC;ctx.fill(p);} return p;};
  g.L=(d,col,w)=>{const p=new Path2D(d);ctx.lineCap='round';ctx.lineJoin='round'; if(line){ctx.strokeStyle=LC;ctx.lineWidth=w+10;ctx.stroke(p);ctx.save();ctx.globalCompositeOperation='destination-out';ctx.lineWidth=w-2;ctx.stroke(p);ctx.restore();return;} ctx.strokeStyle=K;ctx.lineWidth=w+18;ctx.stroke(p);ctx.strokeStyle=col;ctx.lineWidth=w;ctx.stroke(p);};
  g.E=(x,y,rx,ry,fill,w=10,stroke=K)=>{const p=new Path2D();p.ellipse(x,y,Math.max(.1,rx),Math.max(.1,ry),0,0,7);return g.P(p,fill,w,stroke);};
  g.R=(x,y,w,h,r,fill,sw=12)=>{const p=new Path2D();p.roundRect(x,y,w,h,r);return g.P(p,fill,sw);};
  g.S=(d,w,c=K)=>g.P(d,null,w,c);
  g.at=(x,y,rot,sx,sy,f)=>{ctx.save();ctx.translate(x,y);ctx.rotate(rot);ctx.scale(sx,sy);f();ctx.restore();};
  g.clip=(d,f)=>{if(line)return;ctx.save();ctx.clip(new Path2D(d));f();ctx.restore();};
  return g;}
export const rnd=(i,s=1)=>{const x=Math.sin(i*127.1+s*311.7)*43758.5453;return x-Math.floor(x);};
function arm(g,o,side,h){ // h=[x,y,rot,open]
  const sx=side<0?288:562,sy=672,[x,y,rot=0,op=0]=h; const dx=x-sx,dy=y-sy,d=Math.hypot(dx,dy),L=330; const b=Math.sqrt(Math.max(400,(L/2)**2-(Math.min(d,L*.98)/2)**2))*1.35;
  let nx=-dy/(d||1),ny=dx/(d||1); const out=o.elbow?.[side<0?0:1]??side; if(nx*out<0){nx=-nx;ny=-ny;} const mx=(sx+x)/2+nx*b,my=(sy+y)/2+ny*b;
  g.L(`M${sx} ${sy} Q${mx} ${my} ${x} ${y}`,o.sleeve??o.top,60);
  g.at(x,y,rot,side<0?1:-1,1,()=>{const c=o.glove??o.skin; if(op){g.P('M-30 28 Q-60 -20 -42 -62 Q-28 -84 -13 -58 Q-2 -92 18 -64 Q36 -84 45 -52 Q64 -54 60 -22 Q62 16 32 36Z',c,10);g.S('M-12 -52 L-8 -16 M18 -58 V-18 M42 -46 L38 -14',7);} else {g.P('M-34 -6 Q-38 -42 0 -42 Q40 -40 38 0 Q36 36 0 38 Q-34 34 -34 -6Z',c,10);g.S('M-4 6 q22 -6 34 4 M-6 -14 q20 -8 36 0',6);}});}
function face(g,o,f){
  const {look=[0,0],mouth='smile',brow=0,blink=0,wide=1,sweat=0,blush=1,lid=0}=f; const sk=o.skin;
  for(const s of[-1,1]){const x=425+s*87,y=372; const ry=62*wide*(1-blink*.94);
    if(blink>.8) g.S(`M${x-44} ${y+6} q44 26 88 0`,13); else {g.E(x,y,54*Math.sqrt(wide),ry,'#fff',9); const pr=o.pupil??16; g.E(x+look[0]*24,y+look[1]*30,pr/Math.sqrt(wide),pr/Math.sqrt(wide),K,0); if(!g.line)g.E(x+look[0]*24-5,y+look[1]*30-6,pr*.33,pr*.33,'#fff',0);
      if(lid){g.P(`M${x-60} ${y-6-60*(1-lid)} Q${x} ${y-96} ${x+60} ${y-6-60*(1-lid)} Z`,o.lid??sk,9);} if(o.lash)g.S(`M${x+s*44} ${y-34} l${s*24} -18 M${x+s*52} ${y-14} l${s*26} -6`,8);}
    const by=292-(wide-1)*60-blink*-6; g.S(`M${x-s*44} ${by+brow*26} Q${x} ${by-30} ${x+s*46} ${by-brow*26}`,16,o.browC??K);}
  g.S('M432 398 q-22 36 6 42',9);
  if(blush&&!g.line){g.ctx.globalAlpha=.55;g.E(262,462,30,17,'#ef7f74',0);g.E(590,462,30,17,'#ef7f74',0);g.ctx.globalAlpha=1;}
  const m={smile:()=>g.S('M365 494 Q428 540 490 494',12),flat:()=>g.S('M376 510 H476',12),sad:()=>g.S('M368 526 Q428 480 486 526',12),
    o:()=>{g.E(428,508,28,34,'#7a1f2b',10);},scream:()=>{g.E(428,506,46,56,'#7a1f2b',11);g.P('M398 534 q30 -24 60 0 q-10 24 -30 24 q-20 0 -30 -24z','#ef7f74',0);},
    grin:()=>{g.P('M345 482 Q428 512 512 482 Q506 552 428 554 Q350 552 345 482Z','#7a1f2b',10);g.P('M356 490 Q428 516 501 490 L497 508 Q428 530 360 508Z','#fff',0);},
    talk:()=>g.P('M378 492 Q428 480 478 492 Q474 536 428 538 Q382 536 378 492Z','#7a1f2b',10),wob:()=>g.S('M362 512 q16 -18 32 0 t32 0 t32 0 t30 0',11)};
  if(!o.beard)(m[mouth]||m.smile)();
  if(sweat){for(const[a,b]of[[150,270],[700,250]]){const y=b+((f.t||0)*90%60);g.P(`M${a} ${y-26} q24 34 0 52 q-24 -18 0 -52z`,'#8fd4ff',7);}}}
const HAIR={
  mess:(g,c)=>{g.P('M200 300 Q190 120 330 105 Q300 60 350 40 Q370 78 420 92 Q440 40 500 50 Q480 82 520 100 Q660 115 650 290 Q610 235 560 232 Q500 262 430 226 Q360 268 300 236 Q230 240 200 300Z',c,12);g.S('M340 130 q-50 14 -70 60 M470 110 q60 14 90 50',9,'rgba(255,255,255,.22)');},
  short:(g,c)=>g.P('M200 290 Q196 110 425 104 Q656 110 650 290 Q610 214 520 214 Q360 246 270 206 Q214 230 200 290Z',c,12),
  long:(g,c)=>g.P('M190 640 Q150 120 425 100 Q700 120 660 640 Q600 660 588 560 Q612 330 560 232 Q480 280 425 216 Q360 280 290 232 Q240 330 262 560 Q250 660 190 640Z',c,12),
  bun:(g,c)=>{g.E(425,72,84,72,c,12);g.P('M196 330 Q190 110 425 104 Q660 110 654 330 Q620 226 540 214 Q420 250 300 214 Q230 226 196 330Z',c,12);},
  bald:(g,c)=>{g.P('M205 380 Q176 330 204 270 Q236 300 226 380Z',c,10);g.P('M645 380 Q674 330 646 270 Q614 300 624 380Z',c,10);},
  curly:(g,c)=>{const p=new Path2D();for(const[x,y,r]of[[230,250,64],[270,165,72],[370,115,76],[480,115,76],[580,165,72],[622,250,64]])p.addPath((()=>{const q=new Path2D();q.arc(x,y,r,0,7);return q;})());g.P(p,c,20);if(!g.line){g.ctx.fillStyle=c;g.ctx.fill(p);}g.P('M230 270 Q300 200 425 214 Q560 200 622 270 Q560 160 425 160 Q290 160 230 270Z',c,0);},
  pony:(g,c)=>{g.P('M640 210 Q770 230 752 400 Q742 480 690 500 Q712 380 640 320Z',c,12);HAIR.short(g,c);},
  cap:(g,c)=>{g.P('M200 262 Q196 90 425 86 Q656 90 650 262Z',c,13);g.P('M190 250 H560 Q700 252 716 300 Q560 288 190 292Z',c,12);},
  helmet:(g,c)=>{g.P('M190 285 Q186 90 425 80 Q664 90 660 285Z',c,14);g.P('M160 285 Q425 235 690 285 Q695 318 655 312 Q425 270 195 312 Q155 318 160 285Z',c,12);g.R(367,120,116,100,26,'#6d7684',11);g.E(425,170,36,36,'#fffbd0',9);},
  hat:(g,c)=>{g.P('M262 232 Q250 60 330 50 Q425 78 520 50 Q600 60 588 232Z',c,13);g.P('M255 190 H595 V236 H255Z','#c9a24a',10);g.P('M140 240 Q425 200 710 240 Q700 290 425 276 Q150 290 140 240Z',c,13);}};
HAIR.bandana=(g,c)=>{g.P('M196 330 Q180 260 206 210 L640 210 Q672 260 654 330 Q630 250 560 236 H290 Q222 250 196 330Z','#8d8f9a',12);g.P('M196 236 Q190 92 425 86 Q660 92 654 236 Q425 168 196 236Z',c,13);g.P('M640 190 Q742 150 748 214 Q700 236 650 222 Q722 262 700 306 Q650 276 636 232Z',c,11);if(!g.line)for(const[x,y]of[[290,160],[380,126],[470,130],[560,160],[335,186],[515,186]])g.E(x,y,11,11,'#fff',0);};
export function person(g,o,f){ // o = wygląd, f = poza
  const t=f.t||0,c=g.ctx,wk=f.walk||0,ph=t*Math.PI*2*(f.wf||1.6),bob=(wk?Math.abs(Math.sin(ph))*-20*wk:Math.sin(t*2.6)*5)+(f.dy||0);
  const hem=1040+bob;
  if(f.shadow!==0&&!g.line){const q=c.createRadialGradient(0,0,0,0,0,1);q.addColorStop(0,'rgba(8,6,20,.5)');q.addColorStop(1,'rgba(8,6,20,0)');c.save();c.translate(425,1500);c.scale(330,46);c.fillStyle=q;c.fillRect(-1,-1,2,2);c.restore();}
  for(const s of[-1,1]){const st=wk?Math.sin(ph+(s>0?Math.PI:0)):0,lift=wk?Math.max(0,Math.cos(ph+(s>0?Math.PI:0)))*60*wk:0; const fx=425+s*(o.skirt?62:85)+st*88*wk*(f.dir||1),fy=1450-lift; const lx=425+s*(o.skirt?62:82);
    g.L(`M${lx} ${hem-10} Q${(lx+fx)/2+ (wk?18*(f.dir||1):s*-8)} ${(hem+fy)/2} ${fx} ${fy-40}`,o.pants,o.skirt?52:80);
    const d=wk?(f.dir||1):s; if(f.bare){g.P(`M${fx-46} ${fy+48} Q${fx-52} ${fy-34} ${fx} ${fy-36} Q${fx+48+d*18} ${fy-28} ${fx+50+d*22} ${fy+48}Z`,o.skin,11);g.S(`M${fx+d*28} ${fy+46} v-16 M${fx+d*46} ${fy+46} v-14`,6);}
    else {g.P(`M${fx-62-(d<0?16:0)} ${fy+22} Q${fx-68} ${fy-62} ${fx} ${fy-66} Q${fx+68} ${fy-62} ${fx+62+(d>0?16:0)} ${fy+22} Q${fx+60} ${fy+50} ${fx} ${fy+50} Q${fx-60} ${fy+50} ${fx-62-(d<0?16:0)} ${fy+22}Z`,o.shoes,11); if(o.pom)g.E(fx+d*26,fy-14,21,21,'#fff',7);
      if(f.mud&&!g.line){for(let i=0;i<9;i++){const a=fx-54+i*14;g.S(`M${a} ${fy+44} l${(rnd(i)-.5)*22} ${-18-rnd(i,2)*26}`,7,i%2?'#4f9a3c':'#7cc353');}}}}
  c.save();c.translate(425,hem);c.rotate((f.lean||0)+(wk?Math.sin(ph*1)*.02:0));c.translate(-425,-hem);
  c.translate(0,bob);
  const body=o.skirt?'M298 640 Q425 575 552 640 Q592 860 640 1130 Q425 1185 210 1130 Q258 860 298 640Z':'M278 640 Q300 585 420 585 Q545 585 572 640 Q618 800 604 985 Q600 1040 545 1045 L305 1045 Q250 1040 246 985 Q232 800 278 640Z';
  const front=f.armsBack?0:1; if(!front){arm(g,o,-1,f.L||[215,930]);arm(g,o,1,f.R||[635,930]);}
  g.P(body,o.top,13);
  g.clip(body,()=>{if(o.stripe){c.fillStyle=o.stripe;for(let i=0;i<14;i++)c.fillRect(205+i*36,560,13,520);} c.fillStyle='rgba(43,40,107,.17)';c.fill(new Path2D('M200 560 L335 560 Q285 800 325 1200 L180 1200Z'));});
  g.S(body,13);
  if(o.overall){g.P('M300 790 H550 L600 1040 Q425 1075 250 1040Z',o.overall,11);for(const x of[318,532]){g.L(`M${x} 632 V796`,o.overall,28);g.E(x,798,14,14,'#f1c94c',7);}g.R(355,860,140,100,14,o.overall,8);}
  else if(o.suit){g.P('M352 592 L425 800 L498 592Z','#fff',9);g.P('M405 640 L425 624 L445 640 L438 700 L452 780 L425 812 L398 780 L412 700Z',o.suit,8);g.S('M352 592 L330 690 L372 700 L425 800 L478 700 L520 690 L498 592',10);g.S('M425 800 V1040',8);}
  else if(o.collar!==0){g.P('M352 592 L425 684 L498 592Z',o.skin,10);if(o.buttons){g.S('M425 684 V1040',7);for(const y of[760,850,940])g.E(442,y,10,10,'#fff',6);}}
  if(o.pack){g.P('M270 640 Q300 760 290 900','rgba(0,0,0,0)',0);g.L('M300 640 V840',o.pack,24);g.L('M550 640 V840',o.pack,24);}
  if(f.mid)f.mid(g);
  const hd=()=>{c.save();c.translate(425,570);c.rotate((f.tilt||0)+Math.sin(t*1.7)*.012);c.translate(-425+(f.hx||0),-570+(f.hy||0));
    if(o.hair[0]==='long')HAIR.long(g,o.hair[1]);
    for(const x of[205,645])g.E(x,385,34,46,o.skin,12); g.R(205,150,440,430,120,o.skin,14); g.clip('M205 270 Q205 150 325 150 H525 Q645 150 645 270 V460 Q645 580 525 580 H325 Q205 580 205 460Z',()=>{c.fillStyle='rgba(120,60,110,.18)';c.fill(new Path2D('M205 150 h110 q-60 220 40 430 h-150z'));});
    if(o.hair[0]==='long'){g.P('M205 330 Q196 160 425 150 Q654 160 645 330 Q600 210 500 206 Q425 250 350 206 Q250 210 205 330Z',o.hair[1],11);}
    if(o.beard){g.P('M203 420 Q235 470 295 445 Q355 420 425 440 Q495 420 555 445 Q615 470 647 420 Q660 560 585 650 Q425 730 265 650 Q190 560 203 420Z',o.beard,12);if(f.face?.mouth==='o')g.E(425,535,34,30,'#7a1f2b',9);else if(f.face?.mouth==='sad'||f.face?.mouth==='flat')g.S('M372 546 Q425 514 478 546',10);else g.P('M347 520 Q425 590 503 520 Q425 545 347 520Z','#fff',9);}
    face(g,o,{...(f.face||{}),t}); if(o.beard)g.E(427,418,38,28,'#dc8a68',9);
    if(o.hair[0]!=='long')HAIR[o.hair[0]](g,o.hair[1]);
    if(o.glasses){for(const x of[338,512])g.E(x,372,72,72,null,11);g.S('M410 366 q15 -10 30 0',10);}
    c.restore();};
  if(front&&!f.handsTop){arm(g,o,-1,f.L||[215,930]);arm(g,o,1,f.R||[635,930]);}
  hd(); if(front&&f.handsTop){arm(g,o,-1,f.L||[215,930]);arm(g,o,1,f.R||[635,930]);}
  if(f.top)f.top(g); c.restore(); if(f.over)f.over(g);}
export const C={
  hero:{skin:'#f8d9b8',hair:['mess','#5a3424'],top:'#d9ecf8',stripe:'#7fb4dd',pants:'#4f86b5',shoes:'#e8564f',pom:1,buttons:1},
  care:{skin:'#e9b996',hair:['bun','#7a5a48'],top:'#e6dcc4',overall:'#3f6f8f',pants:'#3f6f8f',shoes:'#4a4e5a',glove:'#f2d13c',lash:1,browC:'#6d6f7a',lid:'#d49a78'},
  care2:{skin:'#c98d62',hair:['cap','#3f8f5a'],top:'#c9563c',overall:'#4d5f86',pants:'#4d5f86',shoes:'#5a3c28',glove:'#f2d13c'},
  miner:{skin:'#e9b48d',hair:['helmet','#f7c531'],top:'#d9552f',overall:'#5b6b85',pants:'#5b6b85',shoes:'#7a4a2c',beard:'#c98b45',browC:'#9c6327'},
  boss:{skin:'#e0a77e',hair:['hat','#4a3a5e'],top:'#4a4f7c',suit:'#c8413a',pants:'#3a3f66',shoes:'#22202c',browC:'#3a2a22'},
  mom:{skin:'#f3c9a5',hair:['long','#a8472e'],top:'#e08a3c',pants:'#f3c9a5',shoes:'#8c3b55',skirt:1,lash:1},
  dad:{skin:'#e8b48c',hair:['short','#2e2430'],top:'#6fae7a',pants:'#6b5a4a',shoes:'#3f2f28',glasses:1},
  kid:{skin:'#f8d9b8',hair:['pony','#d99a35'],top:'#d95d8a',pants:'#4a6fb0',shoes:'#f2f2f2',pack:'#3f8f86',lash:1},
  kid2:{skin:'#a86e48',hair:['curly','#2a1d22'],top:'#f2b63d',pants:'#3f6f5a',shoes:'#d9452f',pack:'#c2433a'},
  nurse:{skin:'#c98d62',hair:['bun','#3a2430'],top:'#f4fbff',pants:'#c98d62',shoes:'#fff',skirt:1,lash:1},
  gran:{skin:'#f1cdb0',hair:['bun','#d9d6de'],top:'#8a6fb5',pants:'#f1cdb0',shoes:'#6b4a3a',skirt:1,glasses:1},
  punk:{skin:'#f3c9a5',hair:['curly','#e0702e'],top:'#3a87a8',pants:'#34406b',shoes:'#fff'},
  swim:{skin:'#e8b48c',hair:['bald','#5a3a28'],top:'#e8b48c',pants:'#e8b48c',shoes:'#e8b48c',collar:0,beard:'#5a3a28'}};
export const PROP={
  vac:(g,x,y,rot=0,s=1)=>g.at(x,y,rot,s,s,()=>{g.L('M0 -560 L0 -150','#c9d0d8',22);g.P('M-34 -590 Q0 -630 34 -590 L20 -520 H-20Z','#3a3f4c',11);g.P('M-62 -430 Q0 -500 62 -430 L78 -130 H-78Z','#d5452f',13);g.S('M-34 -400 Q0 -430 34 -400 M-44 -190 H44',8);g.P('M-120 -20 Q-110 -140 0 -140 Q110 -140 120 -20Z','#8c2f2a',13);g.R(-96,-76,60,30,12,'#ffe9a8',8);}),
  mower:(g,x,y,rot=0,s=1)=>g.at(x,y,rot,s,s,()=>{g.L('M-40 -110 L-330 -470','#c9d0d8',20);g.L('M-380 -470 L-300 -490','#3a3f4c',26);g.P('M-170 -50 Q-160 -170 0 -175 Q170 -170 190 -50Z','#e08a1f',13);g.R(-70,-240,130,80,18,'#3a3f4c',12);for(const a of[-130,140]){g.E(a,-36,48,48,'#2b2d36',11);g.E(a,-36,17,17,'#c9d0d8',7);}}),
  suitcase:(g,x,y,c='#a5643c',s=1)=>g.at(x,y,0,s,s,()=>{g.S('M-34 -8 V-44 H34 V-8',16);g.R(-105,-8,210,150,20,c,13);g.S('M-60 -8 V142 M60 -8 V142',9);}),
  sofa:(g,x,y,s=1)=>g.at(x,y,0,s,s,()=>{g.P('M-430 -330 Q-430 -400 -360 -400 H360 Q430 -400 430 -330 V-120 H-430Z','#e08a2f',15);g.R(-400,-190,800,130,30,'#eda24a',13);g.S('M0 -190 V-62',10);for(const a of[-1,1])g.R(a>0?380:-500,-270,120,230,44,'#d07a22',14);g.S('M-400 -40 v40 M400 -40 v40',26);}),
  book:(g,x,y,s=1)=>g.at(x,y,0,s,s,()=>{g.P('M0 20 Q-90 -30 -190 0 V-150 Q-90 -180 0 -130 Q90 -180 190 -150 V0 Q90 -30 0 20Z','#a83a32',12);g.P('M0 0 Q-80 -44 -170 -18 V-150 Q-80 -176 0 -130Z M0 0 Q80 -44 170 -18 V-150 Q80 -176 0 -130Z','#fbf3dc',9);g.S('M-140 -110 q50 -14 110 6 M-140 -76 q50 -14 110 6 M36 -104 q50 -20 104 -8 M36 -70 q50 -20 104 -8',6,'#8a7a5a');})};
