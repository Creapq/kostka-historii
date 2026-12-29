// Kreska: silnik ujęć. Film to lista ujęć zwracana przez FILM(at,KONIEC) w projects/<p>/film.js. Opis pól: README.md
let g;const CW=1100,CH=1240,ca=mk(CW,CH),cb=mk(CW,CH),q6=mk(180,320),q6b=mk(180,320);
const SW={ // światło na postaciach dla każdej palety
 0:{d:[-1,-.9],rim:'#fff3bd',ra:.85,r0:9.5,r1:20,sh:'rgba(60,40,110,.30)',tint:null},
 1:{d:[-.2,-1],rim:'#c9dcea',ra:.5,r0:9.5,r1:18,sh:'rgba(30,45,80,.35)',tint:'rgba(78,102,132,.36)'},
 2:{d:[-.75,-1],rim:'#a9ffe9',ra:.95,r0:1,r1:13,sh:'rgba(0,6,20,.55)',tint:'rgba(10,30,54,.50)'},
 3:{d:[1,-.8],rim:'#ffd79a',ra:.95,r0:9.5,r1:21,sh:'rgba(60,20,80,.38)',tint:'rgba(150,70,90,.18)'},
 4:{d:[-.8,-1],rim:'#ffffff',ra:.75,r0:9.5,r1:19,sh:'rgba(50,80,130,.28)',tint:'rgba(150,185,225,.12)'},
 5:{d:[1,-.5],rim:'#ff9a3a',ra:1,r0:1,r1:16,sh:'rgba(20,0,10,.55)',tint:'rgba(70,14,20,.40)'}};
// postać malowana osobno, potem oświetlona: cień własny od strony ciemnej, jasna krawędź od światła
function oswietl(g,i,x,y,s,rysuj,cien,odb){const a=ca.getContext('2d'),b=cb.getContext('2d'),l=SW[i],AX=CW/2,AY=CH-90;a.setTransform(1,0,0,1,0,0);a.globalCompositeOperation='source-over';a.clearRect(0,0,CW,CH);a.translate(AX,AY);a.scale(s,s);rysuj(a);a.setTransform(1,0,0,1,0,0);const as=Math.abs(s);
 if(cien){g.save();g.translate(x,y);g.scale(1.15,.20);g.fillStyle=rg(g,0,0,165*as,'rgba(5,12,24,.55)','rgba(5,12,24,0)');g.beginPath();g.arc(0,0,170*as,0,7);g.fill();g.restore()}
 const pas=(d,d0,d1,col)=>{b.setTransform(1,0,0,1,0,0);b.globalCompositeOperation='source-over';b.clearRect(0,0,CW,CH);b.drawImage(ca,-d[0]*d0,-d[1]*d0);b.globalCompositeOperation='destination-out';b.drawImage(ca,-d[0]*d1,-d[1]*d1);b.globalCompositeOperation='destination-in';b.drawImage(ca,0,0);b.globalCompositeOperation='source-in';b.fillStyle=col;b.fillRect(0,0,CW,CH)};
 a.globalCompositeOperation='source-atop';if(l.tint){a.fillStyle=l.tint;a.fillRect(0,0,CW,CH)}
 pas([-l.d[0],-l.d[1]],7*as,30*as,l.sh);a.drawImage(cb,0,0);
 pas(l.d,l.r0*as,l.r1*as,l.rim);a.globalAlpha=l.ra;a.drawImage(cb,0,0);a.globalAlpha=1;
 if(odb&&l.tint)for(const[m,ex,ey,rx,ry,px,py,pr_,lid]of odb){a.setTransform(m);a.save();a.beginPath();a.ellipse(ex,ey,rx-3,Math.max(1,ry-3),0,0,7);a.clip();if(lid>.02){a.beginPath();a.rect(ex-60,ey-ry+ry*2*lid+6,120,200);a.clip()}a.beginPath();a.rect(ex-60,ey-60,120,120);a.moveTo(px+pr_+1.5,py);a.arc(px,py,pr_+1.5,0,2*PI,true);a.fillStyle=i==2?'rgba(232,255,250,.78)':i==5?'rgba(255,232,205,.7)':'rgba(236,245,252,.5)';a.fill('evenodd');a.fillStyle='#fff';a.beginPath();a.arc(px-pr_*.36,py-pr_*.4,pr_*.34,0,7);a.fill();a.restore()}
 a.setTransform(1,0,0,1,0,0);a.globalCompositeOperation='source-over';g.drawImage(ca,x-AX,y-AY)}
// ---------- pogoda i powietrze
let krople,pyl,liscie,mgla,ziarno;
function przygotuj(){seed(9);krople=[...Array(420)].map(()=>[R(),R(),rr(.6,1.5),R()]);pyl=[...Array(60)].map(()=>[rr(0,W),rr(200,1850),rr(2,6),R()*7,rr(8,30)]);liscie=[...Array(18)].map(()=>[R(),R(),R()*7,rr(.7,1.4)]);
 mgla=mk(1600,520);{const q=mgla.getContext('2d');q.filter='blur(34px)';for(let k=0;k<54;k++){const x=rr(0,1600),y=rr(150,400);for(const o of[-1600,0,1600]){q.fillStyle=`rgba(190,215,220,${rr(.10,.26)})`;q.beginPath();q.ellipse(x+o,y,rr(120,300),rr(26,70),0,0,7);q.fill()}}}
 ziarno=[0,1,2].map(()=>{const c=mk(720,1280),q=c.getContext('2d'),d=q.createImageData(720,1280);for(let i=0;i<d.data.length;i+=4){const v=R()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=255}q.putImageData(d,0,0);return c})}
const POGODA={
 deszcz(g,t){g.lineCap='round';krople.forEach(([a,b,k,o])=>{const q=(b+t*1.25*k)%1,y=q*2200-140,x=((a+1-q*.10)%1)*1200-60,l=44*k;g.strokeStyle=`rgba(222,236,246,${.16+.24*o})`;g.lineWidth=1.4+1.9*(k-.5);g.beginPath();g.moveTo(x,y);g.lineTo(x-l*.16,y+l);g.stroke()})},
 snieg(g,t){krople.slice(0,240).forEach(([a,b,k,o])=>{const q=(b+t*.13*k)%1,y=q*2100-90,x=((a+.05*Math.sin(t*1.1+o*9))%1)*1200-60;g.fillStyle=`rgba(255,255,255,${.45+.5*o})`;g.beginPath();g.arc(x,y,2+4.5*(k-.5),0,7);g.fill()})},
 pyl(g,t){for(const[x,y,r,p,s]of pyl){const a=.35+.35*Math.sin(t*2+p),X=(x+t*s+20*Math.sin(t+p))%W,Y=y-20*Math.sin(t*.8+p);g.fillStyle=rg(g,X,Y,r*2.6,`rgba(255,252,210,${a})`,'rgba(255,252,210,0)');g.fillRect(X-r*3,Y-r*3,r*6,r*6)}},
 iskry(g,t){g.save();g.globalCompositeOperation='lighter';for(const[x,y,r,p,s]of pyl){const q=((y/1900)+t*(.10+s*.006))%1,Y=1950-q*2000,X=x+60*Math.sin(t*1.3+p)+q*50;g.fillStyle=rg(g,X,Y,r*3.4,`rgba(255,200,90,${.9*(1-q)})`,'rgba(255,90,20,0)');g.fillRect(X-r*4,Y-r*4,r*8,r*8)}g.restore()},
 popiol(g,t){for(const[x,y,r,p,s]of pyl){const q=((y/1900)+t*(.05+s*.002))%1;g.fillStyle=`rgba(60,48,52,.65)`;g.save();g.translate((x+40*Math.sin(t+p)+W)%W,q*2000-40);g.rotate(t+p);g.fillRect(-r,-r*.5,r*2,r);g.restore()}},
 liscie(g,t){for(const[a,b,c,d]of liscie){const u=(b+t*.10*c)%1,x=((a+u*-.5+1)%1)*1200-60+30*Math.sin(t*2+d),y=u*2000-50;g.save();g.translate(x,y);g.rotate(d+t*2);g.scale(1,Math.sin(t*4+d)*.6+.6);g.fillStyle='#b98f45';g.strokeStyle='#4c4530';g.lineWidth=3;g.beginPath();g.moveTo(-13,0);g.quadraticCurveTo(0,-10,13,0);g.quadraticCurveTo(0,10,-13,0);g.fill();g.stroke();g.restore()}},
 mgla(g,t){g.globalAlpha=.75;const x=-((t*62+900)%1600);for(const o of[0,1600])g.drawImage(mgla,x+o-200,1480);g.globalAlpha=1}};
// ---------- miejsca: warstwy malowane raz i trzymane w pamięci (najwyżej 3 miejsca naraz)
const MIEJSCA={},_cache=new Map();
function miejsceWarstwy(n,i,o){const key=n+i+JSON.stringify(o||{});let v=_cache.get(key);if(v){_cache.delete(key);_cache.set(key,v);return v}
 if(!MIEJSCA[n])throw Error('nie ma miejsca '+n);seed(77);v=MIEJSCA[n](M[i],i,o||{});v.forEach(l=>{if(l.rys){l.c=layer(l.rys);if(l.rozmycie){const d=mk(BW,BH),q=d.getContext('2d');q.filter=`blur(${l.rozmycie}px)`;q.drawImage(l.c,0,0);l.c=d}}});_cache.set(key,v);while(_cache.size>3)_cache.delete(_cache.keys().next().value);return v}
// ---------- jedno ujęcie
function kamera(s,t,u){const[a,b]=s.kam||[[0,0,1.02],[0,0,1.10]],e=s.kamStop?ss(u/s.kamStop):u*(2-u)*.6+u*.4;let x=lp(a[0],b[0],e),y=lp(a[1],b[1],e),z=lp(a[2],b[2],e);x+=2.5*Math.sin(t*1.3);y+=2*Math.sin(t*1.7+1);
 for(const[t0,sila=1]of s.wstrzas||[]){const q=t-t0;if(q>0){const k=Math.exp(-q*3)*sila;x+=26*k*Math.sin(q*83);y+=22*k*Math.sin(q*71)}}
 for(const[t0,ile=.12]of s.doskok||[])z+=ile*ss((t-t0)/.12);return{x,y,z}}
function ujecie(g,s,t,u,T){const i=NASTROJ[s.nastroj];if(i===undefined)throw Error('zły nastrój '+s.nastroj);const C=kamera(s,t,u),L=miejsceWarstwy(s.miejsce,i,s.opcje),osY=s.osY||.62;
 const lay=(f,fn)=>{g.save();const z=1+(C.z-1)*f;g.translate(W*.5,H*osY);g.scale(z,z);g.translate(-W*.5-C.x*f,-H*osY-C.y*f);fn();g.restore()};
 g.globalAlpha=1;g.globalCompositeOperation='source-over';g.fillStyle=M[i].sky[0];g.fillRect(0,0,W,H);
 for(const l of L)if(!l.przed)lay(l.k,()=>{if(l.c)g.drawImage(l.c,-OX,-OY);if(l.zywe)l.zywe(g,t+(s.czas0||0),T)});
 lay(1,()=>{if(s.rys)s.rys(g,t,u,i);
  const A=(s.aktorzy||[]).map((a,n)=>({...a,n})).sort((a,b)=>(a.y||1735)-(b.y||1735));
  const mr=q=>{const v=(T+q*1.37)%3.4;return v>3.26};
  for(const a of A){if(a.od>t||a.doT<t)continue;const kto=typeof a.kto=='string'?OBSADA[a.kto]:a.kto;if(!kto)throw Error('nie ma w obsadzie '+a.kto);let P=poza(a.mina,a.gest);for(const[t0,mina,gest]of a.zmiany||[])P=mixP(P,poza(mina,gest||a.gest),ss((t-t0)/.16));if(a.patrz){P.lx=a.patrz[0];P.ly=a.patrz[1]}if(a.poprawka)Object.assign(P,a.poprawka);
   const e=a.idzieDo?cl((t-(a.idzieOd||0))/((a.idzieKoniec??s.dur)-(a.idzieOd||0))):0,x=a.idzieDo?lp(a.x,a.idzieDo[0],e):a.x,y=a.idzieDo?lp(a.y||1735,a.idzieDo[1]??a.y??1735,e):a.y||1735,ruch=a.idzieDo&&e>0&&e<1?1:0,s0=(a.s||1)*(a.idzieDo?.[2]?lp(1,a.idzieDo[2],e):1);
   const odw=a.odwroc?-1:1,mowi=a.mowi&&(a.mowi===true||a.mowi.some(([p,q])=>t>=p&&t<q));let oczy;
   const f=q=>{q.scale(odw,1);osoba(q,kto,P,t+a.n*1.7,{mruga:mr(a.n)&&P.k<.5,idzie:ruch||a.marsz,mowi,trzyma:a.trzyma,receWolne:a.receZajete?0:1,kiwa:a.kiwa,receZaCialem:a.receZaCialem});oczy=osoba.oczy.slice()};
   if(a.cienRzucany!==0)oswietl(g,i,x,y,s0,f,1),0;else{oswietl(g,i,x,y,s0,f,0)}
   if(a.pies)0}
  for(const p of s.psy||[])oswietl(g,i,p.x,p.y||1748,p.s||1,q=>{if(p.odwroc)q.scale(-1,1);pies(q,DP[p.jak||'wesolo'],t,mr(3))},1);
  if(s.nad)s.nad(g,t,u,i)});
 for(const l of L)if(l.przed)lay(l.k,()=>{if(l.c)g.drawImage(l.c,-OX,-OY);if(l.zywe)l.zywe(g,t+(s.czas0||0),T)});
 for(const p of s.pogoda||[]){if(!POGODA[p])throw Error('nie ma pogody '+p);POGODA[p](g,T)}
 // światło całego kadru
 if(i==0||i==3){g.globalCompositeOperation='soft-light';g.fillStyle=i?lg(g,W,300,0,1500,'rgba(255,170,90,.6)','rgba(90,40,120,.25)'):lg(g,0,300,W,1500,'rgba(255,236,150,.55)','rgba(255,236,150,0)');g.fillRect(0,0,W,H);g.globalCompositeOperation='source-over'}
 const vg=s.winieta??[.20,.40,.66,.34,.18,.62][i],q=g.createRadialGradient(W/2,H*.52,H*.30,W/2,H*.52,H*.68);q.addColorStop(0,'rgba(4,8,20,0)');q.addColorStop(1,`rgba(4,8,20,${vg})`);g.fillStyle=q;g.fillRect(0,0,W,H)}
function wykoncz(g,i,f){const a=q6.getContext('2d'),b=q6b.getContext('2d');a.filter='none';a.globalCompositeOperation='source-over';a.drawImage(g.canvas,0,0,180,320);a.globalCompositeOperation='multiply';a.drawImage(q6,0,0);b.globalCompositeOperation='copy';b.filter='blur(5px)';b.drawImage(q6,0,0);g.save();g.globalCompositeOperation='screen';g.globalAlpha=[.13,.12,.30,.18,.10,.34][i];g.drawImage(q6b,0,0,W,H);g.globalCompositeOperation='overlay';g.globalAlpha=.055;g.drawImage(ziarno[f%3],0,0,W,H);g.restore()}
// ---------- napisy, lajk, film
let FILMOWE,NAPISY,CZAS=30,SLOWA,KONIEC,EMF,LAJK;
function napisyRys(g,T){const c=NAPISY.find(c=>T>=c.t-.04&&T<c.end);if(!c)return;const k=Math.min(1,(T-c.t+.04)/.10),s=.82+.18*k+Math.sin(k*PI)*.07,Y=FILMOWE.napisyY||330;let r=104;g.font=`${r}px P`;const sp=28,ws=c.ws.map((w,j)=>[w.w.replace(/[.,…!?:;]+$/,''),EMF.has(c.i+j)]);let w=ws.reduce((a,[x])=>a+g.measureText(x).width,0)+sp*(ws.length-1);if(w>930){r*=930/w;w=930;g.font=`${r}px P`}
 g.save();g.translate(W/2,Y);g.scale(s,s);let x=-w/2;for(const[tx,e]of ws){g.font=`${r}px P`;const m=g.measureText(tx).width;g.save();g.shadowColor='rgba(4,8,20,.55)';g.shadowBlur=18;g.shadowOffsetY=6;napis(g,tx,x+m/2,0,r,'#fff',.26,'#0d1424');g.restore();napis(g,tx,x+m/2,0,r,e?(FILMOWE.kolorNapisu||'#ffd23f'):'#fff',0);x+=m+sp*(r/104)}g.restore()}
function lajkRys(g,T){if(LAJK==null)return;const t=T-LAJK,D=2;if(t<0||t>D)return;const k=Math.min(1,t/.18),q=Math.min(1,(D-t)/.15),s=(1+(1-k)*-.6+Math.sin(k*PI)*.2)*q*1.1;g.save();g.translate(FILMOWE.lajkX||200,FILMOWE.lajkY||820);g.rotate(-.08+Math.sin(t*9)*.07);g.scale(s,s);el(g,0,0,104,104,'#ff4d4d',12);const p=(d,l)=>{const q=new Path2D(d);g.fillStyle='#fff';g.fill(q);g.strokeStyle=LN;g.lineWidth=l;g.lineJoin='round';g.stroke(q)};p('M-62 -10 h30 v66 h-30z',8);p('M-26 -8 Q2 -36 -2 -74 Q26 -82 26 -48 Q26 -30 18 -14 H54 Q70 -10 62 8 Q68 20 57 28 Q60 42 48 46 Q46 58 32 58 H-26Z',8);napis(g,'ZOSTAW',0,146,46);napis(g,'LAJKA',0,200,46,'#ffd23f');g.restore()}
async function start(d){ // d: {words,linie,emfaza:[numery słów]}
 g=document.getElementById('c').getContext('2d');await document.fonts.load('40px P');await document.fonts.load('40px Szeryf');await document.fonts.load('40px Pedzel');przygotuj();SLOWA=d.words.words;const st0=[];let k=0;for(const l of d.linie){st0.push(k);k+=l.length}if(k!=SLOWA.length)throw Error(`script.txt ma ${k} słów, a words.json ${SLOWA.length}`);
 const at=(l,w=0)=>{const q=SLOWA[st0[l]+w];if(!q)throw Error(`nie ma słowa ${l}:${w}`);return l||w?Math.max(0,q.t-.08):0};KONIEC=d.words.speech_end+(d.words.tail??1.2);
 FILMOWE=FILM(at,KONIEC);const S=FILMOWE.ujecia;S.forEach((s,i)=>{s.dur=(S[i+1]?S[i+1].t:KONIEC)-s.t;if(s.dur<=0)throw Error(`ujęcie ${i} (${s.id}) ma czas ${s.dur}`)});LAJK=FILMOWE.lajk;
 EMF=new Set(d.emfaza);NAPISY=[];for(let i=0;i<SLOWA.length;){const a=SLOWA[i],b=SLOWA[i+1],para=b&&!st0.includes(i+1)&&!/[.,…!?:]$/.test(a.w)&&(a.w+b.w).length<=15,n=para?2:1;NAPISY.push({ws:SLOWA.slice(i,i+n),i,t:a.t});i+=n}NAPISY.forEach((c,i)=>c.end=Math.min(NAPISY[i+1]?.t-.04||9e9,c.ws.at(-1).end+.35));
 const kl=t=>Math.round(t*CZAS),N=kl(KONIEC);return{N,KONIEC,ujecia:S.map((s,i)=>({id:s.id||'u'+i,frames:(S[i+1]?kl(S[i+1].t):N)-kl(s.t),t:s.t,dur:s.dur,miejsce:s.miejsce})),sfx:S.flatMap(s=>(s.sfx||[]).map(([t,n,gl=0,D])=>({t:s.t+t,type:n,gain:gl,dur:D?Math.min(D,s.dur-t):undefined}))),muzyka:FILMOWE.muzyka}}
function klatka(f,typ=.94){const T=f/CZAS,S=FILMOWE.ujecia;let n=S.length-1;while(n>0&&Math.round(S[n].t*CZAS)>f)n--;const s=S[n],t=Math.max(0,T-s.t),u=cl(t/s.dur);g.setTransform(1,0,0,1,0,0);g.filter='none';if(FILMOWE.styl=='mrok')return klatkaMrok(g,s,t,u,T,f,typ);ujecie(g,s,t,u,T);const i=NASTROJ[s.nastroj];wykoncz(g,i,f);if(s.ekran)s.ekran(g,t,u);
 if(s.przejscie=='blysk'&&t<.35){g.fillStyle=`rgba(255,246,220,${.85*Math.exp(-t*11)})`;g.fillRect(0,0,W,H)}
 if(s.przejscie=='ciemno'&&t<.4){g.fillStyle=`rgba(0,0,0,${1-ss(t/.4)})`;g.fillRect(0,0,W,H)}
 lajkRys(g,T);if(!s.bezNapisow)napisyRys(g,T);return g.canvas.toDataURL('image/jpeg',typ)}
