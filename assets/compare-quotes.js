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
    const road = hourly ? number(key + '-road', 60, included === null ? 24 : included / 60) : 0;
    const separateDays = hourly && road > 0 && days > 1;
    section.querySelector('[data-road-days]').hidden = !separateDays;
    const roadDays = separateDays && get(key + '-road-days').value.trim()
      ? number(key + '-road-days', 1, days, 1) : days;
    const travel = number(key + '-travel', 100, 100000000);
    const fees = number(key + '-fees', 100, 100000000);
    const extra = hourly ? rate : number(key + '-extra', 100, 100000000);
    const step = Number(get(key + '-step').value);
    const overtime = time !== null && included !== null && time + road > included;
    const hints = [];
    if (rate === null) hints.push(hourly ? 'цену часа' : 'цену смены');
    if (included === null) hints.push(hourly ? 'минимум часов' : 'часы работы в смене');
    if (!hourly && extra === null && (overtime || get(key + '-extra').value.trim())) hints.push('ставку переработки');
    if (road === null) hints.push('часы подачи в пределах минимума');
    if (separateDays && roadDays === null) hints.push('число дней с подачей от 1 до ' + days);
    if (overtime && !step) hints.push('округление');
    if (travel === null) hints.push('подачу');
    if (fees === null) hints.push('доплаты');
    if (hints.length || !time || !days) {
      detail.textContent = hints.length ? 'Уточните ' + hints.join(', ') + '.' : 'Заполните график.';
      return null;
    }
    // Превышение минимума округляется отдельно для дней с дорогой и без неё.
    function billed(minutes) {
      return minutes <= included ? included : included + Math.ceil((minutes - included) / step) * step;
    }
    const regular = billed(time);
    const withRoad = billed(time + road);
    const additional = regular - included;
    const above = additional ? Math.round(additional * extra / 60) : 0;
    const work = hourly
      ? Math.round(withRoad * rate / 60) * roadDays + Math.round(regular * rate / 60) * (days - roadDays)
      : (rate + above) * days;
    const total = work + travel + fees;
    const billable = withRoad * roadDays + regular * (days - roadDays);
    detail.textContent = (hourly ? 'К оплате за все дни — ' + duration(billable) +
      (road ? ', из них на подачу — ' + duration(road * roadDays) : '')
      : 'Переработка за день — ' + duration(additional) + ' (' + money(above) + ')') +
      '. По тарифу за все дни — ' + money(work) + '. Сверх тарифа — ' + money(travel + fees) +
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
  // Цена смены и ставка за час имеют разные единицы. Не переносим их между режимами.
  box.addEventListener('change', event => {
    if (!['qa-mode', 'qb-mode'].includes(event.target.id)) return;
    const key = event.target.id.slice(0, 2);
    for (const field of ['base', 'hours', 'extra', 'step', 'road', 'road-days']) {
      const el = get(key + '-' + field);
      el.value = el.defaultValue || '';
    }
    origin.hidden = true;
  });
  box.addEventListener('input', () => {
    if (!origin.hidden) origin.textContent = 'Пример изменён. Проверьте ставки и условия обеих смет.';
    update();
  });
  box.addEventListener('change', update);
  function preset(example) {
    box.querySelectorAll('input, select').forEach(el => { el.value = el.defaultValue || ''; });
    get('qa-mode').value = 'shift';
    get('qb-mode').value = 'shift';
    if (example === 'road') {
      get('qc-time').value = '8';
      get('qa-mode').value = 'hour';
      get('qa-base').value = '3500';
      get('qa-hours').value = '8';
      get('qa-road').value = '1';
      get('qb-base').value = '30000';
      get('qb-hours').value = '8';
      for (const key of ['qa', 'qb']) {
        get(key + '-step').value = '60';
        get(key + '-travel').value = '0';
        get(key + '-fees').value = '0';
      }
    } else if (example) {
      get('qc-time').value = '8,5';
      for (const [key, values] of [['qa', ['shift', '28000', '7', '4000', '60', '0', '0']],
                                   ['qb', ['hour', '3500', '8', '', '30', '5000', '0']]]) {
        ['mode', 'base', 'hours', 'extra', 'step', 'travel', 'fees'].forEach((field, i) => {
          get(key + '-' + field).value = values[i];
        });
      }
    }
    origin.hidden = !example;
    origin.textContent = example === 'road'
      ? 'Условные ставки для проверки. В смете А один час минимума уходит на подачу. Для восьми часов на объекте оплачивают девять. В смете Б все восемь часов отведены работе.'
      : 'Учебные числа из примера выше. Ставки по вашему адресу нужно уточнить.';
    update();
  }
  box.querySelector('[data-example]').addEventListener('click', () => preset(true));
  box.querySelector('[data-road-example]').addEventListener('click', () => preset('road'));
  box.querySelector('[data-clear]').addEventListener('click', () => preset(false));
  update();
  box.hidden = false;
})();
