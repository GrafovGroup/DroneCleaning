/* Capture hydrated pages and visual references from the original site, or recheck
   a local export against saved references. Run from the project root. See docs/DESIGN.md. */
'use strict';
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const {chromium} = require('playwright'), sharp = require('sharp');
const [mode, target, dest, routesFile] = process.argv.slice(2);
const live = mode === 'capture';
const original = 'https://dronecleaning.ca';
if (!(live && target === original) && !(mode === 'compare' && /^http:\/\/127\.0\.0\.1:\d+$/.test(target))) {
  throw new Error('Usage: node tools/visual.cjs capture https://dronecleaning.ca NEW_DIR [paths.json] OR compare http://127.0.0.1:PORT NEW_DIR [paths.json]');
}
if (!dest || fs.existsSync(dest)) throw new Error('Specify a fresh output directory');
const getJSON = p => JSON.parse(fs.readFileSync(p,'utf8'));
const routes = routesFile ? getJSON(routesFile) :
  live ? getJSON('archive/resources.json').filter(r=>r.url.startsWith(original+'/') && (['page','query'].includes(r.kind) && r.status===200) || r.url===original+'/404').map(r=>r.url.slice(original.length))
       : getJSON('reference/screens.json').map(r=>r.route);
const selected = route => !/^\/(?:fr\/)?services\/[^/]+\/[^/]+$/.test(route)
  || route.endsWith('/toronto') || ['/services/window-cleaning/victoria','/fr/services/nettoyage-vitres/victoria'].includes(route);
const queue = [...new Set(routes)].filter(r=>live || selected(r));
if (queue.some(r=> !/^\/[a-z0-9\/-]*(?:\?service=[a-z-]+)?$/.test(r) || r.includes('//') || r.startsWith('/api/'))) throw new Error('Unsafe path');
if (!queue.length) throw new Error('No pages');
const sizes = {desktop:{width:1440,height:960}, mobile:{width:390,height:844}};
const ref = path.join(dest, 'reference');
const mkdir = p=>fs.mkdirSync(p,{recursive:true});
const put = (file,body)=>{ mkdir(path.dirname(file)); fs.writeFileSync(file,body); };
const json = (file,body)=>put(file,JSON.stringify(body,null,2)+'\n');
const sha = bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const delay = ms=>new Promise(resolve=>setTimeout(resolve,ms));
const cache = new Map(), network = new Map(), screens=[], pages=[], problems=[];
const slug = route=>route.slice(1).replaceAll('/','--').replace('?service=','__service-') || 'home';
const compare = async (rel,now) => {
  const then = fs.readFileSync(path.join('reference',rel));
  const decode = file=>sharp(file).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const [a,b] = await Promise.all([decode(then),decode(now)]);
  const sameSize = a.info.width === b.info.width && a.info.height === b.info.height;
  const result = {sameSize,identicalPNG:now.equals(then),reference:[a.info.width,a.info.height],local:[b.info.width,b.info.height]};
  // Compare co-located pixels without resampling or padding. Explicitly report
  // both dimensions if layout changes make the overlap smaller than either page.
  const w=Math.min(a.info.width,b.info.width), h=Math.min(a.info.height,b.info.height);
  let changed=0, over16=0, total=0, peak=0, xMin=w, yMin=h, xMax=0, yMax=0;
  for(let y=0;y<h;y++) {
    let i=3*y*a.info.width, j=3*y*b.info.width;
    for(let x=0;x<w;x++,i+=3,j+=3) {
      const r=Math.abs(a.data[i]-b.data[j]), g=Math.abs(a.data[i+1]-b.data[j+1]), b1=Math.abs(a.data[i+2]-b.data[j+2]);
      const delta=Math.max(r,g,b1); changed+=delta>0; over16+=delta>16;
      if (delta>16) {xMin=Math.min(xMin,x);yMin=Math.min(yMin,y);xMax=Math.max(xMax,x);yMax=Math.max(yMax,y);}
      total+=r+g+b1; peak=Math.max(peak,delta);
    }
  }
  Object.assign(result,{pixels:w*h,changed,over16,peak,meanAbsChannelError:+(total/(3*w*h)).toFixed(6),
    ...(over16?{boundsOver16:[xMin,yMin,xMax,yMax]}:{})});
  if(!sameSize || result.changed>0) put(path.join(dest,'differences',rel),now);
  return result;
};
// Interception disables Chromium's cache. Coalesce immutable assets between tabs
// to avoid re-requesting shared images, fonts or framework code on each route.
async function allow(route,source) {
  const req=route.request(), url=new URL(req.url()), type=req.resourceType();
  const prefetch=url.searchParams.has('_rsc') || req.headers()['next-router-prefetch'] || req.headers()['purpose']==='prefetch';
  const allowed=req.method()==='GET' && !url.pathname.startsWith('/api/') && !prefetch &&
    (url.origin===target || (live && ['https://fonts.gstatic.com','https://fonts.googleapis.com'].includes(url.origin))) &&
    (['document','script','stylesheet','image','font','media','manifest'].includes(type) || (type==='other' && url.pathname.endsWith('icon.svg'))) && !/\b(?:hm|xp)\.js\b/.test(url.pathname);
  const display=prefetch ? url.origin+url.pathname+'?_rsc=…' : allowed || url.origin==='https://app.wtf.ca' ? url.href : url.origin+url.pathname;
  const key=[display,req.method(),type].join('\t');
  if(!network.has(key)) network.set(key,{url:display,method:req.method(),type,policy:allowed?'allowed':prefetch?'blocked prefetch':'blocked',sources:new Set(),requests:0,gets:0,statuses:new Set()});
  const record=network.get(key);
  record.sources.add(source); record.requests++;
  if(!allowed) return route.abort();
  try {
    if(type==='document') {record.gets++; return await route.continue()}
    if(!cache.has(url.href)) {
      record.gets++;
      cache.set(url.href,(async()=>{
        const response=await route.fetch({timeout:30000,maxRedirects:0}), headers=response.headers();
        record.statuses.add(response.status());
        if(!response.ok()) throw new Error('GET '+display+' '+response.status());
        const body=await response.body();
        await response.dispose();
        const safe={};
        for (const name of ['content-type','cache-control','access-control-allow-origin','cross-origin-resource-policy']) if(headers[name]) safe[name]=headers[name];
        record.sha256=sha(body); record.bytes=body.length;
        if(live && url.hostname.startsWith('fonts.')) {
          const f=path.join(dest,'fonts',type==='stylesheet'?'google.css':path.basename(url.pathname));
          put(f,body);json(f+'.json',{url:url.href,when:new Date().toISOString(),headers:safe,sha256:record.sha256,agent:req.headers()['user-agent']});
        }
        return {status:200,headers:safe,body};
      })());
    }
    return await route.fulfill(await cache.get(url.href));
  } catch(err) {
    cache.delete(url.href);
    problems.push({source,asset:display,error:err.message.split('\n')[0]});
    await route.abort().catch(()=>{});
  }
}
function describe() {
  const one=s=>document.querySelector(s);
  const sample=(sel,e=one(sel))=>{
    if(!e) return null;
    const css=getComputedStyle(e),box=e.getBoundingClientRect();
    return {selector:sel,element:e.tagName.toLowerCase(),classes:e.getAttribute('class'),rect:[box.x,box.y,box.width,box.height].map(n=>+n.toFixed(2)),
      ...Object.fromEntries(['display','position','fontFamily','fontSize','fontWeight','lineHeight','letterSpacing','color','backgroundColor','backgroundImage',
        'padding','margin','gap','borderRadius','maxWidth','gridTemplateColumns'].map(k=>[k,css[k]]))};
  };
  const selectors=['body','header','header>div','header nav','header nav a','header button','main','main section','h1','h2','main p',
    'main .glass','main .grid','main .card-hover','main [aria-pressed]','main form','main input[type=email]','main summary','footer','footer a'];
  return {lang:document.documentElement.lang,title:document.title,viewport:[innerWidth,innerHeight],
    extent:[document.documentElement.scrollWidth,document.documentElement.scrollHeight],
    fonts:[...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family+' '+f.weight),
    invalidImages:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.getAttribute('src')),
    checked:[...document.querySelectorAll('input:checked')].map(e=>e.value),
    headerLinks:[...document.querySelectorAll('header a')].map(a=>a.getAttribute('href')),
    controls:[...document.querySelectorAll('button')].map(b=>b.getAttribute('aria-label') || b.innerText),
    styles:selectors.map(s=>sample(s)).filter(Boolean),
    sections:[...document.querySelectorAll('main section')].map(e=>({
      heading:e.querySelector('h1,h2')?.innerText,layout:sample('section',e)}))};
}
const center = async loc=>loc.evaluate(e=>e.scrollIntoView({block:'center',behavior:'instant'}));
const pause = page=>page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r()))));
async function states(page,route,mobile,snap) {
  if(['/', '/fr'].includes(route)) {
    if(mobile) {
      await page.locator('header button').first().click();
      const panel=page.locator('.overflow-y-auto').filter({has:page.locator('a')}).first();
      await panel.waitFor({state:'visible'});
      await snap('menu','Navigation drawer');
      if(await panel.evaluate(el=>el.scrollHeight > el.clientHeight)) {
        await panel.evaluate(el=>el.scrollTop=el.scrollHeight);
        await snap('menu-end','Navigation drawer, scrolled to language and quote links');
        await panel.evaluate(el=>el.scrollTop=0);
      }
      await panel.locator('button').first().click();
    } else {
      await page.locator('header nav a').first().hover();
      await page.waitForFunction(()=>document.querySelectorAll('header nav a').length>7);
      await snap('dropdown','Services menu on hover');
      await page.mouse.move(1,1);
    }
    const choices=page.locator('main button[aria-pressed]');
    for(let i=1;i<await choices.count();i++) {
      const choice=choices.nth(i);
      await center(choice); await choice.click(); await page.mouse.move(1,1);
      if(await choice.getAttribute('aria-pressed')!=='true') throw new Error('Hero selection failed');
      await snap('choice-'+i,'Quote selector · '+(await choice.innerText()));
    }
    const q=page.locator('main details summary').first();
    await center(q); await q.click(); await page.mouse.move(1,1);
    await snap('faq','First answer expanded');
    await page.evaluate(()=>window.scrollTo({top:document.documentElement.scrollHeight,behavior:'instant'}));
    await snap('footer','Footer and network');
    await page.locator(mobile?'button[aria-label=Next]':'button[aria-label="Scroll right"]').last().click();
    await page.mouse.move(1,1); await delay(600);
    await snap('network','Network, one step right');
  }
  if(['/cost-comparison','/fr/comparaison-couts'].includes(route)) {
    const sliders=page.locator('input[type=range]');
    for(const [name,floors,area] of [['minimum',1,1000],['example',35,87000],['maximum',80,200000]]) {
      for (const [i,n] of [floors,area].entries()) {
        await sliders.nth(i).evaluate((el,value)=>{
          Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,String(value));
          el.dispatchEvent(new Event('input',{bubbles:true}));
        },n);
      }
      await pause(page);
      const shown=await page.locator('main .card-hover .font-mono.text-2xl').first().innerText();
      if(Number(shown.replace(/[^0-9]/g,''))!==2200*floors+0.3*area) throw new Error('Calculator output not updated');
      await snap('calculator-'+name,'Calculator · '+floors+' floors · '+area.toLocaleString('en-CA')+' area',true);
    }
  }
  if(route==='/operators') {
    const choices=page.locator('main button');
    for (const [i,name,caption] of [[1,'toronto','Toronto operators'],[17,'empty','City with no listed operators']]) {
      await center(choices.nth(i)); await choices.nth(i).click(); await page.mouse.move(1,1);
      await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
      await snap(name,caption,true);
    }
  }
  if(['/get-a-quote','/fr/soumission'].includes(route)) {
    // No submission, Enter, click on a submit control or network validation.
    const form=page.locator('main form');
    await form.locator('input[type=radio]').first().check();
    for(const i of [0,1]) await form.locator('input[type=checkbox]').nth(i).check();
    for(const [name,index] of [['height',2],['area',1],['city',1]]) await form.locator('select[name='+name+']').selectOption({index});
    await form.locator('input[name=name]').fill('Exemple Demo');
    await form.locator('input[name=email]').fill('example@example.invalid');
    await form.locator('input[name=phone]').fill('4165550100');
    await form.locator('textarea').fill('Demo');
    await page.mouse.move(1,1);
    // Let native focus scrolling finish before taking the still at a
    // predictable page position. The live CSS requests smooth scrolling.
    await page.evaluate(()=>document.activeElement.blur());
    await delay(800);
    await page.evaluate(()=>window.scrollTo({top:0,behavior:'instant'}));
    await snap('filled','Synthetic input, no submission',true);
    const email=form.locator('input[type=email]');
    await email.fill('example'); await email.blur(); await delay(800); await center(email);
    await pause(page);
    await center(email);
    await snap('invalid','Invalid email after blur');
  }
}
async function main() {
  mkdir(dest);
  const mac='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME || (fs.existsSync(mac)?mac:undefined)});
  const metadata={browser:browser.version(),playwright:require('playwright/package.json').version,
    start:new Date().toISOString(),mode,viewports:sizes};
  const getPage=async mobile=>{
    const context=await browser.newContext({viewport:mobile?sizes.mobile:sizes.desktop,isMobile:mobile,hasTouch:mobile,deviceScaleFactor:1,serviceWorkers:'block',locale:'en-CA',timezoneId:'America/Toronto'});
    const page=await context.newPage();
    let source;
    await context.route('**/*',r=>allow(r,source));
    await context.routeWebSocket('**/*',ws=>ws.close());
    page.setDefaultTimeout(5000);
    page.on('pageerror',e=>problems.push({source,error:e.message.slice(0,150)}));
    page.on('response',r=>{
      if(r.request().resourceType()==='document') network.get([r.url(),'GET','document'].join('\t'))?.statuses.add(r.status());
    });
    return {page,at:route=>{source=route;}};
  };
  const render=async (slot,route,device)=>{
    const {page}=slot;slot.at(route);
    await page.mouse.move(1,1);
    const response=await page.goto(target+route,{waitUntil:'load',timeout:45000});
    if(response.status()!==(route==='/404'?404:200) || page.url()!==target+route) throw new Error('Route response '+response.status()+' at '+page.url());
    await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode().catch(()=>{})))});
    await pause(page); await delay(live?210:50);
    const meta=await page.evaluate(describe), when=new Date().toISOString();
    if(meta.invalidImages.length) throw new Error('Missing image '+meta.invalidImages.join(','));
    if(!meta.fonts.length && route!=='/404') throw new Error('No web fonts loaded');
    if(!meta.styles.some(s=>s.selector==='h1')) throw new Error('Missing H1');
    if(live && device==='desktop') {
      const html=await page.content();
      const rel=route.includes('?') ? path.join('archive/rendered-queries',slug(route)+'.html') : route==='/404'?'archive/rendered-error/404.html':path.join('archive/rendered',route,'index.html');
      put(path.join(dest,rel),html);
      Object.assign(meta,{dom:rel,domSHA256:sha(html)});
    }
    if (!selected(route)) {delete meta.styles;delete meta.sections;}
    pages.push({route,device,when,...meta});
    if(!selected(route)) return;
    const snap=async (state,caption,full=false)=>{
      await pause(page);
      const file=device+'/'+slug(route)+(state?'__'+state:'')+'.png';
      const record={route,url:original+route,device,lang:meta.lang,title:meta.title,state:state||'page',caption,full,file,viewport:meta.viewport};
      const bytes=await page.screenshot({fullPage:full,animations:'disabled',caret:'hide',timeout:25000});
      if(live) {
        put(path.join(ref,file),bytes);
        Object.assign(record,{when:new Date().toISOString(),width:bytes.readUInt32BE(16),height:bytes.readUInt32BE(20),sha256:sha(bytes),bytes:bytes.length});
        if(!state && (record.width!==meta.extent[0] || record.height!==meta.extent[1])) problems.push({source:route,device,error:'Screenshot and page dimensions differ',size:[record.width,record.height],extent:meta.extent});
        if(state) {
          const links=await page.evaluate(()=>[...new Set([...document.querySelectorAll('a[href]')].map(x=>x.getAttribute('href')).filter(s=>s.startsWith('/')))]);
          record.internalLinks=links;
        }
      } else Object.assign(record,await compare(file,bytes));
      screens.push(record);
    };
    await snap(null,'Full page',true);
    await states(page,route,device==='mobile',snap);
  };
  async function worker() {
    const desktop=await getPage(false),mobile=await getPage(true);
    while(queue.length) {
      const route=queue.shift();
      for (const [slot,device] of [[desktop,'desktop'],[mobile,'mobile']]) {
        if(device==='mobile' && !selected(route)) continue;
        try {await render(slot,route,device);}
        catch (e) {problems.push({source:route,device,error:e.message.slice(0,450)});console.error(route,device,e.message.slice(0,450));}
        if(live) await delay(125);
      }
      console.log(queue.length,'left',route,screens.length,'screens',problems.length,'problems');
    }
  }
  try {await Promise.all([worker(),worker()]);} finally {await browser.close();}
  const ordered=list=>list.sort((a,b)=>a.route.localeCompare(b.route)||a.device.localeCompare(b.device));
  const events=[...network.values()].map(r=>({...r,statuses:[...r.statuses],sources:[...r.sources].sort()})).sort((a,b)=>a.url.localeCompare(b.url));
  metadata.end=new Date().toISOString(); metadata.problems=problems;
  if(live) {
    json(path.join(ref,'capture.json'),metadata);
    json(path.join(ref,'screens.json'),ordered(screens));
    json(path.join(ref,'layouts.json'),ordered(pages));
    json(path.join(ref,'network.json'),events);
  } else {
    const missing=getJSON('reference/screens.json').filter(s=>routes.includes(s.route) && !screens.some(t=>t.file===s.file)).map(s=>s.file);
    const blocked=events.filter(e=>e.policy!=='allowed');
    json(path.join(dest,'comparison.json'),{...metadata,missing,blocked,results:ordered(screens)});
    console.log('Different dimensions',screens.filter(s=>!s.sameSize).length,'changed',screens.filter(s=>s.changed>0).length,'missing',missing.length,'blocked',blocked.length);
    // Differences are evidence to inspect, not a rendering failure. Use
    // EXACT=1 for a nonzero exit status on any changed pixel or dimension.
    if(missing.length || blocked.length || (process.env.EXACT==='1' && screens.some(s=>!s.sameSize || s.changed))) process.exitCode=1;
  }
  // Full-page PNGs include body overflow even when the root clips it.
  if(problems.some(p=>p.error!=='Screenshot and page dimensions differ')) process.exitCode=1;
}
main().catch(e=>{console.error(e);process.exitCode=1});
