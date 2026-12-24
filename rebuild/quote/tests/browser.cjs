/*
  Run with Node and Playwright. The first argument is the local preview root.
  Every request is fulfilled from local files or a synthetic API reply.
  No browser request can reach a production site or a Formspree server.
  The optional second argument is a screenshot directory. The optional
  third is an extracted dronecleaning.ca deployment root for the mocks.
*/
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require('playwright');
const root = path.resolve(process.argv[2]);
const out = process.argv[3] ? path.resolve(process.argv[3]) : null;
if (out) fs.mkdirSync(out,{recursive:true});
const production = 'https://dronecleaning.ca';
const api = 'https://formspree.io/f/xeaoyvbj';
const mailbox = 'mailto:info@dronerentals.ca';
const deployment = process.argv[4] ? path.resolve(process.argv[4]) : null;
const packageFiles = deployment ? null : JSON.parse(require('node:child_process').execFileSync('python3',['-B','-c',`
import base64,json,zipfile
with zipfile.ZipFile("DroneCleaning-WHC.zip") as deployment:
    names = ("get-a-quote/index.html","fr/soumission/index.html",".htaccess","assets/quote.js","assets/quote.css","assets/base.js","assets/base.css")
    print(json.dumps({k:base64.b64encode(deployment.read("dronecleaning.ca/"+k)).decode() for k in names}))
`], {encoding:'utf8'}));
const readRelease = file => deployment ? fs.readFileSync(path.join(deployment,file)) :
  (packageFiles[file] ? Buffer.from(packageFiles[file],'base64') : fs.readFileSync(path.join(root,file)));
const csp = readRelease('.htaccess').toString().match(/Header always set Content-Security-Policy "([^"]+)"/)[1];
assert(csp.split(';').some(section => section.trim().startsWith('connect-src ') && section.includes(api)));
assert.deepEqual(readRelease('assets/quote.js'),fs.readFileSync(path.join(root,'assets/quote.js')));
const report = {checks:[],blocked:[],errors:[],localReplies:0,mockedPosts:0};
const routes = ['/get-a-quote','/fr/soumission'];
const fakeName = 'Jordan Example', fakeEmail = 'jordan@example.invalid';
const sleep = delay => new Promise(resolve=>setTimeout(resolve,delay));
const pass = s => report.checks.push(s);
const names = ['window-cleaning','solar-panel-cleaning','building-facade','pressure-washing','roof-cleaning','gutter-cleaning','multiple-services'];
const aliases = ['nettoyage-vitres','nettoyage-panneaux-solaires','facade-immeuble','lavage-pression','nettoyage-toiture','nettoyage-gouttieres'];
let browser;
async function setup(width,mode='preview') {
  const origin = ['mock','noscript','preview-at-apex'].includes(mode) ? production :
    mode==='non-apex' ? 'https://www.dronecleaning.ca' : 'http://127.0.0.1:18796';
  const release = !['preview','preview-at-apex'].includes(mode);
  const context = await browser.newContext({
    offline:true,
    viewport:{width,height:900},reducedMotion:'reduce', serviceWorkers:'block',
    locale:'en-CA', javaScriptEnabled:mode!=='noscript'
  });
  const calls = [];
  await context.route('**/*',async route=>{
    const request = route.request(), url = new URL(request.url());
    const block = () => {report.blocked.push({host:url.host,method:request.method()}); return route.abort();};
    if (url.href===api && mode==='mock' && request.method()==='POST') {
      const headers = request.headers();
      const body = await new Response(request.postDataBuffer(),{headers:{'Content-Type':headers['content-type']}}).formData();
      calls.push({fields:Object.fromEntries(body),referrer:headers.referer,accept:headers.accept,
                  cookie:headers.cookie,origin:headers.origin});
      report.mockedPosts++;
      await sleep(175);
      const cors = {'Access-Control-Allow-Origin':origin};
      const answers = [
        {status:503,json:{error:'unavailable'}},
        {status:422,json:{errors:[{message:'bad data'}]}},
        {status:429,json:{error:'rate limited'}},
        {status:200,body:'<html>unexpected</html>',contentType:'text/html'},
        {status:200,json:{ok:false,errors:[{message:'rejected'}]}},
        {status:200,json:{ok:true,next:'/thanks'}}
      ];
      const reply = answers[calls.length-1];
      if (!reply) return block();
      return route.fulfill({...reply,headers:cors});
    }
    if (url.origin !== origin || request.method() !== 'GET') return block();
    const file = path.resolve(root,'.'+url.pathname, routes.includes(url.pathname) ? 'index.html':'');
    if (!file.startsWith(root+path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile())return block();
    report.localReplies++;
    if (release) {
      const mime = {'.html':'text/html; charset=utf-8','.css':'text/css','.js':'application/javascript',
        '.woff2':'font/woff2','.svg':'image/svg+xml','.webp':'image/webp','.png':'image/png','.ico':'image/x-icon'};
      return route.fulfill({body:readRelease(path.relative(root,file)),contentType:mime[path.extname(file)],
        headers:{'Content-Security-Policy':csp}});
    }
    return route.fulfill({path:file});
  });
  const p = await context.newPage();
  p.on('pageerror', e=>report.errors.push(e.message));
  p.on('console', m=>{
    if (m.type()==='error' && !(mode==='mock' && /503|422|429/.test(m.text())))report.errors.push(m.text());
    assert(!m.text().includes(fakeEmail));
  });
  p.setDefaultTimeout(6000);
  const loc = sel => p.locator('[data-quote] '+sel);
  const get = name => loc('[name="'+name+'"]');
  const open = async target=>{
    await p.goto(origin+target);
    await p.evaluate(()=>document.fonts.ready);
  };
  async function capture(tag) {
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    if (out) await p.screenshot({path:path.join(out,tag+'.png'),fullPage:true});
  }
  return {p,context,loc,get,open,capture,calls};
}

async function quote(width,fr) {
  const {p,context,loc,get,open,capture,calls}=await setup(width);
  const name = (fr?'fr':'en')+'-'+width;
  const start = routes[+fr];
  await open(start+'?city=montreal&service='+ (fr?aliases[1]:names[1]) +'&property=solar&floors=16&area=45000#preview-failure');
  assert(await loc('[name=service][value=solar-panel-cleaning]').isChecked());
  assert.equal(await get('city').inputValue(),'montreal');
  assert.equal(await get('buildingType').inputValue(),'solar');
  assert.equal(await get('floors').inputValue(),'16');
  assert.equal(await get('area').inputValue(),'45000');
  assert.equal(await get('city').locator('option').count(),19);
  await capture(name+'-quote');
  await loc('[data-review]').click();
  assert.equal(await p.evaluate(()=>document.activeElement.name),'name');
  await get('name').fill(fakeName);
  await get('email').fill('bad-address');
  await get('phone').fill('44');
  await get('notes').fill('Synthetic review. Leave lift access clear. <em>test</em>');
  await loc('[data-review]').click();
  assert.equal(await p.evaluate(()=>document.activeElement.name),'email');
  assert.equal(await loc('[aria-invalid=true]').count(),2);
  await get('email').fill(fakeEmail);
  await get('phone').fill('+1 416 555 0141');
  await get('service').first().focus();
  await p.keyboard.press('Space');
  assert.equal(await loc('[name=service]:checked').count(),2);
  await loc('[data-review]').focus();
  await p.keyboard.press('Enter');
  await loc('[data-review-panel]').waitFor();
  assert.equal(await loc('[data-summary] em').count(),0);
  assert((await loc('[data-summary]').textContent()).includes('<em>test</em>'));
  await p.goBack();
  await loc('[data-entry]').waitFor();
  assert.equal(await get('email').inputValue(),fakeEmail);
  await p.goForward();
  await loc('[data-review-panel]').waitFor();
  const href = await p.locator('[data-language]').first().getAttribute('href');
  assert(!/Jordan|example|45000|5550|test/.test(href));
  await p.locator('[data-language]').first().click();
  await loc('[data-review-panel]').waitFor();
  assert.equal(new URL(p.url()).pathname,routes[1-Number(fr)]);
  assert(!p.url().includes('jordan'));
  assert((await loc('[data-summary]').innerText()).includes(fakeEmail));
  assert((await loc('[data-summary]').innerText()).includes('45000'));
  await loc('[data-edit]').click();
  assert.equal(await get('city').inputValue(),'montreal');
  assert.equal(await get('phone').inputValue(),'+1 416 555 0141');
  await get('notes').fill(fr ? 'Panneaux sur le toit et vitres de l’entrée. Accès par la cour.' : 'Solar panels on the roof and entrance windows. Access through the yard.');
  await get('city').selectOption('other');
  await loc('[data-review]').click();
  assert.equal(await p.evaluate(()=>document.activeElement.name),'otherCity');
  await get('otherCity').fill('Gatineau, QC');
  await loc('[data-review]').click();
  await p.reload();
  await loc('[data-review-panel]').waitFor();
  await capture(name+'-translated-review');
  assert((await loc('[data-summary]').innerText()).includes('Gatineau'));
  await p.locator('[data-language]').first().click();
  await loc('[data-review-panel]').waitFor();
  await p.evaluate(()=>history.replaceState(history.state,'',location.pathname+location.search+'#preview-failure'));
  await p.reload();
  await loc('[data-send]').evaluate(el=>{el.click();el.click();});
  await loc('[data-error]').waitFor();
  assert((await loc('[data-summary]').innerText()).includes('Gatineau'));
  await capture(name+'-failure');
  await loc('[data-send]').click();
  await loc('[data-done]').waitFor();
  assert.equal(calls.length,0);
  assert(!await p.evaluate(()=>JSON.stringify(sessionStorage).includes('jordan')));
  assert(!await p.evaluate(()=>JSON.stringify(localStorage).includes('jordan')));
  assert.equal(await get('name').inputValue(),'');
  await capture(name+'-success');
  await loc('[data-again]').click();
  assert.equal(await get('name').inputValue(),'');
  await loc('[data-review]').click();
  assert.equal(await p.evaluate(()=>document.activeElement.name),'service');
  await context.close();
  pass(name+' quote preset, keyboard, validation, review, history, translation, edit, failure, retry, no transfer, reset');
}

async function operator(fr) {
  const {p,context,loc,get,open,capture}=await setup(fr ? 360 : 1280);
  await open(routes[+fr]+'?intent=operator&city=toronto');
  assert(await loc('h1 [data-for=operator]').isVisible());
  assert(await loc('[name=service]').first().isHidden());
  await get('company').fill('Synthetic Team');
  await get('name').fill(fakeName);
  await get('email').fill(fakeEmail);
  await loc('[data-review]').click();
  assert.equal(await p.evaluate(()=>document.activeElement.name),'notes');
  await get('notes').fill('This is a local-only test application.');
  await loc('[data-review]').click();
  await capture((fr?'fr':'en')+'-operator');
  await p.locator('[data-language]').first().click();
  await loc('[data-review-panel]').waitFor();
  assert((await loc('[data-summary]').innerText()).includes('Synthetic Team'));
  assert(!p.url().includes('Synthetic'));
  await loc('[data-send]').click();
  await loc('[data-done]').waitFor();
  await loc('[data-again]').click();
  await get('name').fill('Private');
  await loc('[data-clear]').click();
  assert.equal(await get('name').inputValue(),'');
  assert(!await p.evaluate(()=>JSON.stringify(sessionStorage).includes('Private')));
  await context.close();
  pass((fr?'fr':'en')+' operator application validation, language, simulation, clear');
}

async function mock(fr,operator) {
  const {p,context,loc,get,open,calls,capture}=await setup(fr?320:1440,'mock');
  const tag=(fr?'fr':'en')+'-'+(operator?'operator':'quote')+'-formspree';
  await open(routes[+fr]+(operator?'?intent=operator&city=halifax':'?service=window-cleaning&service=roof-cleaning&city=toronto&property=office'));
  assert(await loc('[data-preview]').isHidden());
  assert(await loc('[data-fallback]').isHidden());
  await get('name').fill(fakeName);
  await get('email').fill(fakeEmail);
  await get('notes').fill('Synthetic network test. Édifice');
  if (operator) await get('company').fill('Synthetic Team');
  await loc('[data-review]').click();
  assert.match(await loc('[data-disclosure]').innerText(),/Formspree/);
  assert.equal(calls.length,0);
  await capture(tag+'-review');
  await loc('[data-send]').evaluate(el=>{el.click();el.click();});
  await loc('[data-error]').waitFor();
  assert.equal(calls.length,1);
  const submission = calls[0];
  const values = submission.fields;
  assert.equal(submission.accept,'application/json');
  assert.equal(submission.cookie,undefined);
  assert.equal(submission.referrer,production+'/');
  assert.equal(submission.origin,production);
  assert.equal(values.name,fakeName);
  assert.equal(values.email,fakeEmail);
  assert.equal(values.intent,operator?'operator':'quote');
  assert.equal(values.locale,fr?'fr':'en');
  assert.equal(values.subject,operator?'DroneCleaning.ca operator application':'DroneCleaning.ca quote request');
  assert.equal(values._gotcha,'');
  assert.equal(values.city,operator?'halifax':'toronto');
  assert.equal(values.notes,'Synthetic network test. Édifice');
  assert.equal(values.service,operator?undefined:'window-cleaning, roof-cleaning');
  assert.equal(values.company,operator?'Synthetic Team':undefined);
  assert.equal(values.buildingType,operator?undefined:'office');
  assert.match(values.reference,/^[a-f0-9]{12}$/);
  assert(!JSON.stringify(values).includes('info@dronerentals.ca'));
  assert((await loc('[data-error]').textContent()).includes(values.reference));
  assert.equal(await loc('[data-alternate] a').getAttribute('href'),mailbox);
  await capture(tag+'-error');
  await p.reload();
  for (const count of [2,3,4,5]) {
    await loc('[data-send]').click();
    await loc('[data-error]').waitFor();
    assert.equal(calls.length,count);
    assert.deepEqual(submission,calls.at(-1));
    assert((await loc('[data-summary]').innerText()).includes(fakeEmail));
    assert(await loc('[data-done]').isHidden());
    assert(await loc('[data-edit]').isEnabled());
  }
  await loc('[data-send]').click();
  await loc('[data-done]').waitFor();
  assert.equal(calls.length,6);
  assert.deepEqual(submission,calls.at(-1));
  assert((await loc('[data-done]').textContent()).includes(values.reference));
  assert(!await p.evaluate(()=>JSON.stringify(sessionStorage).includes('jordan')));
  await capture(tag+'-success');
  await context.close();
  pass(tag+' deployment, CSP, approval step, one post per click, 503, 422, 429, HTML, JSON rejection, retry, acceptance');
}

async function gates(mode) {
  const {context,loc,get,open,calls}=await setup(390,mode);
  await open('/get-a-quote?city=regina&service=roof-cleaning&property=office');
  assert(await loc('[data-preview]').isVisible());
  await get('name').fill(fakeName);
  await get('email').fill(fakeEmail);
  await loc('[data-review]').click();
  await loc('[data-send]').click();
  await loc('[data-done]').waitFor();
  assert.match(await loc('[data-done]').innerText(),/Nothing was sent/);
  assert.equal(calls.length,0);
  await context.close();
  pass(mode+' simulation only');
}

async function storage() {
  const noStorage=await setup(390);
  await noStorage.p.addInitScript(()=>Object.defineProperty(window,'sessionStorage',{get(){throw new Error('Unavailable');}}));
  await noStorage.open('/get-a-quote?city=regina&service=roof-cleaning&property=office');
  assert(await noStorage.loc('[data-storage]').isVisible());
  await noStorage.get('name').fill(fakeName);
  await noStorage.get('email').fill(fakeEmail);
  await noStorage.loc('[data-review]').click();
  assert((await noStorage.loc('[data-summary]').innerText()).includes(fakeEmail));
  await noStorage.loc('[data-send]').click();
  await noStorage.loc('[data-done]').waitFor();
  await noStorage.context.close();
  pass('storage refusal warns and allows in-page review');

  const {p,context,loc,get,open}=await setup(640);
  await open('/get-a-quote');
  await get('name').fill('Pending quote');
  await open('/get-a-quote?intent=operator');
  assert.equal(await get('name').inputValue(),'');
  await get('name').fill('Pending operator');
  await open('/fr/soumission');
  assert.equal(await get('name').inputValue(),'Pending quote');
  await p.evaluate(()=>{
    for(const key of Object.keys(sessionStorage).filter(k=>k.startsWith('dc.request.'))) {
      const row=JSON.parse(sessionStorage.getItem(key));
      row.edited=Date.now()-3*3600*1000;
      sessionStorage.setItem(key,JSON.stringify(row));
    }
  });
  await open('/get-a-quote');
  assert.equal(await get('name').inputValue(),'');
  await open('/fr/soumission?intent=operator');
  assert.equal(await get('name').inputValue(),'');
  assert(!await p.evaluate(()=>JSON.stringify(sessionStorage).includes('Pending')));
  await context.close();
  pass('intent-specific drafts and two-hour expiry on reopen');
}

async function extras() {
  const {p,context,loc,get,open}=await setup(320);
  for(const route of routes) {
    for(const [i,slug] of [...names,...aliases].entries()) {
      await open(route+'?service='+slug);
      assert.deepEqual(await loc('[name=service]:checked').evaluateAll(els=>els.map(e=>e.value)),[names[i%7]]);
    }
  }
  await loc('[data-clear]').click();
  await open('/get-a-quote?city=bad&area=-2&floors=65536&service=bad&name=ignored');
  assert.equal(await get('name').inputValue(),'');
  assert.equal(await get('floors').inputValue(),'');
  assert.equal(await get('city').inputValue(),'');
  assert.equal(await get('area').inputValue(),'');
  assert.equal(await loc('[name=service]:checked').count(),0);
  await context.close();
  pass('all service keys, French aliases, invalid preset rejection');
  const noJS=await setup(320,'noscript');
  for(const route of routes) {
    await noJS.open(route);
    assert.equal(await noJS.loc('form').getAttribute('method'),'dialog');
    assert(await noJS.loc('[data-review]').isDisabled());
    assert(await noJS.loc('[data-fallback] a').isVisible());
    assert.equal(await noJS.loc('[data-fallback] a').getAttribute('href'),mailbox);
    await noJS.capture(route.includes('/fr/')?'fr-no-js':'en-no-js');
  }
  await noJS.context.close();
  pass('EN + FR no-JS email fallback and inert form');
}

(async()=>{
  browser=await chromium.launch({channel:'chrome',args:['--host-resolver-rules=MAP * ~NOTFOUND']});
  try {
    await Promise.all([quote(1440,false),quote(390,true),quote(320,false),quote(820,true)]);
    await Promise.all([operator(false),operator(true),extras(),storage()]);
    await Promise.all([mock(false,false),mock(true,false),mock(false,true),mock(true,true)]);
    await Promise.all(['local-release','non-apex','preview-at-apex'].map(gates));
    assert.equal(report.mockedPosts,24);
    assert.deepEqual(report.blocked,[]);
    assert.deepEqual(report.errors,[]);
    report.checks.sort();
    console.log(JSON.stringify(report,null,2));
  } finally { await browser.close(); }
})().catch(e=>{console.error(e,report);process.exitCode=1;});
