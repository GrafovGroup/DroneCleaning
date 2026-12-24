'use strict';
(() => {
  const floors=document.getElementById('floors'), area=document.getElementById('area');
  const french=document.documentElement.lang==='fr-CA';
  const number=new Intl.NumberFormat(document.documentElement.lang);
  const money=new Intl.NumberFormat(document.documentElement.lang,{style:'currency',currency:'CAD',maximumFractionDigits:0});
  const duration=n=>number.format(n)+(french?' jour':' day')+(n===1?'':'s');
  const key='dc.compare';
  const preset=new URLSearchParams();
  const inputQuery=new URLSearchParams(location.search);
  const allowed=document.querySelector('.calculator').dataset;
  for (const name of ['city','service','property']) {
    const selected=inputQuery.get(name);
    if (allowed[name].split(' ').includes(selected)) preset.set(name,selected);
  }
  document.querySelector('[data-language]').search=preset.toString();
  const quoteLinks=Array.from(document.links).filter(a=>a.pathname===document.getElementById('quote-estimate').pathname);
  function compare() {
    const f=floors.valueAsNumber, a=area.valueAsNumber;
    const baseline=f*2200+a*.30, days=Math.ceil(f*1.2);
    for(const input of [floors,area]){
      document.getElementById(input.id+'-amount').value=number.format(input.valueAsNumber);
    }
    document.querySelectorAll('.comparison li').forEach((row,i)=>{
      const price=Math.round(baseline*[.38,.65,.8,1][i]);
      const time=Math.max(1,Math.round(days*[.2,.7,.85,1][i]));
      row.querySelector('strong').textContent=money.format(price);
      row.querySelector('small').textContent=duration(time);
    });
    const saved=money.format(baseline-Math.round(baseline*.38));
    const faster=duration(days-Math.max(1,Math.round(days*.2)));
    document.querySelector('.estimate-end strong').textContent=saved+' · '+faster;
    const next=new URLSearchParams(preset);
    next.set('floors',f);
    next.set('area',a);
    for(const link of quoteLinks) link.search=next.toString();
    try{sessionStorage.setItem(key,JSON.stringify({floors:f,area:a}))}catch{}
  }
  try{
    const prior=JSON.parse(sessionStorage.getItem(key));
    for (const el of [floors,area]){
      const v=prior?.[el.id];
      if(Number.isInteger(v)&&v>=+el.min&&v<=+el.max&&v%el.step===0)el.value=v;
    }
  }catch{}
  document.getElementById('reset-example').addEventListener('click',()=>{
    floors.value=floors.defaultValue;area.value=area.defaultValue;compare();
  });
  for(const input of [floors,area])input.addEventListener('input',compare);
  window.addEventListener('pageshow',compare);
  compare();
})();
