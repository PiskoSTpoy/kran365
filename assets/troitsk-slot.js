(function () {
  'use strict';
  const el = name => document.getElementById('tr-' + name);
  const slot = document.getElementById('troitsk-slot');
  const both = 'Автокран и автовышка';

  function minutes(key) {
    const raw = el(key).value.trim();
    if (!/^\d{1,4}$/.test(raw)) return NaN;
    const n = Number(raw);
    return n <= 1440 && (key === 'gap' || n > 0) ? n : NaN;
  }

  function toTime(n) {
    return [Math.floor(n / 60), n % 60].map(x => String(x).padStart(2, '0')).join(':');
  }

  function clear() {
    el('summary').value = '';
    el('plan').hidden = true;
  }

  function update() {
    const start = el('start').valueAsNumber / 60000;
    const end = el('end').valueAsNumber / 60000;
    const crane = minutes('crane');
    const lift = minutes('lift');
    const gap = minutes('gap');
    const result = el('result');
    el('link').hidden = true;
    if (![start, end].every(Number.isInteger) || end <= start) {
      result.textContent = 'Укажите начало и более позднее окончание в пределах одного дня.';
      clear();
      return;
    }
    if (![crane, lift, gap].every(Number.isInteger)) {
      result.textContent = 'Введите целое число минут от 1 до 1440. Для перерыва можно указать 0.';
      clear();
      return;
    }
    const craneFirst = el('first').value === 'crane';
    const change = start + (craneFirst ? crane : lift);
    const finish = start + crane + lift + gap;
    if (finish > 1440) {
      result.textContent = 'График выходит за полночь. Разделите работы по дням.';
      clear();
      return;
    }
    const spare = end - finish;
    const lines = [
      'Проезд с ' + toTime(start) + ' до ' + toTime(end) + '.',
      (craneFirst ? 'Автокран' : 'Автовышка') + ' ' + toTime(start) + '–' + toTime(change) + '.',
      'Перерыв ' + gap + ' мин.',
      (craneFirst ? 'Автовышка' : 'Автокран') + ' ' + toTime(change + gap) + '–' + toTime(finish) + '.',
      spare < 0 ? 'Не хватает ' + (-spare) + ' мин.' : spare ? 'Запас ' + spare + ' мин.' : 'Без запаса времени.'
    ];
    if (spare < 0 && start + spare >= 0) {
      lines.push('Чтобы успеть, нужно согласовать въезд не позднее ' + toTime(start + spare) + '.');
    }
    if (crane > 480 || lift > 480) lines.push('Для работы дольше 8 часов нужен отдельный расчёт.');
    result.textContent = lines.join('\n');
    el('link').hidden = false;
    if (!el('plan').hidden) el('summary').value = result.textContent;
  }

  slot.addEventListener('input', update);
  slot.addEventListener('change', update);
  el('use').addEventListener('click', function () {
    update();
    if (el('link').hidden) return;
    el('task').value = both;
    el('summary').value = el('result').textContent;
    el('plan').hidden = false;
  });
  el('task').addEventListener('change', function () {
    if (el('task').value !== both) clear();
  });
  el('clear').addEventListener('click', clear);
  update();
  slot.hidden = false;
})();
