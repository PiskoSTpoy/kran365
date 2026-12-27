// Значения модели и цены берутся из опубликованных данных текущей страницы.
(() => {
  const el = id => document.getElementById(id);
  const form = el('orderForm');
  const model = el('f-crane-model');
  const plan = el('model-plan');
  if (!model || !form || !plan) return;
  const shifts = el('model-shifts');
  const rub = n => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0') + '\u00a0₽';
  let previous = model.value;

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
    const quote = !error && rate
      ? 'Класс ' + opt.dataset.tonnes + ' т ' + (valid
        ? '· ' + rub(rate) + ' × ' + value + ' · от\u00a0' + rub(rate * Number(value))
        : '· за смену от ' + rub(rate))
      : '';
    const text = quote || (error ? 'Проверьте число смен' : model.value
      ? 'Цена по запросу' : 'Выберите модель или запросите подбор');
    if (el('model-total').textContent !== text) el('model-total').textContent = text;
    el('model-result').value = quote;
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
