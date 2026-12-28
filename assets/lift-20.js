// Паспортные ограничения двух примеров. Подбор по рабочей диаграмме остаётся у диспетчера.
(() => {
  const id = name => document.getElementById('f-platform-' + name);
  const fields = ['height', 'floor', 'load'].map(id);
  const cls = id('class');
  if (!cls || fields.some(field => !field)) return;
  const form = cls.form;
  const output = document.createElement('p');
  output.id = 'lift-20-check';
  output.setAttribute('role', 'status');
  output.hidden = true;
  fields[2].closest('.field').after(output);
  const names = ['рабочая высота', 'высота пола', 'нагрузка'];
  const examples = [
    ['P 200 TXE-E Smart Plus', [20, 18, 250]],
    ['MX 210', [21.2, 19.2, 200]]
  ];
  function read(field, index) {
    const value = field.value.trim().toLowerCase();
    if (!value) return null;
    const pattern = index === 2 ? /^(\d+(?:[.,]\d+)?)\s*(?:кг)?$/ : /^(\d+(?:[.,]\d+)?)\s*(?:м)?$/;
    const match = value.match(pattern);
    const number = match ? Number(match[1].replace(',', '.')) : NaN;
    return number > 0 && Number.isFinite(number) ? number : NaN;
  }
  function update() {
    const values = fields.map(read);
    const selected = cls.selectedOptions[0];
    const relevant = !cls.selectedIndex || selected?.dataset.metres === '20' || cls.value === '21 м';
    output.hidden = !relevant || values.every(value => value === null);
    output.textContent = '';
    if (output.hidden) return;
    if (values.some(Number.isNaN)) {
      output.textContent = 'Для сравнения укажите каждую высоту в метрах и общий вес в килограммах одним числом. Остальные поля можно оставить пустыми.';
      return;
    }
    const notes = [];
    for (const [model, limits] of examples) {
      const issues = names.map((name, i) => values[i] !== null && values[i] > limits[i]
        ? name + ' до ' + limits[i].toLocaleString('ru-RU') + (i === 2 ? ' кг' : ' м') : '').filter(Boolean);
      if (issues.length) notes.push(model + ' не подходит — ' + issues.join(', ') + '.');
    }
    output.textContent = notes.join(' ') + (notes.length ? ' ' : '') +
      'Доступ к точке проверим по диаграмме с учётом вылета и веса в люльке.';
  }
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  form.addEventListener('reset', () => requestAnimationFrame(update));
  window.addEventListener('pageshow', update);
  update();
})();
