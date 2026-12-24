'use strict';
(() => {
  const bar = document.querySelector('.bar');
  if (!bar) return;
  const toggle = bar.querySelector('.nav-toggle');
  const lists = Array.from(bar.querySelectorAll('details'));
  function collapse(keep) {
    for (const item of lists) if (item !== keep) item.open=false;
  }
  function drawer(open) {
    toggle.setAttribute('aria-expanded',String(open));
    bar.classList.toggle('open',open);
    if (open) lists[0].querySelector('summary').focus({preventScroll:true});
    else collapse();
  }
  toggle.addEventListener('click',()=>drawer(!bar.classList.contains('open')));
  for (const item of lists) item.addEventListener('toggle',()=>{if(item.open)collapse(item)});
  document.addEventListener('keydown',e=>{
    if (e.key !== 'Escape') return;
    const item = lists.find(list=>list.open);
    if (item) {
      item.open=false;
      item.querySelector('summary').focus();
    } else if (bar.classList.contains('open')) {
      drawer(false);
      toggle.focus();
    }
  });
  document.addEventListener('click',e=>{
    if (!bar.contains(e.target)) drawer(false);
    else if (!e.target.closest('details')) collapse();
  });
  bar.addEventListener('focusout',e=>{
    if (!e.relatedTarget) return;
    if (!bar.contains(e.relatedTarget)) drawer(false);
    else if (!e.relatedTarget.closest('details')) collapse();
  });
  matchMedia('(max-width:1080px)').addEventListener('change',()=>drawer(false));
  window.addEventListener('pageshow',e=>{if (e.persisted) drawer(false)});
})();
