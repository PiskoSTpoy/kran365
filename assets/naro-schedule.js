(function () {
  'use strict';
  const byId = id => document.getElementById(id);
  const calc = byId('nf-calc');
  const start = byId('nf-start');
  const minutes = ['nf-crane', 'nf-gap', 'nf-lift'].map(byId);
  const result = byId('nf-result');
  const apply = byId('nf-apply');
  const status = byId('nf-status');
  const kind = byId('f-nf-kind');
  const saved = byId('f-nf-plan');
  const box = byId('nf-applied');
  const remove = byId('nf-remove');
  if (!calc || !kind || !saved || !box || !remove) return;
  const both = Array.from(kind.options).find(option => option.textContent.trim() === 'Обе машины');
  if (!both) return;

  function clock(t) {
    const day = Math.floor(t / 1440);
    const pad = n => String(n).padStart(2, '0');
    const suffix = day === 0 ? '' : day === 1 ? ' следующего дня' : ' (+' + day + ' сут.)';
    return pad(Math.floor(t / 60) % 24) + ':' + pad(t % 60) + suffix;
  }

  function duration(t) {
    const diff = t - 480;
    return t + ' мин, ' + (diff > 0 ? 'сверх 8 ч на ' + diff + ' мин' :
      diff === 0 ? 'ровно 8 ч' : 'запас ' + (-diff) + ' мин');
  }

  function calculate() {
    if (!start.value || !start.validity.valid ||
        minutes.some(input => !/^\d+$/.test(input.value) || !input.validity.valid)) return '';
    const [crane, gap, lift] = minutes.map(input => input.valueAsNumber);
    const begin = start.valueAsNumber / 60000;
    const ready = begin + crane + gap;
    return [
      'Автокран с ' + clock(begin) + ' до ' + clock(begin + crane) + ' (МСК), ' +
        duration(crane) + ', затем пауза ' + gap + ' мин.',
      'Фасад доступен с ' + clock(ready) + '. Вышка закончит в ' + clock(ready + lift) + '.',
      'Подача вышки вместе с краном в ' + clock(begin) + ' — ожидание ' +
        (crane + gap) + ' мин, всего ' + duration(crane + gap + lift) + '.',
      'Подача вышки к ' + clock(ready) + ' — без ожидания, всего ' + duration(lift) + '.'
    ].join('\n');
  }

  function notify(field) {
    for (const type of ['input', 'change']) field.dispatchEvent(new Event(type, {bubbles: true}));
  }

  function request(plan) {
    if (!plan) return '';
    const text = 'Прошу сравнить два варианта подачи.\n' + plan;
    return saved.tagName === 'TEXTAREA' ? text : text.replace(/\n/g, ' ');
  }

  function clear() {
    box.hidden = true;
    if (!saved.value) return;
    saved.value = '';
    notify(saved);
    status.textContent = 'График удалён из заявки. При необходимости добавьте его заново.';
  }

  function update() {
    const plan = calculate();
    result.textContent = plan || 'Укажите время начала и заполните три поля целыми минутами.';
    apply.disabled = !plan;
    if (kind.value !== both.value || saved.value !== request(plan)) clear();
  }

  for (const field of [start, ...minutes, kind]) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  apply.addEventListener('click', () => {
    update();
    if (apply.disabled) return;
    kind.value = both.value;
    notify(kind);
    saved.value = request(calculate());
    box.hidden = false;
    notify(saved);
    const next = document.createElement('a');
    next.href = '#order';
    next.textContent = 'Указать адрес и запросить расчёт';
    status.replaceChildren('График добавлен. ', next, '.');
  });
  remove.addEventListener('click', event => {
    event.preventDefault();
    clear();
  });
  saved.form.addEventListener('submit', update, true);
  saved.form.addEventListener('reset', clear);
  window.addEventListener('pageshow', update);
  calc.hidden = false;
  update();
})();
