// В URL передаются только названия из справочника. Адрес объекта остаётся в форме.
(() => {
  const root = document.querySelector('[data-mo-picker]');
  if (!root) return;
  const byId = id => document.getElementById(id);
  const groups = [...root.querySelectorAll('.mo-group')];
  const places = [...root.querySelectorAll('[data-mo-item]')];
  const input = byId('mo-query');
  const status = byId('mo-status');
  const selected = byId('mo-selected');
  const instructions = byId('mo-instructions');
  const area = byId('f-order-area');
  const crane = byId('mo-crane');
  const lift = byId('mo-lift');
  const defaults = [status, selected, instructions].map(el => el.textContent);
  const links = [...root.querySelectorAll('[data-mo-height]')].map(el => [el, el.getAttribute('href')]);
  const norm = value => value.toLowerCase().replace(/ё/g, 'е').replace(/[^а-яa-z0-9]+/g, ' ').trim();
  let choice = '';
  const towns = new Map();
  function applyPlace(town) {
    if (area.value === town) return;
    area.value = town;
    area.dispatchEvent(new Event('change', {bubbles:true}));
    area.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function fromForm() {
    const item = towns.get(norm(area.value));
    selectPlace(item?.row, item?.name);
  }
  const type = byId('kk-type');
  function showClass() {
    const opt = type.selectedOptions[0];
    const rate = Number(opt?.dataset.rate);
    if (!type.value) {
      byId('mo-class').textContent = defaultClass;
      return;
    }
    byId('mo-class').textContent = opt.textContent.replace('Автокран ', '') +
      (rate ? ' от ' + rate.toLocaleString('ru-RU') + ' ₽ за смену' : ' по запросу');
  }
  const defaultClass = byId('mo-class').textContent;
  let liftTerm = '';
  function orderSuffix() {
    const params = choice ? 'place=' + encodeURIComponent(choice) : '';
    const query = [params, liftTerm].filter(Boolean).join('&');
    return query ? '#order?' + query : '';
  }
  let liftPath = '/avtovyshki/';
  const liftLabel = byId('mo-height');
  const defaultHeight = liftLabel.textContent;
  function linkedClass() {
    const match = location.hash.match(/^#(?:mo-(\d{2,3})(t|m)|okruga)(?:\?(.*))?$/);
    if (!match || (!match[2] && !match[3])) return;
    const active = links.find(([link]) => match[2] === 'm' && link.dataset.moHeight === match[1]);
    if (!active && match[2] === 'm') return;
    if (match[2] === 't') {
      const path = '/avtokrany/' + match[1] + '-tonn/';
      if (![...type.options].some(opt => opt.value === path)) return;
      type.value = path;
      type.dispatchEvent(new Event('change', {bubbles: true}));
    }
    liftPath = active ? active[1] : '/avtovyshki/';
    liftLabel.textContent = active ? match[1] + ' м ' + active[0].dataset.price +
      (active[0].dataset.price === 'по запросу' ? '' : ' за смену') : defaultHeight;
    byId('mo-lift-action').textContent = active ? 'Указать адрес и дату →' : 'Выбрать высоту →';
    for (const [link] of links) link.closest('tr').classList.toggle('is-selected', link === active?.[0]);
    const params = new URLSearchParams(match[3]);
    const name = params.get('place');
    liftTerm = '';
    if (active || !match[2]) {
      if (/^[0-7]$/.test(params.get('hours'))) liftTerm = 'hours=' + params.get('hours');
      else if (/^[1-9]\d{0,3}$/.test(params.get('shifts'))) liftTerm = 'shifts=' + params.get('shifts');
    }
    const row = name && places.find(item => item.dataset.town === name ||
      [...item.querySelectorAll('button')].some(button => button.textContent === name));
    if (row) {
      applyPlace(name);
      selectPlace(row, name);
    }
    else selectPlace(places.find(item => item.classList.contains('is-selected')), choice);
    byId(row ? 'mo-choice' : 'okruga').scrollIntoView({block:'start'});
  }
  function setupPair() {
    const enable = byId('mo-pair-on');
    const panel = byId('mo-pair-fields');
    const mode = byId('mo-mode');
    const tonnes = byId('mo-tonnes');
    const days = byId('mo-days');
    const metres = byId('mo-metres');
    const period = byId('mo-period');
    const hourly = byId('mo-hourly');
    const hours = byId('mo-hours');
    const shifts = byId('kk-shifts');
    const plan = byId('f-rental-plan');
    const text = byId('mo-pair-text');
    const total = byId('mo-sum');
    const trigger = byId('mo-both');
    const form = byId('orderForm');
    const money = n => n.toLocaleString('ru-RU') + ' ₽';
    const fire = (node, name) => node.dispatchEvent(new Event(name, {bubbles:true}));
    for (const option of type.options) tonnes.append(option.cloneNode(true));
    for (const opt of tonnes.options) opt.textContent = opt.textContent.replace('Автокран ', '');
    tonnes.options[0].textContent = 'Подобрать';
    const sync = () => {
      tonnes.value = type.value;
      days.value = shifts.value;
      update();
    };
    function update() {
      const on = enable.checked;
      panel.hidden = panel.disabled = !on;
      // Общая аналитика различает заявку на обе машины и выбор одного крана.
      mode.id = on ? 'local-mode' : 'mo-mode';
      byId('mo-full').hidden = period.disabled = hourly.checked;
      byId('mo-short').hidden = !hourly.checked;
      const lines = [];
      if (on) {
        const c = tonnes.selectedOptions[0];
        const h = metres.selectedOptions[0];
        const manual = !byId('plan-sync').hidden && !!plan.value.trim();
        const valid = days.validity.valid && period.validity.valid;
        const craneAmount = Number(c.dataset.rate) * days.valueAsNumber;
        const liftAmount = hourly.checked ? 0 : Number(h.dataset.rate) * period.valueAsNumber;
        if (!valid) lines.push('Укажите целое число смен. Для крана от 1 до 60, для вышки от 1 до 9999.');
        else {
          if (manual) lines.push('Автокран по отдельным условиям. Проверьте текст заявки ниже.');
          else lines.push((tonnes.value ? 'Автокран ' + c.textContent : 'Автокран, нужен подбор') + ', смен: ' + days.value +
            (craneAmount ? ' — от ' + money(craneAmount) : ' — по запросу'));
          const term = hourly.checked ? (hours.value === '0' ? 'неполная смена' : 'часов: ' + hours.value) : 'смен: ' + period.value;
          lines.push('Автовышка ' + (metres.value ? metres.value + ' м' : 'по подбору') + ', ' + term +
            (liftAmount ? ' — от ' + money(liftAmount) : ' — по запросу'));
          if (hourly.checked) lines.push('Уточните минимальную оплату вышки.');
          lines.push(!manual && craneAmount && liftAmount
            ? 'Без подачи и доплат — от ' + money(craneAmount + liftAmount) + '.'
            : 'Общая сумма после уточнения обеих ставок.');
        }
      }
      total.textContent = lines.join('\n');
      if (on) {
        for (const [id, label] of [['mo-when','Когда нужна вышка'],['mo-access','Работа с люльки']]) {
          const value = byId(id).value.trim();
          if (value) lines.push(label + ': ' + value);
        }
        lines.push('Укажите подачу каждой машины отдельно и итог за весь заказ.');
      }
      const next = lines.join('\n');
      if (next !== text.value) {
        text.value = next;
        fire(text, 'input');
      }
    }
    function open(preset) {
      if (preset) {
        const [t, c, h, v] = preset.split(',');
        type.value = '/avtokrany/' + t + '-tonn/';
        shifts.value = c;
        fire(type,'change');
        fire(shifts,'input');
        metres.value = h;
        period.value = v;
        hourly.checked = false;
      } else {
        const active = links.find(([a]) => a.closest('tr').classList.contains('is-selected'));
        if (active) metres.value = active[0].dataset.moHeight;
        const params = new URLSearchParams(liftTerm);
        if (params.has('hours')) {
          hourly.checked = true;
          hours.value = params.get('hours');
        } else if (params.has('shifts')) {
          hourly.checked = false;
          period.value = params.get('shifts');
        }
      }
      enable.checked = true;
      sync();
      fire(enable,'input');
    }
    trigger.hidden = false;
    trigger.addEventListener('click', () => open());
    for (const link of document.querySelectorAll('[data-mo-plan]')) {
      link.parentElement.hidden = false;
      link.addEventListener('click', () => open(link.dataset.moPlan));
    }
    enable.closest('.mo-pair').hidden = false;
    enable.addEventListener('change', sync);
    tonnes.addEventListener('change', () => {
      type.value = tonnes.value;
      fire(type,'change');
    });
    days.addEventListener('input', () => {
      shifts.value = days.value;
      fire(shifts,'input');
    });
    panel.addEventListener('input', update);
    panel.addEventListener('change', update);
    plan.addEventListener('input', update);
    byId('autocrane-estimate').addEventListener('change', sync);
    byId('autocrane-estimate').addEventListener('input', sync);
    byId('kk-request').addEventListener('click', sync);
    form.addEventListener('submit', event => {
      if (!enable.checked) return;
      sync();
      if (!days.validity.valid || !period.validity.valid) {
        event.preventDefault();
        event.stopImmediatePropagation();
        (!days.validity.valid ? days : period).focus();
      }
    }, true);
    window.addEventListener('pageshow', sync);
    sync();
  }
  type.addEventListener('change', showClass);
  showClass();

  function selectPlace(row, town) {
    choice = town || '';
    const permit = row && row.querySelector('.mo-permit');
    selected.textContent = !row ? defaults[1] : town.includes(',') ? town : town + ' · ' + row.dataset.district;
    instructions.textContent = !row ? defaults[2] : permit ?
      'Закрытая территория. До заказа уточните у принимающей стороны порядок допуска машины и экипажа. Подачу подтвердит диспетчер.' :
      'Название места перейдёт в заявку. Укажите улицу, номер дома и точку въезда на объект.';
    const suffix = orderSuffix();
    lift.href = liftPath + suffix;
    for (const [link, path] of links) link.href = path + suffix;
    for (const item of places) item.classList.toggle('is-selected', item === row);
  }
  function choose(row, name) {
    applyPlace(name);
    selectPlace(row, name);
    byId('mo-choice').focus({preventScroll: true});
    byId('mo-choice').scrollIntoView({block: 'start'});
  }
  places.forEach(row => {
    row.querySelector('[data-mo-pick]').addEventListener('click', e => {
      e.preventDefault();
      choose(row, row.dataset.town);
    });
    const local = row.querySelector('.mo-town__alias');
    if (local) {
      const names = local.textContent.split(' · ');
      local.replaceChildren();
      for (const town of names) {
        const button = document.createElement('button');
        button.type = 'button';
        button.textContent = town;
        button.addEventListener('click', () => choose(row, town));
        local.append(button);
      }
    }
    for (const name of [row.dataset.town, ...Array.from(row.querySelectorAll('button'), b => b.textContent)]) {
      towns.set(norm(name), {row, name});
    }
    row.dataset.search = norm([row.dataset.town, row.dataset.district, ...row.querySelectorAll('button')].map(x => x.textContent || x).join(' '));
  });
  function filter() {
    const key = norm(input.value);
    let count = 0;
    for (const row of places) {
      row.hidden = !row.dataset.search.includes(key);
      if (!row.hidden) count++;
    }
    for (const group of groups) {
      group.hidden = !group.querySelector('li:not([hidden])');
      group.open = !!key && !group.hidden;
    }
    status.textContent = !key ? defaults[0] : count ? 'Округов найдено — ' + count + '. Выберите место подачи.' :
      'Совпадений нет. Выберите округ или укажите свой населённый пункт в форме заявки.';
  }
  area.addEventListener('input', fromForm);
  area.addEventListener('change', fromForm);
  window.addEventListener('pageshow', fromForm);
  root.querySelector('.mo-search').hidden = false;
  input.addEventListener('input', filter);
  byId('mo-reset').addEventListener('click', () => {
    if (choice) applyPlace('');
    input.value = '';
    filter();
    input.focus();
  });
  crane.addEventListener('click', () => {
    if (type && !type.value) {
      type.value = '/avtokrany/25-tonn/';
      type.dispatchEvent(new Event('change', { bubbles: true }));
    }
  });
  setupPair();
  filter();
  fromForm();
  window.addEventListener('hashchange', linkedClass);
  linkedClass();
})();
