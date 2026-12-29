// Silnik swiat3d. Pliki robocze (tła, lektor z pauzami, info) leżą w /tmp/swiat3d/<projekt>/.
//   node studio/swiat3d/render.mjs info  <p>                              czasy ujęć, lista teł, final.json
//   node studio/swiat3d/render.mjs kadry <p> <folder> [ujęcie:0..1,…]      kadry próbne (bez listy: środek każdego ujęcia)
//   node studio/swiat3d/render.mjs film  <p> <folder> [procesy]           wszystkie klatki 00000.jpg; CZESC=1/4 = tylko druga z czterech części
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import os from 'os';
const TU=import.meta.dirname,req=createRequire(import.meta.url);let pw;
for(const p of ['playwright','playwright-core','/opt/node22/lib/node_modules/playwright'])try{pw=req(p);break;}catch{}
if(!pw)throw Error('brak playwright');
const [tryb,proj,dir,...rest]=process.argv.slice(2),P=path.resolve(TU,'../projects',proj),ROB=`/tmp/swiat3d/${proj}`;
const mime={'.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.ttf':'font/ttf'};
const plik=u=>{const m=[['/three/',`${TU}/node_modules/three/build/`],['/silnik/',TU+'/'],['/film/',P+'/'],['/robocze/',ROB+'/'],['/pl/',ROB+'/pl/']].find(([a])=>u.startsWith(a));return u==='/Poppins-Bold.ttf'?path.resolve(TU,'../public/fonts/Poppins-Bold.ttf'):m?path.join(m[1],path.normalize('/'+u.slice(m[0].length))):null;};
const srv=http.createServer((q,r)=>{const f=plik(decodeURIComponent(q.url.split('?')[0]));fs.readFile(f||'',(e,b)=>{if(e){r.writeHead(404);return r.end();}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(b);});}).listen(0,'127.0.0.1');
await new Promise(r=>srv.on('listening',r));const url=`http://127.0.0.1:${srv.address().port}/silnik/index.html`;
let bledy=0;const blad=(...a)=>{bledy++;console.log('BŁĄD',...a);};
const otworz=async()=>{const b=await pw.chromium.launch({executablePath:process.env.CHROME||undefined,args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>{blad(e.stack.slice(0,900));});await p.goto(url);await p.waitForFunction('window.F&&F.ready',{timeout:60000}).catch(()=>{srv.close();process.exit(1);});return[b,p];};
const [b0,p0]=await otworz(),I=await p0.evaluate('({N:F.N,END:F.END,shots:F.shots,sfx:F.sfx,muzyka:F.muzyka,tla:F.tla})');
if(tryb==='info'){fs.writeFileSync(ROB+'/info.json',JSON.stringify(I));
  const kl=I.shots.map(s=>Math.ceil(s[0]*30-1e-3)),ujecia=I.shots.map((s,i)=>({id:s[3],frames:(kl[i+1]??I.N)-kl[i],tlo:s[2]}));
  fs.writeFileSync(P+'/final.json',JSON.stringify({silnik:'swiat3d',audio:`${proj}/mix.wav`,shots:{fps:30,width:1080,height:1920,shots:ujecia}},null,1)+'\n');
  fs.writeFileSync(P+'/tla.json',JSON.stringify(I.tla)+'\n');console.log(I.N,'klatek',I.END.toFixed(2)+' s');I.shots.forEach((s,k)=>console.log(k,s[3],s[0].toFixed(2),s[1].toFixed(2)+' s',s[2]));
  const brak=I.tla.filter(n=>!fs.existsSync(`${ROB}/pl/${n}.z`));console.log('tła:',I.tla.join(' '));if(brak.length)console.log('do policzenia:',brak.join(' '));await b0.close();}
else{fs.mkdirSync(dir,{recursive:true});const q=[];
  if(tryb==='film'){const[cz,z]=(process.env.CZESC||'0/1').split('/').map(Number);for(let f=Math.floor(I.N*cz/z);f<Math.floor(I.N*(cz+1)/z);f++)q.push([f,String(f).padStart(5,'0')]);}
  else for(const a of rest.length?rest:I.shots.map((_,i)=>i+':.5')){const[s,u='.5']=a.split(':'),h=I.shots[+s];if(!h)throw Error('nie ma ujęcia '+s);for(const v of u.split(','))q.push([Math.min(I.N-1,Math.round((h[0]+h[1]*+v)*30+.5)),`${s.padStart(2,'0')}_${v}`]);}
  const n=Math.min(q.length,tryb==='film'?+(rest[0]||os.cpus().length):3),ile=Math.ceil(q.length/n),T0=Date.now();let gotowe=0;
  await Promise.all(Array.from({length:n},async(_,i)=>{const[b,p]=i?await otworz():[b0,p0];for(const[f,nm]of q.slice(i*ile,(i+1)*ile)){try{const s=await p.evaluate(([f,k])=>F.frame(f,k),[f,tryb==='film'?.95:.88]);fs.writeFileSync(`${dir}/${nm}.jpg`,Buffer.from(s.split(',')[1],'base64'));}catch(e){blad(nm,String(e).slice(0,400));}if(++gotowe%200===0)console.log(gotowe,'/',q.length,((Date.now()-T0)/gotowe).toFixed(0)+' ms/kl.');}await b.close();}));
  console.log('gotowe',gotowe,((Date.now()-T0)/1000).toFixed(1)+' s');}
srv.close();process.exit(bledy?1:0);
