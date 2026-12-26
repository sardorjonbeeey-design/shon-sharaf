// node build.mjs : puts the changed source code into a new playable page, build/match.html
// Models, pictures, sounds and fonts are taken from match.html, so nothing else is needed.
import fs from 'fs';import {buildSync} from 'esbuild';
const old=fs.readFileSync('match.html','utf8');fs.mkdirSync('build',{recursive:true});
buildSync({entryPoints:['match/game.js'],bundle:true,minify:true,format:'iife',outfile:'build/match.js',nodePaths:['node_modules']});
const js=fs.readFileSync('build/match.js','utf8').replaceAll('</script','<\\/script');
const a=old.lastIndexOf('<script>')+8,z=old.lastIndexOf('</script>');
let page=old.slice(0,a)+js+old.slice(z);
const e=page.indexOf('</style>'),head=page.slice(0,e),f=head.lastIndexOf('@font-face'),c=head.indexOf('}',f)+1;
page=head.slice(0,c)+fs.readFileSync('ui/ui.css','utf8')+fs.readFileSync('match/match.css','utf8')+page.slice(e);
fs.writeFileSync('build/match.html',page);
fs.writeFileSync('build/match.bin.gz',Buffer.from(old.match(/window\.DATA="([^"]+)"/)[1],'base64'));
console.log('build/match.html',(page.length/1e6).toFixed(1)+' MB');
