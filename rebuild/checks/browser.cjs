/* Render each page at desktop and mobile widths. Check local redirects and
   every historical quote query. Requires the metadata.json from metadata.py. */
'use strict';
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const assert=require('node:assert/strict');
const {origin,mode,metadata,routes,samples,run,launch,open,goto,finish}=require('./preview.cjs');
const historical=fs.readFileSync('seo/quote-queries.csv','utf8').trim().split(/\r?\n/).slice(1).map(row=> {
  const url=new URL(row.split(',')[0]);return url.pathname+url.search;
});
const aliases=Object.fromEntries(Object.entries(metadata.pages)
  .filter(([p])=>/^\/fr\/services\/[^/]+$/.test(p)).map(([p,r])=>[p.split('/').pop(),r.counterpart.split('/').pop()]));
const handoffs=Object.keys(metadata.quoteLinks);
const redirectMap=JSON.parse(fs.readFileSync('rebuild/aliases.json','utf8'));
const queries=Array.from(new Set(historical.concat(mode==='sample'?handoffs.slice(0,6):handoffs)));
const results=[], addresses=[], followups=[], assets=[];
const jobs=mode==='sample'?samples:routes;

function inspect(){
  const all=(sel,scope=document)=>Array.from(scope.querySelectorAll(sel));
  const css=e=>getComputedStyle(e);
  const visible=e=>!e.closest('details:not([open]) > :not(summary)')&&e.getClientRects().length && css(e).visibility!=='hidden';
  const headings=all('h1').filter(visible);
  const links=all('a[href]').map(a=>a.getAttribute('href'));
  const clipped=[];
  // Text ranges expose clipped lines even if overflow-x is hidden on the root.
  for(const root of all('body>header,main,body>footer')){
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
    for(let t=walker.nextNode();t;t=walker.nextNode()){
      const el=t.parentElement;
      if(!t.nodeValue.trim()||!visible(el)||el.closest('[aria-hidden=true],.skip-link,.skip,option,select,style,script,svg,textarea,.sr-only,[inert],[hidden]'))continue;
      let min=0, max=innerWidth;
      for(let a=el;a&&a!==document.body;a=a.parentElement){
        const s=css(a);
        if(['auto','scroll'].includes(s.overflowX)){min=-Infinity;max=Infinity;break;}
        if(!['hidden','clip'].includes(s.overflowX))continue;
        const b=a.getBoundingClientRect();
        max=Math.min(max,b.right);min=Math.max(min,b.left);
      }
      const range=document.createRange();range.selectNodeContents(t);
      for(const rect of range.getClientRects()){
        if(rect.width>0 && (rect.left<min-2 || rect.right>max+2)){
          clipped.push([t.nodeValue.trim().slice(0,65),Math.round(rect.left),Math.round(rect.right),Math.round(min),Math.round(max)]);
        }
      }
    }
  }
  const controls=all('input:not([type=hidden]),select,textarea,button').filter(visible);
  const unnamed=controls.filter(el=>!el.labels?.length && !el.innerText.trim() && !el.getAttribute('aria-label')
    && !el.getAttribute('aria-labelledby') && !el.getAttribute('title') && !el.closest('[aria-hidden=true]'))
    .map(el=>[el.tagName,el.name,el.id,el.className]);
  const summary={
    lang:document.documentElement.lang,title:document.title,
    canonical:document.querySelector('link[rel=canonical]')?.href,
    headings:headings.map(e=>e.innerText.trim()),
    width:innerWidth,height:document.documentElement.scrollHeight,canvas:document.documentElement.scrollWidth,
    images:document.images.length,
    fonts:[...new Set([...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family))],
    assetErrors:[...document.images].filter(i=>i.currentSrc && !i.naturalWidth).map(i=>i.getAttribute('src')),
    schema:all('script[type="application/ld+json"]').map(s=>JSON.parse(s.textContent)).length,
    controls:controls.length,links:links.length,
    city:document.querySelector('[name=city]')?.value, property:document.querySelector('[name=buildingType]')?.value,
    checked:all('[name=service]:checked').map(el=>el.value),
    languageTargets:all('[data-language][href],a[hreflang]').map(a=>a.pathname),
    ...(clipped.length?{clipped}:{}),...(unnamed.length?{unnamed}:{})
  };
  return {summary,links};
}
async function check(p, route, width){
  await goto(p,route);
  if(route==='/404')return;
  await p.evaluate(async()=>{
    for(const img of document.images) img.loading='eager';
    await Promise.all([...document.images].map(img=>img.decode().catch(()=>{})));
    await document.fonts.ready;
  });
  const {summary:r,links}=await p.evaluate(inspect);
  const url=new URL(route,origin),base=url.pathname,meta=metadata.pages[base];
  results.push({route,...r});
  const problems=[];
  function expect(test,name,detail){if(!test)problems.push([name,detail]);}
  expect(r.width===width && r.canvas<=width+1,'viewport',[r.width,r.canvas]);
  expect(!r.clipped,'clipped text',r.clipped?.slice(0,3));
  expect(r.headings.length===1&&r.headings[0],'visible H1',r.headings);
  expect(r.title===meta.title,'title',r.title);
  expect(r.lang.toLowerCase()===meta.language+'-ca','language',r.lang);
  expect(r.canonical===meta.canonical,'canonical',r.canonical);
  expect(r.assetErrors.length===0,'image errors',r.assetErrors);
  expect(r.fonts.includes('Inter'),'local font',r.fonts);
  expect(r.schema>0,'structured data');
  expect(r.languageTargets.includes(meta.counterpart),'language switch',r.languageTargets);
  if(r.unnamed)followups.push([route,width,'Review accessible names',r.unnamed]);
  if(['/get-a-quote','/fr/soumission'].includes(base)){
    expect(await p.locator('[data-quote][data-delivery=preview]').count()===1,'preview guard absent');
  }
  const values=url.searchParams.getAll('service').flatMap(v=>v.split(','));
  if(values.length)expect(values.every(v=>r.checked.includes(aliases[v]||v)),'quote choice',r.checked);
  for(const key of ['city','property']){
    if(url.searchParams.has(key))expect(r[key]===url.searchParams.get(key),'quote '+key,r[key]);
  }
  if(url.searchParams.get('intent')==='operator'){
    expect((await p.locator('[data-quote] h1 [data-for=operator]').first().isVisible()),'operator application intent');
  }
  for(const href of links){
    const u=new URL(href,origin+route);
    if(u.origin!==origin)continue;
    const target=metadata.pages[u.pathname];
    if(!target && !metadata.assets[u.pathname]){problems.push(['broken rendered link',href]);continue;}
    if(u.hash && target)expect(target.ids.includes(decodeURIComponent(u.hash.slice(1))),'broken rendered fragment',href);
  }
  for(const problem of problems)run.errors.push([route,width,...problem]);
}
async function redirects(){
  const entries=[...jobs.filter(p=>p!=='/'),...queries].map(d=>[d.replace(/(\?|$)/,'/$1'),d,'slash']);
  for(const d of jobs)entries.push([(d==='/'?'':d)+'/index.html',d,'index']);
  for(const [source,target] of Object.entries(redirectMap)){
    assert(metadata.pages[target] && !metadata.pages[source],'invalid alias '+source);
    entries.push([source,target,'alias'],[source+'/',target,'alias slash'],
      [source+'?source=local%20check',target+'?source=local%20check','alias query']);
  }
  await Promise.all(Array.from({length:4},async()=>{
    while(entries.length){
      const [src,dest,kind]=entries.shift();
      try{
        const res=await fetch(origin+src,{redirect:'manual',signal:AbortSignal.timeout(12000)});
        const to=res.headers.get('location');
        addresses.push({kind,from:src,code:res.status,to});
        if(res.status!==308 || !to || new URL(to,origin).href!==origin+dest)
          run.errors.push([src,'redirect',res.status,to]);
        await res.arrayBuffer();
      }catch(e){run.errors.push([src,e.message]);}
    }
  }));
}
async function files(){
  for(const [name,entry] of Object.entries(metadata.assets)){
    try{
      const res=await fetch(origin+name,{redirect:'manual',signal:AbortSignal.timeout(12000)});
      const digest=createHash('sha256').update(new Uint8Array(await res.arrayBuffer())).digest('hex');
      const type=res.headers.get('content-type')||'';
      if(res.status!==200||digest!==entry.sha256||type.startsWith('text/html'))
        run.errors.push([name,'asset response mismatch',res.status,type]);
      assets.push({name,status:res.status,type,sha256:digest});
    }catch(e){run.errors.push([name,e.message]);}
  }
}
async function main(){
  assert.equal(historical.length,20);
  await redirects();
  await files();
  const browser=await launch();
  try{
    for(const width of [1440,390]){
      const queue=[...jobs,...queries,'/404'];
      await Promise.all(Array.from({length:4},async()=>{
        const ctx=await open(browser,width,{reducedMotion:'reduce'});
        // Full document navigation with clean state for each URL.
        await ctx.addInitScript(()=>{try{localStorage.clear();sessionStorage.clear()}catch{}});
        try{
          const p=await ctx.newPage();
          while(queue.length){
            const route=queue.shift();
            try{await check(p,route,width);}
            catch(e){run.errors.push([route,width,e.message.slice(0,300)]);}
            if(queue.length&&queue.length%75===0)console.log(width,queue.length,'left',run.errors.length,'errors');
          }
        }finally{await ctx.close();}
      }));
    }
  }finally{await browser.close();}
  if(results.length!==2*(jobs.length+queries.length))run.errors.push(['navigation count',results.length]);
  const totals={paths:jobs.length,redirects:addresses.length,aliases:Object.keys(redirectMap).length,assets:assets.length,
    historicalQuoteURLs:historical.length,quoteURLs:queries.length,views:results.length,
    expected404Checks:2,images:results.reduce((n,r)=>n+r.images,0),links:results.reduce((n,r)=>n+r.links,0),
    needsReview:followups.length};
  results.sort((a,b)=>a.route.localeCompare(b.route)||a.width-b.width);addresses.sort((a,b)=>a.from.localeCompare(b.from));
  finish('browser.json',{totals,results,redirects:addresses,assets,followups});
}
main().catch(e=>{console.error(e);process.exitCode=1});
