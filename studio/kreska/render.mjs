// node studio/kreska/render.mjs info  <projekt>                           -> projects/<p>/final.json (ujęcia i klatki) + /tmp/kreska/<p>/info.json
// node studio/kreska/render.mjs kadry <projekt> <folder> [ujęcie:0..1 …]    -> kadry próbne (bez listy: środek każdego ujęcia)
// node studio/kreska/render.mjs film  <projekt> <folder> [od] [do] [procesy] -> wszystkie klatki 00000.jpg
import {createRequire} from 'module';import fs from 'fs';import path from 'path';import os from 'os';
const HERE=import.meta.dirname,req=createRequire(import.meta.url);let pw;for(const p of['playwright','playwright-core','/opt/node22/lib/node_modules/playwright'])try{pw=req(p);break}catch{}
if(!pw)throw Error('brak playwright (npm i playwright)');
const [tryb,proj,dir,...rest]=process.argv.slice(2),P=path.resolve(HERE,'../projects',proj),czyt=f=>fs.readFileSync(path.join(P,f),'utf8');
const linie=czyt('script.txt').split('\n').filter(l=>l.trim()).map(l=>l.split(/\s+/).filter(Boolean)),words=JSON.parse(czyt('words.json'));
// żółte słowa w napisach = WIELKIE w lektor.txt
const goly=s=>s.toLowerCase().replace(/[^\p{L}\p{N}]/gu,''),lek=czyt('lektor.txt').replace(/\[[^\]]*\]/g,' ').split(/\s+/).filter(w=>goly(w));
const emfaza=lek.map((w,i)=>{const q=w.replace(/[^\p{L}]/gu,'');return q.length>1&&q===q.toUpperCase()?i:-1}).filter(i=>i>=0);if(lek.length!==linie.flat().length)console.log(`UWAGA: lektor.txt ma ${lek.length} słów, script.txt ${linie.flat().length}: żółte słowa mogą się przesunąć`);
const otworz=async()=>{const b=await pw.chromium.launch({executablePath:process.env.CHROME||undefined,args:['--allow-file-access-from-files']}),p=await b.newPage();p.on('pageerror',e=>{console.log('BŁĄD',e.stack.slice(0,900));process.exitCode=1});await p.goto('file://'+path.join(HERE,'index.html'));await p.addScriptTag({content:czyt('film.js')});const info=await p.evaluate(d=>start(d),{words,linie,emfaza});return[b,p,info]};
const [b0,p0,I]=await otworz();
if(tryb==='info'){const w=`/tmp/kreska/${proj}`;fs.mkdirSync(w,{recursive:true});fs.writeFileSync(w+'/info.json',JSON.stringify(I));fs.writeFileSync(path.join(P,'final.json'),JSON.stringify({silnik:'kreska',audio:`${proj}/mix.wav`,shots:{fps:30,width:1080,height:1920,shots:I.ujecia.map(u=>({id:u.id,frames:u.frames,miejsce:u.miejsce}))}},null,1)+'\n');console.log(I.N,'klatek',I.KONIEC.toFixed(2)+' s');I.ujecia.forEach((u,i)=>console.log(i,u.id,u.t.toFixed(2),u.dur.toFixed(2)+' s',u.miejsce));await b0.close()}
else{fs.mkdirSync(dir,{recursive:true});const od=f=>{let s=0;return I.ujecia.map(u=>[s,s+=u.frames])},Z=od();let q=[];
 if(tryb==='film'){const a=+(rest[0]||0),z=Math.min(I.N,+(rest[1]||I.N));for(let f=a;f<z;f++)q.push([f,String(f).padStart(5,'0')])}
 else for(const a of rest.length?rest:I.ujecia.map((_,i)=>i+':.5')){const[s,u]=a.split(':');for(const v of(u||'.5').split(',')){const[x,y]=Z[+s];q.push([Math.min(y-1,Math.round(x+(y-x)*+v)),`${s.padStart(2,'0')}_${v}`])}}
 const n=Math.min(q.length,tryb==='film'?+(rest[2]||os.cpus().length):4),ch=Math.ceil(q.length/n),T0=Date.now();let done=0;
 await Promise.all(Array.from({length:n},async(_,i)=>{const[b,p]=i?await otworz():[b0,p0];for(const[f,nm]of q.slice(i*ch,(i+1)*ch)){const s=await p.evaluate(([f,k])=>klatka(f,k),[f,tryb==='film'?.95:.88]);fs.writeFileSync(`${dir}/${nm}.jpg`,Buffer.from(s.split(',')[1],'base64'));if(++done%200===0)console.log(done,'/',q.length,((Date.now()-T0)/done).toFixed(0)+' ms/kl.')}await b.close()}));console.log('gotowe',done,((Date.now()-T0)/1000).toFixed(1)+' s')}
