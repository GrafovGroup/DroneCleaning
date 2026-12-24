/* Shared guards for the two Chrome checks. Local, read-only previews only. */
'use strict';
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const [origin = 'http://127.0.0.1:8173', dest = 'work/qa', mode] = process.argv.slice(2);
assert.match(origin, /^http:\/\/127\.0\.0\.1:\d+$/, 'Only a loopback HTTP origin is accepted');
fs.mkdirSync(dest,{recursive:true});
const load = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const save = (file,obj) => fs.writeFileSync(path.join(dest,file), JSON.stringify(obj,null,1)+'\n');
const metadata = load(path.join(dest,'metadata.json'));
const routes = Object.keys(metadata.pages);
const samples = ['/', '/services', '/services/window-cleaning', '/services/window-cleaning/toronto',
  '/services/solar-panel-cleaning/charlottetown', '/industries', '/industries/commercial-buildings',
  '/cities', '/cities/toronto', '/technology', '/cost-comparison', '/compliance',
  '/operators', '/for-operators', '/get-a-quote', '/blog', '/blog/how-drone-cleaning-works',
  '/blog/transport-canada-drone-regulations-2026','/privacy', '/terms'
].flatMap(r=>[r,metadata.pages[r]?.counterpart]).filter(r=>metadata.pages[r]);
const run = {requests:0, blocked:[], failures:[], errors:[], responses:{}};
const slug = route=>route === '/' ? 'home' : route.slice(1).replace(/[^a-z0-9-]/gi, '_');
const short = url=>url.startsWith(origin) ? url.slice(origin.length) : new URL(url).origin + new URL(url).pathname;

async function launch() {
  const browser=await chromium.launch({channel:'chrome',headless:true,
    args:['--disable-sync','--disable-background-networking','--disable-component-update']});
  run.browser=browser.version();
  return browser;
}
async function open(browser,width,options={}){
  const height = width===1440 ? 960 : width===390 ? 844 : width===320 ? 640 : 900;
  const mobile = width<=768;
  const ctx=await browser.newContext({viewport:{width,height},isMobile:mobile,hasTouch:mobile,
    deviceScaleFactor:1,serviceWorkers:'block',locale:'en-CA',timezoneId:'America/Toronto',...options});
  await ctx.routeWebSocket('**/*',ws=>{run.blocked.push(['websocket',short(ws.url())]);ws.close()});
  await ctx.route('**/*',r=>{
    const req=r.request(), url=new URL(req.url());
    run.requests++;
    if(url.origin===origin && req.method()==='GET' && !/^\/api(?:\/|$)/.test(url.pathname))return r.continue();
    run.blocked.push([req.method(),short(req.url())]);
    return r.abort();
  });
  ctx.on('response',r=>{
    const name=short(r.url());
    if(r.status()>=400 && !(r.status()===404 && name==='/404')) run.failures.push([name,r.status()]);
    run.responses[r.status()]=(run.responses[r.status()]||0)+1;
  });
  ctx.on('requestfailed',r=>run.failures.push([short(r.url()),r.failure()?.errorText]));
  ctx.on('page',p=>{
    p.on('pageerror',e=>run.errors.push([short(p.url()),width,e.message.slice(0,250)]));
    p.on('console',m=>{
      if(m.type()==='error' && !(p.url()===origin+'/404' && m.text().includes('404')))
        run.errors.push([short(p.url()),width,m.text().replaceAll(origin,'').slice(0,250)]);
    });
  });
  ctx.setDefaultTimeout(5000);
  ctx.setDefaultNavigationTimeout(25000);
  return ctx;
}
async function goto(p, route) {
  const r=await p.goto(origin+route,{waitUntil:'load'});
  assert.equal(r.status(), route==='/404'?404:200, route+' HTTP response');
  assert.equal(p.url(),origin+route,route+' unexpected redirect');
  const robots=(r.headers()['x-robots-tag']||'').toLowerCase();
  assert(robots.includes('noindex') && robots.includes('nofollow'),route+' preview indexing guard');
  await p.evaluate(()=>document.fonts.ready);
}
async function snap(p,name,fullPage=false){
  const folder=path.join(dest,'screens');
  fs.mkdirSync(folder,{recursive:true});
  if(fullPage)await p.evaluate(async()=>{
    for(const img of document.images)img.loading='eager';
    await Promise.all([...document.images].map(i=>i.decode()));
    await document.fonts.ready;
  });
  const file=name+'.png';
  await p.screenshot({path:path.join(folder,file),animations:'disabled',fullPage,caret:'hide',timeout:18000});
  return file;
}
function finish(file,data){
  const counts={requests:run.requests,errors:run.errors.length,failures:run.failures.length,blocked:run.blocked.length};
  save(file,{...data,...run,totals:{...data.totals,...counts}});
  console.log(file,{...data.totals,...counts});
  if(counts.errors||counts.failures||counts.blocked){
    console.log('Errors',run.errors.slice(0,6),'Failures',run.failures.slice(0,4),'Blocked',run.blocked.slice(0,4));
    process.exitCode=1;
  }
}
module.exports={origin,dest,mode,metadata,routes,samples,run,slug,short,launch,open,goto,snap,finish};
