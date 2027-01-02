// rec_live.js: on the players' server the new modes report to the same anonymous statistics as the match (inject.js). One short event per game
export const report=d=>{const{kind,...o}=d;window.TELL&&TELL('game',{m:kind,...Object.fromEntries(Object.entries(o).filter(([,v])=>v!==0&&v!==''&&v!=null&&typeof v!=='object').slice(0,14).map(([k,v])=>[k,typeof v==='string'?v.slice(0,40):v]))})};
