// Minutes on site exclude travel to the job.
(() => {
  'use strict';
  const get = key => document.getElementById('klin-' + key);
  const section = get('time');
  const fields = ['count', 'job', 'move', 'extra'].map(get);
  const result = get('result');
  const apply = get('use');
  const summary = get('summary');
  const task = get('task');
  const duration = n => n < 60 ? n + ' мин' : Math.floor(n / 60) + ' ч' + (n % 60 ? ' ' + n % 60 + ' мин' : '');

  function compare(minutes, hours) {
    const left = hours * 60 - minutes;
    if (!left) return hours + ' ч — без запаса.';
    return hours + ' ч — ' + (left > 0 ? 'запас ' : 'не хватает ') + duration(Math.abs(left)) + '.';
  }

  function update() {
    const values = fields.map((input, i) => {
      const value = input.value.trim();
      const valid = /^\d+$/.test(value) && Number(value) >= (i < 2 ? 1 : 0) &&
        Number(value) <= (i === 0 ? 99 : 1440);
      input.setAttribute('aria-invalid', String(!valid));
      return valid ? Number(value) : NaN;
    });
    apply.hidden = values.some(Number.isNaN);
    if (apply.hidden) {
      result.textContent = 'Введите от 1 до 99 стоянок, от 1 до 1440 минут работы на каждой и от 0 до 1440 минут на остальные операции. Только целые числа.';
      return '';
    }
    const [count, job, move, extra] = values;
    const total = count * job + (count - 1) * move + extra;
    const line = 'Стоянки — ' + count + ' × ' + job + ' мин. ' +
      (count > 1 ? 'Перестановки — ' + (count - 1) + ' × ' + move + ' мин. ' : '') +
      'Подготовка и проезд на объекте — ' + extra + ' мин. Всего ' + duration(total) + '.';
    result.textContent = line + ' ' + compare(total, 7) + ' ' + compare(total, 8);
    return line;
  }

  function attach(text) {
    get('plan').hidden = !text;
    summary.value = text;
    summary.dispatchEvent(new Event('input', {bubbles: true}));
  }

  section.addEventListener('input', () => {
    update();
    if (summary.value) attach('');
  });
  apply.addEventListener('click', e => {
    const line = update();
    if (!line) { e.preventDefault(); return; }
    if (!task.value.toLowerCase().includes('автовышка')) {
      task.selectedIndex = task.options.length - 1;
      task.dispatchEvent(new Event('change', {bubbles: true}));
    }
    attach(line);
  });
  task.addEventListener('change', () => {
    if (!task.value.toLowerCase().includes('автовышка')) attach('');
  });
  get('remove').addEventListener('click', () => {
    attach('');
    task.focus();
  });
  summary.form.addEventListener('reset', () => attach(''));
  section.hidden = false;
  update();
})();
