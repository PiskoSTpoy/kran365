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

  const links = Array.from(document.querySelectorAll('a[href^="/avtovyshki/"]'))
    .map(a => [a, a.getAttribute('href')])
    .filter(([, path]) => /^\/avtovyshki\/(?:\d+-metrov\/)?$/.test(path));

  function locality(value) {
    const name = value.trim().replace(/ +/g, ' ');
    if (name.length > place.maxLength || /\d{5}/.test(name)) return '';
    return /^[А-Яа-яЁёA-Za-z0-9 .,'()‑–—-]+$/.test(name) && /[А-Яа-яЁёA-Za-z]/.test(name) ? name : '';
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
        if (place.value) address.value = '';
        place.value = name;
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

  place.addEventListener('input', rememberPlace);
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
