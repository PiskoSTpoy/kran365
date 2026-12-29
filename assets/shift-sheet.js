// Печатный лист по текущему расчёту. В него не попадают контакты и текст заявки.
(function () {
  'use strict';
  const get = id => document.getElementById(id);
  const calc = get('autocrane-estimate');
  const button = get('kk-print');
  const type = get('kk-type');
  const shifts = get('kk-shifts');
  const overnight = get('kk-overnight');
  const model = get('f-crane-model');
  if (!calc || !button || !type || !shifts || typeof window.print !== 'function') return;
  const css = document.querySelector('link[href^="/assets/shift-sheet.css"]');
  if (!css?.sheet) return;

  function create(tag, parent, text) {
    const el = document.createElement(tag);
    el.textContent = text;
    parent.append(el);
    return el;
  }

  function valid() {
    if (calc.hasAttribute('data-review')) return false;
    const delivery = get('kk-delivery');
    const needsCost = delivery && !delivery.hidden && get('kk-mode').value;
    return (!needsCost || !get('kk-total').hidden) && type.value && shifts.validity.valid && Number.isInteger(shifts.valueAsNumber);
  }

  function refresh() {
    button.disabled = !valid();
  }

  function clearSheet() {
    get('shift-sheet')?.remove();
    document.body.classList.remove('printing-shifts');
  }

  function printSheet() {
    clearSheet();
    if (!valid()) {
      (type.value ? shifts : type).focus();
      return;
    }
    const choice = type.selectedOptions[0];
    const count = shifts.valueAsNumber;
    const priced = !calc.hasAttribute('data-offroad') && !calc.hasAttribute('data-kato') && Number(choice.dataset.rate) > 0;
    const priceDate = document.querySelector('.price-terms time[datetime]');
    const sheet = create('article', document.body, '');
    sheet.id = 'shift-sheet';
    sheet.hidden = true;
    const head = create('header', sheet, '');
    create('b', head, 'КРАН365');
    create('span', head, 'Москва и Московская область   /   ' + new Date().toLocaleDateString('ru-RU'));
    create('h1', sheet, choice.textContent.trim() + ' · расчёт по сменам');
    create('p', sheet, 'Предварительный расчёт для согласования заказа. Ставку, наличие и состав комплекта подтвердит диспетчер.');
    const table = create('table', sheet, '');
    function row(name, value) {
      const tr = table.insertRow();
      create('th', tr, name).scope = 'row';
      create('td', tr, value);
    }
    row('Число смен', count);
    if (count > 1) row('Между сменами', overnight?.value ? overnight.selectedOptions[0].textContent : 'Согласовать стоянку или повторную подачу');
    if (model?.value && (type.options.length === 1 || model.dataset.catalog === 'listed')) row('Желаемая модель', model.value + ' · уточнить наличие и ставку');
    if (calc.hasAttribute('data-offroad') && !get('f-drive')?.value) row('Шасси', 'Вездеход 6×6 · ставка по запросу');
    if (get('f-drive')?.value) row('Шасси', get('f-drive').value + ' · уточнить ставку');
    if (priced) {
      row('За смену' + (priceDate ? ' · прайс от ' + priceDate.textContent : ''), 'от ' + Number(choice.dataset.rate).toLocaleString('ru-RU') + ' ₽ с оператором и топливом');
    }
    row('Только работа за смены', priced ? get('kk-price').textContent : 'По запросу');
    if (get('kk-total') && !get('kk-total').hidden && !get('kk-delivery').hidden) {
      row('Подача по вашим данным', get('kk-travel').textContent);
      row('Расчёт без других доплат', get('kk-total').textContent);
    }
    table.rows[table.rows.length - 1].className = 'subtotal';

    create('h2', sheet, 'Что уточнить до согласования полной суммы');
    const lines = create('dl', sheet, '');
    for (const [name, note] of [
      ['Объект и дата', 'Адрес въезда, окно подачи, часы работы'],
      ['Минимальный заказ', 'Длительность смены и учёт времени в пути'],
      ['Подача и возврат', 'Маршрут, количество рейсов и стоимость за весь заказ'],
      ['Противовес и оснастка', 'Состав комплекта и отдельный транспорт, если нужен'],
      ['Ожидание и переработка', 'Ставка, шаг округления и начало отсчёта'],
      ['Итог по смете', 'Полная сумма с доплатами, условия по НДС']
    ]) {
      const item = create('div', lines, '');
      create('dt', item, name);
      create('dd', item, note);
    }
    create('p', sheet, 'Для подбора приложите схему площадки, массу с оснасткой, высоту и вылеты при заборе и установке груза.');
    const foot = create('footer', sheet, '');
    create('b', foot, '+7 (905) 553-58-69');
    create('span', foot, 'kran365.ru' + (choice.dataset.spec ? '/avtokrany/#klass-po-tz' : choice.value));
    document.body.classList.add('printing-shifts');
    window.print();
  }

  window.addEventListener('afterprint', clearSheet);
  calc.addEventListener('input', refresh);
  calc.addEventListener('change', refresh);
  window.addEventListener('pageshow', refresh);
  button.addEventListener('click', printSheet);
  refresh();
  button.hidden = false;
})();
