// The 2-second pick: one design for the previews and for the game (test copy).
// pickCSS: the style. pickHTML(o): the overlay. o={title,sub,slow,t,cards:[power,move,move],miss}
export const EL={ice:['#7fe8ff','#2a8cff','#0c3a9c'],fire:['#ffd04a','#ff6a1f','#a3160a'],lightning:['#fff066','#ffb21e','#6b2bd1'],shadow:['#d8a6ff','#8a3cff','#2a0d5c'],water:['#7ff3ff','#18a6ff','#0b3f9a'],tree:['#c8ff6a','#3fcf3a','#0d6b2a'],stone:['#f0d29a','#b88a4a','#5a3a1c'],sand:['#ffe9a8','#e8b04a','#8a5a18'],iron:['#eef3ff','#9aa8c8','#3a4560'],wind:['#e8fff6','#7fe8c8','#1f7a66']};
export const pickCSS=`
#pk{position:fixed;inset:0;z-index:60;pointer-events:none;font-family:Rubik,system-ui,sans-serif;color:#fff;-webkit-user-select:none;user-select:none}
#pk .vig{position:absolute;inset:0;background:radial-gradient(ellipse 75% 70% at 50% 42%,transparent 55%,rgba(6,10,40,.62) 100%);box-shadow:inset 0 0 0 3px rgba(255,210,30,.0)}
#pk .lines{position:absolute;inset:0;opacity:.18;background:repeating-linear-gradient(100deg,transparent 0 46px,rgba(255,255,255,.55) 46px 48px,transparent 48px 120px);mask:radial-gradient(ellipse 70% 60% at 50% 45%,transparent 60%,#000 100%);-webkit-mask:radial-gradient(ellipse 70% 60% at 50% 45%,transparent 60%,#000 100%)}
#pk .top{position:absolute;left:0;right:0;top:calc(10px + env(safe-area-inset-top));display:flex;flex-direction:column;align-items:center;gap:2px}
#pk .band{padding:3px 64px 5px;background:linear-gradient(90deg,transparent,rgba(10,16,58,.88) 18%,rgba(10,16,58,.88) 82%,transparent);text-align:center}
#pk .ttl{font-weight:900;font-style:italic;font-size:30px;line-height:1.05;letter-spacing:.5px;text-transform:uppercase;color:#ffd21e;text-shadow:0 3px 0 #9a4a00,0 0 18px rgba(255,180,30,.55);-webkit-text-stroke:1px #6b2a00}
#pk .sub{font-weight:800;font-size:13px;color:#e6ecff;letter-spacing:.3px}
#pk .slow{position:absolute;left:calc(14px + env(safe-area-inset-left));top:calc(12px + env(safe-area-inset-top));font-weight:900;font-style:italic;font-size:13px;padding:4px 10px;border-radius:99px;background:#ff3d6a;box-shadow:0 3px 0 #8a0f2a;letter-spacing:.6px}
#pk .row{position:absolute;left:0;right:0;bottom:calc(18px + env(safe-area-inset-bottom));display:flex;justify-content:center;align-items:flex-end;gap:12px;pointer-events:auto}
#pk .card{position:relative;width:138px;height:98px;border-radius:18px;background:linear-gradient(170deg,#3a4fb4,#1b2670 70%);border:3px solid rgba(255,255,255,.85);box-shadow:0 6px 0 #0a1040,0 10px 22px rgba(0,0,0,.45);display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding:0 8px 9px;box-sizing:border-box;cursor:pointer;transition:transform .08s}
#pk .card:active{transform:translateY(4px);box-shadow:0 2px 0 #0a1040}
#pk .ic{position:absolute;top:-20px;left:50%;margin-left:-23px;width:46px;height:46px;border-radius:50%;background:linear-gradient(180deg,#ffe25a,#ff9d1e);border:3px solid #fff;box-shadow:0 4px 0 #9a4a00;display:flex;align-items:center;justify-content:center}
#pk .ic svg{width:27px;height:27px;fill:#14205e}
#pk .nm{font-weight:900;font-style:italic;font-size:19px;line-height:1;white-space:nowrap;text-transform:uppercase;text-shadow:0 2px 0 rgba(0,0,0,.45);text-align:center}
#pk .ds{margin-top:4px;font-weight:800;font-size:11px;line-height:1.15;color:#cfd8ff;text-align:center}
#pk .key{position:absolute;top:7px;right:9px;font-weight:900;font-size:11px;color:rgba(255,255,255,.55)}
#pk .card.pw{width:176px;height:124px;border-color:#fff;align-items:flex-start;padding:0 0 12px 14px;overflow:visible}
#pk .card.pw .art{position:absolute;right:-16px;bottom:6px;height:160px;filter:drop-shadow(0 4px 6px rgba(0,0,0,.45))}
#pk .card.pw .tag{position:absolute;top:-13px;left:12px;font-weight:900;font-style:italic;font-size:12px;letter-spacing:.8px;padding:4px 10px 4px 8px;border-radius:8px;background:#ff8a1e;border:2px solid #fff;box-shadow:0 3px 0 #8a3a00;display:flex;align-items:center;gap:4px}
#pk .card.pw .tag svg{width:14px;height:14px;fill:#fff}
#pk .card.pw .nm{font-size:21px;white-space:normal;text-align:left;max-width:110px;position:relative}
#pk .card.pw .ds{text-align:left;color:#fff;max-width:104px;position:relative;opacity:.92}
#pk .card.pw .glow{position:absolute;inset:-9px;border-radius:24px;pointer-events:none}
#pk .tmr{position:relative;width:62px;height:62px;margin-bottom:34px;flex:none}
#pk .tmr .ring{position:absolute;inset:0;border-radius:50%}
#pk .tmr .in{position:absolute;inset:6px;border-radius:50%;background:#101a5a;border:2px solid rgba(255,255,255,.25);display:flex;flex-direction:column;align-items:center;justify-content:center}
#pk .tmr b{font-weight:900;font-style:italic;font-size:22px;line-height:1}
#pk .tmr i{font-style:normal;font-weight:800;font-size:9px;color:#cfd8ff;letter-spacing:.5px}
#pk .miss{position:absolute;left:0;right:0;bottom:calc(2px + env(safe-area-inset-bottom));text-align:center;font-weight:800;font-size:10.5px;color:#ffb7c4;text-shadow:0 1px 2px #000}
#pk.out{transition:opacity .25s;opacity:0}
`;
export function pickHTML(o){const[c1,c2,c3]=EL[o.el]||EL.ice,t=Math.max(0,o.t??2),f=t/2,warn=t<.7?'#ff3d3d':'#ffd21e',[P,...M]=o.cards;
const mv=(c,i)=>`<div class="card" data-i="${i+1}"><span class="key">${i+2}</span><div class="ic">${c.icon}</div><div class="nm"${c.name.length>10?' style="font-size:16px"':''}>${c.name}</div><div class="ds">${c.desc}</div></div>`;
return `<div class="vig"></div><div class="lines"></div><div class="slow">SLOW-MO</div>
<div class="top"><div class="band"><div class="ttl">${o.title}</div><div class="sub">${o.sub}</div></div></div>
<div class="row">
<div class="card pw" data-i="0" style="background:linear-gradient(160deg,${c1} 0%,${c2} 45%,${c3} 100%);box-shadow:0 6px 0 ${c3},0 0 0 3px ${c1}55,0 0 28px ${c2}cc"><div class="glow" style="box-shadow:0 0 22px ${c1}aa"></div><div class="tag">${o.bolt}POWER</div>${P.art?`<img class="art" src="${P.art}">`:''}<div class="nm">${P.name}</div><div class="ds">${P.desc}</div></div>
<div class="tmr"><div class="ring" style="background:conic-gradient(${warn} ${f*360}deg,rgba(255,255,255,.14) 0)"></div><div class="in"><b>${t.toFixed(1)}</b><i>TAP ONE</i></div></div>
${M.map(mv).join('')}</div><div class="miss">${o.miss}</div>`}
