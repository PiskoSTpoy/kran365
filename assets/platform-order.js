// Для сравнения переносим только место из справочника, срок и класс из каталога.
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

  const tasks = ['/uslugi/avtovyshka-dlya-montazha-vyvesok/', '/uslugi/avtovyshka-dlya-zameny-svetilnikov/', '/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/'];
  const links = Array.from(document.querySelectorAll('a[href^="/avtovyshki/"],a[href^="/uslugi/"]'))
    .map(a => [a, a.getAttribute('href')])
    .filter(([, path]) => /^\/avtovyshki\/(?:\d+-metrov\/)?(?:#(?:sravnenie-smen|avtovyshka-dlya-organizacii))?$/.test(path) || tasks.includes(path));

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
    updateLinks();
  }

  const districts = document.querySelectorAll('a[data-platform-district],a[href^="/geo/moskovskaya-oblast/#mo-"],a[href="/geo/moskovskaya-oblast/#okruga"]');
  const fixedTerms = Array.from(document.querySelectorAll('.lift-terms a[data-term]'),
    link => [link,link.pathname,link.dataset.term]);
  const duration = byId('f-platform-duration');
  const validShifts = /^[1-9]\d{0,3}$/;
  const validHours = /^[0-7]$/;
  const classPage = /^\/avtovyshki\/\d+-metrov\/$/.test(location.pathname);
  let previousQuery;
  function updateLinks() {
    const name = locality(place.value);
    const cls = /^(\d+) м$/.exec(height.value);
    const terms = [];
    if (name) terms.push('place=' + encodeURIComponent(name));
    if (hourly.checked) {
      if (validHours.test(duration.selectedIndex)) terms.push('hours=' + duration.selectedIndex);
    } else if (validShifts.test(shifts.value.trim())) terms.push('shifts=' + shifts.value.trim());
    const query = terms.join('&');
    if (cls && query) terms.push('height=' + cls[1]);
    const withClass = terms.join('&');
    const signature = (cls ? cls[1] : '') + ':' + query;
    if (signature === previousQuery) return;
    previousQuery = signature;
    // Срок в ячейке важнее предыдущего выбора в форме. Точный адрес не передаётся.
    for (const [link, path, term] of fixedTerms) {
      const placeParam = name ? 'place=' + encodeURIComponent(name) + '&' : '';
      link.setAttribute('href', path + '#order?' + placeParam + 'shifts=' + term);
    }
    for (const district of districts) {
      const target = cls ? 'mo-' + cls[1] + 'm' : 'okruga';
      district.setAttribute('href', '/geo/moskovskaya-oblast/#' + target + (query ? '?' + query : ''));
    }
    for (const [link, path] of links) {
      // Класс на странице конкретной вышки всегда задаёт её собственный адрес.
      const params = path.includes('-metrov/') ? query :
        withClass || (cls && link.hasAttribute('data-winter-link') ? 'height=' + cls[1] : '');
      const separator = path.includes('#') ? '?' : '#';
      link.setAttribute('href', path + (params ? separator + params : ''));
    }
  }

  function fromFragment() {
    const fragment = location.hash.slice(1);
    const anchor = /^(order|sravnenie-smen|avtovyshka-dlya-organizacii)\?/.exec(fragment);
    const params = new URLSearchParams(anchor ? fragment.slice(anchor[0].length) : fragment);
    if (params.has('place')) {
      const name = locality(params.get('place'));
      if (name && name !== place.value) {
        place.value = name;
        onPlaceChange();
        place.dispatchEvent(new Event('input', {bubbles: true}));
      }
    }
    if (!classPage && params.has('height')) {
      const option = Array.from(height.options).find(o =>
        o.hasAttribute('data-rate') && o.value === params.get('height') + ' м');
      if (option) {
        height.value = option.value;
        height.dispatchEvent(new Event('change', {bubbles:true}));
      }
    }
    if (params.has('hours') || params.has('shifts')) {
      const hours = params.get('hours');
      const count = params.get('shifts');
      if (validHours.test(hours) && duration.options[+hours]) {
        hourly.checked = true;
        duration.selectedIndex = +hours;
        hourly.dispatchEvent(new Event('change', {bubbles:true}));
      } else if (validShifts.test(count)) {
        hourly.checked = false;
        shifts.value = count;
        shifts.dispatchEvent(new Event('change', {bubbles:true}));
      }
    }
    if (anchor) byId(anchor[1])?.scrollIntoView({block: 'start', behavior: 'instant'});
  }

  // platform-quote.js уже рассчитал сумму по прайсу или запросил уточнение.
  // Не переносим подсказки и прежнюю сумму в режим почасового заказа.
  function updateEstimate() {
    updateLinks();
    const selected = height.selectedOptions[0];
    const quoted = selected?.hasAttribute('data-rate') ||
      (selected?.hasAttribute('data-pair') && total.hasAttribute('data-priced-pair'));
    estimate.value = !hourly.checked && shifts.getAttribute('aria-invalid') !== 'true' &&
      quoted && !total.hasAttribute('data-review') ? total.textContent.trim() : '';
  }

  place.addEventListener('input', onPlaceChange);
  place.addEventListener('change', () => {
    onPlaceChange();
    if (/^#(?:(?:order|sravnenie-smen|avtovyshka-dlya-organizacii)\?)?place=/.test(location.hash)) {
      history.replaceState(null, '', location.pathname + location.search + '#order');
    }
  });
  form.addEventListener('input', updateEstimate);
  form.addEventListener('change', updateEstimate);
  form.addEventListener('submit', updateEstimate, true);
  window.addEventListener('hashchange', fromFragment);
  window.addEventListener('pageshow', event => {
    if (!event.persisted) fromFragment();
    updateEstimate();
  });
  updateEstimate();
})();
