// В расчёте используются целые минуты и копейки. Итог округляется за каждый день.
(function () {
  'use strict';
  const box = document.getElementById('compare-quotes');
  if (!box) return;
  const get = id => document.getElementById(id);
  const result = get('qc-result');
  const plan = get('qc-plan');
  const target = get('f-rental-plan');
  const origin = box.querySelector('[data-origin]');
  const money = value => (value / 100).toLocaleString('ru-RU', { maximumFractionDigits: 2 }) + '\u00a0₽';
  const duration = minutes => Math.floor(minutes / 60) + ' ч ' + (minutes % 60) + ' мин';
  let lastPlan = '';

  function number(id, scale, max, min = 0) {
    const field = get(id);
    const input = field.value.trim().replace(',', '.');
    const valid = /^(?:\d+|\d{1,3}(?:[ \u00a0\u202f]\d{3})+)(?:\.\d{1,2})?$/.test(input);
    const clock = scale === 60 && /^(\d{1,2}):([0-5]\d)$/.exec(input);
    const n = clock ? Number(clock[1]) + Number(clock[2]) / 60 : valid ? Number(input.replace(/\s/g, '')) : NaN;
    const value = Math.round(n * scale);
    const ok = n >= min && n <= max && Math.abs(n * scale - value) < 1e-6;
    field.setAttribute('aria-invalid', String(Boolean(input) && !ok));
    return ok ? value : null;
  }

  function quote(key, time, days) {
    const section = box.querySelector('[data-quote="' + key + '"]');
    const detail = section.querySelector('[data-breakdown]');
    const hourly = get(key + '-mode').value === 'hour';
    section.querySelector('label[for="' + key + '-base"]').textContent = hourly ? 'Цена часа, ₽' : 'Цена смены, ₽';
    section.querySelector('label[for="' + key + '-hours"]').textContent = hourly ? 'Минимум часов в день' : 'Часов работы в смене';
    section.querySelector('[data-overtime]').hidden = hourly;
    section.querySelector('[data-hourly]').hidden = !hourly;
    const rate = number(key + '-base', 100, 100000000, 0.01);
    const included = number(key + '-hours', 60, 24, hourly ? 0 : 1 / 60);
    const travel = number(key + '-travel', 100, 100000000);
    const fees = number(key + '-fees', 100, 100000000);
    const extra = hourly ? rate : number(key + '-extra', 100, 100000000);
    const step = Number(get(key + '-step').value);
    const overtime = time !== null && included !== null && time > included;
    const hints = [];
    if (rate === null) hints.push(hourly ? 'цену часа' : 'цену смены');
    if (included === null) hints.push(hourly ? 'минимум часов' : 'часы работы в смене');
    if (!hourly && extra === null && (overtime || get(key + '-extra').value.trim())) hints.push('ставку переработки');
    if (overtime && !step) hints.push('округление');
    if (travel === null) hints.push('подачу');
    if (fees === null) hints.push('доплаты');
    if (hints.length || !time || !days) {
      detail.textContent = hints.length ? 'Уточните ' + hints.join(', ') + '.' : 'Заполните график.';
      return null;
    }
    const additional = overtime ? Math.ceil((time - included) / step) * step : 0;
    const above = additional ? Math.round(additional * extra / 60) : 0;
    const perDay = hourly ? Math.round((included + additional) * rate / 60) : rate + above;
    const total = perDay * days + travel + fees;
    detail.textContent = (hourly ? 'К оплате за день — ' + duration(included + additional)
      : 'Переработка за день — ' + duration(additional) + ' (' + money(above) + ')') +
      '. Работа за все дни — ' + money(perDay * days) + '. Подача и доплаты — ' + money(travel + fees) +
      '. Итого ' + money(total) + ', за час на объекте — ' + money(Math.round(total * 60 / (time * days))) + '.';
    return total;
  }

  function updatePlan(value) {
    target.value = value;
    get('rental-plan').hidden = !value;
    target.dispatchEvent(new Event('input', { bubbles: true }));
  }

  function update() {
    const time = number('qc-time', 60, 24, 1 / 60);
    const days = number('qc-days', 1, 999, 1);
    const a = quote('qa', time, days);
    const b = quote('qb', time, days);
    const schedule = time && days ? 'Автокран, дней — ' + days + ', работа на объекте по ' + duration(time) : '';
    if (lastPlan && lastPlan !== schedule) {
      if (target.value === lastPlan) updatePlan('');
      lastPlan = '';
    }
    plan.hidden = !target || !schedule;
    plan.textContent = target && target.value && target.value !== lastPlan ? 'Заменить график в заявке' : 'Перенести в заявку только график';
    if (!schedule) result.textContent = 'Укажите до 24 часов в день с точностью до минуты и целое число дней от 1 до 999.';
    else if (a === null || b === null) result.textContent = 'Для сравнения нужны условия обеих смет. Пустые суммы не считаются нулевыми.';
    else result.textContent = 'Смета А — ' + money(a) + '. Смета Б — ' + money(b) + '. ' +
      (a === b ? 'Итоги равны.' : 'Смета ' + (a < b ? 'А' : 'Б') + ' дешевле на ' + money(Math.abs(a - b)) + '.');
    return schedule;
  }

  plan.addEventListener('click', () => {
    lastPlan = update();
    if (lastPlan) updatePlan(lastPlan);
  });
  box.addEventListener('input', update);
  box.addEventListener('change', update);
  function preset(example) {
    box.querySelectorAll('input, select').forEach(el => { el.value = el.defaultValue || ''; });
    get('qa-mode').value = 'shift';
    get('qb-mode').value = 'shift';
    if (example) {
      get('qc-time').value = '8,5';
      for (const [key, values] of [['qa', ['shift', '28000', '7', '4000', '60', '0', '0']],
                                   ['qb', ['hour', '3500', '8', '', '30', '5000', '0']]]) {
        ['mode', 'base', 'hours', 'extra', 'step', 'travel', 'fees'].forEach((field, i) => {
          get(key + '-' + field).value = values[i];
        });
      }
    }
    origin.hidden = !example;
    update();
  }
  box.querySelector('[data-example]').addEventListener('click', () => preset(true));
  box.querySelector('[data-clear]').addEventListener('click', () => preset(false));
  update();
  box.hidden = false;
})();
