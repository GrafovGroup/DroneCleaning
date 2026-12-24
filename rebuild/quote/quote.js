(() => {
  'use strict';
  const root = document.querySelector('[data-quote]');
  if (!root) return;
  const get = sel => root.querySelector(sel);
  const all = sel => Array.from(root.querySelectorAll(sel));
  const form = get('[data-entry]');
  const review = get('[data-review-panel]');
  const done = get('[data-done]');
  const send = get('[data-send]');
  const edit = get('[data-edit]');
  const clear = get('[data-clear]');
  const error = get('[data-error]');
  const field = name => form.elements.namedItem(name);
  const serviceInputs = all('input[name="service"]');
  const languages = Array.from(document.querySelectorAll('a[data-language]'));
  const locale = root.dataset.locale;
  const t = (en, fr) => locale === 'fr' ? fr : en;
  const live = root.dataset.delivery === 'configured' && location.origin === 'https://dronecleaning.ca';
  const draftKey = 'dc.request.2.' + (live ? 'delivery.' : 'preview.') +
    (new URLSearchParams(location.search).get('intent') === 'operator' ? 'operator' : 'quote');
  const lifetime = 2 * 3600 * 1000;
  const alias = {
    'nettoyage-vitres':'window-cleaning', 'nettoyage-panneaux-solaires':'solar-panel-cleaning',
    'facade-immeuble':'building-facade', 'lavage-pression':'pressure-washing',
    'nettoyage-toiture':'roof-cleaning', 'nettoyage-gouttieres':'gutter-cleaning'
  };
  const requestId = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2, '0')).join('');
  const valueKeys = ['city','otherCity','buildingType','floors','area','company','notes','name','email','phone'];
  let busy = false, panel = 'entry', simulatedFailure = location.hash === '#preview-failure';
  let id = requestId(), operator = false, initial = '', restored = false;
  let expiry;
  const values = list => list.map(input => input.value);
  const selection = () => serviceInputs.filter(input => input.checked);
  const validOption = (name, candidate) => !!candidate && values(Array.from(field(name).options)).includes(candidate);
  const available = input => !input.closest('[hidden]:not(form)');

  // Only public, bounded choices may cross a page boundary in a link.
  function readPresets() {
    const search = new URLSearchParams(location.search);
    const clean = {};
    const services = search.getAll('service').flatMap(key => key.split(',')).map(s => alias[s] || s);
    if (search.get('intent') === 'operator') clean.intent = 'operator';
    else {
      const selected = values(serviceInputs).filter(s => services.includes(s));
      if (selected.length) clean.service = selected;
      const property = search.get('property');
      if (validOption('buildingType', property)) clean.buildingType = property;
      for (const key of ['floors','area']) {
        const num = search.get(key);
        if (/^[1-9]\d{0,8}$/.test(num) && +num <= +field(key).max) clean[key] = num;
      }
    }
    if (validOption('city', search.get('city'))) clean.city = search.get('city');
    return clean;
  }

  // Keep personal details, notes and user-entered dimensions out of URLs.
  function updateLanguages() {
    const choices = new URLSearchParams();
    if (operator) choices.set('intent','operator');
    else {
      for (const s of selection()) choices.append('service',s.value);
      if (field('buildingType').value) choices.set('property',field('buildingType').value);
    }
    if (field('city').value) choices.set('city',field('city').value);
    for (const a of languages) {
      const url = new URL(a.href,location.href);
      if (url.origin === location.origin && ['/fr/soumission','/get-a-quote'].includes(url.pathname)) {
        url.search = choices;
        a.setAttribute('href',url.pathname + url.search);
      }
    }
    return choices.toString();
  }

  function applyIntent() {
    for (const item of all('[data-for]')) item.hidden = item.dataset.for !== (operator ? 'operator' : 'quote');
    field('notes').required = operator;
    field('notes').minLength = operator ? 10 : 0;
    get('[data-preview]').hidden = live;
    if (!live) get('[data-disclosure]').textContent = get('[data-preview]').textContent;
    enable();
  }

  function enable() {
    get('[data-other]').hidden = field('city').value !== 'other';
    for (const control of form.querySelectorAll('input,textarea,select')) control.disabled = !available(control);
  }

  function scope() {
    const labels = [];
    if (!operator && selection().length) labels.push(selection().map(s => s.closest('label').textContent.trim()).join(', '));
    if (field('city').value) labels.push(field('city').selectedOptions[0].textContent);
    if (!operator && field('floors').value) labels.push(field('floors').value + t(' storeys', ' étages'));
    get('[data-scope]').textContent = labels.join(' · ') || t('Your selections will appear here.', 'Vos choix s’afficheront ici.');
    const active = values(selection());
    for (const part of all('[data-surface]')) part.classList.toggle('active',!operator && active.includes(part.dataset.surface));
    updateLanguages();
  }

  function data() {
    const v = {intent:operator ? 'operator' : 'quote',locale,service:operator ? [] : values(selection())};
    for (const name of valueKeys) {
      if (!field(name).disabled) v[name] = field(name).value;
    }
    return v;
  }

  function forget() {
    clearTimeout(expiry);
    try { sessionStorage.removeItem(draftKey); } catch { /* No persistent browser storage. */ }
  }
  function save() {
    if (panel === 'done') return;
    clear.hidden = false;
    try {
      const next = {id, initial, panel, edited:Date.now(), values:data(), localeUrl:updateLanguages()};
      sessionStorage.setItem(draftKey, JSON.stringify(next));
      clearTimeout(expiry);
      expiry = setTimeout(forget,lifetime);
    } catch {
      get('[data-storage]').hidden = false;
    }
  }
  function load() {
    let saved;
    try { saved = JSON.parse(sessionStorage.getItem(draftKey)); }
    catch { get('[data-storage]').hidden = false; }
    if (saved && Date.now() - saved.edited < lifetime && /^[a-f0-9]{32}$/.test(saved.id) && saved.values) return saved;
    forget();
  }

  function fill(info) {
    operator = info.intent === 'operator';
    for (const name of valueKeys) {
      if (typeof info[name] === 'string') field(name).value = info[name];
    }
    for (const checkbox of serviceInputs) checkbox.checked = (info.service || []).includes(checkbox.value);
    applyIntent();
    scope();
  }

  function issue(name, text = '') {
    const message = get('#rq-error-' + name);
    if (!message) return;
    message.textContent = text;
    const controls = name === 'service' ? serviceInputs : [field(name)];
    for (const element of controls) {
      const help = name === 'notes' ? ['rq-note-help'] : [];
      if (text) help.push(message.id);
      element.setAttribute('aria-invalid', String(Boolean(text)));
      if (help.length) element.setAttribute('aria-describedby', help.join(' '));
      else element.removeAttribute('aria-describedby');
    }
  }

  function validate() {
    let first;
    function errorFor(key, message) {
      if (!first) first = key === 'service' ? serviceInputs[0] : field(key);
      issue(key,message);
    }
    if (!operator && !selection().length) errorFor('service', t('Choose at least one option.', 'Choisissez au moins une option.'));
    for (const key of valueKeys) {
      issue(key);
      const input = field(key), value = input.value.trim();
      if (input.disabled) continue;
      if (!value && input.required) errorFor(key, t('Complete this field.', 'Remplissez ce champ.'));
      else if (key === 'email' && (!input.validity.valid || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value))) {
        errorFor(key,t('Enter a valid email address.', 'Entrez un courriel valide.'));
      } else if (key === 'phone' && value && (!/^[+0-9 .()\-]+$/.test(value) ||
        !/^(?:1?\d{10}|\+\d{8,15})$/.test(value.replace(/[ .()\-]/g,'')))) {
        errorFor(key,t('Use 10 digits or include an international prefix with +.', 'Utilisez 10 chiffres ou ajoutez le préfixe international avec +.'));
      } else if (operator && key === 'notes' && Array.from(value).length < 10) {
        errorFor(key,t('Add at least 10 characters about your experience.', 'Décrivez votre expérience en au moins 10 caractères.'));
      } else if (input.type === 'number' && (input.validity.badInput || (value && (!/^[1-9]\d*$/.test(value) || !input.validity.valid)))) {
        errorFor(key,t('Enter a whole number from 1 to ', 'Entrez un nombre entier de 1 à ') + Number(input.max).toLocaleString(locale+'-CA') + '.');
      }
    }
    if (first) first.focus();
    return !first;
  }

  function showReview() {
    const rows = get('[data-summary]');
    rows.replaceChildren();
    function item(label,value) {
      if (!value) return;
      const entry = document.createElement('div');
      const term = document.createElement('dt'), description = document.createElement('dd');
      term.textContent = label;
      description.textContent = value;
      entry.append(term,description);
      rows.append(entry);
    }
    item(t('Request','Demande'), operator ? t('Operator application','Candidature') : t('Cleaning quote','Soumission de nettoyage'));
    if (!operator) item(t('Services','Services'),selection().map(c=>c.closest('label').textContent.trim()).join(', '));
    for (const key of valueKeys) {
      const input = field(key);
      if (input.disabled) continue;
      const label = input.labels[0].cloneNode(true);
      for (const child of label.querySelectorAll('[hidden]')) child.remove();
      item(label.textContent.trim(), input.tagName === 'SELECT' ? input.selectedOptions[0]?.textContent : input.value.trim());
    }
  }

  function lock(state) {
    busy = state;
    clear.disabled = edit.disabled = send.disabled = state;
    get('[data-send] span').textContent = state ? t('Sending…','Envoi…') : !live ? t('Test submission','Simuler l’envoi') :
      operator ? t('Send application','Envoyer ma candidature') : t('Send request','Envoyer ma demande');
  }

  function view(next, focus = true) {
    panel = next;
    form.hidden = next !== 'entry';
    review.hidden = next !== 'review';
    done.hidden = next !== 'done';
    get('.rq-trail').hidden = next === 'done';
    get('[data-preview]').hidden = live || next !== 'entry';
    get('[data-scope]').hidden = next === 'done';
    get('.rq-title > p:last-child').hidden = next === 'done';
    for (const [i,step] of all('.rq-trail li').entries()) {
      if ((next === 'entry' ? 0 : 1) === i) step.setAttribute('aria-current','step');
      else step.removeAttribute('aria-current');
    }
    if (next === 'review') showReview();
    else error.hidden = true;
    const heading = next === 'entry' ? get('h1') : get('[data-' + (next === 'review' ? 'review-panel' : 'done') + '] h2');
    if (focus) {
      heading.focus({preventScroll:true});
      heading.scrollIntoView({block:'start'});
    }
    save();
  }

  function reset() {
    forget();
    id = requestId();
    form.reset();
    for (const key of [...valueKeys,'service']) issue(key);
    get('[data-summary]').replaceChildren();
    applyIntent();
    scope();
    history.replaceState({dcStep:'entry'},'',location.pathname + (operator ? '?intent=operator' : ''));
    initial = JSON.stringify(readPresets());
    view('entry');
    forget();
    clear.hidden = true;
  }

  function complete(reference) {
    const title = !live ? t('Preview complete', 'Aperçu terminé') :
      operator ? t('Application submitted','Candidature envoyée') : t('Request submitted','Demande envoyée');
    get('[data-done] h2').textContent = title;
    get('[data-done] p').textContent = !live ?
      t('Nothing was sent. The draft has been cleared from this tab.', 'Rien n’a été envoyé. Le brouillon a été effacé de cet onglet.') :
      t('Keep this reference for follow-up. ', 'Conservez ce numéro de référence pour le suivi. ') + reference;
    form.reset();
    get('[data-summary]').replaceChildren();
    scope();
    forget();
    history.replaceState({dcStep:'done'},'',location.pathname + (operator ? '?intent=operator' : ''));
    view('done');
  }

  async function submit() {
    if (busy || panel !== 'review') return;
    lock(true);
    error.hidden = true;
    const draft = data();
    const reference = id.slice(0,12);
    const control = new AbortController();
    const timeout = setTimeout(() => control.abort(), 24000);
    try {
      if (!live) {
        // The preview never uses a transport, including in the failure demonstration.
        await new Promise(resolve => setTimeout(resolve,350));
        if (simulatedFailure) {
          simulatedFailure = false;
          throw new Error('demonstration');
        }
      } else {
        const fields = new FormData();
        fields.set('subject', operator ? 'DroneCleaning.ca operator application' : 'DroneCleaning.ca quote request');
        fields.set('reference',reference);
        fields.set('_gotcha',field('website').value);
        for (const [key,value] of Object.entries(draft)) {
          if (key === 'service' && operator) continue;
          fields.set(key, Array.isArray(value) ? value.join(', ') : value.trim());
        }
        const response = await fetch('https://formspree.io/f/xeaoyvbj', {
          method:'POST', headers:{Accept:'application/json'}, body:fields,
          credentials:'omit', redirect:'error', referrerPolicy:'origin',
          signal:control.signal
        });
        if (!response.ok) throw new Error(String(response.status));
        const body = await response.json();
        if (!body || typeof body !== 'object' || Array.isArray(body) || body.ok === false ||
            body.error || body.errors?.length || body.captcha) {
          throw new Error('unconfirmed');
        }
      }
      complete(reference);
    } catch (failure) {
      let text = t('We couldn’t confirm submission. Your draft is intact. Check with us before trying again to avoid a duplicate.',
                   'L’envoi reste à confirmer. Votre brouillon est conservé. Vérifiez auprès de nous avant de réessayer pour éviter un doublon.');
      if (!live) text = t('Test failure. Nothing was sent. Your draft is intact. Try again.', 'Échec simulé. Rien n’a été envoyé. Votre brouillon est intact. Réessayez.');
      else if (['400','422'].includes(failure.message)) text = t('Check your details and try again.', 'Vérifiez les renseignements et réessayez.');
      else if (failure.message === '429') text = t('Too many attempts. Your draft is intact. Try again later.', 'Trop de tentatives. Votre brouillon est intact. Réessayez plus tard.');
      if (live) text += t(' Reference ', ' Référence ') + reference;
      get('[data-error-text]').textContent = text;
      get('[data-alternate]').hidden = !live;
      error.hidden = false;
      error.scrollIntoView({block:'nearest'});
    } finally {
      clearTimeout(timeout);
      lock(false);
    }
  }

  function initialize() {
    const presets = readPresets();
    initial = JSON.stringify(presets);
    const saved = load();
    const useSaved = !!saved && (presets.intent || 'quote') === saved.values.intent;
    const same = useSaved && (saved.initial === initial || saved.localeUrl === location.search.slice(1));
    const info = !useSaved ? presets : same ? saved.values : {...saved.values, ...presets};
    if (same) id = saved.id;
    fill(info);
    get('[data-review]').disabled = false;
    lock(false);
    restored = same && saved.panel === 'review';
    history.replaceState({dcStep:restored ? 'review' : 'entry'},'');
    if (restored || useSaved || Object.keys(presets).length) view(restored ? 'review' : 'entry',false);
    else {
      view('entry',false);
      clear.hidden = true;
      forget();
    }
    get('[data-fallback]').hidden = true;
  }

  form.addEventListener('input',e=>{
    if (e.target.name === 'website') return;
    id = requestId();
    issue(e.target.name);
    enable();
    scope();
    save();
  });
  form.addEventListener('submit',e=>{
    e.preventDefault();
    if (busy || panel !== 'entry' || !validate()) return;
    history.pushState({dcStep:'review'},'');
    view('review');
  });
  edit.addEventListener('click',()=>{
    history.replaceState({dcStep:'entry'},'');
    view('entry');
  });
  send.addEventListener('click',submit);
  clear.addEventListener('click',reset);
  get('[data-again]').addEventListener('click',reset);
  window.addEventListener('popstate', e=>{
    if (busy || panel === 'done' || !e.state?.dcStep) return;
    view(e.state?.dcStep === 'review' && validate() ? 'review' : 'entry');
  });
  window.addEventListener('pageshow', e=>{
    if (e.persisted && panel !== 'done') {
      id = requestId();
      get('[data-summary]').replaceChildren();
      form.reset();
      initialize();
    }
  });
  initialize();
})();
