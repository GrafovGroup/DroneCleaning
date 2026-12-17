/* Build a standalone, searchable gallery. All thumbnail previews are embedded.
   Usage: node tools/gallery.cjs [reference-directory] */
'use strict';
const fs = require('node:fs'), path = require('node:path'), sharp = require('sharp');
const dir = process.argv[2] || 'reference';
const load = name => JSON.parse(fs.readFileSync(path.join(dir,name),'utf8'));
const screens=load('screens.json'), metadata=load('capture.json');
const esc=s=>String(s).replace(/[<>&"']/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[c]));
const tag=r=>r.route==='/404'?'Error page':r.route.includes('?')?'Quote selections':r.route==='/' || r.route==='/fr'?'Home':
 /\/(get-a-quote|soumission)$/.test(r.route)?'Quote form':/\/(operators|operateurs|for-operators|pour-operateurs)$/.test(r.route)?'Operators':
 /\/services\/[^/]+\//.test(r.route)?'Local services':r.route.includes('/services')?'Services':r.route.includes('/industries')?'Industries':
 /\/(cities|villes)/.test(r.route)?'Cities':r.route.includes('/blog')?'Blog':/\/(privacy|terms|confidentialite|conditions)$/.test(r.route)?'Legal':'Guides';
const groups=['Home','Quote form','Operators','Services','Local services','Industries','Cities','Guides','Blog','Legal','Quote selections','Error page'];
const order=r=>groups.indexOf(tag(r));
screens.sort((a,b)=>order(a)-order(b)||a.route.localeCompare(b.route)||Number(a.state!=='page')-Number(b.state!=='page')||a.state.localeCompare(b.state)||a.device.localeCompare(b.device));
const interactive=screens.filter(s=>s.state!=='page').length;
const optionalLink=(file,label)=>fs.existsSync(path.join(dir,file))?'<a href="'+file+'">'+label+'</a>':'';
const intro=`<!doctype html><html lang="en-CA"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>DroneCleaning.ca • Visual archive</title>
<style>
*{box-sizing:border-box}body{background:#f6f8fc;color:#111a31;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;margin:0}header{background:#0f0f1e;color:white}
.wrap{max-width:1440px;margin:auto;padding-inline:clamp(16px,4vw,60px)}
header .wrap{padding-block:36px 32px}header p{margin:0;color:#bdcbe1}h1{font-size:clamp(2rem,5vw,3.5rem);line-height:1.1;margin:8px 0 18px;letter-spacing:-.045em}h1 span{color:#3da5ff}h1 small{display:block;letter-spacing:0;font-size:20px;margin-top:10px;font-weight:500}nav{margin-top:14px;display:flex;gap:15px;flex-wrap:wrap;font-size:14px}nav a{color:#99ceff}a{color:#0657b7;text-underline-offset:3px}input,select,button,.button{background:white;color:inherit;border:1px solid #c9d4e0;border-radius:8px;padding:10px 12px;min-width:0;font:inherit;cursor:pointer;text-decoration:none}input{cursor:text}button:hover,.button:hover{background:#edf5ff}a:focus-visible,input:focus-visible,select:focus-visible,button:focus-visible{outline:3px solid #339cff;outline-offset:3px}form{display:grid;gap:10px;grid-template-columns:minmax(240px,1fr) repeat(5,auto);padding-top:24px}#status{display:block;padding:15px 0;font-size:15px;font-weight:600}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(290px,100%),1fr));gap:20px;padding-bottom:50px}
article{background:white;overflow:hidden;border:1px solid #dce4ee;border-radius:12px;box-shadow:0 2px 5px #26335309}article:focus-within{outline:3px solid #339cff}article a{display:block;text-decoration:none;color:inherit;height:100%}article a:hover h2{color:#0657b7}article a:hover img{filter:brightness(1.15)}
.preview{height:225px;background:#e4eaf3;display:grid;place-items:center;overflow:hidden}.preview img{width:100%;height:100%;max-height:225px;object-fit:cover;object-position:top}.mobile img{width:auto;max-width:100%;object-fit:contain}
.copy{padding:15px 18px 18px}h2{font-size:18px;font-weight:650;line-height:1.3;margin:8px 0}code{word-break:break-word;font-size:13px;color:#405270}
.info{font-size:12px;text-transform:uppercase;color:#0657b7;letter-spacing:.05em;font-weight:600}.dims{color:#586682;font-size:13px;margin-top:12px}
dialog{height:97dvh;width:min(98vw,1600px);max-width:none;max-height:none;padding:0;border:none;border-radius:12px;overflow:hidden;background:#edf2f7;color:inherit}dialog[open]{display:flex;flex-direction:column}dialog::backdrop{background:#0f0f1eee}body:has(dialog[open]){overflow:hidden}.actions{display:flex;align-items:center;justify-content:space-between;background:white;padding:12px 16px;gap:6px}.actions div{flex:1;overflow-wrap:anywhere}.actions strong{display:block;font-size:16px}.actions code{display:block;font-size:13px}#canvas{overflow:auto;flex:1}#canvas img{max-width:100%;margin:auto;display:block}#canvas.actual img{max-width:none}
@media(max-width:1050px){form{grid-template-columns:repeat(3,1fr)}input{grid-column:1/-1}}
@media(max-width:670px){form{grid-template-columns:repeat(2,1fr)}form button{grid-column:1/-1}.actions{flex-wrap:wrap;padding:10px;font-size:14px}.actions div{flex:0 0 100%}.actions button,.button{padding:6px}header .wrap{padding-block:24px}nav{gap:12px}}
</style></head><body>
<header><div class="wrap"><p>Live capture · ${esc(metadata.start.slice(0,10))} · Chrome ${esc(metadata.browser)}</p>
<h1>Drone<span>Cleaning</span>.ca<small>Visual archive</small></h1>
<p>${screens.length-interactive} full-page references and ${interactive} interactive views from the English and French site. Desktop at 1440 × 960 and mobile at 390 × 844. Select a preview to view the original PNG.</p>
<nav><a href="screens.json">Image index</a><a href="layouts.json">Measurements</a><a href="network.json">Requests</a>${optionalLink('breakpoints.json','Breakpoints')}${optionalLink('comparison.json','Pixel comparison')}${optionalLink('../docs/DESIGN.md','Design notes')}</nav></div></header>
<main class="wrap"><form id="controls" role="search">
<input aria-label="Search captures" type="search" id="search" placeholder="Search titles, paths or controls">
<select id="language" aria-label="Language"><option value="">All languages</option><option value="en">English</option><option value="fr">Français</option></select>
<select id="device" aria-label="Screen"><option value="">Both screens</option><option value="desktop">Desktop</option><option value="mobile">Mobile</option></select>
<select id="group" aria-label="Section"><option value="">All sections</option>${groups.filter(g=>screens.some(r=>tag(r)===g)).map(g=>'<option>'+esc(g)+'</option>').join('')}</select>
<select id="kind" aria-label="View"><option value="">All captures</option><option value="page">Full pages</option><option value="state">Interactions</option></select>
<button type="reset">Reset</button></form><output id="status" aria-live="polite">${screens.length} captures</output><div id="grid">\n`;
async function card(r){
  const mobile=r.device==='mobile';
  const width=mobile?220:600;
  const img=await sharp(path.join(dir,r.file)).extract({top:0,left:0,width:r.width,height:Math.min(r.height,r.viewport[1])}).resize({width}).webp({quality:76}).toBuffer();
  const title=r.state==='page'?r.title.split(/\s+[|–—]\s+DroneCleaning\.ca$/)[0]:r.caption;
  const lang=r.route==='/404'?'':r.route.startsWith('/fr')?'fr':'en';
  return `<article data-device="${r.device}" data-language="${lang}" data-kind="${r.state==='page'?'page':'state'}" data-group="${esc(tag(r))}"><a href="${esc(r.file)}" title="${esc(r.url)}">
<div class="preview ${r.device}"><img alt="" loading="lazy" src="data:image/webp;base64,${img.toString('base64')}"></div>
<div class="copy"><div class="info">${esc(tag(r))} · ${lang?lang+' · ':''}${r.device}</div><h2>${esc(title)}</h2>
<code>${esc(r.route)}</code><div class="dims">${r.full?'Full page':'Viewport'} · ${r.width} × ${r.height} · PNG</div></div></a></article>\n`;
}
const end=`</div></main>
<dialog aria-labelledby="title"><div class="actions"><div><strong id="title"></strong><code id="path"></code></div>
<button type="button" id="prev" aria-label="Previous image">←</button><button type="button" id="next" aria-label="Next image">→</button>
<button type="button" id="zoom">1:1</button><a class="button" id="image" href="#" target="_blank" rel="noopener">PNG ↗</a><button type="button" id="close">Close</button></div>
<div id="canvas"><img id="full" alt=""></div></dialog>
<script>
const by=id=>document.getElementById(id), dialog=document.querySelector('dialog'), cards=Array.from(document.querySelectorAll('article'));
const norm=t=>t.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');
let visible=cards, active=0;
function filter(){
  const q=norm(by('search').value).trim().split(/\\s+/);
  visible=cards.filter(card=>{
    const text=norm(card.textContent);
    card.hidden=!q.every(w=>text.includes(w))||['language','device','group','kind'].some(k=>by(k).value&&by(k).value!==card.dataset[k]);
    return !card.hidden;
  });
  by('status').textContent=visible.length+' of '+cards.length+' captures';
}
by('controls').oninput=filter;by('controls').onreset=()=>setTimeout(filter,0);by('controls').onsubmit=e=>e.preventDefault();
function view(i){
  active=(i+visible.length)%visible.length;
  const c=visible[active], url=c.querySelector('a').href;
  by('title').textContent=c.querySelector('h2').textContent+' · '+c.dataset.device;
  by('path').textContent=c.querySelector('code').textContent+' · '+(active+1)+' / '+visible.length;
  by('full').src=url;by('full').alt=by('title').textContent;by('image').href=url;
  by('canvas').scrollTo(0,0);
  if(!dialog.open)dialog.showModal();
}
cards.forEach(c=>c.querySelector('a').onclick=e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||!dialog.showModal)return;
  e.preventDefault();view(visible.indexOf(c));
});
by('prev').onclick=()=>view(active-1);by('next').onclick=()=>view(active+1);by('close').onclick=()=>dialog.close();
dialog.onclose=()=>by('full').removeAttribute('src');
by('zoom').onclick=()=>by('zoom').textContent=by('canvas').classList.toggle('actual')?'Fit':'1:1';
dialog.onkeydown=e=>{if(e.key==='ArrowLeft')view(active-1);if(e.key==='ArrowRight')view(active+1)};
filter();
</script></body></html>\n`;
(async()=>{
  const parts=[intro];
  for(const r of screens)parts.push(await card(r));
  fs.writeFileSync(path.join(dir,'index.html'),parts.join('')+end);
})().catch(e=>{console.error(e);process.exitCode=1});
