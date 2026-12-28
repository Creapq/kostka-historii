import fs from 'fs'; import {geoConicConformal,geoPath} from 'd3-geo'; import * as topo from 'topojson-client';
const w=JSON.parse(fs.readFileSync('node_modules/world-atlas/countries-50m.json')); const C=topo.feature(w,w.objects.countries).features;
const pr=geoConicConformal().parallels([49,65]).rotate([112,0]).center([0,57]).scale(1150).translate([800,900]); const P=geoPath(pr);
const can=C.find(c=>c.properties.name==='Canada'); const [kx,ky]=pr([-129.48,55.46]); console.log('kitsault',kx,ky);
let s=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1600" width="1600" height="1600"><defs><clipPath id="c"><rect x="40" y="40" width="1520" height="1520"/></clipPath></defs><rect width="1600" height="1600" fill="#efe3c4"/><g clip-path="url(#c)"><rect x="40" y="40" width="1520" height="1520" fill="#a9cfd3"/>`;
for(const c of C){const d=P(c); if(d) s+=`<path d="${d}" fill="${c===can?'#f2c25b':'#e6d6ae'}" stroke="#3a2a22" stroke-width="${c===can?5:3}"/>`;}
for(let i=0;i<9;i++) s+=`<path d="M${40+i*190} 40 V1560 M40 ${40+i*190} H1560" stroke="#3a2a22" stroke-opacity=".10" stroke-width="2"/>`;
s+=`</g><rect x="40" y="40" width="1520" height="1520" fill="none" stroke="#3a2a22" stroke-width="7"/><text x="${kx+190}" y="${ky+20}" font-family="Poppins" font-weight="900" font-size="84" letter-spacing="8" fill="#7a4a1c">KANADA</text></svg>`;
fs.writeFileSync('svg/map.svg',s);
const sky=(n,st,ex='')=>fs.writeFileSync(`svg/${n}.svg`,`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="1600" height="1000"><defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">${st.map(([o,c])=>`<stop offset="${o}" stop-color="${c}"/>`).join('')}</linearGradient><filter id="b"><feGaussianBlur stdDeviation="14"/></filter></defs><rect width="1600" height="1000" fill="url(#g)"/>${ex}</svg>`);
let r=5;const R=()=>(r=(r*16807)%2147483647)/2147483647;
sky('sky_night',[[0,'#0a1238'],[.55,'#1d2f6e'],[.85,'#3f5aa8'],[1,'#6f7fc4']],Array.from({length:240},()=>`<circle cx="${R()*1600}" cy="${R()*800}" r="${.7+R()*1.8}" fill="#fff" opacity="${.4+R()*.6}"/>`).join(''));
const cl=(x,y,s,o)=>`<g transform="translate(${x} ${y}) scale(${s})" fill="#fff" opacity="${o}" filter="url(#b)"><ellipse cx="0" cy="0" rx="130" ry="34"/><ellipse cx="-50" cy="-28" rx="60" ry="42"/><ellipse cx="40" cy="-38" rx="72" ry="52"/></g>`;
sky('sky_day',[[0,'#3f97e6'],[.6,'#8fd0f7'],[1,'#dff3fb']],cl(420,420,1.1,.95)+cl(980,300,1.4,.9)+cl(1250,560,.9,.9)+cl(700,650,.8,.8));
sky('sky_dusk',[[0,'#3a2f6b'],[.45,'#a4527f'],[.75,'#ef8a5b'],[1,'#ffd08a']],cl(500,520,1.2,.35)+cl(1050,420,1.4,.3));
const sg=(n,t,bg,fg,w=600)=>fs.writeFileSync(`svg/${n}.svg`,`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} 160" width="${w}" height="160"><rect width="${w}" height="160" rx="20" fill="${bg}"/><text x="${w/2}" y="112" text-anchor="middle" font-family="Poppins" font-weight="900" font-size="92" fill="${fg}">${t}</text></svg>`);
sg('s_bank','BANK','#1f4f9a','#fff',420);sg('s_kino','KINO','#c4282f','#ffe28a',420);sg('s_buty','SKLEP','#e08a1f','#fff',460);sg('s_mall','GALERIA','#7a2f4f','#ffd98a',620);sg('s_shop','SUPERSAM','#d5452f','#fff',700);sg('s_bib','BIBLIOTEKA','#3f6b4a','#ffe9b8',760);
