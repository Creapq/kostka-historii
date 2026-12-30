import {C,K} from '/silnik/puppet.js';import {O,W,H,txt} from '/silnik/engine.js';
export const MUZYKA=(at,END)=>[['a',0]];
const KID={skin:'#f6d4b4',hair:['mess','#6a4428'],top:'#e8892f',stripe:'#f2b63d',pants:'#8a6a42',shoes:'#5a3a28',collar:1,browC:'#5a3a24'};
const WIK={...C.dad,skin:'#f6dcc4',hair:['short','#c9a860'],top:'#c8102e',beard:'#d9a03a',glasses:0};
const helm=g=>{g.P('M196 250 Q196 70 425 66 Q654 70 654 250 Q425 216 196 250Z','#9aa0aa',13);g.S('M425 70 V236',9,'#6a707a');g.P('M196 250 Q425 210 654 250 L654 274 Q425 236 196 274Z','#c9a24a',10);for(const s of[-1,1])g.P(`M${425+s*220} 200 Q${425+s*330} 170 ${425+s*350} -10 Q${425+s*300} 110 ${425+s*215} 150Z`,'#f4ead0',11);};
export function build(at,END){return[{t0:0,plate:'pole',bezNapisow:1,cam:()=>({zoom:1.12,u:.5,v:.52}),actors:[
 {who:WIK,u:.63,v:1.243,H:.80,z:1,pose:()=>({shadow:0,L:[120,640,.3,1],R:[760,520,-.2,1],top:g=>helm(g),face:{look:[-.5,.6],mouth:'grin',wide:1.1,brow:.9}})},
 {who:KID,u:.27,v:1.17,H:.56,z:5,pose:()=>({handsTop:1,shadow:0,L:[150,470,.25,1],R:[700,470,-.25,1],tilt:-.05,face:{look:[.6,-.5],mouth:'scream',wide:1.35,brow:-.8,sweat:1}})}],
 over:()=>{txt('172 LATA',W/2,395,200,{lw:.26,rot:-.035});txt('WOJNY',W/2,622,215,{lw:.28,rot:-.035,fill:'#ffd23f'});}}];}
