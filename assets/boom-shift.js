// Ставка относится к классу. Проверку модели и комплектации выполняет диспетчер.
(() => {
  const byId = id => document.getElementById(id);
  const model = byId('f-crane-model');
  const shifts = byId('f-boom-days');
  const dimension = byId('f-boom-dimension');
  const message = byId('boom-shift-price');
  const copy = byId('f-boom-price');
  const mass = byId('f-lift-mass');
  const massWarning = byId('f-boom-mass-warning');
  const form = byId('orderForm');
  if (!model || !shifts || !dimension || !message || !copy || !mass || !massWarning || !form) return;
  const rub = value => value.toLocaleString('ru-RU') + ' ₽';

  const warning = byId('boom-warning');
  const note = byId('f-boom-warning');
  const reach = [byId('f-lift-pickup'), byId('f-lift-reach')];
  const height = byId('f-lift-height');
  const length = Number(dimension.dataset.metres);
  // Поле в тоннах. Явные килограммы сверяем с пределом в кг, сохраняя исходное значение.
  // Класс позволяет исключить вариант, но не подтверждает работу на заданном вылете.
  function checkMass(option) {
    const raw = mass.value.trim();
    const match = /^(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:[.,](\d+))?\s*(кг|т|тонн[ыа]?)?$/i.exec(raw);
    const kg = match?.[3]?.toLowerCase() === 'кг';
    mass.dataset.liftDetail = kg ? 'Масса с оснасткой (кг)' : 'Масса с оснасткой (т)';
    if (!raw) return '';
    if (!match || !/[1-9]/.test(raw))
      return 'Уточните массу с оснасткой в тоннах или укажите число с единицей «кг». Цена по запросу.';
    const limits = option?.dataset.classes || option?.dataset.tonnes;
    if (!limits) return '';
    const whole = Number(match[1].replace(/\s/g, ''));
    const fraction = /[1-9]/.test(match[2] || '');
    const exceeded = limits.split(',').filter(tonnes => {
      const limit = Number(tonnes) * (kg ? 1000 : 1);
      return whole > limit || (whole === limit && fraction);
    });
    if (!exceeded.length) return '';
    return 'Масса с оснасткой превышает грузоподъёмность ' +
      (exceeded.length === 1 ? 'класса ' : 'классов ') + exceeded.join(', ') +
      ' т. Нужен подбор по схеме. Цена по запросу.';
  }

  function checkValues() {
    if (!warning || !note) return;
    const horizontal = dimension.value === 'Горизонтальный рабочий вылет';
    const vertical = dimension.value === 'Высота крюка';
    const numbers = (horizontal ? reach : vertical ? [height] : [])
      .map(el => el?.value.trim().replace(',', '.')).filter(value => value && /^\d+(?:\.\d+)?$/.test(value)).map(Number);
    const differs = numbers.length && !numbers.includes(length);
    note.value = differs ? (horizontal
      ? 'Уточнить, в какой точке нужен вылет ' + length + ' м. Указанные вылеты отличаются.'
      : 'Уточнить высоту крюка ' + length + ' м и отдельно указанную высоту подъёма.') : '';
    warning.textContent = note.value;
    warning.hidden = !differs;
  }
  for (const link of document.querySelectorAll('[data-boom-need]')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      if (link.hasAttribute('data-boom-compare')) {
        model.selectedIndex = model.querySelector('[data-compare]').index;
        model.dispatchEvent(new Event('change', {bubbles:true}));
      }
      dimension.value = link.dataset.boomNeed;
      dimension.dispatchEvent(new Event('input', {bubbles:true}));
      dimension.dispatchEvent(new Event('change', {bubbles:true}));
      event.preventDefault();
      const focus = link.hasAttribute('data-boom-compare') ? shifts : dimension;
      focus.focus({preventScroll:true});
      focus.scrollIntoView({block:'center'});
    });
  }

  function update() {
    const option = model.selectedOptions[0];
    const rate = Number(option?.dataset.shift);
    const tonnes = option?.dataset.tonnes;
    const count = Number(shifts.value);
    copy.value = '';
    checkValues();
    massWarning.value = checkMass(option);
    if (massWarning.value) {
      message.textContent = massWarning.value;
    } else if (dimension.value !== 'Уточнить при подборе' && dimension.value !== 'Длина основной стрелы') {
      message.textContent = 'Сначала проверим модель по схеме и требуемой высоте или вылету. Цену уточним по заявке.';
    } else if (option?.dataset.compare && dimension.value === 'Длина основной стрелы' && Number.isInteger(count)) {
      const [a, b] = option.dataset.compare.split(',').map(Number);
      const n = count || 1;
      copy.value = (count ? 'Смен — ' + n : 'За смену') + '. 90 т — от ' + rub(a * n) +
        ', 100 т — от ' + rub(b * n) + '. Разница — ' + rub(Math.abs(b - a) * n) +
        '. Нужен один кран. Без подачи, возврата и доставки противовеса.';
      message.textContent = copy.value + ' Применимость обеих моделей проверим по схеме.';
    } else if (!tonnes) {
      message.textContent = model.value
        ? 'В заявке запросим сравнение полных смет по одной схеме подъёма.'
        : 'Для оценки аренды выберите модель из таблицы или оставьте подбор диспетчеру.';
    } else if (!rate || !Number.isInteger(count)) {
      message.textContent = 'Ставку для класса ' + tonnes + ' т и подачу рассчитаем по заявке.';
    } else {
      const amount = count ? rub(rate) + ' × ' + count + ' = ' + rub(rate * count) : rub(rate) + ' за смену';
      copy.value = tonnes + ' т, от ' + amount + ' без подачи, возврата и доставки противовеса.';
      message.textContent = 'Ориентир для класса ' + copy.value + ' Модель и ставку проверим по массе, вылетам и схеме подъёма.';
    }
  }
  for (const field of [model, shifts, dimension, mass, ...reach, height].filter(Boolean)) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  form.addEventListener('submit', update, true);
  form.addEventListener('reset', () => queueMicrotask(update));
  window.addEventListener('pageshow', update);
  update();
})();
