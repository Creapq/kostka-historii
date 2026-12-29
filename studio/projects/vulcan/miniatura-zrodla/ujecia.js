import {C,K} from '/silnik/puppet.js';import {O,W,H,txt} from '/silnik/engine.js';
export const MUZYKA=(at,END)=>[['a',0]];
const KID={...C.hero,top:'#f2b63d',stripe:null,pants:'#3f6fa5'};
export function build(at,END){return[{t0:0,plate:'minimost',bezNapisow:1,cam:()=>({zoom:1.0}),actors:[{who:KID,u:.665,v:1.235,H:.68,d:2.2,bias:1,pose:()=>({handsTop:1,shadow:0,L:[150,470,.25,1],R:[700,470,-.25,1],tilt:.05,face:{look:[-.55,-.5],mouth:'scream',wide:1.35,brow:-.8,sweat:1}})}],
 over:()=>{txt('NIE MA',W/2,395,195,{lw:.26,rot:-.035});txt('WYJŚCIA',W/2,622,196,{lw:.28,rot:-.035,fill:'#ffd23f'});}}];}
