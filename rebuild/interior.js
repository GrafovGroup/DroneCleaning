'use strict';
(() => {
  const clean = text => text.toLowerCase()
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[’'.-]/g, '').trim();
  for (const root of document.querySelectorAll('.inside [data-directory]')) {
    const french = root.matches(':lang(fr)');
    const search = root.querySelector('.in-search');
    const input = search.querySelector('input');
    const results = search.querySelector('[data-count]');
    const reset = search.querySelector('[data-reset]');
    const items = Array.from(root.querySelectorAll('[data-place]'), node =>
      [node, clean(node.dataset.place), clean(node.dataset.province)]);
    const codes = new Set(items.map(item => item[2]));
    function filter() {
      const query = clean(input.value).split(/[,\s]+/);
      let count = 0;
      for (const [node, terms, code] of items) {
        node.hidden = !query.every(term => codes.has(term) ? code === term : terms.includes(term));
        if (!node.hidden) count++;
      }
      const label = french ? (count === 1 ? 'ville' : 'villes') : (count === 1 ? 'city' : 'cities');
      results.textContent = count ? count + ' ' + label : (french ? 'Aucune ville trouvée' : 'No cities found');
      reset.hidden = !input.value;
    }
    input.addEventListener('input', filter);
    reset.addEventListener('click', () => {
      input.value = '';
      input.focus();
      filter();
    });
    window.addEventListener('pageshow', filter);
    filter();
    search.hidden = false;
  }
})();
