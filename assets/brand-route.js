// Только значения из справочников. Адрес, комментарии и контакты остаются в исходной форме.
(() => {
  'use strict';
  const area = document.getElementById('f-order-area');
  if (!area) return;
  const key = name => name.trim().toLowerCase().replace(/ё/g, 'е').replace(/ +/g, ' ');
  const towns = new Map([...area.list.options].map(option => [key(option.value), option.value]));
  for (const item of document.querySelectorAll('[data-msk-name][data-order-area]')) {
    const name = item.dataset.orderArea;
    towns.set(key(name), name);
  }
  const links = [...document.querySelectorAll('[data-brand-route]')];
  function update() {
    const place = towns.get(key(area.value));
    for (const link of links) {
      const values = new URLSearchParams();
      if (place) values.set('place', place);
      if (link.dataset.brandRoute) values.set('model', link.dataset.brandRoute);
      link.hash = values.size ? 'order?' + values : 'order';
    }
  }
  if (links.length) {
    area.addEventListener('input', update);
    area.addEventListener('change', update);
    window.addEventListener('pageshow', update);
    update();
    return;
  }

  function restore() {
    if (!location.hash.startsWith('#order?')) return;
    const values = new URLSearchParams(location.hash.slice(7));
    const place = towns.get(key(values.get('place') || ''));
    const model = document.getElementById('f-crane-model');
    const name = values.get('model');
    if (place) {
      area.value = place;
      area.dispatchEvent(new Event('input', {bubbles:true}));
      area.dispatchEvent(new Event('change', {bubbles:true}));
    }
    if (name && model && [...model.options].some(o => o.value === name)) {
      model.value = name;
      model.dispatchEvent(new Event('input', {bubbles:true}));
      model.dispatchEvent(new Event('change', {bubbles:true}));
    }
    document.getElementById('order')?.scrollIntoView({block:'start',behavior:'instant'});
  }
  window.addEventListener('hashchange', restore);
  restore();
})();
