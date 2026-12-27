// Значения модели и цены берутся из опубликованных данных текущей страницы.
(() => {
  const el = id => document.getElementById(id);
  const form = el('orderForm');
  const model = el('f-crane-model');
  const plan = el('model-plan');
  if (!model || !form || !plan) return;
  const shifts = el('model-shifts');
  const rub = n => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0') + '\u00a0₽';
  const mass = el('f-lift-mass');
  let previous = model.value;

  function review(opt) {
    const raw = mass.value.trim();
    if (!raw || !model.value) return '';
    const parsed = /^(\d+(?:[.,]\d+)?)\s*(?:т|тонн[ыа]?)?$/i.exec(raw);
    const tonnes = parsed && Number(parsed[1].replace(',', '.'));
    if (!tonnes || !Number.isFinite(tonnes)) return 'Уточните массу с оснасткой в тоннах.';
    if (tonnes > Number(opt.dataset.tonnes)) return 'Масса с оснасткой выше класса крана. Нужен подбор.';
    return '';
  }

  function update() {
    const opt = model.selectedOptions[0];
    const value = shifts.value.trim();
    const valid = /^[1-9]\d{0,3}$/.test(value);
    const error = !!value && !valid;
    const rate = Number(opt?.dataset.rate);
    const single = !!model.value && !opt.hasAttribute('data-multi');
    el('model-limit').hidden = !single;
    if (!single || previous !== model.value) el('model-replace').selectedIndex = 0;
    previous = model.value;
    el('model-return').hidden = !valid || Number(value) < 2;
    if (el('model-return').hidden) el('model-repeat').selectedIndex = 0;
    el('model-error').hidden = !error;
    shifts.setAttribute('aria-invalid', String(error));
    const warning = review(opt);
    const quote = !error && !warning && rate
      ? 'Класс ' + opt.dataset.tonnes + ' т ' + (valid
        ? '· ' + rub(rate) + ' × ' + value + ' · от\u00a0' + rub(rate * Number(value))
        : '· за смену от ' + rub(rate))
      : '';
    const inquiry = warning ? warning + ' Цена по запросу.' :
      opt?.hasAttribute('data-offroad') ? 'Для шасси 6×6 ставка по запросу.' :
      model.value && !rate ? (opt.dataset.tonnes ? 'Класс ' + opt.dataset.tonnes + ' т · цена по запросу' : 'Цена по запросу') : '';
    const text = quote || (error ? 'Проверьте число смен' : inquiry ||
      (model.value ? 'Цена по запросу' : 'Выберите модель или запросите подбор'));
    if (el('model-total').textContent !== text) el('model-total').textContent = text;
    el('model-result').value = quote || inquiry;
    el('model-lines-result').value = el('model-itemize').checked
      ? 'Аренда, подача и возврат, перевозка противовеса при необходимости, часы на объекте, переработка и НДС' : '';
    return !error;
  }

  for (const link of document.querySelectorAll('[data-model-shifts]')) {
    link.addEventListener('click', () => {
      shifts.value = link.dataset.modelShifts;
      shifts.dispatchEvent(new Event('input', {bubbles:true}));
    });
  }
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('submit', event => {
    if (!update()) {
      event.preventDefault();
      event.stopImmediatePropagation();
      shifts.focus();
    }
  }, true);
  form.addEventListener('reset', () => queueMicrotask(update));
  window.addEventListener('pageshow', update);
  plan.hidden = false;
  update();
})();
