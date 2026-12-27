// night.js: the menu "Night Show" (approved by the user, 2026-12-27): a dark stage, one big hero who glows in his colour, his team behind him in the dark.
// The heroes are the approved drawings (ui/night), so the 3D stadium does not have to be drawn meanwhile. What the player wears is painted on them.
import {U,VP} from './hud.js';import * as K from './coins.js';
// light, dark, glow
export const HUE={ice:['#8AD4FF','#1C62E0','#2f8bff'],fire:['#FFB52E','#F0480A','#ff6a10'],lightning:['#FFE45A','#7A3DF0','#8f5bff'],water:['#6FE0FF','#0A63D8','#17a5ff'],wind:['#B6FFE6','#0F9C82','#3fe0b4'],sand:['#FFE09A','#B8741A','#e8a63a'],shadow:['#C79BFF','#4A12C8','#8b3dff'],iron:['#DDE8FF','#5D6D86','#7f9ad8'],tree:['#B8F06A','#1E7F2E','#4fc23f'],stone:['#E4D9C2','#6A7288','#c99a5a'],cup:['#FFE27A','#C07A08','#ffb81a'],shop:['#D2A6FF','#5A16D8','#8a3cf0']};
const src=k=>NIGHT[k],done={},busy={},load=u=>new Promise((r,j)=>{const i=new Image;i.onload=()=>r(i);i.onerror=j;i.src=u}),rgb=c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16));
const paint=async(k,s,b)=>{const[a,m]=await Promise.all([load(src(k)),load(src(k+'_m'))]),e=document.createElement('canvas'),w=e.width=a.width,h=e.height=a.height,g=e.getContext('2d',{willReadFrequently:true});g.drawImage(m,0,0,w,h);const M=g.getImageData(0,0,w,h).data;g.clearRect(0,0,w,h);g.drawImage(a,0,0);const I=g.getImageData(0,0,w,h),d=I.data,S=s&&rgb(s.c),N=s&&s.n&&rgb(s.n),B=b&&rgb(b.c);
  for(let i=0;i<d.length;i+=4){if(!d[i+3])continue;let q=S?M[i]/255:0;if(q>.02){const l=Math.min(1.35,d[i+2]/190),f=.22+.78*l;for(let j=0;j<3;j++)d[i+j]+=(Math.min(255,S[j]*f)-d[i+j])*q}q=N?M[i+2]/255:0;if(q>.02)for(let j=0;j<3;j++)d[i+j]+=(N[j]-d[i+j])*q;q=B?M[i+1]/255:0;if(q>.02){const l=Math.min(1.3,(d[i]*.3+d[i+1]*.5+d[i+2]*.2)/205),f=.12+.88*l*l;for(let j=0;j<3;j++)d[i+j]+=(Math.min(255,B[j]*f+(l>.98?(l-.98)*260:0))-d[i+j])*q}}
  g.putImageData(I,0,0);return new Promise(r=>e.toBlob(x=>r(URL.createObjectURL(x)),'image/webp',.9))};
// the picture of a hero in the shirt and boots that are worn now, or in the ones that are being tried
const key=(k,w)=>k+'|'+(w[0]?w[0].id:'')+'|'+(w[1]?w[1].id:'');
export const worn=()=>[K.item(U.co.s)||null,K.item(U.co.b)||null];
export const pic=(k,w=worn())=>w[0]||w[1]?done[key(k,w)]||'':src(k);
// pictures that are not painted yet: first the plain one, then the right one, without a jump
export function dressUp(root){for(const e of root.querySelectorAll('img[data-k]')){const k=e.dataset.k,w=(e.dataset.w||'|').split('|').map(x=>K.item(x)||null),q=key(k,w);if(!w[0]&&!w[1]||done[q])continue;(busy[q]=busy[q]||paint(k,...w)).then(u=>{done[q]=u;if(e.isConnected&&e.dataset.k===k)e.src=u}).catch(()=>{})}}
const img=(k,c,w=worn())=>`<img class="nh ${c}" data-k="${k}" data-w="${w.map(x=>x?x.id:'').join('|')}" src="${pic(k,w)||src(k)}" alt="" draggable="false">`;
const SP=[[8,72,3.6,0],[14,40,4.4,1.2],[22,80,3.9,2.1],[27,30,5,.6],[35,86,4.2,2.8],[44,24,4.8,1.7],[52,78,3.7,.3],[58,46,4.5,2.4],[63,84,4.1,1.1],[69,34,5.1,3],[75,66,3.8,.9],[81,50,4.6,2]];
const sparks=()=>`<div class="nsp">${SP.map(([x,y,d,w])=>`<i style="left:${x}%;top:${y}%;animation-duration:${d}s;animation-delay:-${w}s"></i>`).join('')}</div>`;
// the stage behind a page. star: the main hero, two: the ones behind him, c: colour, at: where he stands (home, side, boots, dim, win)
export const stage=(star,{two=[],c=star,at='home',w,extra=''}={})=>`<div class="ab ns n-${at} k-${star||'cup'}" style="--l:${HUE[c][0]};--dk:${HUE[c][1]};--gl:${HUE[c][2]}">${two[0]?img(two[0],'l'):''}${two[1]?img(two[1],'r'):''}<div class="ngl"></div>${star?img(star,'m',w):''}${extra}${sparks()}<div class="nfd"></div></div>`;
export const cupPic=()=>`<img class="ncup" src="${src('cup')}" alt="">`;
