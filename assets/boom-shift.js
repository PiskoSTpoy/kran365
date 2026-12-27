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

  function update() {
    const option = model.selectedOptions[0];
    const rate = Number(option?.dataset.shift);
    const tonnes = option?.dataset.tonnes;
    const count = Number(shifts.value);
    copy.value = '';
    if (!tonnes) {
      message.textContent = model.value
        ? 'В заявке запросим сравнение полных смет по одной схеме подъёма.'
        : 'Для оценки аренды выберите модель из таблицы или оставьте подбор диспетчеру.';
    } else if (dimension.value !== 'Уточнить при подборе' && dimension.value !== 'Длина основной стрелы') {
      message.textContent = 'Сначала проверим модель по схеме и требуемой высоте или вылету. Цену уточним по заявке.';
    } else if (!rate || !Number.isInteger(count)) {
      message.textContent = 'Ставку для класса ' + tonnes + ' т и подачу рассчитаем по заявке.';
    } else {
      const amount = count ? rub(rate) + ' × ' + count + ' = ' + rub(rate * count) : rub(rate) + ' за смену';
      copy.value = tonnes + ' т, от ' + amount + ' без подачи, возврата и доставки противовеса.';
      message.textContent = 'Ориентир для класса ' + copy.value + ' Комплектацию и ставку подтвердим отдельно.';
    }
  }
  for (const field of [model, shifts, dimension]) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  form.addEventListener('submit', update, true);
  window.addEventListener('pageshow', update);
  update();
})();
