/* Additional check for photo-backed hero text. Match text bounds and changed
   pixels between the normal page and a second view with transparent glyphs.
   Compare the intended foreground against the missing-glyph background.
   Local rendering only. Requires the optional Sharp package. */
'use strict';
const sharp = require('sharp');
const {launch,open,goto,finish} = require('./preview.cjs');
const selectors = ['.kicker','.intro h1','.intro h1 em','.intro p','.intro .how','.meter b','.caption span'];
const widths = [320,390,768,1024,1081,1440,1920];
const rows = [];

function luminance(rgb){
  return rgb.map(v=>v/255).reduce((n,x,i)=>n+[.2126,.7152,.0722][i]*
    (x<=.04045 ? x/12.92 : ((x+.055)/1.055)**2.4),0);
}

function regions(selectors){
  return selectors.map(selector=>{
    const el=document.querySelector(selector),style=getComputedStyle(el);
    const bounds=[];
    for(const node of el.childNodes){
      if(node.nodeType!==Node.TEXT_NODE||!node.textContent.trim())continue;
      const range=document.createRange();
      range.selectNodeContents(node);
      for(const r of range.getClientRects()){
        bounds.push([Math.floor(r.left),Math.floor(r.top),Math.ceil(r.right),Math.ceil(r.bottom)]);
      }
    }
    const fg=style.color.match(/\d+/g).slice(0,3).map(Number);
    const size=parseFloat(style.fontSize);
    const limit=size>=24||(parseFloat(style.fontWeight)>=700&&size>=18.6667)?3:4.5;
    return {selector,bounds,fg,limit};
  });
}

async function inspect(page,width,route,slide){
  const cells=await page.evaluate(regions,selectors);
  const snapshot=async()=>sharp(await page.screenshot({animations:'disabled'})).removeAlpha().raw().toBuffer();
  const normal=await snapshot();
  const style=await page.addStyleTag({content:'.hero *{-webkit-text-fill-color:transparent!important;text-shadow:none!important}'});
  const background=await snapshot();
  await style.evaluate(el=>el.remove());
  for(const {selector,bounds,fg,limit} of cells){
    const ink=luminance(fg);
    let lowest=Infinity, pixels=0, below=0;
    for(const [x1,y1,x2,y2] of bounds){
      for(let y=y1;y<y2;y++)for(let x=x1;x<x2;x++){
        const i=3*(y*width+x);
        if(x<0||x>=width||y<0||i+2>=normal.length)continue;
        const diff=Math.abs(normal[i]-background[i])+Math.abs(normal[i+1]-background[i+1])+Math.abs(normal[i+2]-background[i+2]);
        if(diff<45)continue;
        const paper=luminance([background[i],background[i+1],background[i+2]]);
        const ratio=(Math.max(ink,paper)+.05)/(Math.min(ink,paper)+.05);
        lowest=Math.min(lowest,ratio);
        pixels++;
        if(ratio<limit)below++;
      }
    }
    if(pixels)rows.push({width,route,slide,selector,limit,lowest:+lowest.toFixed(2),pixels,below});
  }
}

async function main(){
  const browser=await launch();
  try{
    for(const width of widths){
      const ctx=await open(browser,width,{viewport:{width,height:1040},reducedMotion:'reduce'});
      try{
        const p=await ctx.newPage();
        for(const route of ['/','/fr']){
          await goto(p,route);
          await p.evaluate(async()=>Promise.all(Array.from(document.querySelectorAll('.slide'),i=>i.decode())));
          for(let slide=1;slide<=3;slide++){
            await inspect(p,width,route,slide);
            if(slide!==3)await p.locator('[data-slide="1"]').click();
          }
        }
      }finally{await ctx.close();}
    }
  }finally{await browser.close();}
  const findings=rows.filter(r=>r.below>0);
  finish('contrast.json',{totals:{widths:widths.length,regions:rows.length,needsReview:findings.length},rows,findings});
}
main().catch(e=>{console.error(e);process.exitCode=1});
