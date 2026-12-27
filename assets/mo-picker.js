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
  let applied = '';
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
    if (row) selectPlace(row, name);
    else selectPlace(places.find(item => item.classList.contains('is-selected')), choice);
    byId(row ? 'mo-choice' : 'okruga').scrollIntoView({block:'start'});
  }
  type.addEventListener('change', showClass);
  showClass();

  function selectPlace(row, town) {
    choice = town || '';
    const permit = row && row.querySelector('.mo-permit');
    selected.textContent = row ? town + ' · ' + row.dataset.district : defaults[1];
    instructions.textContent = !row ? defaults[2] : permit ?
      'Закрытая территория. До заказа уточните у принимающей стороны порядок допуска машины и экипажа. Подачу подтвердит диспетчер.' :
      'Название места перейдёт в заявку. Укажите улицу, номер дома и точку въезда на объект.';
    const suffix = orderSuffix();
    lift.href = liftPath + suffix;
    for (const [link, path] of links) link.href = path + suffix;
    for (const item of places) item.classList.toggle('is-selected', item === row);
  }
  function choose(row, name) {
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
    selectPlace(null);
  }
  root.querySelector('.mo-search').hidden = false;
  input.addEventListener('input', filter);
  byId('mo-reset').addEventListener('click', () => {
    if (applied && area && area.value === applied) {
      area.value = '';
      area.dispatchEvent(new Event('change', {bubbles: true}));
      area.dispatchEvent(new Event('input', {bubbles: true}));
    }
    applied = '';
    input.value = '';
    filter();
    input.focus();
  });
  crane.addEventListener('click', () => {
    if (choice && area) {
      area.value = choice;
      applied = choice;
      area.dispatchEvent(new Event('change', { bubbles: true }));
      area.dispatchEvent(new Event('input', { bubbles: true }));
    }
    if (type && !type.value) {
      type.value = '/avtokrany/25-tonn/';
      type.dispatchEvent(new Event('change', { bubbles: true }));
    }
  });
  filter();
  window.addEventListener('hashchange', linkedClass);
  linkedClass();
})();
