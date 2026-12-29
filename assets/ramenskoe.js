// График поставки ферм не задаёт срок аренды техники.
(() => {
  const id = key => document.getElementById(key);
  const plan = id('truss-plan');
  if (!plan) return;
  const form = id('orderForm');
  const trips = id('truss-trips');
  const last = id('truss-last');
  const mode = id('local-mode');
  const model = id('local-crane-class');
  const days = id('local-lift-shifts');
  const parking = id('truss-lift-stay');

  // Место для отдельного расчёта не меняет адрес крана и разгрузки ферм.
  const source = form.querySelector('[data-ram-lights]');
  const pick = id('ram-light-place');
  const link = id('ram-light-link');
  if (source && pick && link) {
    function lighting() {
      // Общая форма уже исключила свободный текст и неподходящий класс.
      const params = new URLSearchParams(source.hash.replace(/^#order\?/, ''));
      if (pick.value) params.set('place', pick.value);
      const name = params.get('place');
      id('ram-light-status').textContent = name ? 'В расчёт перейдёт место подачи — ' + name + '.' :
        'Название вне списка. Введите его повторно в форме освещения.';
      link.href = source.pathname + (params.size ? '#order?' + params : '#order');
    }
    new MutationObserver(lighting).observe(source, {attributes:true, attributeFilter:['href']});
    pick.addEventListener('change', lighting);
    id('f-order-area').addEventListener('input', () => {
      pick.value = '';
      lighting();
    });
    window.addEventListener('pageshow', lighting);
    id('ram-light-choice').hidden = false;
    lighting();
  }

  function sync() {
    last.hidden = !trips.value;
    for (const field of last.querySelectorAll('input,select')) field.disabled = last.hidden;
    parking.disabled = !(Number(days.value) > 1 || days.value === 'long');
    parking.parentElement.hidden = parking.disabled;
    parking.parentElement.style.display = parking.disabled ? 'none' : '';
    if (parking.disabled) parking.value = '';
  }
  function clearLast() {
    if (!trips.value) {
      for (const field of last.querySelectorAll('input,select')) field.value = '';
    }
  }
  trips.addEventListener('change', clearLast);
  form.addEventListener('input', sync, true);
  form.addEventListener('change', sync, true);
  window.addEventListener('pageshow', sync);
  form.addEventListener('reset', () => queueMicrotask(() => {
    mode.dispatchEvent(new Event('change', {bubbles:true}));
  }));
  id('truss-reset').addEventListener('click', () => {
    for (const field of plan.querySelectorAll('input,select')) field.value = '';
    trips.dispatchEvent(new Event('change', {bubbles:true}));
    trips.focus();
  });
  document.querySelector('[data-truss-open]')?.addEventListener('click', event => {
    if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    if (!mode.value && !model.value) model.value = '32';
    mode.value = ['both','lift'].includes(mode.value) ? 'both' : 'crane';
    plan.open = true;
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    trips.focus();
  });
  sync();
})();
