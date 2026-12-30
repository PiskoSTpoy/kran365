// Переносим место из справочника, срок и готовые варианты техники. Свободный текст остаётся в форме.
(() => {
  const byId = id => document.getElementById(id);
  const form = byId('orderForm');
  const place = byId('f-platform-place');
  const address = byId('f-platform-address');
  const estimate = byId('f-platform-estimate');
  const height = byId('f-platform-class');
  const compact = byId('f-platform-compact');
  const access = byId('f-platform-terrain');
  const boom = byId('f-platform-boom');
  const two = byId('f-platform-two');
  const shifts = byId('f-platform-shifts');
  const hourly = byId('f-platform-short');
  const total = byId('platform-total');
  const check = byId('platform-check');
  if (!form || !place || !address || !estimate || !height || !shifts || !hourly || !total) return;

  const tasks = ['/avtovyshki/moskovskaya-oblast/', '/avtovyshki/s-lyulkoy/', '/avtovyshki/na-chas/', '/avtovyshki/teleskopicheskaya/', '/avtovyshki/vezdehod/', '/geo/ruza/', '/uslugi/avtovyshka-dlya-montazha-vyvesok/', '/uslugi/avtovyshka-dlya-zameny-svetilnikov/', '/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/'];
  const acceptsPreset = path => tasks.includes(path) || path.split('#')[0] === '/avtovyshki/';
  const compactPath = '/avtovyshki/16-metrov/';
  const twentyPath = '/avtovyshki/20-metrov/';
  const twentyFourPath = '/avtovyshki/24-metra/';
  const isTwentyFour = path => path.split('#')[0] === twentyFourPath;
  const quotePath = '/avtovyshki/25-metrov/';
  const lift35Path = '/avtovyshki/35-metrov/';
  const gatePath = '/avtovyshki/22-metra/';
  const highPath = '/avtovyshki/50-metrov/';
  const links = Array.from(document.querySelectorAll('a[href^="/avtovyshki/"],a[href^="/uslugi/"],a[data-ruza-towns]'))
    .map(a => [a, a.getAttribute('href')])
    .filter(([, path]) => /^\/avtovyshki\/(?:\d+-metrov\/)?(?:#(?:sravnenie-smen|avtovyshka-24-25-m|avtovyshka-dlya-organizacii|kolenchataya))?$/.test(path) ||
      tasks.includes(path) || path === gatePath || isTwentyFour(path));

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
  const classPage = /^\/avtovyshki\/\d+-metrov\/$/.test(location.pathname) || location.pathname === twentyFourPath;
  // Только готовая кнопка может добавить высоту в ссылку. Самостоятельный ввод остаётся в заявке.
  const presetFields = {point: byId('f-platform-height'), floor: byId('f-platform-floor')};
  const presetPattern = /^(point|floor)-(20|22|24|25|28|30|35|50)$/;
  let need = '';
  let presetField = null;
  let previousQuery;
  function updateLinks() {
    const name = locality(place.value);
    // Параметры площадки остаются здесь. Не предлагаем на другой странице класс,
    // для которого расчёт уже остановлен из-за высоты, вылета или нагрузки.
    const cls = check && !check.hidden ? null : /^(\d+) м$/.exec(height.value);
    const terms = [];
    if (name) terms.push('place=' + encodeURIComponent(name));
    if (hourly.checked) {
      if (validHours.test(duration.selectedIndex)) terms.push('hours=' + duration.selectedIndex);
    } else if (validShifts.test(shifts.value.trim())) terms.push('shifts=' + shifts.value.trim());
    const selected = height.selectedOptions[0];
    const options = [];
    if (compact?.checked) options.push('compact=1');
    if (access?.value) options.push('access=' + (access.selectedIndex === 1 ? 'offroad' : 'compare'));
    if (boom?.value) options.push('boom=' + boom.selectedIndex);
    if (two?.checked) options.push('two=1');
    terms.push(...options);
    const cardQuery = terms.join('&');
    // Переносим только отметку, выбранную готовой кнопкой. Ручной ввод
    // заменяем просьбой повторить проверку, без передачи метража или текста.
    const manual = (!need && form.dataset.reviewHeight === '1') ||
      Object.values(presetFields).some(field => field?.value.trim() && (!need || field !== presetField));
    const cardHeight = manual ? 'review=height' : need ? 'need=' + need : '';
    const cardParams = (path, values) => {
      if (!cardHeight || path === highPath && !manual && !need.endsWith('-50')) return values;
      return values ? values + '&' + cardHeight : cardHeight;
    };
    if (selected?.dataset.spec) terms.push('spec=' + selected.dataset.spec + '-' + selected.dataset.metres);
    const query = terms.join('&');
    if (cls) terms.push('height=' + cls[1]);
    const withClass = terms.join('&');
    const serviceQuery = need && !manual && !cls && !selected?.dataset.spec &&
      (!height.selectedIndex || selected?.hasAttribute('data-rate')) ?
      [...terms, 'need=' + need].join('&') : withClass;
    const signature = (cls ? cls[1] : '') + ':' + withClass + ':' + serviceQuery + ':' + cardHeight;
    if (signature === previousQuery) return;
    previousQuery = signature;
    // Срок в ячейке важнее предыдущего выбора в форме. Точный адрес не передаётся.
    for (const [link, path, term] of fixedTerms) {
      const placeParam = name ? 'place=' + encodeURIComponent(name) + '&' : '';
      const values = placeParam + 'shifts=' + term + (options.length ? '&' + options.join('&') : '');
      link.setAttribute('href', path + '#order?' + cardParams(path, values));
    }
    const districtTerms = cls ? query : serviceQuery;
    const districtQuery = manual ? cardParams('', districtTerms) : districtTerms;
    for (const district of districts) {
      const target = cls ? 'mo-' + cls[1] + 'm' : 'okruga';
      district.setAttribute('href', '/geo/moskovskaya-oblast/#' + target + (districtQuery ? '?' + districtQuery : ''));
    }
    // Карточка по ТЗ принимает свой класс или свою отметку точки/пола.
    function specParams(path, size) {
      const matching = selected?.dataset.metres === size;
      const terms = matching ? query : cardQuery;
      return manual || (!matching && need.endsWith('-' + size)) ? cardParams(path, terms) : terms;
    }
    for (const [link, path] of links) {
      if (link.hasAttribute('data-kamaz45')) {
        // Специальный заказ. Из текущей формы берём только город, срок и число машин.
        const request = terms.filter(v => /^(place|hours|shifts|two)=/.test(v));
        request.push('height=45', 'access=offroad', 'base=43118');
        if (manual) request.push('review=height');
        link.setAttribute('href', path + '#order?' + request.join('&'));
        continue;
      }
      if (link.hasAttribute('data-ruza-towns') && !link.dataset.ruzaTowns.split('|').includes(name)) {
        link.setAttribute('href', path);
        continue;
      }
      // Компактная вышка 15 м и 16 м — разные требования на одной странице.
      const params = path === compactPath ? specParams(path, selected?.dataset.metres === '15' ? '15' : '16') :
        path === twentyPath ? specParams(path, '20') :
        isTwentyFour(path) ? specParams(path, '24') :
        path === quotePath ? specParams(path, '25') :
        path === lift35Path ? specParams(path, '35') :
        path === gatePath ? specParams(path, '22') :
        path.includes('-metrov/') ? cardParams(path, cardQuery) :
        acceptsPreset(path) && manual ? cardParams(path, serviceQuery) :
        acceptsPreset(path) ? serviceQuery : withClass;
      const separator = path.includes('#') ? '?' : '#';
      link.setAttribute('href', path + (params ? separator + params : ''));
    }
  }

  for (const field of Object.values(presetFields)) {
    field?.addEventListener('input', () => {
      if (field === presetField) presetField = null;
      need = '';
    });
  }
  // До обработчика platform-quote.js снимаем прежнюю готовую отметку, в том числе
  // полученную при возврате из услуги. Ручные данные остаются в заявке.
  for (const link of document.querySelectorAll('[data-lift-need],[data-floor-request]')) {
    if (!link.hasAttribute('data-floor-request') && !/^(point|floor|exact|min)(-|$)/.test(link.dataset.liftNeed)) continue;
    link.addEventListener('click', event => {
      if (!presetField || event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      presetField.value = '';
      presetField = null;
      need = '';
    }, true);
    if (link.hasAttribute('data-floor-request')) continue;
    link.addEventListener('click', event => {
      if (event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      const raw = link.dataset.liftNeed;
      const preset = presetPattern.exec(raw === 'point' ? 'point-22' : raw);
      if (preset && presetFields[preset[1]]?.value === preset[2]) {
        presetField = presetFields[preset[1]];
        need = preset[0];
        updateLinks();
      }
    });
  }

  function fromFragment() {
    const fragment = location.hash.slice(1);
    const anchor = /^(order|modeli|smeta|smeta-vezdehod|proezd-22|smena-28|sravnenie-smen|avtovyshka-24-25-m|avtovyshka-dlya-organizacii|kolenchataya)\?/.exec(fragment);
    const params = new URLSearchParams(anchor ? fragment.slice(anchor[0].length) : fragment);
    if (params.has('place')) {
      const name = locality(params.get('place'));
      if (name && name !== place.value) {
        place.value = name;
        onPlaceChange();
        place.dispatchEvent(new Event('input', {bubbles: true}));
      }
    }
    if (access && ['offroad', 'compare'].includes(params.get('access'))) {
      access.selectedIndex = params.get('access') === 'offroad' ? 1 : 2;
      access.dispatchEvent(new Event('input', {bubbles:true}));
    }
    const chassis = byId('f-road-base');
    if (chassis && params.get('base') === '43118' && params.get('access') === 'offroad' &&
        params.get('height') === '45') {
      chassis.value = 'КАМАЗ-43118 6×6';
      chassis.dispatchEvent(new Event('change', {bubbles:true}));
    }
    if (compact && params.get('compact') === '1') {
      compact.checked = true;
      compact.dispatchEvent(new Event('input', {bubbles:true}));
    }
    if (boom && /^[1-3]$/.test(params.get('boom'))) {
      boom.selectedIndex = Number(params.get('boom'));
      boom.dispatchEvent(new Event('input', {bubbles:true}));
    }
    if (two && params.get('two') === '1') {
      two.checked = true;
      two.dispatchEvent(new Event('input', {bubbles:true}));
    }
    const preset = presetPattern.exec(params.get('need') || '');
    const specSize = location.pathname === compactPath ? (/^(exact|min)-15$/.test(params.get('spec')) ? '15' : '16') :
      location.pathname === twentyPath ? '20' : location.pathname === twentyFourPath ? '24' :
      location.pathname === quotePath ? '25' : location.pathname === lift35Path ? '35' : '';
    const cardPreset = (specSize && preset?.[2] === specSize) ||
      (location.pathname === gatePath && preset?.[2] === '22') ||
      (location.pathname === highPath && preset?.[2] === '50');
    const keepClass = classPage && !specSize && location.pathname !== highPath;
    if (params.get('review') === 'height' && !Object.values(presetFields).some(f => f?.value)) {
      form.dataset.reviewHeight = '1';
      const details = presetFields.point?.closest('details');
      if (details) details.open = true;
      height.dispatchEvent(new Event('change', {bubbles:true}));
    } else if (preset && params.getAll('need').length === 1 && (acceptsPreset(location.pathname) || cardPreset || keepClass) &&
        !params.has('spec') && !params.has('height')) {
      const field = presetFields[preset[1]];
      const initialCard = (cardPreset || keepClass) && height.selectedOptions[0]?.defaultSelected;
      if (field && !Object.values(presetFields).some(f => f?.value) && (!height.selectedIndex || initialCard)) {
        if (initialCard && !keepClass) height.selectedIndex = 0;
        field.value = preset[2];
        const details = field.closest('details');
        if (details) details.open = true;
        field.dispatchEvent(new Event('input', {bubbles:true}));
        presetField = field;
        need = preset[0];
        updateLinks();
      }
    }
    const matchingSpec = specSize && params.getAll('spec').length === 1 &&
      ['exact-' + specSize, 'min-' + specSize].includes(params.get('spec')) && !params.has('need') && !params.has('height');
    if ((!classPage || matchingSpec) && params.has('spec')) {
      const option = Array.from(height.options).find(o =>
        o.dataset.spec && o.dataset.spec + '-' + o.dataset.metres === params.get('spec'));
      if (option) {
        height.selectedIndex = option.index;
        height.dispatchEvent(new Event('change', {bubbles:true}));
      }
    } else if (!classPage && params.has('height')) {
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
    if (/^#(?:(?:order|proezd-22|smena-28|sravnenie-smen|avtovyshka-24-25-m|avtovyshka-dlya-organizacii|kolenchataya)\?)?place=/.test(location.hash)) {
      history.replaceState(null, '', location.pathname + location.search + '#order');
    }
  });
  form.addEventListener('input', updateEstimate);
  form.addEventListener('change', updateEstimate);
  form.addEventListener('submit', updateEstimate, true);
  // Печатаем тот же проверенный текст, что доступен для ручного копирования.
  const draft = form.querySelector('[data-copy-draft]');
  const text = byId('order-copy-text');
  if (draft && text && typeof window.print === 'function') {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'btn';
    button.id = 'platform-print';
    button.textContent = 'Распечатать заявку';
    draft.append(button);
    button.addEventListener('click', () => {
      if (draft.hidden || !text.value || byId('platform-sheet')) return;
      const sheet = document.createElement('section');
      sheet.id = 'platform-sheet';
      sheet.textContent = 'КРАН365 · Заявка на автовышку\n\n' + text.value;
      document.body.append(sheet);
      document.body.classList.add('print-platform');
      try {
        window.print();
      } finally {
        document.body.classList.remove('print-platform');
        sheet.remove();
      }
    });
  }
  window.addEventListener('hashchange', fromFragment);
  window.addEventListener('pageshow', event => {
    if (!event.persisted) fromFragment();
    updateEstimate();
  });
  updateEstimate();
})();
