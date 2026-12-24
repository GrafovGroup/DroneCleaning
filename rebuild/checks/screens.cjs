/* Representative captures and narrower layouts. Check keyboard-visible navigation,
   static content without JavaScript, text clipping and solid background contrast. */
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {origin,dest,mode,metadata,samples,run,slug,launch,open,goto,snap,finish}=require('./preview.cjs');
const pair=r=>[r,metadata.pages[r].counterpart];
const homes=pair('/');
const important=['/', '/get-a-quote', '/services/window-cleaning', '/services/window-cleaning/toronto',
  '/cost-comparison', '/for-operators', '/cities', '/operators'].flatMap(pair);
const checks=[], screens=[], results=[], findings=[];
const directories=Object.keys(metadata.pages)
  .filter(r=>r==='/operators'||r==='/cities'||/^\/services\/[^/]+$/.test(r)).flatMap(pair);
function measure() {
  const all=(s,root=document)=>Array.from(root.querySelectorAll(s));
  const css=e=>getComputedStyle(e);
  const visible=e=>e&&!e.closest('details:not([open]) > :not(summary)')&&e.getClientRects().length&&css(e).visibility!=='hidden'&&css(e).opacity!=='0';
  const rgba=s=>s.startsWith('rgb')?s.match(/\d+\.?\d*/g).map(Number):null;
  const luminance=c=>c.slice(0,3).map(n=>n/255).reduce((sum,v,i)=>
    sum+[.2126,.7152,.0722][i]*(v<=.04045?v/12.92:((v+.055)/1.055)**2.4),0);
  const ratio=(a,b)=>(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
  const blend=(fore,back)=>fore.slice(0,3).map((n,i)=>n*(fore[3]??1)+back[i]*(1-(fore[3]??1)));
  let sampled=0,skipped=0,lowest=Infinity,overlap=0;
  const contrast=[],clipped=[],overlaps=[];
  const walker=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  for(let t=walker.nextNode();t;t=walker.nextNode()){
    const text=t.nodeValue.trim().slice(0,70),el=t.parentElement;
    if(!text||!visible(el)||el.closest('[aria-hidden=true],.skip-link,.skip,option,select,style,script,svg,textarea,.sr-only,[inert],[hidden],noscript')) continue;
    const c=css(el),fg=rgba(c.color),layers=[];
    let left=0,right=innerWidth,measureColor=!!fg,scrollable=false,done=false;
    for(let a=el;a;a=a.parentElement){
      const cs=css(a),bg=rgba(cs.backgroundColor);
      if(['auto','scroll'].includes(cs.overflowX))scrollable=true;
      if(['hidden','clip'].includes(cs.overflowX)){
        const box=a.getBoundingClientRect();left=Math.max(left,box.left);right=Math.min(right,box.right);
      }
      if(cs.opacity!=='1'||cs.mixBlendMode!=='normal')measureColor=false;
      if(!done){
        if(!bg||cs.backgroundImage!=='none')measureColor=false;
        else layers.push(bg);
        if(bg&&(bg[3]??1)===1)done=true;
      }
    }
    const range=document.createRange();range.selectNodeContents(t);
    const boxes=[...range.getClientRects()].filter(b=>b.width>0&&b.height>0);
    if(!boxes.length)continue;
    if(!scrollable&&boxes.some(b=>b.left<left-2||b.right>right+2))clipped.push(text);
    if(!measureColor||!done){skipped++;continue;}
    const bg=layers.reduceRight((back,fore)=>blend(fore,back),[255,255,255]);
    const contrastValue=ratio(luminance(blend(fg,bg)),luminance(bg)),fs=parseFloat(c.fontSize);
    sampled++;
    lowest=Math.min(lowest,contrastValue);
    const expected=fs>=24 || (parseFloat(c.fontWeight)>=700&&fs>=18.667)?3:4.5;
    if(contrastValue<expected-.01)contrast.push([text,c.color,bg.map(Math.round),+contrastValue.toFixed(2),expected,el.className]);
  }
  const header=document.querySelector('header'),links=all('a,button,summary',header).filter(visible);
  for(const [i,a] of links.entries()){
    const p=a.getBoundingClientRect();
    for(const b of links.slice(i+1)){
      const q=b.getBoundingClientRect();
      if(Math.min(p.right,q.right)-Math.max(p.left,q.left)>2&&Math.min(p.bottom,q.bottom)-Math.max(p.top,q.top)>2){
        overlap++; overlaps.push([a.textContent.trim().slice(0,45),b.textContent.trim().slice(0,45)]);
      }
    }
  }
  const title=document.querySelector('h1'),box=title.getBoundingClientRect();
  const animations=document.getAnimations().filter(a=>a.playState==='running'&&a.effect.getTiming().iterations===Infinity).length;
  return {width:innerWidth,height:document.documentElement.scrollHeight,canvas:document.documentElement.scrollWidth,
    viewportHeight:innerHeight,deviceScaleFactor:devicePixelRatio,title: title.innerText, h1Top:Math.round(box.top), h1Bottom:Math.round(box.bottom),h1Size:css(title).fontSize,
    headerHeight:header.offsetHeight, menu:Boolean(visible(header.querySelector('.nav-toggle'))),
    sampled,skipped,lowestSolidContrast:sampled?+lowest.toFixed(2):null,animations,
    ...(clipped.length?{clipped}:{}),...(contrast.length?{contrast}:{}),...(overlap?{overlaps}:{})};
}
async function capture(p,route,name,full=false){
  const width=p.viewportSize().width;
  screens.push({route,width,name,file:await snap(p,width+'-'+slug(route)+'-'+name,full)});
}
async function keyboard(p,route,width){
  const toggle=p.locator('.nav-toggle').first(),nav=p.locator('#primary').first();
  await p.keyboard.press('Tab');
  const focus=await p.evaluate(()=>{
    const el=document.activeElement,r=el.getBoundingClientRect(),s=getComputedStyle(el);
    return {label:el.innerText.trim().slice(0,60),tag:el.tagName,top:r.top,left:r.left,width:r.width,
      visible:r.bottom>0&&r.top<innerHeight&&r.right>0&&r.left<innerWidth,
      style:s.outline+' / '+s.boxShadow};
  });
  assert(focus.tag!=='BODY'&&focus.visible,'first keyboard target outside viewport');
  checks.push({route,width,check:'first tab',focus});
  if(focus.tag==='A'){
    const href=await p.evaluate(()=>document.activeElement.getAttribute('href'));
    if(href?.startsWith('#')){
      await p.keyboard.press('Enter');
      await p.waitForTimeout(120);
      assert.equal(new URL(p.url()).hash,href,'skip link');
      const dest=await p.evaluate(()=>document.getElementById(location.hash.slice(1))?.id);
      assert.equal('#'+dest,href);
      checks.push({route,width,check:'skip target',dest});
      await p.evaluate(()=>{history.replaceState(null,'',location.pathname);window.scrollTo({top:0,behavior:'instant'});});
    }
  }
  const drawer=await toggle.isVisible();
  if(drawer){
    await toggle.focus();
    await p.keyboard.press('Enter');
    await p.waitForTimeout(240);
    assert.equal(await toggle.getAttribute('aria-expanded'),'true','menu state after opening');
    await nav.waitFor({state:'visible'});
    const cut=await nav.evaluate(el=>[...el.querySelectorAll('a')].filter(a=>{
      const box=a.getBoundingClientRect();
      return box.width>0&&(box.left<0||box.right>innerWidth+1);
    }).length);
    assert.equal(cut,0,'menu links outside viewport');
    await capture(p,route,'keyboard-menu');
  }
  const first=nav.locator('.nav-drop summary').first();
  await first.focus();
  await p.keyboard.press('Enter');
  await p.waitForTimeout(100);
  const list=nav.locator('.nav-drop').first();
  assert(await list.evaluate(el=>el.open),'services dropdown did not open');
  await p.keyboard.press('Tab');
  const sublink=list.locator('a').first();
  assert(await sublink.evaluate(el=>el===document.activeElement),'first submenu link is not next in tab order');
  const panel=await list.locator('a').evaluateAll(links=>links.map(a=>{
    const r=a.getBoundingClientRect();
    return [a.pathname,r.left,r.right,r.width];
  }));
  assert.equal(panel.length,7,'expected services directory and 6 services');
  assert(panel.every(row=>row[1]>=-1 && row[2]<=width+1 && row[3]>0),'dropdown outside viewport');
  checks.push({route,width,check:'keyboard services dropdown'});
  if([390,1440].includes(width))await capture(p,route,'keyboard-services');
  await p.keyboard.press('Escape');
  await p.waitForTimeout(150);
  if(await list.evaluate(el=>el.open))findings.push([route,width,'Escape did not close dropdown']);
  if(drawer){
    if(await toggle.getAttribute('aria-expanded')==='true')await p.keyboard.press('Escape');
    await p.waitForTimeout(230);
    assert.equal(await toggle.getAttribute('aria-expanded'),'false','menu state after Escape');
    if(!await toggle.evaluate(el=>el===document.activeElement))findings.push([route,width,'Escape did not restore menu focus']);
    checks.push({route,width,check:'keyboard menu'});
  }
  const faq=p.locator('.faq summary');
  const total=await faq.count();
  assert.equal(total,15,'FAQ count');
  const disclosure=faq.first();
  await disclosure.focus();
  await p.keyboard.press('Enter');
  assert(await disclosure.evaluate(el=>el.parentElement.open),'FAQ keyboard open');
  await p.keyboard.press('Space');
  assert(!await disclosure.evaluate(el=>el.parentElement.open),'FAQ keyboard close');
  checks.push({route,width,check:'keyboard FAQ'});
}
async function directory(p,route,width){
  const list=p.locator('.inside [data-directory]');
  const field=list.getByRole('searchbox'),info=list.locator('[data-count]'),reset=list.locator('[data-reset]');
  const shown=list.locator('[data-place]:visible');
  assert(await field.isVisible(),'city search unavailable');
  assert.equal(await shown.count(),17,'initial city count');
  const original=await info.innerText();
  assert.equal(await info.getAttribute('aria-live'),'polite','count announcements');
  for(const value of ['montreal','MOnTRÉal','zzzzzzzz']){
    await field.fill(value);
    const expected=value.startsWith('z')?0:1;
    await p.waitForFunction(n=>[...document.querySelectorAll('.inside [data-place]')]
      .filter(a=>a.getClientRects().length).length===n,expected);
    assert.notEqual(await info.innerText(),original,'city result count did not update');
    if(expected)assert.match(await shown.first().getAttribute('href'),/montreal/,'unexpected city result');
  }
  await reset.click();
  assert.equal(await field.inputValue(),'','city reset left a query');
  assert.equal(await shown.count(),17,'restored city directory');
  assert.equal(await info.innerText(),original,'restored city count');
  if(!await field.evaluate(el=>el===document.activeElement))findings.push([route,width,'city reset focus']);
  checks.push({route,width,check:'city search, no match and reset'});
}
async function sample(browser,width){
  const zoom=width===720?{viewport:{width:720,height:480},deviceScaleFactor:2,isMobile:false,hasTouch:false}:{};
  const ctx=await open(browser,width,{reducedMotion:'reduce',...zoom});
  const p=await ctx.newPage();
  try{
    const targets=mode==='quick'?homes:[...new Set([...samples,...([390,1440].includes(width)?directories:[])])];
    for(const route of targets){
      try{
        await goto(p,route);
        const m=await p.evaluate(measure);
        results.push({route,...m});
        if(m.width!==width||m.canvas>width+1||m.clipped||m.overlaps)
          run.errors.push([route,width,'layout',m.clipped,m.overlaps,m.canvas]);
        if(m.contrast||m.animations)findings.push([route,width,'review contrast or motion',m.contrast?.length||0,m.animations]);
        if(homes.includes(route)||([390,1440].includes(width)&&important.includes(route)))
          await capture(p,route,'viewport');
        if(homes.includes(route)&&[390,1440].includes(width))
          await capture(p,route,'full',true);
        if(homes.includes(route)&&[320,390,768,1081,1440].includes(width))
          await keyboard(p,route,width);
        if([390,1440].includes(width)&&directories.includes(route))
          await directory(p,route,width);
      }catch(e){run.errors.push([route,width,e.message.split('\n')[0]]);}
    }
  }finally{await ctx.close();}
}
async function noScript(browser,width){
  const ctx=await open(browser,width,{javaScriptEnabled:false});
  try {
    const p=await ctx.newPage();
    for(const route of important){
      await goto(p,route);
      assert(await p.locator('h1').first().isVisible(),route+' no static heading');
      assert(await p.locator('main').first().isVisible(),route+' no static body');
      const links=await p.locator('a[href]').count();
      assert(links>1,route+' no static link alternatives');
      checks.push({route,width,check:'no JS',links});
    }
  }finally{await ctx.close();}
}
function compareIndex(){
  const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('"','&quot;').replaceAll('<','&lt;').replaceAll('>','&gt;');
  const rows=screens.filter(s=>s.name==='viewport'&&[1440,390].includes(s.width));
  const cards=rows.map(({route,width,file})=>{
    const d=width===1440?'desktop':'mobile', base=route==='/'?'home':route.slice(1).replaceAll('/','--');
    const old=path.relative(dest,path.resolve('reference',d,base+'.png')).split(path.sep).join('/');
    return '<section><h2>'+esc(route)+' · '+d+'</h2><div>'+
      [[old,'Archived'],['screens/'+file,'Private rebuild']].map(([src,text])=>
        '<figure style="--ratio:'+width+'/'+(width===1440?960:844)+'"><figcaption>'+text+'</figcaption><a href="'+esc(src)+'"><img loading="lazy" width="'+width+'" height="'+(width===1440?960:844)+'" src="'+esc(src)+'" alt="'+text+'"></a></figure>').join('')+'</div></section>';
  });
  fs.writeFileSync(path.join(dest,'compare.html'),'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DroneCleaning.ca comparison</title><style>body{font:16px system-ui;margin:3%;background:#f5f6f7;color:#102438}div{display:flex;gap:16px}section{margin:2em auto}figure{margin:0;max-width:49%}img{object-fit:cover;object-position:top;display:block;max-width:100%;height:auto;aspect-ratio:var(--ratio)}figcaption{margin-bottom:8px}a{display:block}h1,h2{overflow-wrap:anywhere}</style><h1>DroneCleaning.ca · First screens</h1>'+cards.join('')+'</html>');
}
async function main(){
  const browser=await launch();
  const widths=[1440,390,320,768,1024,720,1081,1280];
  try{
    const queue=[...widths];
    await Promise.all([1,2,3].map(async()=>{while(queue.length)await sample(browser,queue.shift());}));
    for(const width of [390,1440])await noScript(browser,width);
  }finally{await browser.close();}
  screens.sort((a,b)=>b.width-a.width||a.route.localeCompare(b.route)); compareIndex();
  const totals={measurements:results.length,widths:widths.length,captures:screens.length,interactions:checks.length,
    needsReview:findings.length,solidTextSamples:results.reduce((sum,r)=>sum+r.sampled,0)};
  finish('screens.json',{totals,results,screens,checks,findings});
}
main().catch(e=>{console.error(e);process.exitCode=1});
