// Ставка относится к классу. Проверку модели и комплектации выполняет диспетчер.
(() => {
  const byId = id => document.getElementById(id);
  const model = byId('f-crane-model');
  const shifts = byId('f-boom-days');
  const dimension = byId('f-boom-dimension');
  const message = byId('boom-shift-price');
  const copy = byId('f-boom-price');
  const form = byId('orderForm');
  if (!model || !shifts || !dimension || !message || !copy || !form) return;
  const rub = value => value.toLocaleString('ru-RU') + ' ₽';

  const warning = byId('boom-warning');
  const note = byId('f-boom-warning');
  const reach = [byId('f-lift-pickup'), byId('f-lift-reach')];
  const height = byId('f-lift-height');
  const length = Number(dimension.dataset.metres);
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
    if (dimension.value !== 'Уточнить при подборе' && dimension.value !== 'Длина основной стрелы') {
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
      message.textContent = 'Ориентир для класса ' + copy.value + ' Комплектацию и ставку подтвердим отдельно.';
    }
  }
  for (const field of [model, shifts, dimension, ...reach, height].filter(Boolean)) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  form.addEventListener('submit', update, true);
  window.addEventListener('pageshow', update);
  update();
})();
