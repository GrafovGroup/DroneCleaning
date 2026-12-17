/* Check local layout either side of each media breakpoint, including text
   accidentally clipped by a card or the viewport. Requires Node and Playwright. */
'use strict';
const {chromium}=require('playwright'), fs=require('node:fs');
const [origin,out]=process.argv.slice(2);
if(!/^http:\/\/127\.0\.0\.1:\d+$/.test(origin)||!out||fs.existsSync(out))
  throw new Error('node tools/breakpoints.cjs http://127.0.0.1:PORT NEW_FILE.json');
const widths=[320,390,639,640,767,768,1023,1024,1279,1280,1440,1535,1536];
const paths=Object.keys(JSON.parse(fs.readFileSync('project/routes.json','utf8'))).sort();
function measure(){
  const css=el=>getComputedStyle(el);
  const q=s=>document.querySelector(s);
  const header=q('header'),wrap=q('header>div'),nav=q('header nav'),menu=q('header button');
  const show=el=>!!el.getClientRects().length;
  const rec={
    width:innerWidth, canvas:document.documentElement.scrollWidth,
    headerHeight:header.offsetHeight, headerWidth:wrap.offsetWidth,
    gutter:parseFloat(css(wrap).paddingLeft),nav:show(nav),menu:show(menu),
    titleSize:parseFloat(css(q('h1')).fontSize),
    ...(q('main [role=group]')?{pickerColumns:css(q('main [role=group]')).gridTemplateColumns.split(' ').length}:{}),
    ...(q('form')?{formPadding:parseFloat(css(q('form')).paddingLeft)}:{})
  };
  const clipped=[];
  for(const root of document.querySelectorAll('header,main,footer')){
    const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
    for(let t=walker.nextNode();t;t=walker.nextNode()){
      const el=t.parentElement;
      if(!t.nodeValue.trim()||!show(el)||el.closest('option,select,style,script,svg,textarea,.sr-only'))continue;
      let min=0, max=innerWidth;
      for(let a=el;a&&a!==document.body;a=a.parentElement){
        if(['auto','scroll'].includes(css(a).overflowX)){min=-Infinity;max=Infinity;break}
        if(!['hidden','clip'].includes(css(a).overflowX))continue;
        const b=a.getBoundingClientRect();
        max=Math.min(max,b.right);min=Math.max(min,b.left);
      }
      const range=document.createRange();range.selectNodeContents(t);
      for(const rect of range.getClientRects()){
        if(rect.width>0 && (rect.left<min-1 || rect.right>max+1)){
          clipped.push({text:t.nodeValue.trim().slice(0,100),bounds:[Math.round(rect.left),Math.round(rect.right)],clip:[Math.round(min),Math.round(max)]});
        }
      }
    }
  }
  if(clipped.length)rec.clipped=clipped;
  return rec;
}
async function run(){
  const browser=await chromium.launch({channel:'chrome',headless:true});
  const ctx=await browser.newContext({serviceWorkers:'block',locale:'en-CA',viewport:{width:1440,height:900}});
  const report={browser:browser.version(),widths,routes:paths.length,blocked:[],errors:[],results:{}};
  await ctx.route('**/*',r=>{
    const req=r.request();if(new URL(req.url()).origin===origin&&req.method()==='GET')return r.continue();
    report.blocked.push(req.url());return r.abort();
  });
  try{
    const jobs=paths.slice();
    await Promise.all([1,2,3].map(async()=>{
      const page=await ctx.newPage();page.on('pageerror',e=>report.errors.push(e.message));
      while(jobs.length){
        const route=jobs.shift(), results=[];
        await page.goto(origin+route,{waitUntil:'load'});
        await page.addStyleTag({content:'*,*::before,*::after{animation:none!important;transition:none!important}'});
        for(const width of widths) {
          await page.setViewportSize({width,height:900});
          await page.evaluate(()=>document.fonts.ready);
          const m=await page.evaluate(measure); results.push(m);
          if(m.clipped||m.width!==m.canvas||m.nav===m.menu||m.nav!==(width>=1280)){
            report.errors.push([route,width,m.clipped?.length||0]);console.log(route,width,JSON.stringify(m.clipped));
          }
        }
        report.results[route]=results;
      }
    }));
    report.results=Object.fromEntries(paths.map(p=>[p,report.results[p]]));
    report.errors.sort();
    fs.writeFileSync(out,JSON.stringify(report,null,1)+'\n');
    if(report.errors.length||report.blocked.length)process.exitCode=1;
    console.log(paths.length,'paths,',widths.length,'widths,',report.errors.length,'observations');
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
