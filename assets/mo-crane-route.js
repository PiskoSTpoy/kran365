// В ссылках между областью и карточками передаём только значения из справочника и график.
// Улица, телефон и индивидуальный расчёт подачи остаются в исходной форме.
(() => {
  const get = id => document.getElementById(id);
  const area = get('f-order-area');
  const type = get('kk-type');
  const shifts = get('kk-shifts');
  const night = get('kk-overnight');
  const picker = get('mo-choice');
  if (!area || !type || !shifts || !night) return;
  // Справочник области распознаёт «д Верея Раменский округ» без точек и запятых.
  // Для Жилино-1 сохраняем дефис, чтобы не принять номер дома за часть названия.
  function normalize(text) {
    const name = text.trim().toLowerCase().replace(/ё/g, 'е').replace(/[‐‑–—]/g, '-');
    return /\d/.test(name) ? name : name.replace(/[.,\s-]+/g, ' ').trim();
  }
  const names = new Map();
  for (const {value} of area.list.options) {
    const key = normalize(value);
    // В ссылку попадает только однозначное полное название из списка.
    names.set(key, names.has(key) ? '' : value);
  }
  const town = value => names.get(normalize(value || '')) || '';
  const change = node => node.dispatchEvent(new Event('change', {bubbles:true}));
  const cardLink = get('kk-details');
  const back = document.querySelector('a[href^="/geo/moskovskaya-oblast/#mo-"]');
  const path = back?.getAttribute('href');
  // Сравнивать тоннаж можно без повторного ввода графика. Оставляем ссылки с собственными якорями.
  const siblings = picker ? [] : Array.from(document.querySelectorAll('a[href^="/avtokrany/"]'))
    .map(a => [a, a.getAttribute('href')])
    .filter(([a, href]) => !a.id && /^\/avtokrany\/\d+-tonn\/$/.test(href));
  const validShifts = value => /^(?:[1-9]|[1-5]\d|60)$/.test(value);
  function update() {
    const params = new URLSearchParams();
    const place = town(area.value);
    if (place) params.set('place', place);
    if (validShifts(shifts.value)) {
      params.set('shifts', shifts.value);
      if (+shifts.value > 1 && night.value) params.set('night', night.value);
    }
    const suffix = params.size ? '?' + params : '';
    const carry = place || (params.has('shifts') && +shifts.value > 1);
    for (const [link, href] of siblings) {
      link.setAttribute('href', href + (carry ? '#rent' + suffix : ''));
    }
    if (picker && cardLink && type.value) {
      cardLink.setAttribute('href', type.value + (suffix ? '#rent' + suffix : ''));
    } else if (!picker && back) {
      back.setAttribute('href', path + suffix);
    }
  }

  function restore() {
    const [target, data] = location.hash.slice(1).split('?');
    if (!data) return;
    const heading = get(target);
    if (picker) {
      if (!/^mo-\d{2,3}t$/.test(target) || !heading) return;
    } else if (target !== 'rent' && !heading?.matches('h2,h3')) return;
    const params = new URLSearchParams(data);
    const place = town(params.get('place'));
    if (place && area.value !== place) {
      area.value = place;
      change(area);
      area.dispatchEvent(new Event('input', {bubbles:true}));
    }
    if (validShifts(params.get('shifts'))) {
      shifts.value = params.get('shifts');
      night.value = +shifts.value > 1 && ['stay','return'].includes(params.get('night')) ? params.get('night') : '';
      change(shifts);
      change(night);
    }
    update();
    // Браузер ищет ID целиком, включая параметры. Ждём раскрытия расчётов над заголовком.
    if (!picker && target !== 'rent') {
      const hash = location.hash;
      const reveal = () => {
        if (location.hash === hash) heading.scrollIntoView({block:'start', behavior:'instant'});
      };
      if (document.readyState === 'complete') reveal();
      else window.addEventListener('load', reveal, {once:true});
    }
  }
  for (const field of [get('autocrane-estimate'), area]) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  window.addEventListener('hashchange', restore);
  window.addEventListener('pageshow', update);
  restore();
  update();
})();
