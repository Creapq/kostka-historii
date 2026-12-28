// Kreska: wspólne narzędzia malarskie, palety nastrojów i gotowe elementy tła. Opis: README.md
// ---------- shared helpers
const W=1080,H=1920,OX=140,OY=110,BW=W+OX*2,BH=H+OY*2,PI=Math.PI;
const mk=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
let _s=1;const seed=n=>_s=n;const R=()=>(_s=(_s*16807)%2147483647)/2147483647;const rr=(a,b)=>a+(b-a)*R();const pick=a=>a[R()*a.length|0];
const hex=h=>h[0]=='#'?[1,3,5].map(i=>parseInt(h.substr(i,2),16)):h.match(/[\d.]+/g).slice(0,3).map(Number); // '#rrggbb' albo 'rgba(…)'
const rgb=(a,o=1)=>`rgba(${a[0]|0},${a[1]|0},${a[2]|0},${o})`;
const mix=(a,b,t)=>{a=typeof a=='string'?hex(a):a;b=typeof b=='string'?hex(b):b;return[0,1,2].map(i=>a[i]+(b[i]-a[i])*t)};
const mx=(a,b,t,o=1)=>rgb(mix(a,b,t),o);const al=(h,o)=>rgb(hex(h),o);
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=x=>{x=cl(x);return x*x*(3-2*x)},lp=(a,b,t)=>a+(b-a)*t;
function blob(g,p,close=1){const n=p.length;g.beginPath();if(close){let a=p[n-1],b=p[0];g.moveTo((a[0]+b[0])/2,(a[1]+b[1])/2);for(let i=0;i<n;i++){const c=p[i],d=p[(i+1)%n];g.quadraticCurveTo(c[0],c[1],(c[0]+d[0])/2,(c[1]+d[1])/2)}g.closePath()}else{g.moveTo(...p[0]);for(let i=1;i<n-1;i++){const c=p[i],d=p[i+1];const e=i==n-2?d:[(c[0]+d[0])/2,(c[1]+d[1])/2];g.quadraticCurveTo(c[0],c[1],e[0],e[1])}if(n==2)g.lineTo(...p[1])}}
const poly=(g,p)=>{g.beginPath();p.forEach((v,i)=>i?g.lineTo(...v):g.moveTo(...v));g.closePath()};
const lg=(g,x0,y0,x1,y1,...s)=>{const q=g.createLinearGradient(x0,y0,x1,y1);s.forEach((c,i)=>Array.isArray(c)?q.addColorStop(c[0],c[1]):q.addColorStop(i/(s.length-1),c));return q};
const rg=(g,x,y,r,...s)=>{const q=g.createRadialGradient(x,y,0,x,y,r);s.forEach((c,i)=>Array.isArray(c)?q.addColorStop(c[0],c[1]):q.addColorStop(i/(s.length-1),c));return q};
const noise1=(x,s)=>{const f=n=>{const v=Math.sin(n*127.1+s*311.7)*43758.5453;return v-Math.floor(v)};const i=Math.floor(x),t=ss(x-i);return lp(f(i),f(i+1),t)};
const fbm=(x,s)=>noise1(x,s)*.55+noise1(x*2.1,s+3)*.28+noise1(x*4.7,s+7)*.17;
// ---------- nastroje
const M=[
 {sky:['#2c8fe0','#79c8f5','#ffeec2'],haze:'#ffe9bf',m1:'#8fb9dc',m2:'#7aa9c0',h1:'#8fcf62',h2:'#62b547',h3:'#4aa23c',g:['#3f9a35','#66bd3f','#a4dc58','#d6ee7a'],path:['#f3d79a','#d9ae6a'],line:'#26364f',trunk:['#8a5a37','#5f3a26','#c48a52'],leaf:['#2f8f3c','#52b545','#8fd650','#d4f07a'],wall:'#fff3dc',wall2:'#e8cfae',roof:'#3f7fb0',roof2:'#2d5f8c',win:'#bfe8ff',door:'#d9823b',cl:'#ffffff',cl2:'#cfe3f5',sun:'#fff6d0'},
 {sky:['#43566f','#71869b','#a7b4bb'],haze:'#9fb0ba',m1:'#7c8fa1',m2:'#667c8c',h1:'#6f8a78',h2:'#577465',h3:'#466254',g:['#2f4a42','#476657','#62806a','#8a9f80'],path:['#8f8d88','#66686d'],line:'#1b2735',trunk:['#54483f','#362f2d','#77695b'],leaf:['#4a4f35','#6f6a3a','#96803f','#b89a55'],wall:'#aeb4b3',wall2:'#858f94',roof:'#475a6d',roof2:'#354556',win:'#3b4b5c',door:'#5f5348',cl:'#8593a1',cl2:'#5a6a7b',sun:'#c4ced4'},
 {sky:['#050a1c','#10233f','#2c4a5c'],haze:'#2c5560',m1:'#17304a',m2:'#112439',h1:'#1b414b',h2:'#13303a',h3:'#0e2129',g:['#07131a','#123039','#1f4b4e','#3d827b'],path:['#4a6b72','#243c47'],line:'#02060d',trunk:['#141a22','#090d13','#2f4d56'],leaf:['#0b1a1e','#10272a','#1b4040','#2c605a'],wall:'#2b3b46',wall2:'#1a2731',roof:'#121e2b',roof2:'#0b141e',win:'#ffae3a',door:'#0a0e14',cl:'#28455a',cl2:'#13263a',sun:'#e9f7ee'},
 {sky:['#3b2f6b','#c9617a','#ffc27a'],haze:'#ffb489',m1:'#8a5f8d',m2:'#6f5180',h1:'#7d7a52',h2:'#5f6a48',h3:'#47573f',g:['#33462f','#53693b','#8a8a45','#d3a452'],path:['#d9a877','#a5735a'],line:'#241a38',trunk:['#6b4338','#452a2c','#a8694a'],leaf:['#3a4a30','#5b6a35','#99803a','#e0a04c'],wall:'#f0c9a0',wall2:'#b98776',roof:'#6b4a78',roof2:'#4d355f',win:'#ffd98a',door:'#8f4d3c',cl:'#ffc7a8',cl2:'#b5728f',sun:'#ffe2a8'},
 {sky:['#7fa9cf','#b9d3e6','#f2f3f2'],haze:'#e6eef4',m1:'#a9bfd3',m2:'#8fa9c0',h1:'#f1f6fa',h2:'#dbe7f0',h3:'#bccfde',g:['#9fb7c9','#c9dae6','#e8f1f7','#ffffff'],path:['#cfd9e2','#a3b3c2'],line:'#22344d',trunk:['#6b5548','#483a36','#927a68'],leaf:['#dfeaf2','#f0f6fa','#ffffff','#ffffff'],wall:'#e6d3bd',wall2:'#bfa893',roof:'#f5f9fc',roof2:'#cfdde8',win:'#ffe09a',door:'#a3512f',cl:'#ffffff',cl2:'#c3d3e2',sun:'#fffdf2'},
 {sky:['#1a0a18','#5a1420','#e0561f'],haze:'#c2451f',m1:'#4a1a26',m2:'#35131f',h1:'#4a2c2c',h2:'#352024',h3:'#25161b',g:['#150c10','#33201f','#5a3426','#a8562a'],path:['#7a4a3a','#40262a'],line:'#0c0509',trunk:['#2c1a1c','#170d10','#6b3524'],leaf:['#1c1212','#33201a','#5a3020','#9a4a22'],wall:'#8f6455',wall2:'#543840',roof:'#3a2430',roof2:'#24161f',win:'#ffc04a',door:'#1d1014',cl:'#8a3426',cl2:'#33121c',sun:'#ffb04a'}];
// nazwa nastroju -> numer palety
const NASTROJ={wesolo:0,smutno:1,strasznie:2,wieczor:3,zima:4,lawa:5};
// ---------- painted layers, one set per mood
const layer=f=>{const c=mk(BW,BH),g=c.getContext('2d');g.translate(OX,OY);g.lineCap=g.lineJoin='round';f(g);return c};
const X0=-OX,X1=W+OX,Y0=-OY,Y1=H+OY;
function ridge(g,y,amp,fr,s,fill){g.beginPath();g.moveTo(X0,Y1);for(let x=X0;x<=X1;x+=6)g.lineTo(x,y-amp*fbm(x*fr,s));g.lineTo(X1,Y1);g.closePath();g.fillStyle=fill;g.fill()}
const ry=(x,y,amp,fr,s)=>y-amp*fbm(x*fr,s);
function cloud(g,x,y,k,c,c2,line){ // puffy, two-tone, soft underside
 const b=[[-150,0,58],[-90,-38,72],[-10,-70,92],[80,-44,78],[150,-4,56],[60,10,64],[-60,12,64]];
 const pth=(o=0,dy=0)=>{g.beginPath();for(const q of b){g.moveTo(x+(q[0]+q[2]+o)*k,y+(q[1]+dy)*k);g.arc(x+q[0]*k,y+(q[1]+dy)*k,(q[2]+o)*k,0,7)}};
 g.save();g.globalAlpha=.9;g.fillStyle=c2;pth();g.fill();g.save();pth();g.clip();g.fillStyle=c;g.beginPath();for(const q of b){g.moveTo(x,y);g.arc(x+(q[0]-14)*k,y+(q[1]-22)*k,q[2]*.94*k,0,7)}g.fill();g.restore();g.restore()}
function tuft(g,x,y,h,c,n=4,sp=1){for(let i=0;i<n;i++){const a=(i-(n-1)/2)*.24*sp+rr(-.1,.1),l=h*rr(.7,1.1);g.beginPath();g.moveTo(x-2.4,y);g.quadraticCurveTo(x+Math.sin(a)*l*.4,y-l*.6,x+Math.sin(a)*l,y-Math.cos(a)*l);g.quadraticCurveTo(x+Math.sin(a)*l*.4+3,y-l*.5,x+2.4,y);g.fillStyle=c;g.fill()}}
function grass(g,yf,y1,col,n,h0,h1,skip){const L=[];for(let i=0;i<n;i++){const x=rr(X0,X1),u=R()**.85;const y=yf(x)+u*(y1-yf(x));L.push([x,y,u])}L.sort((a,b)=>a[1]-b[1]);for(const[x,y,u]of L){if(skip&&skip(x,y))continue;const h=lp(h0,h1,u);tuft(g,x,y+4,h,pick(col),3+(R()*3|0))}}
function mountain(g,y,amp,fr,s,c,c2,i){ridge(g,y,amp,fr,s,c);g.save();g.beginPath();g.moveTo(X0,Y1);for(let x=X0;x<=X1;x+=6)g.lineTo(x,ry(x,y,amp,fr,s));g.lineTo(X1,Y1);g.clip();
 for(let x=X0;x<X1;x+=rr(16,34)){const t=ry(x,y,amp,fr,s),l=rr(40,190);g.globalAlpha=.22;g.fillStyle=R()<.5?c2:mx(c,'#ffffff',i==2?.10:.32);g.beginPath();g.moveTo(x,t);g.lineTo(x+rr(14,50),t+l);g.lineTo(x-rr(6,34),t+l*.8);g.fill()}g.restore()}
function house(g,x,y,i){const m=M[i];g.save();g.translate(x,y);g.lineWidth=7;g.strokeStyle=m.line;
 const sh=(p,f)=>{poly(g,p);g.fillStyle=f;g.fill();g.stroke()};
 sh([[62,-250],[62,-318],[100,-318],[100,-225]],mx(m.wall2,m.trunk[0],.4));sh([[54,-318],[108,-318],[108,-334],[54,-334]],m.trunk[1]);
 sh([[-125,18],[-125,-165],[125,-165],[125,18]],lg(g,-125,0,125,0,m.wall,m.wall2));
 g.save();poly(g,[[-125,18],[-125,-165],[125,-165],[125,18]]);g.clip();seed(12);for(let k=0;k<36;k++){g.strokeStyle=al(m.wall2,.55);g.lineWidth=5;const a=rr(-125,110),b=rr(-160,15);g.beginPath();g.moveTo(a,b);g.lineTo(a+rr(14,40),b);g.stroke()}g.fillStyle=al(m.line,.28);g.fillRect(-130,-168,260,26);g.restore();
 g.lineWidth=7;g.strokeStyle=m.line;sh([[-160,-150],[-104,-268],[104,-268],[160,-150]],lg(g,0,-268,0,-150,m.roof,m.roof2));
 g.save();poly(g,[[-160,-150],[-104,-268],[104,-268],[160,-150]]);g.clip();for(let r=0;r<5;r++)for(let c=-9;c<10;c++){g.strokeStyle=al(m.line,.42);g.lineWidth=3.5;g.beginPath();g.arc(c*20+(r%2)*10,-256+r*25,12,0,PI);g.stroke()}if(i==0){g.fillStyle=lg(g,-160,0,70,0,'rgba(255,246,190,.45)','rgba(255,246,190,0)');g.fillRect(-160,-270,330,130)}g.restore();
 // round attic window, two windows, a door. at night it becomes a face
 const win=(wx,wy,w,h)=>{g.lineWidth=6;g.strokeStyle=m.line;g.fillStyle=i==2?'#ffb23c':m.win;g.beginPath();g.roundRect(wx-w/2,wy-h/2,w,h,i==2?22:7);g.fill();g.stroke();if(i==0){g.fillStyle='rgba(255,255,255,.75)';poly(g,[[wx-w/2+5,wy+h/2-5],[wx-w/2+5,wy],[wx,wy-h/2+5],[wx+12,wy-h/2+5]]);g.fill()}g.lineWidth=5;g.beginPath();g.moveTo(wx,wy-h/2);g.lineTo(wx,wy+h/2);g.moveTo(wx-w/2,wy);g.lineTo(wx+w/2,wy);g.stroke()};
 win(-72,-88,58,62);win(72,-88,58,62);
 if(i==0)for(const wx of[-72,72]){g.fillStyle=m.trunk[0];g.fillRect(wx-34,-54,68,13);g.strokeRect(wx-34,-54,68,13);for(let k=0;k<6;k++){g.fillStyle=['#ffffff','#ffd84a','#ff9ecb'][k%3];g.beginPath();g.arc(wx-27+k*11,-59,7.5,0,7);g.fill()}}
 g.lineWidth=6;g.fillStyle=m.door;g.beginPath();g.moveTo(-27,18);g.lineTo(-27,-52);g.quadraticCurveTo(0,-80,27,-52);g.lineTo(27,18);g.closePath();g.fill();g.stroke();if(i!=2){g.fillStyle='#ffd24a';g.beginPath();g.arc(15,-18,4.5,0,7);g.fill()}
 g.restore()}
const KONAR=[[1010,1200],[985,1010],[960,880],[880,812],[760,806],[640,838]];
function tree(g,i){const m=M[i];seed(44);
 const galaz=(p,w0,w1,f)=>{const n=26,q=[];for(let k=0;k<=n;k++){const t=k/n*(p.length-1),a=Math.min(p.length-2,t|0),u=t-a,P=j=>p[cl(j,0,p.length-1)];q.push([0,1].map(d=>.5*(2*P(a)[d]+(P(a+1)[d]-P(a-1)[d])*u+(2*P(a-1)[d]-5*P(a)[d]+4*P(a+1)[d]-P(a+2)[d])*u*u+(3*P(a)[d]-P(a-1)[d]-3*P(a+1)[d]+P(a+2)[d])*u*u*u)))}
  const L=[],Rr=[];q.forEach((v,k)=>{const b=q[Math.min(n,k+1)],a=q[Math.max(0,k-1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,w=lp(w0,w1,k/n)/2*(1+.09*Math.sin(k*1.7));L.push([v[0]-(b[1]-a[1])/l*w,v[1]+(b[0]-a[0])/l*w]);Rr.unshift([v[0]+(b[1]-a[1])/l*w,v[1]-(b[0]-a[0])/l*w])});return[...L,...Rr]};
 const T=[galaz(KONAR,150,20),galaz([[1030,1210],[1045,980],[1040,760],[1110,560],[1190,430]],150,44),galaz([[1030,900],[990,700],[900,560],[830,470]],70,16),galaz([[880,812],[820,740],[740,700],[668,640]],34,8),galaz([[1045,700],[1010,540],[1040,380],[980,270]],54,10)];
 if(i==2)T.push(galaz([[900,560],[820,560],[760,520],[700,545]],18,3),galaz([[830,470],[800,400],[820,330],[770,280]],14,3),galaz([[740,700],[680,720],[610,690],[560,715]],14,3),galaz([[668,640],[610,600],[590,540]],9,2),galaz([[640,838],[590,850],[540,900],[520,960]],18,3),galaz([[590,850],[540,836],[500,850]],9,2),galaz([[980,270],[930,220],[900,150]],10,3),galaz([[1010,540],[950,470],[930,400]],14,3));
 g.lineJoin='round';g.strokeStyle=m.line;g.lineWidth=15;for(const p of T){poly(g,p);g.stroke()}
 // roots
 for(const[a,b]of[[930,1212],[1000,1236],[880,1190]]){g.fillStyle=m.trunk[0];}
 for(const p of T){poly(g,p);g.fillStyle=lg(g,860,0,1120,0,m.trunk[2],[.35,m.trunk[0]],m.trunk[1]);g.fill();g.save();g.clip();for(let k=0;k<70;k++){const v=pick(p);g.strokeStyle=al(pick([m.trunk[1],m.trunk[1],m.trunk[2]]),.55);g.lineWidth=rr(3,8);const x=v[0]+rr(-70,70),y=v[1]+rr(-60,60);g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+rr(-12,12),y+30,x+rr(-14,14),y+rr(50,110));g.stroke()}g.restore()}
 if(i==2)return;
 // leaves: dark mass first, then lighter dabs towards the sun
 const C=[[900,420,200],[1060,330,230],[1100,560,210],[760,560,150],[960,610,170],[680,660,112],[820,690,110],[1010,190,190],[1180,420,220],[842,300,130]];
 const dens=i==0?1:.42;const lv=(x,y,s,a,c)=>{g.save();g.translate(x,y);g.rotate(a);g.fillStyle=c;g.beginPath();g.moveTo(-s,0);g.quadraticCurveTo(0,-s*.62,s,0);g.quadraticCurveTo(0,s*.62,-s,0);g.fill();g.restore()};
 if(i==0)for(const[x,y,r]of C){g.fillStyle=m.line;g.beginPath();for(let a=0;a<18;a++){const q=a/18*PI*2;g.moveTo(x,y);g.arc(x+Math.cos(q)*r*.84,y+Math.sin(q)*r*.74,r*.235,0,7)}g.fill()}
 if(i==0)for(const[x,y,r]of C){g.fillStyle=m.leaf[0];g.beginPath();g.ellipse(x,y,r*.93,r*.84,0,0,7);g.fill();for(let a=0;a<18;a++){const q=a/18*PI*2;g.beginPath();g.arc(x+Math.cos(q)*r*.84,y+Math.sin(q)*r*.74,r*.20,0,7);g.fill()}}
 for(let p=0;p<4;p++)for(const[x,y,r]of C)for(let k=0;k<r*[1.6,1.35,.85,.42][p]*(i==0?1.15:.42);k++){const a=rr(0,7),d=Math.sqrt(R())*r*(p<2?1.0:.86),lx=x+Math.cos(a)*d-p*r*.10,ly=y+Math.sin(a)*d*.88-p*r*.12;const lit=cl(.42-(lx-x)/r*.42-(ly-y)/r*.55-(lx-930)/900);if(p&&R()>lit*(p>1?1.5:1.7)-(p>1?.28:0))continue;lv(lx,ly,rr(11,21),rr(0,3.1),al(m.leaf[p],i==0?.92:.86))}
}

const st=(g,f,w=8,c=LN)=>{g.fillStyle=f;g.fill();g.strokeStyle=c;g.lineWidth=w;g.lineJoin=g.lineCap='round';g.stroke()};
const LN='#1b2133';
// kształt z konturem: wielokąt, prostokąt, elipsa, linia
const pk=(g,p,f,w=7,c=LN)=>{poly(g,p);st(g,f,w,c)};
const pr=(g,x,y,w,h,f,r=6,lw=7,c=LN)=>{g.beginPath();g.roundRect(x,y,w,h,r);st(g,f,lw,c)};
const el=(g,x,y,a,b,f,lw=7,c=LN)=>{g.beginPath();g.ellipse(x,y,a,b,0,0,7);lw?st(g,f,lw,c):(g.fillStyle=f,g.fill())};
const ln=(g,p,c=LN,w=7)=>{g.beginPath();p.forEach((v,i)=>i?g.lineTo(...v):g.moveTo(...v));g.strokeStyle=c;g.lineWidth=w;g.lineCap=g.lineJoin='round';g.stroke()};
const napis=(g,s,x,y,r,f='#fff',lw=.22,c=LN)=>{g.font=`${r}px P`;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';if(lw){g.strokeStyle=c;g.lineWidth=r*lw;g.strokeText(s,x,y)}g.fillStyle=f;g.fillText(s,x,y)};
