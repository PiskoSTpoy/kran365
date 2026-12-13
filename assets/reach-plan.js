// Геометрия на плане для запроса сметы. Не вычисляет допуск к работе.
(function () {
  'use strict';
  const get = id => document.getElementById(id);
  const plan = get('reach-plan');
  const targets = [get('f-lift-pickup'), get('f-lift-reach')];
  if (!plan || targets.some(t => !t)) return;
  const transfer = get('rp-transfer');
  const hint = plan.querySelector('[data-plan-hint]');
  const summary = get('rp-summary');
  const inputs = Array.from(plan.querySelectorAll('input'));
  let copied = null;

  function length(input) {
    const str = input.value.trim().replace(',', '.');
    const ok = /^\d{1,3}(?:\.\d{1,2})?$/.test(str);
    input.setAttribute('aria-invalid', String(str !== '' && !ok));
    return ok ? Number(str) : null;
  }

  function point(key) {
    const x = length(get('rp-' + key + '-x'));
    const y = length(get('rp-' + key + '-y'));
    const label = plan.querySelector('[data-radius="' + key + '"]');
    if (x === null || y === null || !(x || y)) {
      label.textContent = (x === 0 && y === 0) ? 'Точка совпадает с осью. Проверьте размеры.' : '';
      return null;
    }
    const result = Math.hypot(x, y).toFixed(2).replace('.', ',');
    label.textContent = 'Вылет ≈ ' + result + ' м';
    return result;
  }

  function write(field, str) {
    field.value = str;
    field.dispatchEvent(new Event('input', {bubbles: true}));
  }

  function update() {
    const values = [point('start'), point('end')];
    const complete = values.every(Boolean);
    if (copied && values.some((v, i) => v !== copied[i])) {
      targets.forEach((t, i) => {
        if (t.value === copied[i]) write(t, '');
      });
      copied = null;
    }
    transfer.hidden = !complete;
    transfer.textContent = targets.some(t => t.value) ? 'Заменить оба вылета в заявке' : 'Перенести вылеты в заявку';
    summary.textContent = complete
      ? 'По плану, с округлением до 0,01 м. Забор ≈ ' + values[0] + ' м, установка ≈ ' + values[1] + ' м.'
      : 'Введите обе пары расстояний в метрах, до двух цифр после запятой. Пустое поле не считается нулём.';
    return values;
  }

  function preset(example) {
    inputs.forEach((el, i) => { el.value = example ? ['6', '8', '21', '0'][i] : ''; });
    hint.hidden = !example;
    update();
  }

  plan.querySelector('[data-plan-example]').addEventListener('click', () => preset(true));
  plan.querySelector('[data-plan-clear]').addEventListener('click', () => preset(false));
  plan.addEventListener('input', update);
  targets.forEach(t => t.addEventListener('input', () => {
    transfer.textContent = targets.some(t => t.value) ? 'Заменить оба вылета в заявке' : 'Перенести вылеты в заявку';
  }));
  transfer.addEventListener('click', event => {
    const values = update();
    if (!values.every(Boolean)) {
      event.preventDefault();
      return;
    }
    targets.forEach((t, i) => write(t, values[i]));
    copied = values;
  });
  update();
  plan.hidden = false;
})();
