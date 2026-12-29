// Суммируем только известные количества. График и число смен задаёт заказчик.
(() => {
  const form = document.getElementById('orderForm');
  const route = document.getElementById('light-zones');
  if (!form || !route) return;
  const rows = document.getElementById('light-rows');
  const add = document.getElementById('light-add');
  const template = document.getElementById('light-row');
  const list = document.getElementById('light-list');
  const status = document.getElementById('light-status');
  const terrain = document.getElementById('f-platform-terrain');
  const note = document.getElementById('light-ground');
  const linked = document.getElementById('light-linked');
  const names = {area:'место', count:'светильников', height:'высота', offset:'отступ',
    surface:'подъезд', track:'путь по грунту', access:'доступ'};
  const surfaces = {road:'твёрдое покрытие', offroad:'грунт, нужен вездеход',
    compare:'сравнить работу с дороги и заезд по грунту', unknown:'покрытие нужно уточнить'};
  // Выбор для всего объекта переживает добавление и удаление отдельных зон.
  let preferred = Math.max(0, terrain.selectedIndex);
  let required = 0;
  function syncTerrain() {
    terrain.selectedIndex = preferred || required;
    linked.hidden = !required;
  }
  function chooseTerrain(event) {
    if (event.type === 'input' || terrain.selectedIndex !== (preferred || required)) {
      preferred = Math.max(0, terrain.selectedIndex);
    }
    syncTerrain();
  }
  // До пересчёта суммы в platform-quote.js, в том числе при входе из каталога.
  terrain.addEventListener('input', chooseTerrain, true);
  terrain.addEventListener('change', chooseTerrain, true);

  function update() {
    const records = [];
    let total = 0;
    let missing = 0;
    let offroad = false;
    let compare = false;
    Array.from(rows.children).forEach((row, index) => {
      const title = 'Зона ' + (index + 1);
      row.querySelector('legend').textContent = title;
      row.querySelector('button').setAttribute('aria-label', 'Убрать зону ' + (index + 1));
      const parts = [];
      const surface = row.querySelector('[data-part=surface]').value;
      const access = row.querySelector('[data-part=access]').value;
      // Свободное описание без явного выбора требует уточнения, а не заказа вездехода.
      const clarify = !surface && /вездеход|грунт|бездорож|распутиц/i.test(access);
      const track = row.querySelector('[data-part=track]');
      const trackLabel = track.closest('label');
      trackLabel.hidden = track.disabled = !surface || surface === 'road';
      trackLabel.classList.toggle('field', !track.disabled);
      if (surface === 'offroad') offroad = true;
      if (surface === 'compare' || surface === 'unknown' || clarify) compare = true;
      for (const field of row.querySelectorAll('[data-part]')) {
        if (field.disabled) continue;
        const key = field.dataset.part;
        const value = key === 'surface' ? surfaces[surface] : field.value.trim();
        if (value) parts.push(names[key] + ' — ' + value +
          (['height','offset','track'].includes(key) && /\d$/.test(value) ? ' м' : ''));
      }
      if (clarify) parts.push('проверить условия подъезда');
      if (!parts.length) return;
      const count = row.querySelector('[data-part=count]').value.trim();
      if (/^\d{1,6}$/.test(count) && Number(count) > 0) total += Number(count);
      else missing++;
      records.push(title + '. ' + parts.join(', '));
    });
    required = compare ? 2 : offroad ? 1 : 0;
    syncTerrain();
    const text = records.length ? 'Зон в заявке — ' + records.length +
      (total ? '. Указано светильников — ' + total : '') +
      (missing ? '. Уточнить количество светильников в зонах — ' + missing : '') : '';
    const summary = compare
      ? 'Сравните работу с дороги и заезд по грунту. Для каждого варианта укажите число подач, время на переезды, минимальную оплату и итог за объект.'
      : offroad ? 'Уточните наличие вездехода, стоимость подачи и итог за все зоны.' : '';
    list.value = records.length ? [text, ...records, summary].filter(Boolean).join('\n') : '';
    if (status.textContent !== text) status.textContent = text;
    note.hidden = !required;
    const hint = required ? (compare ? 'Сравним оба подъезда.' : 'Уточним стоимость вездехода.') +
      ' Стоимость всего заказа согласуем отдельно. Ставка обычной вышки не применяется.' : '';
    if (note.textContent !== hint) note.textContent = hint;
  }

  add.addEventListener('click', () => {
    rows.append(template.content.cloneNode(true));
    update();
    rows.lastElementChild.querySelector('input').focus();
  });
  rows.addEventListener('click', event => {
    if (!event.target.closest('.light-remove')) return;
    const row = event.target.closest('fieldset');
    const next = row.nextElementSibling;
    row.remove();
    update();
    list.dispatchEvent(new Event('input', {bubbles: true}));
    (next ? next.querySelector('input') : add).focus();
  });
  rows.addEventListener('input', update);
  rows.addEventListener('change', update);
  form.addEventListener('submit', update, true);
  form.addEventListener('reset', () => {
    rows.replaceChildren();
    preferred = 0;
    update();
    queueMicrotask(() => list.dispatchEvent(new Event('input', {bubbles:true})));
  });
  window.addEventListener('pageshow', update);
  route.hidden = false;
})();
