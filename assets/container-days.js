(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const cd = id => byId('cd-' + id);
  const sheet = cd('calculator');
  const period = byId('f-lift-window');
  if (!sheet || !period || !cd('quote')) return;
  const rate = Number(sheet.dataset.rate);
  const money = value => value.toLocaleString('ru-RU').replace(/\s/g, ' ') + ' ₽';
  const names = ['Короткий выезд', 'Подача', 'Стропальщики и оснастка', 'Ожидание и прочие доплаты'];
  const fields = ['short', 'delivery', 'crew', 'other'].map(cd);
  let previous = null;
  let comparison = '';

  function updateQuote(text) {
    cd('quote').value = text;
    cd('preview').textContent = text;
    cd('attached').hidden = !text;
    period.readOnly = Boolean(text);
    period.dispatchEvent(new Event('input', {bubbles: true}));
  }
  function detach() {
    if (previous === null) return;
    period.value = previous;
    previous = null;
    updateQuote('');
  }
  function calculate() {
    detach();
    const values = fields.map((el, index) => {
      const raw = el.value.trim();
      if (!raw) return null;
      const valid = /^(?:\d{1,9}|\d{1,3}(?:[ \u00a0\u202f]\d{3}){1,2})$/.test(raw);
      const n = valid ? Number(raw.replace(/\s/g, '')) : NaN;
      return n === 0 && !index ? NaN : n;
    });
    const invalid = values.findIndex(Number.isNaN);
    cd('attach').hidden = invalid >= 0;
    if (invalid >= 0) {
      comparison = '';
      cd('result').textContent = names[invalid] + ' — укажите целую сумму ' +
        (invalid ? 'от 0' : 'от 1') + ' до 999 999 999 ₽ или оставьте поле пустым.';
      return;
    }
    const [short, ...extras] = values;
    const sum = extras.includes(null) ? null : extras.reduce((a, b) => a + b, 0);
    const lines = [
      'Расчёт действителен, если для обоих дней подходит дорожный автокран 25 т. В ставку за смену входят машинист и топливо.',
      names.map((name, i) => name + ' — ' + (values[i] === null ? 'уточнить' : money(values[i]))).join('. ') + '.',
      'Короткий выезд по согласованию и смена 8 ч — ' +
        (short === null ? 'цена выезда + ' + money(rate) : money(rate + short)) + ' без доплат и подачи.',
      'Две смены по 8 ч — ' + money(rate * 2) + ' без доплат и подачи.'
    ];
    if (sum === null) lines.push('Для общей цены нужно уточнить расходы за оба дня.');
    else {
      if (short !== null) lines.push('Короткий выезд и смена с указанными расходами — ' + money(short + rate + sum) + '.');
      lines.push('Две смены с указанными расходами — ' + money(rate * 2 + sum) + '.');
    }
    comparison = lines.join(' ');
    cd('result').textContent = comparison;
  }
  sheet.addEventListener('input', calculate);
  cd('attach').addEventListener('click', event => {
    if (!comparison) return event.preventDefault();
    if (previous === null) previous = period.value;
    period.value = 'День 1 — короткий выезд или смена 8 ч, день 2 — смена 8 ч';
    updateQuote('Прошу сравнить два графика и подтвердить стоимость. ' + comparison);
  });
  cd('remove').addEventListener('click', () => {
    detach();
    period.focus();
  });
  period.form.addEventListener('reset', detach);
  window.addEventListener('pageshow', e => { if (!e.persisted) calculate(); });
  calculate();
  sheet.hidden = false;
})();
