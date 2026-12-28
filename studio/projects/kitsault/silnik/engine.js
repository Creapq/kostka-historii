// Silnik 2,5D: tło z Blendera (obraz + głębia) jako siatka, na niej płaskie rysunkowe postacie.
import * as THREE from 'three';
import {mk,person,K} from './puppet.js';
THREE.ColorManagement.enabled=false;
export const W=1080,H=1920,MARG=1.1;
const PW=1400,PH=1900,OX=270,OY=300; // płótno postaci: układ postaci 860x1560 z zapasem na ręce i rekwizyty
const cv=document.createElement('canvas');cv.width=W;cv.height=H;
const R=new THREE.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true,alpha:false});
R.setPixelRatio(1);R.setSize(W,H,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.sortObjects=true;
export const out=document.getElementById('o');out.width=W;out.height=H;export const O=out.getContext('2d');
const cam=new THREE.PerspectiveCamera(50,W/H,.02,2000);
const NS=`float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}`;
const plates={};
export async function loadPlate(n){ if(plates[n])return plates[n];
  const j=await (await fetch(`/pl/${n}.json`)).json(), z=new Float32Array(await (await fetch(`/pl/${n}.z`)).arrayBuffer());
  const tex=await new THREE.TextureLoader().loadAsync(`/pl/${n}.png`);tex.generateMipmaps=false;tex.minFilter=THREE.LinearFilter;tex.colorSpace=THREE.NoColorSpace;
  const zw=621,zh=1104,tan=Math.tan(j.fov*Math.PI/360),asp=9/16,far=n.startsWith('aerial')?400:n.match(/street|front|mine/)?150:40;
  for(let i=0;i<z.length;i++)if(z[i]<.45)z[i]=i>=zw?z[i-zw]:far; // szczeliny: głębia z sąsiada
  // pierwszy plan poszerzony o 2 px: krawędzie nie ząbkują przy ruchu kamery
  {const q=z.slice();for(let y=0;y<zh;y++)for(let x=0;x<zw;x++){let m=1e9;for(let k=-2;k<=2;k++){const X=x+k;if(X>=0&&X<zw&&q[y*zw+X]<m)m=q[y*zw+X];}z[y*zw+x]=m;}q.set(z);for(let y=0;y<zh;y++)for(let x=0;x<zw;x++){let m=1e9;for(let k=-2;k<=2;k++){const Y=y+k;if(Y>=0&&Y<zh&&q[Y*zw+x]<m)m=q[Y*zw+x];}z[y*zw+x]=m;}}
  const st=1,nx=Math.floor((zw-1)/st)+1,ny=Math.floor((zh-1)/st)+1,pos=new Float32Array(nx*ny*3),uv=new Float32Array(nx*ny*2),idx=new Uint32Array((nx-1)*(ny-1)*6);let k=0;
  for(let y=0;y<ny;y++)for(let x=0;x<nx;x++){const i=y*nx+x,px=Math.min(zw-1,x*st),py=Math.min(zh-1,y*st),d=Math.min(far,z[py*zw+px]);const u=px/(zw-1),v=py/(zh-1),ex=x===0||x===nx-1?1.3:1,ey=y===0||y===ny-1?1.3:1;/* brzeg wyciągnięty poza kadr */pos.set([(2*u-1)*tan*asp*d*ex,(1-2*v)*tan*d*ey,-d],i*3);uv.set([u,1-v],i*2);
    if(x<nx-1&&y<ny-1){idx.set([i,i+nx,i+1,i+1,i+nx,i+nx+1],k);k+=6;}}
  const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.BufferAttribute(pos,3));geo.setAttribute('uv',new THREE.BufferAttribute(uv,2));geo.setIndex(new THREE.BufferAttribute(idx,1));
  const at=(u,v)=>Math.min(far,z[Math.round(Math.min(.999,Math.max(0,v))*(zh-1))*zw+Math.round(Math.min(.999,Math.max(0,u))*(zw-1))]);
  return plates[n]={n,tan,asp,tex,geo,at,j};}
// maska odsłaniania tła (ołówek rysuje miasteczko)
const mc=document.createElement('canvas');mc.width=270;mc.height=480;const mx=mc.getContext('2d');const mt=new THREE.CanvasTexture(mc);mt.colorSpace=THREE.NoColorSpace;mt.generateMipmaps=false;mt.minFilter=THREE.LinearFilter;
const pm=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{a:{value:null},b:{value:null},m:{value:mt},mode:{value:0},mixv:{value:0},grade:{value:new THREE.Vector4(1,1,1,1)},px:{value:new THREE.Vector2(1/1242,1/2208)}},
 vertexShader:`varying vec2 vu;void main(){vu=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:`varying vec2 vu;uniform sampler2D a,b,m;uniform float mode,mixv;uniform vec4 grade;uniform vec2 px;${NS}
 float lum(vec2 u){return dot(texture2D(a,u).rgb,vec3(.3,.59,.11));}
 vec3 sk(vec2 u){vec2 p=px*2.2;float gx=lum(u+vec2(p.x,0))-lum(u-vec2(p.x,0)),gy=lum(u+vec2(0,p.y))-lum(u-vec2(0,p.y));float e=smoothstep(.05,.2,length(vec2(gx,gy)));float l=lum(u);float ha=smoothstep(.35,.0,l)*step(.55,fract((u.x*1.0+u.y*1.78)*95.))*.35;return mix(vec3(.965,.945,.89),vec3(.16,.17,.26),clamp(e+ha,0.,1.));}
 void main(){vec3 c=texture2D(a,vu).rgb;
  if(mode>.5&&mode<1.5){vec2 k=texture2D(m,vu).rg;c=mix(texture2D(b,vu).rgb,sk(vu),smoothstep(.4,.6,k.r));c=mix(c,texture2D(a,vu).rgb,smoothstep(.1,.9,k.g));}
  if(mode>1.5)c=mix(c,texture2D(b,vu).rgb,mixv);
  float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,grade.w)*grade.rgb;gl_FragColor=vec4(c,1.);}`});
const world=new THREE.Scene();const pmesh=new THREE.Mesh(new THREE.BufferGeometry(),pm);pmesh.frustumCulled=false;world.add(pmesh);
const slots=[];
function slot(i){ if(slots[i])return slots[i]; const c=document.createElement('canvas');c.width=PW;c.height=PH;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.NoColorSpace;t.premultiplyAlpha=true;t.anisotropy=4;
  const mat=new THREE.ShaderMaterial({transparent:true,premultipliedAlpha:true,depthWrite:false,uniforms:{m:{value:t},tint:{value:new THREE.Vector3(1,1,1)},seed:{value:0},al:{value:1}},vertexShader:`varying vec2 vu;void main(){vu=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 vu;uniform sampler2D m;uniform vec3 tint;uniform float seed,al;${NS} void main(){vec2 q=vu*vec2(26.,36.)+seed*17.3;vec2 u=vu+(vec2(vn(q),vn(q+91.))-.5)*vec2(.0046,.0034);vec4 c=texture2D(m,u);gl_FragColor=vec4(c.rgb*tint,c.a)*al;}`});
  const me=new THREE.Mesh(new THREE.PlaneGeometry(1,1),mat);me.frustumCulled=false;world.add(me);return slots[i]={c,x:c.getContext('2d'),t,me,mat};}
const cA=document.createElement('canvas');cA.width=PW;cA.height=PH;const xA=cA.getContext('2d');const cB=document.createElement('canvas');cB.width=PW;cB.height=PH;const xB=cB.getContext('2d');
// zygzak: punkt i ścieżka od góry do dołu ramki
export function zig(p,b,n=9){const s=Math.max(0,Math.min(1,p))*n,i=Math.min(n-1,Math.floor(s)),f=s-i;const y0=b[1]+(b[3]-b[1])*(i/n),y1=b[1]+(b[3]-b[1])*((i+1)/n);const l=i%2===0;return [l?b[0]+(b[2]-b[0])*f:b[2]-(b[2]-b[0])*f,y0+(y1-y0)*f];}
function zigPath(x,p,b,w,n=9){x.lineWidth=w;x.lineCap='round';x.lineJoin='round';x.beginPath();x.moveTo(b[0],b[1]);const s=p*n;for(let i=1;i<=Math.floor(s);i++){const q=zig(i/n,b,n);x.lineTo(...q);}x.lineTo(...zig(p,b,n));x.stroke();}
const BB=[150,30,720,1500];
export const P3=new THREE.Vector3();
let cur;
export function toScreen(x,y,z){P3.set(x,y,z).project(cam);return [(P3.x+1)/2*W,(1-P3.y)/2*H];}
export function plateScreen(u,v,d){const p=cur;d=d??p.at(u,v);return toScreen((2*u-1)*p.tan*p.asp*d,(1-2*v)*p.tan*d,-d);}
export function renderScene(S,t,u,T){ // S: ujęcie; t: czas w ujęciu; u: 0..1
  const p=cur=plates[S.plate],b=S.plate2&&plates[S.plate2];
  pmesh.geometry=p.geo;pm.uniforms.a.value=p.tex;pm.uniforms.b.value=b?b.tex:p.tex;pm.uniforms.mode.value=S.reveal?1:S.mix?2:0;if(S.mix)pm.uniforms.mixv.value=S.mix(t,u);const gr=S.grade?S.grade(t,u):[1,1,1,1];pm.uniforms.grade.value.set(...gr);
  let rp=null;if(S.reveal){rp=S.reveal(t,u);mx.globalCompositeOperation='source-over';mx.fillStyle='#000';mx.fillRect(0,0,270,480);mx.globalCompositeOperation='lighter';const box=[-10,20,280,470];mx.strokeStyle='#f00';if(rp>0)zigPath(mx,rp,box,72,10);const g=Math.max(0,(rp-.16)/.84);mx.strokeStyle='#0f0';if(g>0)zigPath(mx,rp>=1?1:g,box,72,10);if(rp>=1){mx.fillStyle='#ff0';mx.fillRect(0,0,270,480);}mt.needsUpdate=true;}
  const c=S.cam?S.cam(t,u):{};cam.position.set(c.x||0,c.y||0,c.z||0);cam.rotation.set(c.pitch||0,c.yaw||0,c.roll||0);cam.fov=2*Math.atan(p.tan/(MARG*(c.zoom||1)))*180/Math.PI;
  // przesunięcie kadru (środek na punkcie tła pu,pv) bez zmiany perspektywy
  const zm=MARG*(c.zoom||1),pu=c.u??.5,pv=c.v??.5;const lim=.5-.5/zm;const du=Math.max(-lim,Math.min(lim,pu-.5)),dv=Math.max(-lim,Math.min(lim,pv-.5));const sh=c.shake||0;cam.setViewOffset(W,H,du*zm*W+sh*Math.sin(t*71)*W*.01,dv*zm*H+sh*Math.cos(t*83)*W*.01,W,H);cam.updateProjectionMatrix();cam.updateMatrixWorld();
  const tt=Math.floor(t*12+.001)/12,seed=Math.floor(T*8)%5;const tips=[];
  slots.forEach(s=>s.me.visible=false);
  (S.actors||[]).forEach((a,i)=>{const pose=a.pose?a.pose(tt,u,t):{};if(pose.hide||(a.from&&t<a.from)||(a.to&&t>a.to))return;const s=slot(i),x=s.x;s.me.visible=true;
    const dr=a.draw?a.draw(tt):null,er=a.erase?a.erase(tt):null;
    const paint=(ctx,line)=>{ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,PW,PH);ctx.setTransform(1,0,0,1,OX,OY);const g=mk(ctx,line,S.lineC);if(a.custom)a.custom(g,tt,u,pose);else person(g,a.who,{t:tt+i*.37,...pose});};
    x.setTransform(1,0,0,1,0,0);x.globalCompositeOperation='source-over';const bb=a.bb||BB;
    if(dr!=null&&dr<1.25){paint(xA,true);const mask=(ctx,q)=>{ctx.setTransform(1,0,0,1,OX,OY);ctx.globalCompositeOperation='destination-in';ctx.strokeStyle='#000';if(q<=0){ctx.save();ctx.setTransform(1,0,0,1,0,0);ctx.clearRect(0,0,PW,PH);ctx.restore();}else if(q<1)zigPath(ctx,q,bb,330,9);ctx.globalCompositeOperation='source-over';};
      mask(xA,dr);x.clearRect(0,0,PW,PH);x.drawImage(cA,0,0);const q=(dr-.25);if(q>0){paint(xB,false);mask(xB,q);x.drawImage(cB,0,0);}
      if(dr<1)tips.push(['pencil',zig(dr,bb),i]);}
    else {if(a.lineOnly)x.setLineDash(a.lineOnly);paint(x,!!a.lineOnly);x.setLineDash([]);x.setTransform(1,0,0,1,0,0);}
    if(er!=null&&er>0){x.setTransform(1,0,0,1,OX,OY);x.globalCompositeOperation='destination-out';x.strokeStyle='#000';zigPath(x,Math.min(1,er),bb,300,8);x.globalCompositeOperation='source-over';if(er>=1){x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,PW,PH);}else tips.push(['eraser',zig(er,bb,8),i]);
      // smugi po gumce
      x.setTransform(1,0,0,1,OX,OY);x.globalAlpha=.07*Math.max(0,1-Math.max(0,er-1)*1.5);x.strokeStyle='#e9e2f2';zigPath(x,Math.min(1,er),bb,60,8);x.globalAlpha=1;}
    s.t.needsUpdate=true;
    const au=typeof a.u==='function'?a.u(tt,u,t):a.u,av=typeof a.v==='function'?a.v(tt,u,t):a.v,ah=typeof a.H==='function'?a.H(tt,u,t):a.H;
    const d0=a.d??p.at(Math.min(.98,Math.max(.02,au)),Math.min(.98,av)),bias=a.bias??.93,d=d0*bias;const hh=2*p.tan*d*ah; // wysokość 1460 jednostek postaci
    const k=hh/1460;const fx=(2*au-1)*p.tan*p.asp*d,fy=(1-2*av)*p.tan*d;const fl=a.flip?-1:1;
    s.me.scale.set(PW*k*fl,PH*k,1);s.me.position.set(fx+((PW/2-(425+OX))*k)*fl,fy+(OY+1500-PH/2)*k,-d-i*1e-5*d*0);s.me.renderOrder=10+(a.z??-d0);
    s.mat.uniforms.tint.value.set(...(a.tint||S.tint||[1,1,1]));s.mat.uniforms.seed.value=seed;s.mat.uniforms.al.value=pose.alpha??1;
    a._scr=(px,py)=>toScreen(fx+(px-425)*k*fl,fy+(1500-py)*k,-d);a._k=k;});
  R.render(world,cam);O.setTransform(1,0,0,1,0,0);O.globalAlpha=1;O.globalCompositeOperation='source-over';O.drawImage(cv,0,0);
  if(rp!=null&&rp>0&&rp<1){const q=zig(rp,[-.04,.04,1.04,.98],10);tips.push(['pencil',null,-1,plateScreen(q[0],q[1])]);}
  return {tips:tips.map(([k,q,i,s])=>[k,s||S.actors[i]._scr(q[0],q[1])]),cam:c};}
const drawAt=(x,y,r,s,f)=>{O.save();O.translate(x,y);O.rotate(r);O.scale(s,s);f(mk(O,false));O.restore();};
export function pencil(x,y,s=1,wob=0){drawAt(x,y,.62+wob*.12,s,g=>{O.save();O.globalAlpha=.25;O.fillStyle='#0a0818';O.beginPath();O.ellipse(40,14,60,16,0,0,7);O.fill();O.restore();
  g.P('M0 0 L-34 -92 H34Z','#f0cfa0',12);g.P('M-11 -32 L0 0 L11 -32Z','#23222e',5);g.P('M-34 -92 V-560 H34 V-92 q-11 -20 -22 0 q-12 -22 -23 0 q-12 -20 -23 0Z','#f6b32c',13);g.P('M12 -100 V-554 H30 V-100Z','#d98a17',0);g.S('M-12 -112 V-552',7,'rgba(255,255,255,.55)');g.P('M-37 -560 H37 V-620 H-37Z','#b9c2cc',12);g.S('M-34 -590 H34',6);g.P('M-35 -620 V-668 Q0 -706 35 -668 V-620Z','#ee7f8c',12);});}
export function eraser(x,y,s=1,wob=0,t=0){drawAt(x,y,.35+wob*.16,s,g=>{g.P('M-78 6 Q-84 -40 -70 -70 L-56 -300 Q0 -326 56 -300 L74 -64 Q80 -20 70 6 Q0 22 -78 6Z','#f28b9a',14);g.P('M-64 -140 L-56 -300 Q0 -326 56 -300 L67 -140 Q0 -124 -64 -140Z','#3a74c9',12);g.S('M-60 -200 Q0 -184 62 -200',10,'#fff');g.S('M-48 -30 L-44 -108',9,'rgba(255,255,255,.5)');});
  for(let i=0;i<12;i++){const a=(t*2.3+i*.137)%1,dx=Math.sin(i*7.3)*120*a*s,dy=(-60*a+230*a*a)*s;O.save();O.globalAlpha=1-a;O.translate(x+dx,y+dy);O.rotate(i+t*4);O.fillStyle=i%3?'#e8879a':'#54505f';O.beginPath();O.ellipse(0,0,13*s,5*s,0,0,7);O.fill();O.restore();}}
export function txt(s,x,y,size,{fill='#fff',stroke='#17131c',lw=.24,rot=0,scale=1,align='center',alpha=1}={}){O.save();O.globalAlpha=alpha;O.translate(x,y);O.rotate(rot);O.scale(scale,scale);O.font=`700 ${size}px Pop`;O.textAlign=align;O.textBaseline='middle';O.lineJoin='round';O.strokeStyle=stroke;O.lineWidth=size*lw;if(lw)O.strokeText(s,0,0);O.fillStyle=fill;O.fillText(s,0,0);O.restore();}
export const G=()=>mk(O,false);
