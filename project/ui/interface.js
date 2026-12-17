// This file is wrapped by tools/build.py with "ui" from project/ui.
// No old framework, analytics, tracking, persistence, network API or remote calls.
const french = document.documentElement.lang === 'fr-CA';
const pick = (selector, root = document) => root.querySelector(selector);
const many = (selector, root = document) => Array.from(root.querySelectorAll(selector));
function fragment(source) {
  const t = document.createElement('template');
  t.innerHTML = source;
  return t.content.firstElementChild;
}

function navigation() {
  const header = pick('header');
  const services = pick('nav > div', header);
  const dropdown = fragment(ui.dropdown);
  const drawer = fragment(ui.drawer);
  const toggle = pick('button[aria-label="Menu"]', header);
  const icon = toggle.firstElementChild;
  const closeIcon = fragment(ui.close);
  function show() {
    if (!dropdown.isConnected) services.append(dropdown);
  }
  function hide() {
    // Removing a focused link can synchronously fire focusout.
    if (dropdown.contains(document.activeElement)) services.firstElementChild.focus();
    dropdown.remove();
  }
  services.addEventListener('mouseenter', show);
  services.addEventListener('mouseleave', hide);
  services.addEventListener('focusin', () => {
    if (!dropdown.isConnected) show();
  });
  services.addEventListener('focusout', e => {
    if (!services.contains(e.relatedTarget)) hide();
  });

  for (const a of many('a', drawer)) {
    if (['EN', 'FR'].includes(a.textContent)) {
      a.setAttribute('href', many('a', header).find(link => link.textContent === a.textContent).getAttribute('href'));
    }
  }
  function menu(open) {
    if (open) document.body.append(drawer);
    else drawer.remove();
    header.classList.toggle('z-50', !open);
    header.classList.toggle('z-[1]', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.replaceChildren(open ? closeIcon : icon);
  }
  toggle.addEventListener('click', () => menu(!drawer.isConnected));
  drawer.firstElementChild.addEventListener('click', () => menu(false));
  for (const link of many('button, a', drawer)) link.addEventListener('click', () => menu(false));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      menu(false);
      hide();
    }
  });
  matchMedia('(min-width: 1280px)').addEventListener('change', e => {
    if (e.matches && drawer.isConnected) menu(false);
  });
}

function network() {
  const prev = pick('button[aria-label="Scroll left"]');
  const next = pick('button[aria-label="Scroll right"]');
  const desktop = prev.parentElement;
  const container = desktop.parentElement;
  const strip = pick('.overflow-x-auto', desktop);
  const anchors = many('a', strip);
  // The desktop strip repeats the series three times to loop in each direction.
  const count = anchors.length / 3;
  function move(pixels) {
    strip.scrollBy({ left: pixels, behavior: 'smooth' });
  }
  prev.addEventListener('click', () => move(-300));
  next.addEventListener('click', () => move(300));
  strip.addEventListener('scroll', () => {
    const width = strip.scrollWidth / 3;
    if (strip.scrollLeft >= width * 2) strip.scrollLeft -= width;
    else if (strip.scrollLeft <= 0) strip.scrollLeft += width;
  });

  const mobile = fragment(ui['mobile-network']);
  const display = pick('a', mobile);
  let current = 0;
  function step(delta) {
    current = (current + delta + count) % count;
    const original = anchors[current];
    display.href = original.href;
    const svg = pick('svg', original).cloneNode(true);
    svg.setAttribute('class', pick('svg', display).getAttribute('class'));
    pick('svg', display).replaceWith(svg);
    for (const selector of ['span:first-child', 'span:last-child', 'a > div > div:last-child']) {
      pick(selector, display).textContent = pick(selector, original).textContent;
    }
  }
  pick('[aria-label="Previous"]', mobile).addEventListener('click', () => step(-1));
  pick('[aria-label="Next"]', mobile).addEventListener('click', () => step(1));
  const small = matchMedia('(max-width: 639px)');
  function adjust() {
    container.replaceChildren(small.matches ? mobile : desktop);
    if (small.matches) step(0);
    else strip.scrollLeft = strip.scrollWidth / 3;
  }
  adjust();
  small.addEventListener('change', adjust);
  document.fonts.ready.then(() => {
    if (!small.matches) strip.scrollLeft = strip.scrollWidth / 3;
  });
}

function selector() {
  const card = pick('[data-hero-quote-card]');
  if (!card) return;
  const buttons = many('button', card);
  const active = buttons[0].className;
  const inactive = buttons[1].className;
  const link = pick('a', card);
  const range = pick('[aria-live]', card);
  buttons.forEach((button, i) => button.addEventListener('click', () => {
    for (const b of buttons) {
      b.setAttribute('aria-pressed', String(b === button));
      b.className = b === button ? active : inactive;
    }
    const key = Object.keys(ui.prices)[i];
    link.setAttribute('href', link.pathname + '?service=' + key);
    range.textContent = ui.prices[key];
  }));
}

function calculator() {
  const sliders = many('input[type="range"]');
  if (!sliders.length) return;
  const [floors, area] = sliders;
  const cards = many('main .card-hover');
  const [money, time] = many('main .text-4xl.font-mono');
  const costs = [1, 0.65, 0.80, 0.38];
  const times = [1, 0.70, 0.85, 0.20];
  const dollars = n => french ? n.toLocaleString() + ' $' : '$' + n.toLocaleString();
  const day = french ? ' jour' : ' day';
  function update() {
    const cost = 2200 * floors.valueAsNumber + 0.3 * area.valueAsNumber;
    const days = Math.ceil(1.2 * floors.valueAsNumber);
    for (const input of sliders) {
      pick('label span', input.parentElement).textContent = input.valueAsNumber.toLocaleString();
    }
    cards.forEach((card, i) => {
      const duration = Math.max(1, Math.round(days * times[i]));
      pick('.font-mono.text-2xl', card).textContent = dollars(Math.round(cost * costs[i]));
      pick('.font-mono.text-lg', card).textContent = duration + day + (duration === 1 ? '' : 's');
    });
    money.textContent = dollars(Math.round(cost * 0.62));
    time.textContent = Math.round(days * 0.8) + day + 's';
  }
  for (const input of sliders) input.addEventListener('input', update);
  update();
}

function operators() {
  // The French page instead has direct links to each city.
  if (location.pathname.replace(/\/$/, '') !== '/operators') return;
  const buttons = many('main button');
  const active = buttons[0].className;
  const inactive = buttons[1].className;
  const grid = buttons[0].parentElement.nextElementSibling;
  const cards = Array.from(grid.children);
  const empty = document.createElement('p');
  empty.className = 'text-slate/60 text-center py-12';
  empty.textContent = 'No certified operators in this city yet — check back soon or apply to be the first.';
  buttons.forEach((b, index) => b.addEventListener('click', () => {
    for (const button of buttons) button.className = button === b ? active : inactive;
    const matches = cards.filter(c => index === 0 || pick('p', c).textContent.trim() === b.textContent);
    grid.replaceChildren(...matches);
    if (!matches.length) grid.replaceWith(empty);
    else if (empty.isConnected) empty.replaceWith(grid);
  }));
}

function normalizePhone(value) {
  const raw = value.trim().replace(/[^\d+]/g, '');
  const digits = raw.replace(/\D/g, '');
  if (raw.startsWith('+')) return digits.length >= 8 && digits.length <= 15 ? '+' + digits : null;
  if (digits.length === 10) return '+1' + digits;
  if (digits.length === 11 && digits.startsWith('1')) return '+' + digits;
  return null;
}

function quote() {
  const form = pick('main form');
  if (!form) return;
  const phone = form.elements.namedItem('phone');
  const service = new URLSearchParams(location.search).get('service');
  const index = [...Object.keys(ui.prices), 'multiple-services'].indexOf(service);
  if (index >= 0) many('input[name="service"]', form)[index].checked = true;
  const required = fragment('<p role="alert" class="text-center text-red-400 text-sm">Please fill in all required fields before submitting.</p>');
  const invalidPhone = fragment('<p role="alert" class="text-red-400 text-sm mt-2"></p>');
  invalidPhone.textContent = french ? 'Veuillez entrer un numéro de téléphone valide.' : 'Please enter a valid phone number.';
  form.addEventListener('input', event => {
    const field = event.target;
    if (field === phone) invalidPhone.remove();
    for (const f of many('[aria-invalid="true"]', form)) {
      if (f.name === field.name) f.setAttribute('aria-invalid', 'false');
    }
    if (!pick('[aria-invalid="true"]', form)) required.remove();
  });
  form.addEventListener('submit', event => {
    event.preventDefault();
    // EN has noValidate + custom required-field handling. FR uses native controls.
    if (!form.checkValidity()) {
      if (french) return form.reportValidity();
      const invalid = many(':invalid', form);
      for (const field of invalid) field.setAttribute('aria-invalid', 'true');
      pick('[type="submit"]', form).after(required);
      invalid[0].focus();
      return;
    }
    required.remove();
    if (phone.value.trim()) {
      const number = normalizePhone(phone.value);
      if (!number) {
        if (!french) phone.setAttribute('aria-invalid', 'true');
        phone.after(invalidPhone);
        return;
      }
      phone.value = number;
    }
    // Stop here. The original network submission and analytics are deliberately absent.
    const summary = fragment(ui.success);
    pick('main').replaceChildren(summary);
    summary.scrollIntoView({
      behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',
      block: 'start'
    });
    summary.focus({ preventScroll: true });
  });
}

navigation();
network();
selector();
calculator();
operators();
quote();
