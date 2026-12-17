/* Full restore drill. Requires Node and Playwright with a local Chrome installation.
   Only localhost GETs are allowed. Never point this at production. */
'use strict';
const { chromium } = require('playwright');
const fs = require('node:fs'), assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const [dir, dest, quick] = process.argv.slice(2);
if (!dir || !dest) throw Error('node tools/browser.cjs EXPORT REPORT.json [sample]');
const read = p=>JSON.parse(fs.readFileSync(p,'utf8'));
const routes = Object.keys(read('project/routes.json'));
const captures = read('archive/resources.json');
const slugs = ['window-cleaning','solar-panel-cleaning','building-facade','pressure-washing','roof-cleaning','gutter-cleaning','multiple-services'];
const queries = captures.filter(r=>r.kind==='query').map(r=>r.url.split('.ca')[1]);
const tests = [...routes.filter(u=>!quick||['/','/blog','/cost-comparison','/fr/comparaison-couts','/fr/operateurs','/fr','/get-a-quote','/fr/soumission','/operators','/fr/blogue','/services/window-cleaning/toronto','/fr/villes/regina'].includes(u)),...queries,'/404'];
let origin, browser;
const report={pages:[], checks:[], errors:[], nonlocal:[], failures:[], requests:0};
const server=spawn(process.env.PYTHON || 'python3',['tools/serve.py',dir,'--port','0'],{stdio:['ignore','pipe','inherit']});
async function inspect(page,route,width) {
  const response=await page.goto(origin+route,{waitUntil:'load',timeout:25000});
  const error=route==='/404';
  assert.equal(response.status(),error?404:200);
  assert.equal(page.url(),origin+route);
  const row=await page.evaluate(async()=>{
    const all=s=>Array.from(document.querySelectorAll(s));
    const bad=[];
    await Promise.all(Array.from(document.images).map(async i=>{
      i.loading='eager';
      try { await i.decode(); if(!i.naturalWidth) throw Error('image'); } catch {bad.push(i.src);}
    }));
    await document.fonts.ready;
    const links=all('a[href]').map(a=>a.getAttribute('href'));
    const fragments=links.filter(h=>h.startsWith('#')&&!document.getElementById(h.slice(1)));
    const local=links.filter(h=>!h.startsWith('#')&&!/^https?:|^mailto:|^tel:/.test(h));
    const langs=all('header a').filter(a=>['EN','FR'].includes(a.textContent.trim())).map(a=>a.getAttribute('href'));
    const pairs=all('link[hreflang]').filter(a=>a.hreflang!=='x-default').map(a=>new URL(a.href).pathname);
    return {
      title:document.title, h1:document.querySelector('h1')?.textContent.trim(), lang:document.documentElement.lang,
      width:innerWidth,height:document.documentElement.scrollHeight,overflow:document.documentElement.scrollWidth-innerWidth,
      mainOverflow:document.querySelector('main')?.scrollWidth-innerWidth||0,
      images:document.images.length,bad,fragments,local,langs,pairs,
      fontFamilies:[...new Set([...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family))],
      schema:all('script[type="application/ld+json"]').map(s=>JSON.parse(s.textContent)).length,
      selected:all('input[name=service]').findIndex(i=>i.checked)
    };
  });
  const {local,langs,pairs,bad,fragments,...metrics}=row;
  report.pages.push({route,...metrics,internalLinks:local.length});
  assert.equal(row.width,width);
  assert(row.title && row.h1);
  if(error)return;
  assert(row.fontFamilies.includes('Inter'),'Inter');
  assert.equal(row.lang,/^\/fr(\/|$)/.test(route)?'fr-CA':'en-CA');
  assert.deepEqual(bad,[]);assert.deepEqual(fragments,[]);
  assert.deepEqual([...new Set(local.filter(h=>!routes.includes(h)&&!queries.includes(h)))],[]);
  assert.deepEqual(langs.sort(),pairs.sort());
  assert.equal(row.selected,slugs.indexOf(new URL(page.url()).searchParams.get('service')));
  assert(row.overflow<=1,'root overflow '+row.overflow);
}
async function interact(ctx,width) {
  const p=await newTab(ctx);
  p.setDefaultTimeout(6000);
  for(const fr of [false,true]) {
    const lang=fr?'fr':'en', home=fr?'/fr':'/', quote=fr?'/fr/soumission':'/get-a-quote';
    const done=what=>report.checks.push([width,lang,what]);
    await p.goto(origin+home);
    if(width<1280){
      await p.locator('header button').first().click();
      const panel=p.locator('.overflow-y-auto').filter({has:p.locator('a')}).first();
      assert(await panel.isVisible());
      assert((await panel.locator('a').count())>6);
      await panel.locator('button').first().click();
      assert.equal(await panel.count(),0);
      done('mobile drawer');
    } else {
      await p.locator('header nav a').first().hover();
      assert((await p.locator('header nav a').count())>7);
      await p.mouse.move(1,1);
      done('service menu');
    }
    const hero=p.locator('[data-hero-quote-card]');
    const prices=Object.values(read('project/ui/prices-'+lang+'.json'));
    for(let i=0;i<6;i++){
      await hero.locator('button').nth(i).evaluate(b=>b.click());
      assert.equal(await hero.locator('a').getAttribute('href').then(u=>new URL(u,origin).pathname+new URL(u,origin).search),quote+'?service='+slugs[i]);
      assert.equal(await hero.locator('[aria-live]').textContent(),prices[i]);
    }
    done('six prices and deep links');
    const count=await p.locator('main details summary').evaluateAll(xs=>xs.filter(x=>{x.click();const open=x.parentElement.open;x.click();return open&&!x.parentElement.open}).length);
    assert(count>0);done('FAQ '+count);
    if(width<640){
      const a=p.locator('a[href^="https://"]').last(), before=await a.getAttribute('href');
      await p.locator('[aria-label="Next"]').last().evaluate(b=>b.click());
      assert.notEqual(await a.getAttribute('href'),before);
      await p.locator('[aria-label="Previous"]').last().evaluate(b=>b.click());
      assert.equal(await a.getAttribute('href'),before);
    }else {
      const strip=p.locator('.overflow-x-auto').last();
      const before=await strip.evaluate(e=>e.scrollLeft);
      await p.locator('[aria-label="Scroll right"]').last().evaluate(b=>b.click());
      await p.waitForFunction(v=>[...document.querySelectorAll('.overflow-x-auto')].pop().scrollLeft!==v,before);
    }
    done('network carousel');
    await p.goto(origin+(fr?'/fr/comparaison-couts':'/cost-comparison'));
    const calcs=await p.evaluate(()=>{
      const sliders=[...document.querySelectorAll('input[type=range]')];
      return [[1,1000],[47,72000],[80,200000]].map(vals=>{
        sliders.forEach((s,i)=>{s.value=vals[i];s.dispatchEvent(new Event('input',{bubbles:true}))});
        return [...document.querySelectorAll('main .text-4xl.font-mono')].map(e=>Number(e.textContent.replace(/\D/g,'')));
      });
    });
    assert.deepEqual(calcs,[[1,1000],[47,72000],[80,200000]].map(([n,a])=>[Math.round((2200*n+.3*a)*.62),Math.round(Math.ceil(1.2*n)*.8),62]));
    done('three savings estimates');
    await p.goto(origin+quote);
    await p.locator('[name=email]').fill('not-an-email');
    await p.locator('[name=notes]').fill('short');
    assert.deepEqual(await p.evaluate(()=>[document.querySelector('[name=email]').validity.typeMismatch,document.querySelector('[name=notes]').validity.tooShort]),[true,true]);
    done('email and ten-character notes constraints');
    const formResult=await p.evaluate(()=>{
      const form=document.querySelector('form');
      // Only our local simulation is exercised, no production scripts in this export.
      if(location.hostname!=='127.0.0.1' || !document.querySelector('meta[http-equiv="Content-Security-Policy"]')) throw Error('not local');
      form.requestSubmit();
      const invalid=form.matches(':invalid');
      for(const s of document.querySelectorAll('form select'))s.selectedIndex=1;
      document.querySelector('input[type=radio]').checked=true;
      document.querySelector('input[type=checkbox]').checked=true;
      for(const [key,val] of Object.entries({name:'Demo',email:'example@example.invalid',phone:'12',notes:'Local form test'}))form.elements.namedItem(key).value=val;
      form.requestSubmit();
      const phoneError=!!form.querySelector('[role=alert]');
      form.elements.namedItem('phone').value='4165550100';
      form.requestSubmit();
      return [invalid,phoneError,!!document.querySelector('main [role=status]'),form.elements.namedItem('phone').value];
    });
    assert.deepEqual(formResult,[true,true,true,'+14165550100']);done('required, invalid phone, local confirmation');
  }
  await p.goto(origin+'/operators');
  const results=await p.evaluate(()=>{
    const buttons=[...document.querySelectorAll('main button')];
    return [...buttons,buttons[0]].map(b=>{b.click();return b.parentElement.nextElementSibling.children.length;});
  });
  assert.equal(results.length,19);assert(results[0]>0&&results.includes(0)&&results[0]===results[18]);
  report.checks.push([width,'en','17 operator city filters and reset']);
  await p.goto(origin+'/services/window-cleaning/toronto');
  const switchTo=p.locator('header a').filter({hasText:/^FR$/});
  await Promise.all([p.waitForURL(origin+'/fr/services/nettoyage-vitres/toronto'),switchTo.evaluate(el=>el.click())]);
  report.checks.push([width,'both','service city language switch']);
  await p.close();
}
async function newTab(ctx){
 const p=await ctx.newPage();
 p.on('pageerror',e=>report.errors.push([p.url(),String(e)]));
 p.on('console',m=>{if(m.type()==='error'&&!(p.url().endsWith('/404')&&m.text().includes('404'))) report.errors.push([p.url(),m.text()])});
 return p;
}
async function run(){
 origin=await new Promise((resolve,reject)=>{
   server.stdout.once('data',d=>resolve(d.toString().match(/http:\/\/127\.0\.0\.1:\d+/)[0]));
   server.once('exit',()=>reject(Error('Server failed')));
 });
 browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-sync']});
 report.browser=browser.version();
 for(const width of [1440,390]){
   const ctx=await browser.newContext({viewport:{width,height:width===390?844:960},isMobile:width===390,hasTouch:width===390,serviceWorkers:'block',locale:'en-CA'});
   await ctx.route('**/*',r=>{
     const q=r.request();report.requests++;
     if(new URL(q.url()).origin===origin && q.method()==='GET')return r.continue();
     report.nonlocal.push([q.method(),q.url()]);return r.abort();
   });
   ctx.on('response',r=>{if(r.status()>=400&&r.url()!==origin+'/404')report.failures.push([r.url(),r.status()])});
   ctx.on('requestfailed',q=>report.failures.push([q.url(),q.failure()?.errorText]));
   const queue=tests.slice();
   await Promise.all(Array.from({length:quick?2:4},async()=>{
     const p=await newTab(ctx);
     while(queue.length){
       const route=queue.shift();
       try{await inspect(p,route,width)}catch(e){report.errors.push([route,width,e.message.slice(0,350)])}
       if(report.pages.length%80===0)console.log(width,report.pages.length,report.errors.length,report.failures.length);
     }
     await p.close();
   }));
   try{await interact(ctx,width)}catch(e){report.errors.push(['interactions',width,e.stack.slice(0,650)])}
   await ctx.close();
 }
 report.pages.sort((a,b)=>a.route.localeCompare(b.route)||a.width-b.width);
 const totals={navigations:report.pages.length,requests:report.requests,errors:report.errors.length,blocked:report.nonlocal.length,failed:report.failures.length,checks:report.checks.length};
 console.log(totals,report.errors.slice(0,4),report.failures.slice(0,4));
 fs.writeFileSync(dest,JSON.stringify({totals,...report},null,1)+'\n');
 if(totals.navigations!==tests.length*2 || totals.errors || totals.blocked || totals.failed) process.exitCode=1;
}
run().catch(e=>{console.error(e);process.exitCode=1}).finally(async()=>{if(browser)await browser.close();server.kill()});
