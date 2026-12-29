// Расчёт массы изделий без оснастки. Подбор крана остаётся отдельной проверкой.
(function () {
  'use strict';
  const panel = document.getElementById('mass-panel');
  const form = document.getElementById('f-lift-mass')?.form;
  if (!panel || !form) return;
  const byId = id => document.getElementById('mass-' + id);
  const result = byId('result');
  const apply = byId('apply');
  const grade = byId('grade');
  const number = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 3});
  const kg = n => number.format(n) + ' кг';
  const field = document.createElement('textarea');
  field.className = 'input';
  field.readOnly = true;
  field.rows = 4;
  field.dataset.liftDetail = 'Расчёт без оснастки';
  field.id = 'mass-summary';
  const label = document.createElement('label');
  label.htmlFor = field.id;
  label.textContent = 'Предварительный расчёт груза';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.className = 'btn btn--ghost';
  remove.textContent = 'Убрать расчёт';
  const preview = document.createElement('div');
  const fields = document.createElement('div');
  fields.className = 'field';
  preview.hidden = true;
  fields.append(label, field, remove);
  preview.append(fields);
  form.querySelector('button[type="submit"]').before(preview);

  function setSummary(text) {
    if (field.value === text) return;
    field.value = text;
    field.dispatchEvent(new Event('input', { bubbles: true }));
  }
  function clear() {
    preview.hidden = true;
    setSummary('');
  }
  function value(id, whole = false) {
    const raw = byId(id).value.trim();
    if (!(whole ? /^\d+$/ : /^\d+(?:[.,]\d{1,3})?$/).test(raw)) return NaN;
    const n = Number(raw.replace(',', '.'));
    return n > 0 ? n : NaN;
  }
  function error(text) {
    result.textContent = text;
    apply.hidden = true;
    return '';
  }
  const blocks = Array.from(panel.querySelectorAll('[data-block]'));
  const staged = byId('staged');
  const shifts = byId('shifts');
  const rubles = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 2});
  function blockList() {
    let count = 0, total = 0, max = 0, heaviest;
    const rows = [];
    for (const f of blocks) {
      const raw = f.value.trim();
      if (!raw) continue;
      const n = Number(raw);
      if (!/^\d+$/.test(raw) || n > 9999)
        return error('ФБС ' + f.dataset.block + ' — введите целое количество от 0 до 9 999.');
      if (!n) continue;
      const unit = Number(f.dataset.kg);
      rows.push('ФБС ' + f.dataset.block + ' — ' + n + ' шт. × ' + kg(unit) + ' = ' + kg(unit * n));
      count += n;
      total += unit * n;
      if (unit > max) { max = unit; heaviest = f.dataset.block; }
    }
    if (!count) return error('Укажите количество хотя бы для одной марки.');
    rows.push('Всего ' + number.format(count) + ' шт. — ' + kg(total) + ' (' + number.format(total / 1000) + ' т).',
      'Самый тяжёлый блок — ФБС ' + heaviest + ', ' + kg(max) + ' без оснастки.');
    if (staged && staged.value.trim()) {
      const raw = staged.value.trim();
      if (!/^\d+$/.test(raw) || Number(raw) > count)
        return error('Блоков с промежуточной разгрузкой должно быть от 0 до ' + count + '. Укажите целое число.');
      rows.push('Сначала на площадку — ' + Number(raw) + ' шт. Поштучные подъёмы с учётом монтажа — ' + (count + Number(raw)) + '.');
    }
    if (shifts && shifts.value) {
      const cost = Number(shifts.dataset.rate) * Number(shifts.value);
      rows.push('Для сравнения, дорожный автокран 25 т, ' + shifts.value + ' × 8 ч — ' + rubles.format(cost) + ' ₽.',
        'Доля аренды на блок ≈ ' + rubles.format(cost / count) + ' ₽. Оператор и топливо включены. Без подачи, доставки блоков и работы бригады.',
        'Уточнить применимость крана и срок работ.');
    }
    result.textContent = rows.join('\n');
    apply.hidden = false;
    return 'Справочные массы по ГОСТ 13579-2018. Сверить с поставщиком.\n' + result.textContent;
  }
  if (blocks.length) {
    byId('clear').addEventListener('click', () => {
      blocks.forEach(input => { input.value = ''; });
      if (staged) staged.value = '';
      if (shifts) shifts.value = '';
      clear();
      calculate();
      blocks[0].focus();
    });
  }
  function calculate() {
    if (blocks.length) return blockList();
    const count = value('count', true);
    if (!(count <= 9999)) return error('Введите целое количество от 1 до 9 999.');
    let rows;
    if (grade) {
      const unit = Number(grade.value);
      rows = [grade.selectedOptions[0].textContent + ' · ' + count + ' шт.',
        'Один марш — ' + kg(unit), 'Партия — ' + kg(unit * count)];
    } else {
      const width = value('width'), length = value('length'), thickness = value('thickness');
      const pack = value('pack', true);
      if (!(width >= 100 && width <= 10000 && length >= 100 && length <= 30000 && thickness >= 0.1 && thickness <= 500))
        return error('Размеры в мм. Ширина от 100 до 10 000, длина от 100 до 30 000, толщина от 0,1 до 500. До трёх знаков после запятой.');
      if (!(pack <= count)) return error('Укажите целое число листов в самой большой пачке от 1 до ' + count + '.');
      const unit = width * length * thickness * 7.85 / 1000000;
      rows = ['Лист ' + [width, length, thickness].map(n => String(n).replace('.', ',')).join(' × ') + ' мм · ' + count + ' шт.',
        'Один лист — ' + kg(unit), 'Пачка из ' + pack + ' шт. — ' + kg(unit * pack), 'Партия — ' + kg(unit * count)];
    }
    result.textContent = rows.join('\n');
    apply.hidden = false;
    return rows.join('. ') + '. Без упаковки и оснастки. Сверить с документами.';
  }
  for (const event of ['input', 'change']) panel.addEventListener(event, () => {
    const summary = calculate();
    if (field.value !== summary) clear();
  });
  apply.addEventListener('click', e => {
    const summary = calculate();
    if (!summary) { e.preventDefault(); return; }
    setSummary(summary);
    preview.hidden = false;
  });
  remove.addEventListener('click', () => {
    clear();
    form.querySelector('button[type="submit"]').focus();
  });
  form.addEventListener('reset', clear);
  panel.hidden = false;
  calculate();
})();
