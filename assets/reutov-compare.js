// Запрашиваем подбор одной вышки. Не складываем стоимость двух альтернатив.
(() => {
  const el = id => document.getElementById(id);
  const panel = el('rt-choice');
  const form = el('orderForm');
  const mode = el('local-mode');
  const model = el('local-lift-class');
  const town = el('f-order-area');
  const shifts = el('local-lift-shifts');
  const height = el('f-local-height');
  if (!panel || !form || !mode || !model || !town || !shifts || !height) return;

  const selected = document.createElement('div');
  selected.id = 'rt-selected';
  selected.hidden = true;
  const label = document.createElement('span');
  label.setAttribute('role','status');
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.dataset.liftDetail = 'Подбор вышки';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.textContent = 'Убрать сравнение';
  selected.append(label, remove, detail);
  model.closest('.field').after(selected);

  function display(text) {
    if (detail.value === text) return;
    selected.hidden = !text;
    label.textContent = detail.value = text;
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function update() {
    const value = height.value.trim();
    const match = /^(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(value);
    const metres = match && Number(match[1].replace(',', '.'));
    if (value && !(metres > 0 && metres <= 21)) {
      display('Проверьте высоту точки и подберите одну вышку по рабочей диаграмме. Сравнение 21 и 28 м отложено до уточнения высоты.');
      return;
    }
    const days = Number(shifts.value);
    let text = 'Нужна одна вышка. Сравните 21 и 28 м для одной точки по диаграммам и укажите подачу каждой отдельно.';
    if (days > 0) {
      const price = size => Number(model.querySelector('option[value="' + size + '"]').dataset.price);
      const amount = v => (v * days).toLocaleString('ru-RU') + ' ₽';
      const low = price(21), high = price(28);
      if (low && high) text += ' Смен — ' + days + '. Без подачи и доплат 21 м от ' + amount(low) +
        ', 28 м от ' + amount(high) + '. Разница — ' + amount(high - low) + '.';
    } else text += ' Цены уточнить по графику.';
    display(text);
  }
  const clear = () => display('');
  function sync(event) {
    if (selected.hidden || event.target === detail) return;
    if (event.target === town || model.value || mode.value === 'crane' || !mode.value) clear();
    else update();
  }
  form.addEventListener('input', sync);
  form.addEventListener('change', sync);
  form.addEventListener('submit', sync, true);
  form.addEventListener('reset', clear);
  remove.addEventListener('click', clear);
  el('rt-apply').addEventListener('click', () => {
    if (mode.value !== 'both') mode.value = 'lift';
    model.value = '';
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    update();
    height.closest('details').open = true;
    el('local-lift').scrollIntoView({block:'start'});
    model.focus({preventScroll:true});
  });
  panel.hidden = false;
})();
