// Данные ворот остаются на странице. Передаём их в текст общей заявки только по выбору клиента.
(() => {
  const id = name => document.getElementById(name);
  const form = id('orderForm');
  const entry = id('klin-entry');
  const area = id('f-order-area');
  const pair = id('mo-pair-on');
  const preset = document.querySelector('[data-mo-plan][data-order-area="Клин"]');
  if (!entry || !area || !form || !pair || !preset || pair.closest('.mo-pair').hidden) return;
  const park = id('klin-park');
  const fields = ['building', 'side', 'gate', 'ramp', 'slot'].map(name => id('klin-' + name));
  const labels = ['Корпус или склад', 'Сторона подъезда', 'КПП и ворота', 'Рампа', 'Время въезда'];
  const box = document.createElement('div');
  box.id = 'klin-attached';
  box.hidden = true;
  const note = document.createElement('span');
  note.className = 'ym-hide-content';
  const edit = document.createElement('a');
  edit.href = '#klin-vorota';
  edit.textContent = 'Изменить данные';
  const clear = document.createElement('button');
  clear.type = 'button';
  clear.textContent = 'Убрать въезд';
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.dataset.liftDetail = 'Въезд для обеих машин';
  box.append(note, edit, clear, detail);
  id('mo-pair-fields').before(box);
  const signal = (element, event) => element.dispatchEvent(new Event(event, {bubbles: true}));
  const inKlin = () => area.value.trim().toLowerCase() === 'клин';
  let linked = false;
  let currentPark = park.value;
  const drafts = new Map();

  function update() {
    const lines = [];
    if (linked && pair.checked && inKlin()) {
      if (park.value) lines.push('Объект — ' + park.value);
      fields.forEach((field, i) => {
        if (field.value.trim()) lines.push(labels[i] + ' — ' + field.value.trim());
      });
    }
    const text = lines.join('\n');
    box.hidden = !text;
    if (text !== detail.value) {
      note.textContent = detail.value = text;
      signal(detail, 'input');
    }
  }
  function resetEntry() {
    linked = false;
    drafts.clear();
    currentPark = park.value = '';
    fields.forEach(field => { field.value = ''; });
    update();
  }
  function onTown() {
    if (!inKlin()) resetEntry();
    else update();
  }
  // При работе с разными складами номер ворот не копируется с другого объекта.
  park.addEventListener('change', () => {
    drafts.set(currentPark, fields.map(field => field.value));
    currentPark = park.value;
    const saved = drafts.get(currentPark);
    fields.forEach((field, i) => { field.value = saved ? saved[i] : ''; });
    update();
  });
  fields.forEach(field => field.addEventListener('input', update));
  clear.addEventListener('click', () => {
    resetEntry();
    pair.focus();
  });
  pair.addEventListener('input', update);
  pair.addEventListener('change', update);
  area.addEventListener('change', onTown);
  area.addEventListener('input', onTown);
  form.addEventListener('reset', resetEntry);
  form.addEventListener('submit', update, true);
  id('klin-add').addEventListener('click', () => {
    if (!inKlin()) {
      area.value = 'Клин';
      signal(area, 'change');
      signal(area, 'input');
    }
    pair.checked = true;
    signal(pair, 'change');
    linked = true;
    update();
    id('order').scrollIntoView({block:'start'});
    pair.focus({preventScroll:true});
  });
  preset.addEventListener('click', () => {
    linked = true;
    update();
  });
  entry.hidden = false;
})();
