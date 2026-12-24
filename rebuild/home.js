'use strict';
(() => {
  const slides = [...document.querySelectorAll('.slide')];
  const caption = document.querySelector('.caption');
  let index = 0;
  function advance(delta) {
    index=(index+delta+slides.length)%slides.length;
    slides.forEach((img,i)=>{
      img.classList.toggle('show',i===index);
      img.setAttribute('aria-hidden',String(index!==i));
    });
    document.querySelector('#position').textContent=String(index+1).padStart(2,'0');
    document.querySelector('.meter i').style.transform='translateX('+index*100+'%)';
    caption.href=slides[index].dataset.target;
    caption.querySelector('span').textContent=slides[index].dataset.caption;
  }
  for (const button of document.querySelectorAll('[data-slide]')) {
    button.addEventListener('click',()=>advance(Number(button.dataset.slide)));
  }
  let x,y;
  const hero=document.querySelector('.hero');
  hero.addEventListener('touchstart',e=>{
    if (e.touches.length===1) { x=e.touches[0].clientX;y=e.touches[0].clientY; }
    else x=null;
  },{passive:true});
  hero.addEventListener('touchend',e=>{
    const touch=e.changedTouches[0], dx=touch.clientX-x;
    if (x!=null && Math.abs(dx)>55 && Math.abs(touch.clientY-y)<40) advance(dx<0 ? 1 : -1);
    x=null;
  },{passive:true});
  const plan=document.getElementById('planner');
  const {service,city}=plan.elements;
  const key='dc.plan';
  let chosen=false;
  const targets=[...document.links].filter(a=>['/cost-comparison','/fr/comparaison-couts','/get-a-quote','/fr/soumission'].includes(a.pathname));
  function refresh(){
    const selected=service.selectedOptions[0];
    plan.querySelector('output').textContent=selected.dataset.price;
    plan.querySelector('.text-link').href=selected.dataset.path+(city.value && city.value!=='other' ? '/'+city.value : '');
    if (chosen) {
      const params=new URLSearchParams({service:service.value});
      if (city.value) params.set('city',city.value);
      for (const a of targets) a.search=params.toString();
      try { sessionStorage.setItem(key,JSON.stringify({service:service.value,city:city.value})) } catch {}
    }
  }
  try {
    const saved=JSON.parse(sessionStorage.getItem(key));
    for(const input of [service,city]){
      const value=saved?.[input.name];
      if ([...input.options].some(opt=>opt.value===value)) {input.value=value;chosen=true;}
    }
  } catch {}
  refresh();
  plan.addEventListener('change',()=>{chosen=true;refresh()});
  window.addEventListener('pageshow',refresh);
})();
