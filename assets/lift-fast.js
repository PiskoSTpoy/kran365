// Единственный источник состояния и цены — основная форма заказа.
(() => {
  const id = name => document.getElementById(name);
  const panel = id('lift-fast');
  const form = id('orderForm');
  const height = id('f-platform-class');
  const shifts = id('f-platform-shifts');
  const short = id('f-platform-short');
  const duration = id('f-platform-duration');
  const total = id('platform-total');
  if (!panel || !form || !height || !shifts || !short || !duration || !total) return;
  const choice = id('lift-fast-class');
  const period = id('lift-fast-period');
  const output = id('lift-fast-output');
  const fallback = panel.parentElement.querySelector('.price-badge,.lift-inquiry');
  const group = document.createElement('optgroup');
  group.label = 'По заданию';
  const offer = document.createElement('optgroup');
  offer.label = 'Сопоставить';
  for (const option of height.options) {
    const target = option.dataset.spec ? group : option.dataset.pair ? offer : choice;
    const label = option.index ? option.textContent.trim() : 'Подобрать';
    target.append(new Option(label, String(option.index)));
  }
  choice.append(group);
  if (offer.children.length) choice.append(offer);

  const label = n => n + ' ' + (n % 10 === 1 && n % 100 !== 11 ? 'смена' :
    [2,3,4].includes(n % 10) && ![12,13,14].includes(n % 100) ? 'смены' : 'смен');
  period.add(new Option('Уточнить', 'ask'));
  for (const n of [1,2,3,4,5,6,7,10,14,30]) period.add(new Option(label(n), String(n)));
  const hours = document.createElement('optgroup');
  hours.label = 'Неполная смена';
  for (const option of duration.options) {
    hours.append(new Option(option.index ? option.textContent : 'На часы', 'h' + option.index));
  }
  period.append(hours);
  let custom;
  function sync() {
    const option = height.selectedOptions[0];
    const n = shifts.value.trim();
    const valid = /^[1-9]\d{0,3}$/.test(n);
    choice.value = String(height.selectedIndex);
    const value = short.checked ? 'h' + duration.selectedIndex : valid ? n : 'ask';
    if (custom && custom.value !== value) {
      custom.remove();
      custom = null;
    }
    period.value = value;
    if (!period.value && valid) {
      custom = new Option(label(Number(n)), n);
      period.add(custom, hours);
      period.value = n;
    }
    // Не показываем базовый ориентир при проверке по диаграмме или спецзаказе.
    const review = total.hasAttribute('data-review');
    let message;
    let note = false;
    if (short.checked) {
      message = 'Минимальная оплата по запросу';
      note = true;
    } else if (n && !valid) {
      message = 'Уточните число смен';
      note = true;
    } else if (review || option?.dataset.pair || option?.hasAttribute('data-rate') && !option.dataset.rate) {
      message = option?.dataset.pair ? 'Сравнение в форме расчёта' : 'Цена по запросу';
      note = true;
    } else if (option?.dataset.rate) {
      const amount = Number(option.dataset.rate) * (valid ? Number(n) : 1);
      const price = amount.toLocaleString('ru-RU') + '\u00a0₽';
      message = option.dataset.shiftHours === '8'
        ? price + (valid && Number(n) > 1 ? ' за ' + n + ' × 8 ч' : ' за 8 часов')
        : 'от ' + price + (valid ? '' : ' за смену');
    } else {
      const needs = ['f-platform-height','f-platform-floor','f-platform-load','f-platform-offset'];
      if (n || needs.some(k => id(k)?.value.trim())) {
        message = 'Подбор по задаче';
        note = true;
      } else {
        const first = height.querySelector('option[data-rate]');
        message = 'Пример для ' + first.textContent + ' · от ' + Number(first.dataset.rate).toLocaleString('ru-RU') + '\u00a0₽ за смену';
        note = true;
      }
    }
    output.classList.toggle('is-note', note);
    if (output.textContent !== message) output.textContent = message;
  }
  const notify = field => {
    for (const event of ['input','change']) field.dispatchEvent(new Event(event, {bubbles:true}));
  };
  choice.addEventListener('change', () => {
    height.selectedIndex = Number(choice.value);
    notify(height);
  });
  period.addEventListener('change', () => {
    const value = period.value;
    short.checked = value.startsWith('h');
    if (short.checked) duration.selectedIndex = Number(value.slice(1));
    else shifts.value = value === 'ask' ? '' : value;
    notify(short);
    notify(short.checked ? duration : shifts);
  });
  for (const event of ['input','change']) form.addEventListener(event, sync);
  window.addEventListener('pageshow', sync);
  sync();
  fallback.hidden = true;
  panel.hidden = false;
})();
