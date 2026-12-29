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

  // Сохраняем значения из справочников по тому же правилу, что и каталог.
  const selected = document.getElementById('f-crane-model');
  const shifts = document.getElementById('model-shifts');
  const result = document.getElementById('model-result');
  const total = document.getElementById('model-total');
  if (location.pathname === '/avtokrany/marki/sany/' && selected?.form && shifts && result && total) {
    for (const [path, models, label] of [
      ['/avtokrany/50-tonn/', ['SANY STC500T5'], 'Проверить подачу '],
      ['/avtokrany/60-tonn/', ['SANY SAC600T', 'SANY STC600T5'], 'Проверить длину стрелы и подачу '],
    ]) {
      const info = document.createElement('small');
      const open = document.createElement('a');
      open.href = path + '#autocrane-estimate';
      info.append(open, '. В этой вкладке перенесём модель, число смен и город из списка. Массу, вылеты и адрес укажите в карточке.');
      total.after(info);
      const cards = [...document.querySelectorAll(`a[href="${path}"]`)];
      const specs = document.querySelectorAll(`a[href="${path}#sany-stc500t5-opory"]`);
      function ready() {
        return models.includes(selected.value) &&
          /^(?:[1-9]|[1-5]\d|60)$/.test(shifts.value) &&
          result.value.includes('₽');
      }
      function sync() {
        info.hidden = !ready();
        open.textContent = label + selected.value;
        for (const link of cards) link.href = info.hidden ? path : open.href;
      }
      for (const link of [open, ...cards, ...specs]) {
        link.addEventListener('click', event => {
          if (event.defaultPrevented || !ready() || event.button || event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;
          const data = {path, at:Date.now(), model:selected.value, shifts:shifts.value, place:towns.get(key(area.value))};
          try { sessionStorage.setItem('crane-card-once', JSON.stringify(data)); } catch {}
        });
      }
      for (const event of ['input','change']) selected.form.addEventListener(event, sync);
      selected.form.addEventListener('reset', () => queueMicrotask(sync));
      window.addEventListener('pageshow', sync);
      sync();
    }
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
