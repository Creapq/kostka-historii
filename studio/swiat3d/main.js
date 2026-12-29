import {loadPlate,renderScene,pencil,eraser,txt,out,O,W,H,G} from './engine.js';import * as FILM from '/film/ujecia.js';import {wyszukiwarka,szyld} from './seria.js';
const d=await (await fetch('/robocze/words.json')).json(),L=(await (await fetch('/film/script.txt')).text()).split('\n').filter(l=>l.trim()).map(l=>l.split(/\s+/).filter(Boolean));
const EMPH=new Set(d.emfaza||[]);await document.fonts.load('700 40px Pop');
const st=[];let k=0;for(const l of L){st.push(k);k+=l.length;}const LEAD=.10;
const at=(l,w=0)=>Math.max(0,d.words[st[l]+w].t-(l||w?LEAD:0));const END=d.speech_end+(d.tail??1.7);
const S=FILM.build(at,END);S.forEach((s,i)=>{s.dur=(S[i+1]?.t0??END)-s.t0;if(s.revealPlate){s.plate2=s.plate;s.plate=s.revealPlate;}if(s.mixPlate)s.plate2=s.mixPlate;});
// napisy po 1–2 słowa
const caps=[];for(let i=0;i<d.words.length;){const a=d.words[i],b=d.words[i+1];const lineEnd=st.includes(i+1);const pair=b&&!lineEnd&&!/[.,…]$/.test(a.w)&&(a.w+b.w).length<=14;const n=pair?2:1;caps.push({ws:d.words.slice(i,i+n),i,t:a.t});i+=n;}caps.forEach((c,i)=>c.end=Math.min(caps[i+1]?.t??9e9,c.ws.at(-1).end+.35));
const l0=FILM.LAJK?FILM.LAJK(at):null,LIKE=l0==null?null:[l0,l0+2],[LX,LY]=FILM.LAJK_GDZIE||[215,1000];if(!S.length)throw Error('build() nie zwrócił ujęć');S.forEach((s,i)=>{if(s.dur<=0)throw Error(`ujęcie ${i} (${s.plate}) ma czas ${s.dur}`);});
function like(T){if(!LIKE)return;const t=T-LIKE[0],D=LIKE[1]-LIKE[0];if(t<0||t>D)return;const k=Math.min(1,t/.18),q=Math.min(1,(D-t)/.15),b=1+(1-k)*-.6+Math.sin(k*3.14)*.2,s=b*q*1.25;O.save();O.translate(LX,LY);O.rotate(-.08+Math.sin(t*9)*.07);O.scale(s,s);const g=G();g.E(0,0,118,118,'#ff4d4d',13);g.P('M-62 -10 h30 v66 h-30z','#fff',9);g.P('M-26 -8 Q2 -36 -2 -74 Q26 -82 26 -48 Q26 -30 18 -14 H54 Q70 -10 62 8 Q68 20 57 28 Q60 42 48 46 Q46 58 32 58 H-26Z','#fff',9);O.restore();txt('ZOSTAW',LX,LY+194,52,{scale:s,lw:.28});txt('LAJKA',LX,LY+266,52,{scale:s,lw:.28,fill:'#ffd23f'});}
function caption(T){const c=caps.find(c=>T>=c.t-.04&&T<c.end);if(!c)return;const k=Math.min(1,(T-c.t+.04)/.10),s=.8+.2*k+Math.sin(k*3.14)*.08;const ws=c.ws.map((w,j)=>[w.w.replace(/[.,…]+$/,'').toUpperCase(),EMPH.has(c.i+j)]);let size=112;O.font=`700 ${size}px Pop`;const sp=30;let w=ws.reduce((a,[x])=>a+O.measureText(x).width,0)+sp*(ws.length-1);if(w>940){size*=940/w;O.font=`700 ${size}px Pop`;w=940;}
  O.save();O.translate(W/2,1395);O.scale(s,s);let x=-w/2;for(const[t,e]of ws){O.font=`700 ${size}px Pop`;const m=O.measureText(t).width;txt(t,x,0,size,{align:'left',fill:e?'#ffd23f':'#fff',lw:.26});x+=m+sp*(size/112);}O.restore();}
export const FPS=30,N=Math.ceil(END*FPS);
async function frame(f){const T=f/FPS;let i=S.length-1;while(i>0&&T<S[i].t0-1e-4)i--;const s=S[i],t=T-s.t0,u=t/s.dur;await loadPlate(s.plate);if(s.plate2)await loadPlate(s.plate2);
  const p=await loadPlate(s.plate);if(s.map&&!s.P){const j=p.j,r=j.rot,q=s.map.map((v,a)=>v-j.loc[a]);const c=[0,1,2].map(a=>r[0][a]*q[0]+r[1][a]*q[1]+r[2][a]*q[2]);s.P=[.5+c[0]/-c[2]/p.tan/p.asp/2,.5-c[1]/-c[2]/p.tan/2];}
  const sc=s.map?{...s,cam:(a,b)=>s.cam(a,b,s.P)}:s;const r=renderScene(sc,t,u,T);
  const g=O.createRadialGradient(W/2,H*.48,H*.32,W/2,H*.5,H*.66);g.addColorStop(0,'rgba(10,6,24,0)');g.addColorStop(1,'rgba(10,6,24,.42)');O.fillStyle=g;O.fillRect(0,0,W,H);
  if(s.over)s.over(t,u,s);if(s.szyld)szyld(t-(s.szyld[2]||0),s.szyld[0],s.szyld[1]);if(s.haslo)wyszukiwarka(t,...s.haslo);
  for(const[k,[x,y]]of r.tips){if(k==='pencil'&&!s.noTips)pencil(x,y,s.pencilS||1.15,Math.sin(t*38));if(k==='eraser')eraser(x,y,s.eraserS||1,Math.sin(t*36),t);}
  like(T);if(!s.bezNapisow)caption(T);return s.plate;}
window.F={N,FPS,END,frame:async(f,q=.95)=>{await frame(f);return out.toDataURL('image/jpeg',q);},shots:S.map(s=>[s.t0,s.dur,s.plate,s.id||s.plate]),muzyka:FILM.MUZYKA(at,END),tla:[...new Set(S.flatMap(s=>[s.plate,s.plate2].filter(Boolean)))],sfx:S.flatMap(s=>(s.sfx||[]).map(([t,n,g,D])=>({t:s.t0+t,type:n,gain:g||0,dur:D?Math.min(D,s.dur-t):undefined}))),ready:1};
