/* Validate transitions between different templates, including EN/FR and back. */
const assert=require('node:assert/strict');
const {launch,open,goto,finish,metadata}=require('./preview.cjs');
const results=[];
async function journey(browser,width,fr) {
 const ctx=await open(browser,width,{reducedMotion:'reduce'});
 const p=await ctx.newPage(),home=fr?'/fr':'/';
 const lang=async()=>{await p.locator('a[data-language]').click();await p.waitForLoadState('load')};
 const checked=async(name,value)=>assert.equal(await p.locator('[name='+name+']').inputValue(),value);
 const digits=s=>Number(s.replace(/[^0-9]/g,''));
 try{
  await goto(p,home);
  for(const step of ['02','03','01']){
    await p.locator('[data-slide="1"]').click();
    assert.equal(await p.locator('#position').innerText(),step);
    assert(metadata.pages[await p.locator('.caption').getAttribute('href')]);
  }
  await p.locator('[data-slide="-1"]').click();
  assert.equal(await p.locator('#position').innerText(),'03');
  const planner=p.locator('#planner');
  for(const [key,control] of [['service','solar-panel-cleaning'],['city','montreal']])
    await planner.locator('select[name='+key+']').selectOption(control);
  const href=await planner.locator('a').getAttribute('href');
  assert(metadata.pages[href] && href.endsWith('/montreal'));
  assert.match(await planner.locator('output').innerText(),/3.*8/);
  await lang();
  await checked('service','solar-panel-cleaning');
  await checked('city','montreal');
  await planner.locator('button').click();
  await p.locator('[data-quote]').waitFor();
  await p.waitForLoadState('load');
  await checked('city','montreal');
  assert(await p.locator('[name=service][value=solar-panel-cleaning]').isChecked());
  await p.goBack({waitUntil:'load'});
  await checked('service','solar-panel-cleaning');
  await planner.locator('a').click();
  assert.equal(new URL(p.url()).pathname,metadata.pages[href].counterpart);
  await p.locator('.in-hero a[href*="couts"],.in-hero a[href*="comparison"]').click();
  await p.waitForLoadState('load');
  const calc=p.locator('.calculator');
  for(const [key,f,a,amount] of [['Home',1,1000,950],['End',80,200000,89680],['Home',1,1000,950]]){
    for(const el of ['#floors','#area'])await calc.locator(el).press(key);
    assert.equal(digits(await calc.locator('li strong').first().innerText()),amount);
    assert.equal((await calc.locator('#floors').inputValue()),String(f));
    assert.equal((await calc.locator('#area').inputValue()),String(a));
  }
  await p.locator('#reset-example').click();
  await calc.locator('#floors').press('ArrowRight');
  await calc.locator('#area').press('ArrowLeft');
  await lang();
  assert.equal(await calc.locator('#floors').inputValue(),'21');
  assert.equal(await calc.locator('#area').inputValue(),'49000');
  assert.equal(digits(await calc.locator('li strong').first().innerText()),23142);
  await p.locator('#quote-estimate').click();
  await p.waitForLoadState('load');
  await checked('floors','21');await checked('area','49000');await checked('city','montreal');
  assert(await p.locator('[name=service][value=solar-panel-cleaning]').isChecked());
  await lang();
  await p.waitForLoadState('load');
  await checked('floors','21');await checked('area','49000');await checked('city','montreal');
  results.push({width,home,steps:'gallery, planner, translation, quote, back, local page, calculator, translation, quote, translation'});
 }finally{await ctx.close()}
}
(async()=>{
 const browser=await launch();
 try {for(const width of [390,1440])for(const fr of [false,true])await journey(browser,width,fr)}
 finally{await browser.close()}
 finish('journeys.json',{totals:{journeys:results.length},results});
})().catch(e=>{console.error(e);process.exitCode=1});
