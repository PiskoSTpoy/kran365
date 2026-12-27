// Передаём между карточками только название места во фрагменте адреса.
(() => {
  const byId = id => document.getElementById(id);
  const form = byId('orderForm');
  const place = byId('f-platform-place');
  const address = byId('f-platform-address');
  const estimate = byId('f-platform-estimate');
  const height = byId('f-platform-class');
  const shifts = byId('f-platform-shifts');
  const hourly = byId('f-platform-short');
  const total = byId('platform-total');
  if (!form || !place || !address || !estimate || !height || !shifts || !hourly || !total) return;

  const tasks = ['/uslugi/avtovyshka-dlya-montazha-vyvesok/', '/uslugi/avtovyshka-dlya-zameny-svetilnikov/'];
  const links = Array.from(document.querySelectorAll('a[href^="/avtovyshki/"],a[href^="/uslugi/"]'))
    .map(a => [a, a.getAttribute('href')])
    .filter(([, path]) => /^\/avtovyshki\/(?:\d+-metrov\/)?$/.test(path) || tasks.includes(path));

  const key = name => name.trim().toLowerCase().replace(/ё/g, 'е').replace(/ +/g, ' ');
  const towns = new Map([...byId('platform-towns').options].map(o => [key(o.value), o.value]));
  const locality = value => towns.get(key(value)) || '';
  const hint = byId('platform-place-hint');
  let previous = key(place.value);

  function onPlaceChange() {
    const current = key(place.value);
    if (previous && current !== previous && address.value) {
      address.value = '';
      address.dispatchEvent(new Event('input', {bubbles: true}));
      hint.textContent = 'Место изменилось. Укажите адрес и въезд для новой площадки.';
    }
    previous = current;
    rememberPlace();
  }

  function rememberPlace() {
    const name = locality(place.value);
    const suffix = name ? '#place=' + encodeURIComponent(name) : '';
    for (const [link, path] of links) link.setAttribute('href', path + suffix);
  }

  function fromFragment() {
    const fragment = location.hash.slice(1);
    const order = fragment.startsWith('order?');
    const params = new URLSearchParams(order ? fragment.slice(6) : fragment);
    if (params.has('place')) {
      const name = locality(params.get('place'));
      if (name && name !== place.value) {
        place.value = name;
        onPlaceChange();
        place.dispatchEvent(new Event('input', {bubbles: true}));
      }
    }
    if (order) byId('order').scrollIntoView({block: 'start', behavior: 'instant'});
  }

  // platform-quote.js уже рассчитал сумму по прайсу или запросил уточнение.
  // Не переносим подсказки и прежнюю сумму в режим почасового заказа.
  function updateEstimate() {
    estimate.value = !hourly.checked && shifts.getAttribute('aria-invalid') !== 'true' &&
      height.selectedOptions[0]?.hasAttribute('data-rate') ? total.textContent.trim() : '';
  }

  place.addEventListener('input', onPlaceChange);
  place.addEventListener('change', () => {
    onPlaceChange();
    if (location.hash.startsWith('#order?place=') || location.hash.startsWith('#place=')) {
      history.replaceState(null, '', location.pathname + location.search + '#order');
    }
  });
  form.addEventListener('input', updateEstimate);
  form.addEventListener('change', updateEstimate);
  form.addEventListener('submit', updateEstimate, true);
  window.addEventListener('hashchange', fromFragment);
  window.addEventListener('pageshow', event => {
    if (!event.persisted) fromFragment();
    rememberPlace();
    updateEstimate();
  });
  rememberPlace();
  updateEstimate();
})();
