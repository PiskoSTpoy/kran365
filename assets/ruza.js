// Один источник выбранного места — поле общей формы автовышек.
(() => {
  const el = id => document.getElementById(id);
  const place = el('f-platform-place');
  const town = el('ruza-town');
  const segment = el('ruza-section');
  const model = el('f-platform-class');
  const days = el('f-platform-shifts');
  const short = el('f-platform-short');
  const status = el('ruza-status');
  if (!place || !town || !segment || !model || !days || !short || !status) return;
  const key = t => t.trim().toLowerCase().replace(/ё/g, 'е').replace(/ +/g, ' ');
  const names = new Map([...town.options].map(o => [key(o.value), o.value]));
  const hint = el('platform-place-hint');
  const normalHint = hint.textContent;
  let previous = key(place.value);

  function show() {
    const current = key(place.value);
    if (previous && previous !== current && segment.value) {
      segment.value = '';
      segment.dispatchEvent(new Event('input', {bubbles:true}));
    }
    previous = current;
    town.value = names.get(current) || '';
    if (current === 'дорохово') {
      hint.textContent = 'Уточните, пожалуйста, тип населённого пункта. Для посёлка выберите «посёлок Дорохово». Для другого места укажите полное название вручную.';
    } else if (hint.textContent.startsWith('Уточните, пожалуйста, тип')) {
      hint.textContent = normalHint;
    }
    status.textContent = town.value ? 'В заявке будет указано место подачи — ' + town.value + '.' :
      'Укажите населённый пункт в форме расчёта.';
  }

  town.addEventListener('change', () => {
    const restore = /[?#&]place=/.test(location.hash);
    place.value = town.value;
    place.dispatchEvent(new Event('input', {bubbles:true}));
    place.dispatchEvent(new Event('change', {bubbles:true}));
    // Берём только разрешённые параметры, сформированные общей формой для перехода к освещению.
    if (restore && town.value) {
      const next = document.querySelector('a[href^="/uslugi/avtovyshka-dlya-zameny-svetilnikov/#place="]');
      if (next) history.replaceState(null, '', location.pathname + location.search + '#order?' + next.hash.slice(1));
    }
    if (!town.value) place.focus();
  });
  place.addEventListener('input', show);
  place.addEventListener('change', show);
  window.addEventListener('pageshow', show);
  el('ruza-picker').hidden = false;
  show();

  for (const link of document.querySelectorAll('[data-ruza-height]')) {
    link.addEventListener('click', e => {
      if (e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      const choice = [...model.options].find(o => o.value === link.dataset.ruzaHeight + ' м' && o.dataset.rate);
      if (!choice) return;
      model.selectedIndex = choice.index;
      short.checked = false;
      days.value = link.dataset.ruzaDays;
      for (const field of [model, short, days]) field.dispatchEvent(new Event('change', {bubbles:true}));
    });
  }
})();
