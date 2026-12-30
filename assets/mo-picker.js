// В ссылки попадают только место из справочника, срок и готовые варианты техники.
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
  // Поиск допускает части слов. В ссылки включаем только однозначное название из списка.
  // Как и в mo-crane-route.js, отличаем Жилино-1 от адреса «Жилино, 1».
  function townKey(text) {
    const name = text.trim().toLowerCase().replace(/ё/g, 'е').replace(/[‐‑–—]/g, '-');
    return /\d/.test(name) ? name : name.replace(/[.,\s-]+/g, ' ').trim();
  }
  let choice = '';
  const towns = new Map();
  function applyPlace(town) {
    if (area.value === town) return;
    area.value = town;
    area.dispatchEvent(new Event('change', {bubbles:true}));
    area.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function fromForm() {
    const item = towns.get(townKey(area.value));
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
      (opt.dataset.shiftHours ? ' — ' + money(rate) + ' за 8 часов, дорожный кран' :
        rate ? ' от ' + money(rate) + ' за смену' : ' по запросу');
  }
  const defaultClass = byId('mo-class').textContent;
  const metres = byId('mo-metres');
  const period = byId('mo-period');
  const hourly = byId('mo-hourly');
  const hours = byId('mo-hours');
  const requirements = new Map([
    ['review=height', 'повторно указать высоту точки или пола люльки'],
    ['compact=1', 'компактная машина'],
    ['access=offroad', 'вездеход'],
    ['access=compare', 'сравнить работу с твёрдого покрытия и заезд вездехода'],
    ['boom=1', 'телескопическая стрела'],
    ['boom=2', 'коленчатая стрела'],
    ['boom=3', 'комбинированная стрела'],
    ['two=1', 'две вышки одновременно, срок на каждую']
  ]);
  let extras = [];
  let liftTerm = '';
  const rates = [...root.querySelectorAll('[data-mo-days]')].map(a => ({
    a, path: a.getAttribute('href').split('#')[0], label: a.textContent
  }));
  function orderSuffix(spec, term = liftTerm, need = '') {
    const params = choice ? 'place=' + encodeURIComponent(choice) : '';
    const query = [params, term, ...extras, spec && 'spec=' + spec, need && 'need=' + need].filter(Boolean).join('&');
    return query ? '#order?' + query : '';
  }
  const liftLabel = byId('mo-height');
  const example = liftLabel.textContent;
  const money = n => n.toLocaleString('ru-RU') + ' ₽';
  const fullTerm = () => /^[1-9]\d{0,3}$/.test(period.value);
  const plurals = new Intl.PluralRules('ru');
  const shiftNames = {one: 'смена', few: 'смены', many: 'смен'};
  let liftStarted = false;
  function liftAmount() {
    if (hourly.checked || extras.length || !fullTerm()) return 0;
    return Number(metres.selectedOptions[0]?.dataset.rate || 0) * period.valueAsNumber;
  }
  function showLift() {
    const active = links.find(([a]) => a.dataset.moHeight === metres.value);
    const {spec, need} = metres.selectedOptions[0]?.dataset || {};
    const label = metres.value ? metres.selectedOptions[0].textContent : 'Подобрать высоту';
    // Пример виден только до подбора. Сброс высоты не означает выбор 18 м.
    if (choice || metres.value || liftTerm || extras.length) liftStarted = true;
    const amount = liftAmount();
    const n = period.valueAsNumber;
    const term = hourly.checked ? (hours.value === '0' ? 'неполная смена' : hours.value + ' ч') :
      fullTerm() ? n + ' ' + shiftNames[plurals.select(n)] : 'уточните число смен';
    const price = amount ? (metres.value === '28' ? 'по 8 часов — ' : 'от ') + money(amount) + ' без подачи и доплат' : 'цена по запросу';
    liftLabel.textContent = liftStarted
      ? [label, term, ...extras.map(key => requirements.get(key)), price].join(', ')
      : example;
    byId('mo-lift-action').textContent = metres.value ? 'Указать адрес и дату →' : 'Выбрать высоту →';
    const selection = need?.endsWith('-50') ? '/avtovyshki/50-metrov/' : '/avtovyshki/';
    const routeLink = byId('mo-route-lift');
    if (routeLink) {
      const suffix = orderSuffix(spec, liftTerm, need).replace('#order?', '#');
      const size = active ? 'height=' + active[0].dataset.moHeight : '';
      routeLink.href = '/avtovyshki/moskovskaya-oblast/' + suffix + (size ? (suffix ? '&' : '#') + size : '');
    }
    lift.href = (active ? active[1] : selection) + orderSuffix(spec, liftTerm, need);
    for (const [slug, rowId] of [['ruza', 'mo-46566000'], ['taldom', 'mo-46778000'], ['egoryevsk', 'mo-46522000']]) {
      const local = byId('mo-' + slug);
      if (!local) continue;
      const show = towns.get(townKey(choice))?.row.id === rowId;
      byId('mo-' + slug + '-row').hidden = !show;
      const size = active ? '&height=' + active[0].dataset.moHeight : '';
      const page = '/geo/' + slug + '/';
      local.href = page + (show ? orderSuffix(spec, liftTerm, need) + size : '');
      const rowLink = byId(rowId)?.querySelector('a[href^="' + page + '"]');
      if (rowLink) rowLink.setAttribute('href', local.getAttribute('href'));
    }
    // Для проверки ворот сохраняем город и срок. Класс из соседней строки прайса сюда не переносим.
    const gate = byId('mo-gate');
    if (gate) {
      const gateQuery = orderSuffix(spec?.endsWith('-22') ? spec : '', liftTerm,
        need?.endsWith('-22') ? need : '').replace(/^#order/, '');
      gate.href = '/avtovyshki/22-metra/#proezd-22' + gateQuery;
    }
    // У ссылки в таблице собственная фиксированная высота.
    const suffix = orderSuffix();
    for (const [link, path] of links) {
      link.href = path + suffix;
      link.closest('tr').classList.toggle('is-selected', link === active?.[0]);
    }
    for (const {a, path, label} of rates) {
      const days = a.dataset.moDays;
      a.href = path + orderSuffix(null, 'shifts=' + days);
      const amount = extras.length ? 'Уточнить' : label;
      if (amount !== a.textContent) a.textContent = amount;
      const city = choice ? choice + ', ' : '';
      const term = days === '1' ? '1 смена' : '2 смены';
      a.setAttribute('aria-label', city + 'автовышка ' + a.dataset.moSize + ' м, ' + term + ', ' + amount);
    }
  }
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
    const params = new URLSearchParams(match[3]);
    const name = params.get('place');
    if (active || !match[2]) {
      liftStarted = true;
      extras = [...requirements.keys()].filter(key => {
        const [field, value] = key.split('=');
        return params.get(field) === value;
      });
      metres.querySelector('option[data-spec],option[data-need]')?.remove();
      metres.value = active ? match[1] : '';
      const spec = /^(exact|min)-(15|16|20|22|24|25|30|60|70)$/.exec(params.get('spec'));
      const need = /^(point|floor)-(20|22|24|25|28|30|50)$/.exec(params.get('need'));
      if (!active && spec) {
        const label = (spec[1] === 'exact' ? 'Именно ' : 'От ') + spec[2] + ' м по ТЗ';
        const option = new Option(label, spec[0]);
        option.dataset.spec = spec[0];
        metres.add(option);
        metres.value = spec[0];
      } else if (!active && need && params.getAll('need').length === 1 && !params.has('spec') && !params.has('height')) {
        const label = (need[1] === 'point' ? 'Точка работы на ' : 'Пол люльки на ') + need[2] + ' м';
        const option = new Option(label, need[0]);
        option.dataset.need = need[0];
        metres.add(option);
        metres.value = need[0];
      }
      hourly.checked = /^[0-7]$/.test(params.get('hours'));
      hours.value = hourly.checked ? params.get('hours') : '0';
      const full = /^[1-9]\d{0,3}$/.test(params.get('shifts'));
      period.value = full ? params.get('shifts') : '1';
      liftTerm = hourly.checked ? 'hours=' + hours.value : full ? 'shifts=' + period.value : '';
      updatePair();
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
    const shifts = byId('kk-shifts');
    const plan = byId('f-rental-plan');
    const text = byId('mo-pair-text');
    const total = byId('mo-sum');
    const trigger = byId('mo-both');
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.className = 'btn';
    clear.textContent = 'Снять особые требования к вышке';
    const hasPreset = () => metres.selectedOptions[0]?.matches('[data-spec],[data-need]');
    clear.addEventListener('click', () => {
      extras = [];
      if (hasPreset()) metres.value = '';
      fire(metres, 'change');
    });
    total.after(clear);
    const form = byId('orderForm');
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
      clear.hidden = !extras.length && !hasPreset();
      panel.querySelector('legend').textContent = extras.includes('two=1')
        ? 'Кран и две вышки на один адрес' : 'Две машины на один адрес';
      panel.hidden = panel.disabled = !on;
      // Общая аналитика различает заявку на обе машины и выбор одного крана.
      mode.id = on ? 'local-mode' : 'mo-mode';
      byId('mo-full').hidden = period.disabled = hourly.checked;
      byId('mo-short').hidden = !hourly.checked;
      const lines = [];
      if (on) {
        liftStarted = true;
        liftTerm = hourly.checked ? 'hours=' + hours.value :
          fullTerm() ? 'shifts=' + period.value : '';
        showLift();
        const c = tonnes.selectedOptions[0];
        const h = metres.selectedOptions[0] || metres.options[0];
        const manual = !byId('plan-sync').hidden && !!plan.value.trim();
        const valid = days.validity.valid && (hourly.checked || fullTerm());
        const craneAmount = Number(c.dataset.rate) * days.valueAsNumber;
        const amount = liftAmount();
        if (!valid) lines.push('Укажите целое число смен. Для крана от 1 до 60, для вышки от 1 до 9999.');
        else {
          if (manual) lines.push('Автокран по отдельным условиям. Проверьте текст заявки ниже.');
          else lines.push((tonnes.value ? 'Автокран ' + c.textContent : 'Автокран, нужен подбор') + ', смен: ' + days.value +
            (craneAmount ? (c.dataset.shiftHours ? ' по 8 часов — ' : ' — от ') + money(craneAmount) : ' — по запросу'));
          const term = hourly.checked ? (hours.value === '0' ? 'неполная смена' : 'часов: ' + hours.value) : 'смен: ' + period.value;
          lines.push('Автовышка ' + (metres.value ? h.textContent : 'по подбору') + ', ' + term +
            (amount ? (metres.value === '28' ? ' по 8 часов — ' : ' — от ') + money(amount) : ' — по запросу'));
          if (extras.length) lines.push('Требования к вышке — ' + extras.map(key => requirements.get(key)).join(', ') + '.');
          if (hourly.checked) lines.push('Уточните минимальную оплату вышки.');
          lines.push(!manual && craneAmount && amount
            ? 'Без подачи и доплат — ' + (c.dataset.shiftHours && metres.value === '28' ? '' : 'от ') + money(craneAmount + amount) + '.'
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
      }
      enable.checked = true;
      sync();
      fire(enable,'input');
    }
    trigger.hidden = false;
    trigger.addEventListener('click', () => open());
    // Только явный выбор одного крана снимает вышку. В пределах одного объекта
    // к совместной заявке можно вернуться, сохранив её график и параметры.
    crane.addEventListener('click', event => {
      if (!enable.checked || event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      enable.checked = false;
      fire(enable, 'change');
      fire(enable, 'input');
    });
    const liftFields = [byId('mo-when'), byId('mo-access')];
    const townDrafts = new Map();
    let confirmedArea = area.value.trim();
    function onTown() {
      const next = area.value.trim();
      if (next === confirmedArea) return;
      if (confirmedArea) {
        townDrafts.set(confirmedArea, liftFields.map(field => field.value));
        const draft = townDrafts.get(next);
        liftFields.forEach((field, i) => { field.value = draft ? draft[i] : ''; });
      } else if (townDrafts.has(next) && !liftFields.some(field => field.value)) {
        liftFields.forEach((field, i) => { field.value = townDrafts.get(next)[i]; });
      }
      confirmedArea = next;
      update();
    }
    area.addEventListener('change', onTown);
    // Ссылки с готовым местом подачи вызывают input без снятия фокуса с поля.
    area.addEventListener('input', () => {
      if (document.activeElement !== area) onTown();
    });
    form.addEventListener('reset', () => townDrafts.clear());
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
      // При Enter поле ещё в фокусе. Сначала синхронизируем адрес и стоимость подачи.
      if (area.value.trim() !== confirmedArea) fire(area, 'change');
      if (!enable.checked) return;
      sync();
      if (!days.validity.valid || (!hourly.checked && !fullTerm())) {
        event.preventDefault();
        event.stopImmediatePropagation();
        (!days.validity.valid ? days : period).focus();
      }
    }, true);
    window.addEventListener('pageshow', sync);
    sync();
    return update;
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
    showLift();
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
      const key = townKey(name);
      towns.set(key, towns.has(key) ? null : {row, name});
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
  const updatePair = setupPair();
  filter();
  fromForm();
  window.addEventListener('hashchange', linkedClass);
  linkedClass();
})();
