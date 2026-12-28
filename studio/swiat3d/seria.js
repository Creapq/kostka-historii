// Stałe elementy serii: globus z pinezką na początku, szyld miejsca i pasek wyszukiwania na końcu.
import {O,W,txt} from './engine.js';
import {K} from './puppet.js';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=x=>{x=cl(x);return x*x*(3-2*x);};
const SWIAT=await (await fetch('/silnik/swiat.json')).json(); // Natural Earth 1:110m, domena publiczna: [kraj, [wielokąty [lon,lat]]]
const mix=(a,b,t)=>{const h=c=>[1,3,5].map(i=>parseInt(c.substr(i,2),16)),x=h(a),y=h(b);return`rgb(${x.map((v,i)=>v+(y[i]-v)*t|0)})`;};
const rad=(g,x,y,r,...s)=>{const q=g.createRadialGradient(x,y,0,x,y,r);s.forEach(([o,c])=>q.addColorStop(o,c));return q;};
// globus na mosiężnej podstawce, w układzie postaci (stopy podstawki na y=1500). Do pola custom aktora.
// o: {lon,lat} środek widoku, cel:[lon,lat] miejsce pinezki, pin 0..1 (spada i staje), kraj: nazwa po angielsku do podświetlenia
export function globus(g,o){const c=g.ctx,x=425,y=700,r=o.r||500,D=Math.PI/180,sl=Math.sin(o.lat*D),co=Math.cos(o.lat*D);
  const P=(a,b)=>{const l=(a-o.lon)*D,f=b*D,cf=Math.cos(f);return[x+r*cf*Math.sin(l),y-r*(co*Math.sin(f)-sl*cf*Math.cos(l)),sl*Math.sin(f)+co*cf*Math.cos(l)];};
  c.save();c.fillStyle='rgba(8,6,20,.45)';c.beginPath();c.ellipse(x,1492,360,44,0,0,7);c.fill();c.restore();
  g.P(`M${x-250} 1500 Q${x-240} 1420 ${x-60} 1404 V${y+r+30} H${x+60} V1404 Q${x+240} 1420 ${x+250} 1500Z`,'#d8a648',14);g.S(`M${x-190} 1462 Q${x} 1430 ${x+190} 1462`,8,'rgba(255,255,255,.55)');
  c.save();c.lineCap='round';for(const[w,q]of[[62,K],[36,'#d8a648'],[8,'#fff0b8']]){c.strokeStyle=q;c.lineWidth=w;c.beginPath();c.arc(x,y,r+34,-1.15,Math.PI-.75);c.stroke();}c.restore();
  c.save();c.beginPath();c.arc(x,y,r,0,7);c.fillStyle=rad(c,x-r*.35,y-r*.4,r*1.6,[0,'#7fd2ee'],[.5,'#3a97cc'],[1,'#1b4f8a']);c.fill();c.clip();
  c.strokeStyle='rgba(255,255,255,.16)';c.lineWidth=4;for(let a=-180;a<180;a+=20){c.beginPath();for(let b=-88;b<=88;b+=4){const q=P(a,b);q[2]>0?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]);}c.stroke();}
  for(const[n,L]of SWIAT)for(const w of L){let any=0;const p=w.map(([a,b])=>{const q=P(a,b);if(q[2]>0)any=1;else{const d=Math.hypot(q[0]-x,q[1]-y)||1;q[0]=x+(q[0]-x)/d*r*1.02;q[1]=y+(q[1]-y)/d*r*1.02;}return q;});if(!any)continue;c.beginPath();p.forEach((q,k)=>k?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));c.closePath();const kr=n===o.kraj;c.fillStyle=kr?'#f2b63d':n==='Antarctica'?'#eef6fb':['#7fbf5c','#93c966','#6fb255','#a5cf74'][n.length%4];c.fill();c.strokeStyle=kr?K:'rgba(23,40,30,.6)';c.lineWidth=kr?8:4;c.lineJoin='round';c.stroke();}
  c.fillStyle=rad(c,x-r*.4,y-r*.45,r*1.8,[0,'rgba(255,248,225,.34)'],[.42,'rgba(255,255,255,0)'],[1,'rgba(12,8,40,.62)']);c.fillRect(x-r,y-r,r*2,r*2);c.restore();g.E(x,y,r,r,null,15);
  if(o.cel&&o.pin>0){const q=P(...o.cel);if(q[2]>0){const k=cl(o.pin),py=q[1]-420*(1-k)**2;c.save();c.translate(q[0],py);c.scale(o.pinS||1,o.pinS||1);c.fillStyle='rgba(0,0,0,.3)';c.beginPath();c.ellipse(12,6,40,13,0,0,7);c.fill();g.P('M0 0 C-18 -56 -70 -86 -70 -142 A70 70 0 0 1 70 -142 C70 -86 18 -56 0 0Z','#e5283a',12);g.E(0,-142,27,27,'#fff',9);c.restore();}}}
// kręcenie: widok w chwili t, zatrzymuje się na celu po D sekundach
export const obrot=(t,cel,D=1.5)=>{const q=1-(1-cl(t/D))**2.4;return{lon:cel[0]-760*(1-q),lat:(cel[1]+8)*q+18*(1-q)};};
export function szyld(t,nazwa,pod,y=330){const k=ss(t/.18);if(k<=0)return;let r=128;O.font=`700 ${r}px Pop`;const w=O.measureText(nazwa).width;if(w>960)r*=960/w;txt(nazwa,W/2,y,r,{scale:k*(1+.12*Math.sin(Math.min(1,t/.3)*Math.PI)),lw:.26});const q=ss((t-.25)/.2);if(pod&&q>0)txt(pod,W/2,y+r*.5+50,56,{fill:'#ffd23f',lw:.28,alpha:q});}
// pasek wyszukiwania: hasło wpisuje się od chwili od przez D sekund
export function wyszukiwarka(t,haslo,od=0,D=1.2,y=480){const k=ss((t-od+.35)/.22);if(k<=0)return;const n=Math.round(haslo.length*cl((t-od)/D));O.save();O.translate(W/2,y);O.scale(k,k);O.fillStyle='rgba(8,6,20,.35)';O.beginPath();O.roundRect(-480,-62,964,156,78);O.fill();O.beginPath();O.roundRect(-484,-78,968,156,78);O.fillStyle='#fff';O.fill();O.strokeStyle=K;O.lineWidth=13;O.stroke();O.strokeStyle='#3a74c9';O.lineWidth=12;O.lineCap='round';O.beginPath();O.arc(-408,-6,24,0,7);O.stroke();O.beginPath();O.moveTo(-390,13);O.lineTo(-368,36);O.stroke();O.font='700 56px Pop';O.textAlign='left';O.textBaseline='middle';const q=Math.min(1,770/O.measureText(haslo).width);O.translate(-338,4);O.scale(q,q);O.fillStyle=K;const tx=haslo.slice(0,n);O.fillText(tx,0,0);if(n<haslo.length||Math.floor(t*2.6)%2===0)O.fillRect(O.measureText(tx).width+7,-34,6,66);O.restore();}
