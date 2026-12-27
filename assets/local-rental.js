// Сроки задаются независимо. Учитываем только активную технику, даже если клиент уже заполнял другую.
(() => {
  const el = id => document.getElementById(id);
  const form = el('orderForm');
  const choice = el('local-mode');
  const result = el('local-total');
  const quote = el('local-quote');
  if (!form || !choice || !result || !quote) return;

  const machines = ['crane','lift'].map(key => ({
    key, label: key === 'crane' ? 'Автокран' : 'Автовышка',
    unit: key === 'crane' ? 'т' : 'м',
    group: el('local-' + key),
    model: el('local-' + key + '-class'),
    count: el('local-' + key + '-shifts')
  }));
  const money = value => value.toLocaleString('ru-RU') + '\u00a0₽';

  const area = el('f-order-area');
  const places = el('local-towns');
  const normalize = t => t.trim().toLowerCase().replace(/ё/g, 'е').replace(/ +/g, ' ');
  const towns = new Map([...(places?.options || [])].map(o => [normalize(o.value), o.value]));
  const drive = el('f-drive');
  const standard25 = drive && machines[0].model.querySelector('option[value="25"]');
  const label25 = standard25?.textContent;
  const overnight = el('local-overnight');
  const compareTime = el('local-time-compare');
  const near = form.querySelector('.local-near');
  if (near) {
    near.hidden = false;
    near.querySelectorAll('[data-local-town]').forEach(button => {
      button.addEventListener('click', () => {
        area.value = button.dataset.localTown;
        area.dispatchEvent(new Event('input', {bubbles:true}));
        area.dispatchEvent(new Event('change', {bubbles:true}));
        near.open = false;
        near.querySelector('summary').focus({preventScroll:true});
      });
    });
  }

  // Переносим только публичные названия. Адрес, телефон и суммы за подачу остаются в форме.
  const links = [...document.querySelectorAll('a[href^="/avtovyshki/"],a[href^="/avtokrany/"],a[href^="/uslugi/avtovyshka-"]')]
    .filter(a => !a.hasAttribute('data-local-card') && !a.id && (
      /^\/avtokrany\/\d+-tonn\/$/.test(a.getAttribute('href')) ||
      /^\/avtovyshki\/(?:\d+-metrov\/)?(?:#(?:order\?)?place=.*)?$/.test(a.getAttribute('href')) ||
      /^\/uslugi\/avtovyshka-.*\/#order\?place=/.test(a.getAttribute('href'))))
    .map(a => ({a, path:a.pathname, crane:a.pathname.startsWith('/avtokrany/'),
      order:a.hash.startsWith('#order?'), sale:a.dataset.shifts || ''}));
  let lastState;
  function routes() {
    if (!area || !places) return;
    const town = towns.get(normalize(area.value)) || '';
    const signature = [town, choice.value, drive?.value, overnight.value, area.value.trim() !== '',
      ...machines.flatMap(m => [m.model.value, m.count.value])].join('|');
    if (lastState === signature) return;
    lastState = signature;
    const selected = key => choice.value === key || choice.value === 'both';
    const term = v => /^(?:[1-9]|[1-5]\d|60)$/.test(v);
    const addressHint = town ? 'В карточку перейдёт место подачи из списка. Улицу и дом укажите при заказе.' :
      'Место вне списка останется только в этой заявке. Укажите его заново при переходе в карточку.';
    el('local-transfer').textContent = area.value.trim() ? addressHint : '';
    function target(path, crane, order, sale) {
      const params = new URLSearchParams();
      if (town) params.set('place', town);
      const m = machines[crane ? 0 : 1];
      const active = selected(m.key);
      const shifts = sale || (active ? m.count.value : '');
      if (term(shifts)) {
        params.set('shifts', shifts);
        if (crane && +shifts > 1 && overnight.selectedIndex > 0)
          params.set('night', overnight.selectedIndex === 1 ? 'stay' : 'return');
      } else if (!crane && shifts === 'short') params.set('hours', '0');
      if (!crane && active && m.model.value && !path.includes('-metrov/') && (!sale || sale === 'short'))
        params.set('height', m.model.value);
      if (!params.size) return path;
      return path + (crane ? '#rent?' : order ? '#order?' : '#') + params.toString();
    }
    for (const {a,path,crane,order,sale} of links) {
      a.setAttribute('href', target(path,crane,order,sale));
      if (sale && a.dataset.localPick) {
        const length = sale === '1' ? 'одна смена' : 'две смены';
        a.setAttribute('aria-label', (town ? town + ', ' : '') + 'автовышка ' +
          a.dataset.localPick + ' м, ' + length + ', ' + a.textContent);
      }
    }
    for (const {key,model,count,label,unit} of machines) {
      const card = el('local-' + key + '-card');
      const crane = key === 'crane';
      const n = model.value;
      const exact = term(count.value) || (!crane && count.value === 'short');
      card.hidden = !(selected(key) && n && exact) || !!(crane && drive?.value);
      if (card.hidden) {
        card.removeAttribute('href');
        continue;
      }
      const path = crane ? '/avtokrany/' + n + '-tonn/' : '/avtovyshki/' + n + '-metrov/';
      card.href = target(path, crane, true, '');
      card.textContent = label + ' ' + n + ' ' + unit + ' · характеристики и расчёт';
    }
  }
  area?.addEventListener('input', routes);

  function update() {
    if (drive) {
      drive.parentElement.hidden = machines[0].model.value !== '25';
      if (drive.parentElement.hidden) drive.value = '';
      const nextLabel = drive.value ? '25 т · по запросу' : label25;
      if (standard25.textContent !== nextLabel) standard25.textContent = nextLabel;
    }
    if (compareTime) {
      const available = ['lift','both'].includes(choice.value) && machines[1].count.value === 'short';
      compareTime.parentElement.hidden = !available;
      compareTime.disabled = !available;
      if (!available) compareTime.checked = false;
    }
    routes();
    const lines = [];
    let sum = 0;
    let complete = true;
    for (const machine of machines) {
      const {key, label, group, model, count, unit} = machine;
      const active = choice.value === 'both' || choice.value === key;
      group.hidden = !active;
      group.disabled = !active;
      group.querySelectorAll('[data-local-detail]').forEach(field => {
        if (active) field.dataset.liftDetail = field.dataset.localDetail;
        else field.removeAttribute('data-lift-detail');
      });
      if (!active) continue;
      // У полноприводной машины нет подтверждённой ставки за смену.
      const raw = key === 'lift' && el('f-local-height')?.value.trim();
      const metres = raw && /^(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(raw);
      const conflict = raw && model.value && (!metres || !Number(metres[1].replace(',', '.')) ||
        Number(metres[1].replace(',', '.')) > Number(model.value));
      const note = el('local-lift-check');
      if (key === 'lift' && note) {
        note.hidden = !conflict;
        note.textContent = conflict ? 'Проверьте высоту для выбранной вышки. Нужен подбор по диаграмме.' : '';
      }
      const price = conflict || (key === 'crane' && drive?.value) ? 0 : Number(model.selectedOptions[0]?.dataset.price);
      const title = label + (model.value ? ' ' + model.value + ' ' + unit : ', нужен подбор');
      const shifts = Number(count.value);
      if (price && shifts > 0) {
        sum += price * shifts;
        lines.push(title + ' — ' + money(price) + ' × ' + shifts + ' = ' + money(price * shifts));
      } else {
        complete = false;
        const term = shifts > 0 ? 'смен — ' + shifts : count.selectedOptions[0].textContent.toLowerCase();
        lines.push(title + (conflict ? ', нужен подбор по высоте' : '') + ', ' + term + '. ' + (count.value === 'short'
          ? 'Уточните минимальную оплату и выезд.' : 'Цена по запросу.'));
      }
    }
    const showStay = !machines[0].group.hidden &&
      (Number(machines[0].count.value) > 1 || machines[0].count.value === 'long');
    overnight.closest('[data-local-stay]').hidden = !showStay;
    if (showStay) overnight.dataset.liftDetail = 'Кран между сменами';
    else overnight.removeAttribute('data-lift-detail');
    if (complete && lines.length) lines.push('Без подачи и доплат — от ' + money(sum) + '.');
    else if (lines.length === 2 && !compareTime?.checked) lines.push('Общая сумма после уточнения обеих ставок.');
    if (compareTime?.checked) {
      if (choice.value === 'both') lines.push('В обоих вариантах оставьте график автокрана без изменений.');
      lines.push('Прошу два отдельных расчёта для одной вышки по одному адресу — на указанные часы и на полную смену. В каждом укажите минимальную оплату, подачу, время на объекте и итог с доплатами.');
    }
    result.textContent = lines.join('\n');
    quote.value = result.textContent;
    if (lines.length && !compareTime?.checked) quote.value += '\nПрошу указать стоимость подачи, часы в смене и итог с доплатами.';
  }

  function selectMode(value) {
    choice.value = value;
    choice.dispatchEvent(new Event('change', {bubbles:true}));
    // Смена режима может сдвинуть форму на мобильном экране.
    requestAnimationFrame(() => el('order').scrollIntoView({block:'start'}));
  }

  document.querySelector('[data-local-offroad]')?.addEventListener('click', () => {
    machines[0].model.value = '25';
    drive.selectedIndex = 1;
    selectMode(choice.value === 'lift' || choice.value === 'both' ? 'both' : 'crane');
  });
  form.addEventListener('change', update);
  form.addEventListener('input', event => {
    if (event.target.tagName === 'SELECT' || event.target.id === 'f-local-height') update();
  });
  form.addEventListener('submit', update, true);
  window.addEventListener('pageshow', update);
  // На части страниц есть подробный расчёт крана с печатью сметы.
  const transfer = el('kk-request');
  if (transfer) transfer.addEventListener('click', event => {
    const source = el('kk-type');
    const selected = /^\/avtokrany\/(\d+)-tonn\/$/.exec(source.value);
    const shifts = el('kk-shifts');
    if (!selected || !shifts.value || !shifts.checkValidity()) {
      event.preventDefault();
      (selected ? shifts : source).focus();
      return;
    }
    if (drive) drive.selectedIndex = 0;
    machines[0].model.value = selected[1];
    machines[0].count.value = String(shifts.valueAsNumber);
    const parking = el('kk-overnight');
    el('local-overnight').value = shifts.valueAsNumber > 1 && parking.value
      ? parking.selectedOptions[0].textContent.trim() : '';
    selectMode(['lift','both'].includes(choice.value) ? 'both' : 'crane');
  });

  // Обычный клик заполняет городскую форму. В новой вкладке открывается карточка с тем же выбором.
  document.querySelectorAll('[data-local-pick]').forEach(link => {
    link.addEventListener('click', event => {
      if (event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      const lift = machines[1];
      event.preventDefault();
      if (link.dataset.localPick) lift.model.value = link.dataset.localPick;
      lift.count.value = link.dataset.shifts;
      selectMode(choice.value === 'both' ? 'both' : 'lift');
      lift.model.focus({preventScroll: true});
    });
  });
  document.querySelectorAll('[data-order-crane]').forEach(link => {
    link.addEventListener('click', () => {
      const match = /^Автокран (\d+) т, смен: (\d+)$/.exec(link.dataset.orderCrane);
      if (!match) return;
      machines[0].model.value = match[1];
      machines[0].count.value = match[2];
      selectMode(choice.value === 'both' ? 'both' : 'crane');
    });
  });
  document.querySelectorAll('[data-local-mode]').forEach(link => {
    link.addEventListener('click', () => {
      const mode = link.dataset.localMode;
      if (link.dataset.class) {
        if (drive && mode !== 'lift') drive.selectedIndex = 0;
        const defaults = link.dataset.class.split(',');
        for (const machine of machines) {
          if (mode !== 'both' && mode !== machine.key) continue;
          machine.model.value = defaults.shift();
          machine.count.value = '1';
        }
      }
      selectMode(mode);
    });
  });
  document.querySelectorAll('[data-local-plan]').forEach(link => {
    link.parentElement.hidden = false;
    link.addEventListener('click', () => {
      const plan = link.dataset.localPlan.split(',');
      if (drive) drive.selectedIndex = 0;
      machines.forEach(({model,count}, i) => {
        model.value = plan[2*i];
        count.value = plan[2*i+1];
      });
      selectMode('both');
    });
  });
  update();
  document.querySelector('.local-actions').classList.add('is-ready');
})();
