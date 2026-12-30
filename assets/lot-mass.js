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
  const schedule = document.getElementById('fbs-schedule');
  const stage = byId('stage');
  const arrival = document.getElementById('fbs-arrival');
  const arrivalDetail = arrival?.dataset.liftDetail;
  const singleStage = () => stage && stage.value !== 'both';
  const bookedStage = () => schedule?.selectedOptions[0]?.dataset.stage || 'both';
  function show(node, visible) {
    node.hidden = !visible;
    node.style.display = visible ? '' : 'none';
  }
  function updateArrival() {
    if (!stage || !arrival) return;
    const relevant = bookedStage() !== 'install';
    show(arrival.closest('.field'), relevant);
    if (relevant) arrival.dataset.liftDetail = arrivalDetail;
    else delete arrival.dataset.liftDetail;
  }
  let suggested = false;
  function manualSchedule() {
    suggested = false;
    if (stage && field.value && bookedStage() !== stage.value) clear();
    updateArrival();
  }
  schedule?.addEventListener('change', manualSchedule);
  updateArrival();
  function clear() {
    if (suggested && schedule) {
      schedule.selectedIndex = 0;
      suggested = false;
      updateArrival();
      schedule.dispatchEvent(new Event('input', {bubbles:true}));
    }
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
  const documents = new Map(Array.from(panel.querySelectorAll('[data-document-kg]'),
    input => [input.dataset.documentKg, input]));
  const reaches = new Map(Array.from(panel.querySelectorAll('[data-block-reach]'),
    input => [input.dataset.blockReach, input]));
  const staged = byId('staged');
  const shifts = byId('shifts');
  const rubles = new Intl.NumberFormat('ru-RU', {maximumFractionDigits: 2});
  // Складываем целые граммы. Даже у малой партии при переводе в тонны
  // нужно сохранить все три знака, введённые в поле килограммов.
  function formatGrams(grams, digits = 3) {
    const text = String(grams).padStart(digits + 1, '0');
    const fraction = text.slice(-digits).replace(/0+$/, '');
    return number.format(Number(text.slice(0, -digits))) + (fraction ? ',' + fraction : '') +
      (digits === 3 ? ' кг' : ' т');
  }
  function blockList() {
    const unload = stage?.value === 'unload';
    if (stage) {
      show(staged.closest('.field'), !singleStage());
      show(byId('unload-hint'), unload);
      show(byId('install-hint'), stage.value === 'install');
    }
    // Показываем вылет только для выбранных марок, в том числе при восстановлении формы.
    for (const f of blocks) {
      const input = reaches.get(f.dataset.block);
      if (!input) continue;
      const label = input.closest('[data-reach-label]');
      show(label, !unload && Number(f.value) > 0);
      if (!f.value.trim() || Number(f.value) === 0) input.value = '';
    }
    let count = 0, total = 0, max = 0, heaviest;
    const rows = [];
    for (const f of blocks) {
      const mark = f.dataset.block;
      const supplied = documents.get(mark)?.value.trim() || '';
      const raw = f.value.trim();
      const n = Number(raw);
      if (raw && (!/^\d+$/.test(raw) || n > 9999))
        return error('ФБС ' + mark + ' — введите целое количество от 0 до 9 999.');
      if (!n && supplied)
        return error('ФБС ' + mark + ' — укажите количество блоков с массой по документу.');
      if (!n) continue;
      const parts = /^(\d+)(?:[.,](\d{1,3}))?$/.exec(supplied || f.dataset.kg);
      const unit = parts && Number(parts[1] + (parts[2] || '').padEnd(3, '0'));
      if (!unit)
        return error('ФБС ' + mark + ' — введите массу одного блока в кг больше нуля, до трёх знаков после запятой или точки.');
      if (!Number.isSafeInteger(unit) || unit > Math.floor((Number.MAX_SAFE_INTEGER - total) / n))
        return error('ФБС ' + mark + ' — слишком большая масса партии. Проверьте массу в кг и количество.');
      const reach = !unload && reaches.get(mark)?.value.trim();
      if (reach && (!/^\d+(?:[.,]\d{1,2})?$/.test(reach) || Number(reach.replace(',', '.')) <= 0))
        return error('ФБС ' + mark + ' — укажите вылет при укладке в метрах больше нуля, до двух знаков после запятой, или оставьте поле пустым.');
      const row = unit * n;
      rows.push('ФБС ' + mark + ' — ' + n + ' шт. × ' + formatGrams(unit) + ' = ' + formatGrams(row) +
        (supplied ? ' (по документу поставщика)' : ' (справочно по ГОСТ 13579-2018)') +
        (reach ? ', вылет при укладке ' + reach.replace('.', ',') + ' м' : ''));
      count += n;
      total += row;
      if (unit > max) { max = unit; heaviest = mark; }
    }
    if (!count) return error('Укажите количество хотя бы для одной марки.');
    rows.push('Всего ' + number.format(count) + ' шт. — ' + formatGrams(total) + ' (' + formatGrams(total, 6) + ').',
      'Самый тяжёлый блок — ФБС ' + heaviest + ', ' + formatGrams(max) + ' без оснастки.');
    if (singleStage()) {
      rows.push((unload ? 'Разгрузка на площадку' : 'Монтаж с площадки') +
        ' — поштучных подъёмов за этот этап: ' + number.format(count) + '.');
      if (unload) rows.push('Уточнить минимальную оплату и стоимость подачи.');
    } else if (staged && staged.value.trim()) {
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
    return result.textContent;
  }
  for (const event of ['input', 'change']) panel.addEventListener(event, () => {
    const summary = calculate();
    if (field.value !== summary) clear();
  });
  if (blocks.length) {
    // В длинном списке переход к итогам появляется под редактируемой маркой.
    const jump = document.createElement('a');
    jump.id = 'mass-jump';
    jump.href = stage ? '#mass-stage' : '#mass-staged';
    jump.style.gridColumn = '1 / -1';
    panel.addEventListener('input', event => {
      const row = event.target.closest('[data-fbs-row]');
      if (!row) return;
      const summary = result.textContent.split('\n').find(line => line.startsWith('Всего '));
      jump.textContent = !apply.hidden && summary ? summary + ' К итогам' : 'Проверить данные партии';
      if (jump.parentNode !== row) row.append(jump);
    });
    const compare = document.querySelector('a[href="#fbs-schedule"]');
    compare?.addEventListener('click', event => {
      if (!schedule || event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
      schedule.selectedIndex = 3;
      manualSchedule();
      schedule.dispatchEvent(new Event('input', {bubbles:true}));
    });
    byId('clear').addEventListener('click', () => {
      jump.remove();
      blocks.forEach(input => { input.value = ''; });
      documents.forEach(input => { input.value = ''; });
      reaches.forEach(input => { input.value = ''; });
      if (stage) stage.value = 'both';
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
  apply.addEventListener('click', e => {
    const summary = calculate();
    if (!summary) { e.preventDefault(); return; }
    if (schedule && singleStage()) {
      schedule.selectedIndex = schedule.querySelector('[data-stage="' + stage.value + '"]').index;
      suggested = true;
      updateArrival();
      schedule.dispatchEvent(new Event('input', {bubbles:true}));
    } else if (schedule && staged?.value.trim() && (!schedule.selectedIndex || suggested || bookedStage() !== 'both')) {
      const count = blocks.reduce((sum, f) => sum + Number(f.value), 0);
      const stored = Number(staged.value);
      schedule.selectedIndex = stored === 0 ? 1 : stored === count ? 2 : 4;
      suggested = true;
      updateArrival();
      schedule.dispatchEvent(new Event('input', {bubbles:true}));
    } else if (stage && bookedStage() !== 'both') {
      schedule.selectedIndex = 0;
      updateArrival();
    }
    setSummary(summary);
    preview.hidden = false;
  });
  remove.addEventListener('click', () => {
    clear();
    form.querySelector('button[type="submit"]').focus();
  });
  form.addEventListener('reset', () => {
    clear();
    queueMicrotask(updateArrival);
  });
  panel.hidden = false;
  calculate();
})();
