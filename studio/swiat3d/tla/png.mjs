// Napisy, mapy i nieba jako PNG dla Blendera: node studio/swiat3d/tla/png.mjs <projekt>
// Bierze *.svg z tla/tekstury i z projects/<p>/tekstury (projekt wygrywa), zapisuje /tmp/swiat3d/<p>/tex/.
import {createRequire} from 'module';import fs from 'fs';import path from 'path';
const TU=import.meta.dirname,req=createRequire(import.meta.url);let pw;for(const p of ['playwright','playwright-core','/opt/node22/lib/node_modules/playwright'])try{pw=req(p);break;}catch{}
const proj=process.argv[2],F=path.resolve(TU,'../../projects',proj,'tekstury'),out=`/tmp/swiat3d/${proj}/tex`,svg={};fs.mkdirSync(out,{recursive:true});
for(const d of [TU+'/tekstury',F])if(fs.existsSync(d))for(const f of fs.readdirSync(d))if(f.endsWith('.svg'))svg[f.slice(0,-4)]=path.join(d,f);
const font=fs.readFileSync(path.resolve(TU,'../../public/fonts/Poppins-Bold.ttf')).toString('base64'),b=await pw.chromium.launch({executablePath:process.env.CHROME||undefined}),p=await b.newPage();
for(const[n,f]of Object.entries(svg)){const s=fs.readFileSync(f,'utf8'),m=s.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);if(!m)throw Error(f+': potrzebny viewBox="0 0 szer wys"');await p.setViewportSize({width:Math.ceil(m[1]),height:Math.ceil(m[2])});await p.setContent(`<style>@font-face{font-family:Poppins;font-weight:900;src:url(data:font/ttf;base64,${font})}body{margin:0}svg{display:block}</style>${s}`);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:`${out}/${n}.png`,omitBackground:true});}
await b.close();console.log('tekstury:',Object.keys(svg).join(' '));
