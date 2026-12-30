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
  const summary = el('local-summary');
  const selection = el('local-selection');
  const subtotal = el('local-subtotal');
  const phone = el('f-phone');
  el('local-contact')?.addEventListener('click', event => {
    if (!phone || event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    phone.focus({preventScroll:true});
    phone.scrollIntoView({block:'center', behavior:'instant'});
  });
  const routeJob = el('route-job');
  const routeDays = el('route-days');
  const chassis = key => el('drive-' + key)?.value;
  const special = key => !!chassis(key) || (key === 'crane' && !!routeJob?.value);
  const money = value => value.toLocaleString('ru-RU') + '\u00a0₽';

  const area = el('f-order-area');
  // moscow-districts.js наполняет список из справочника районов до запуска расчёта.
  const moscow = el('msk-suggestions');
  const places = moscow || el('local-towns');
  const normalize = t => t.trim().toLowerCase().replace(/ё/g, 'е').replace(/ +/g, ' ');
  const towns = new Map([...(places?.options || [])].map(o => [normalize(o.value), o.value]));
  if (moscow) towns.set('москва', 'Москва');
  const selectedPlace = () => towns.get(normalize(area.value)) || (moscow && !area.value.trim() ? 'Москва' : '');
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
      /^\/avtokrany\/\d+-tonn\/(?:#[a-z][a-z0-9-]*)?$/.test(a.getAttribute('href')) ||
      a.pathname === '/avtovyshki/moskovskaya-oblast/' || a.pathname === '/avtovyshki/s-lyulkoy/' ||
      a.pathname === '/avtovyshki/vezdehod/' ||
      a.getAttribute('href') === '/avtovyshki/#kolenchataya' ||
      a.getAttribute('href') === '/avtovyshki/28-metrov/#smena-28' ||
      a.pathname === '/avtovyshki/22-metra/' && (a.hash.startsWith('#proezd-22') || a.hash.startsWith('#place=')) ||
      /^\/avtovyshki\/(?:\d+-metrov\/)?(?:#(?:order\?)?place=.*)?$/.test(a.getAttribute('href')) ||
      /^\/uslugi\/avtovyshka-[a-z-]+\/(?:#order\?place=.*)?$/.test(a.getAttribute('href'))))
    .map(a => ({a, path:a.pathname, crane:a.pathname.startsWith('/avtokrany/'), anchor:a.hash,
      order:a.hash.startsWith('#order?'), sale:a.dataset.shifts || ''}));
  // Ссылки в тексте и FAQ. У сквозного меню остаются исходные адреса.
  const services = Array.from(document.querySelectorAll(
    '.prose a[href^="/uslugi/podem-na-kryshu/"], .prose a[href^="/uslugi/razgruzka-fur/"]'))
    .filter(a => !a.closest('.related, nav') && !a.search && !a.hash.includes('?'))
    .map(a => ({a, path:a.pathname, anchor:a.hash, roof:a.pathname === '/uslugi/podem-na-kryshu/'}));
  const liftHeight = el('f-local-height');
  const liftBoom = el('local-lift-boom');
  const distance = el('f-local-distance');
  const load = el('f-local-load');
  function exceeds(field, limit) {
    const raw = field?.value.trim();
    if (!raw || !limit) return false;
    const metres = /^(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(raw);
    const value = metres && Number(metres[1].replace(',', '.'));
    return !value || value > limit;
  }
  // Сверяем с примерами в platform-quote.js. Это не подтверждение рабочей зоны.
  const examples = {
    21: ['Multitel MX 210', 9.8, 200],
    28: ['PALFINGER P 280 CK', 18.8, 300],
    32: ['Multitel MJ 320', 24.7, 280]
  };
  function liftReview(size) {
    if (exceeds(liftHeight, size)) {
      return {reason:'по высоте', warning:'Проверьте высоту для выбранной вышки. Нужен подбор по диаграмме.'};
    }
    if (!examples[size]) return null;
    const [name, reach, capacity] = examples[size];
    const raw = load?.value.trim();
    const weight = raw && /^(\d+(?:[.,]\d+)?)\s*(?:кг)?$/i.exec(raw);
    const kg = weight ? Number(weight[1].replace(',', '.')) : 0;
    if (raw && !kg) {
      return {reason:'по нагрузке', warning:'Уточните общий вес людей и инструмента в килограммах.'};
    }
    const far = exceeds(distance, size === 32 && kg === 280 ? 23 : reach);
    if (!far && kg <= capacity) return null;
    const reason = far && kg > capacity ? 'по вылету и нагрузке' : far ? 'по вылету' : 'по нагрузке';
    return {reason, warning:'Нужен подбор ' + reason + '. Сверим отступ и вес с рабочей диаграммой. Пример для проверки — ' + name + '.'};
  }
  function blockedRoute(machine) {
    const limit = Number(machine.model.value);
    return special(machine.key) || (machine.key === 'lift' ? !!liftReview(limit) : needsReview(limit));
  }
  let lastState;
  function routes() {
    if (!area || !places) return;
    const town = selectedPlace();
    const signature = [town, choice.value, drive?.value, overnight.value, liftBoom?.value, area.value.trim() !== '',
      ...machines.flatMap(m => [m.model.value, m.count.value, blockedRoute(m)])].join('|');
    if (lastState === signature) return;
    lastState = signature;
    const selected = key => choice.value === key || choice.value === 'both';
    const term = v => /^(?:[1-9]|[1-5]\d|60)$/.test(v);
    const shortCrane = clock && selected('crane') && machines[0].count.value === 'short';
    const addressHint = shortCrane ? 'Часы для крана останутся в этой заявке. В карточке ставка указана за смену.' :
      town ? 'В карточку перейдут место из списка и срок. Адрес и параметры груза останутся здесь.' :
      'Место вне списка останется только в этой заявке. Укажите его заново при переходе в карточку.';
    el('local-transfer').textContent = area.value.trim() ? addressHint : '';
    function target(path, crane, order, sale, anchor = '') {
      const params = new URLSearchParams();
      if (town) params.set('place', town);
      const m = machines[crane ? 0 : 1];
      const active = selected(m.key) && !blockedRoute(m);
      // В услуге можно оставить срок и запросить подбор без неподходящего класса.
      const gate = path === '/avtovyshki/22-metra/';
      const articulated = path === '/avtovyshki/' && anchor === '#kolenchataya';
      const service = selected(m.key) && (path === '/avtovyshki/vezdehod/' ||
        ((gate || articulated || path.startsWith('/uslugi/avtovyshka-')) && !special(m.key)));
      const shifts = sale || (active || service ? m.count.value : '');
      if (term(shifts)) {
        params.set('shifts', shifts);
        if (crane && +shifts > 1 && overnight.selectedIndex > 0)
          params.set('night', overnight.selectedIndex === 1 ? 'stay' : 'return');
      } else if (!crane && shifts === 'short') params.set('hours', '0');
      if (anchor === '#smeta-vezdehod' && path === '/avtovyshki/vezdehod/') {
        params.set('access', 'compare');
        return path + anchor + '?' + params;
      }
      if (gate || articulated) {
        if (service && liftBoom?.selectedIndex > 0) params.set('boom', liftBoom.selectedIndex);
        // В карточке 22 м класс задан самой страницей. В каталог переносим и высоты без ставки.
        if (articulated && active && m.model.value) {
          if (m.model.selectedOptions[0].hasAttribute('data-inquiry')) params.set('spec', 'exact-' + m.model.value);
          else params.set('height', m.model.value);
        }
        return path + (gate ? '#proezd-22' : anchor) + (params.size ? '?' + params.toString() : '');
      }
      // Сохраняем исходный раздел карточки даже после смены города или очистки полей.
      if (crane || anchor === '#smena-28') return path + (params.size ? (anchor || '#rent') + '?' + params : anchor);
      if (active && m.model.value && !m.model.selectedOptions[0].hasAttribute('data-inquiry') && !path.includes('-metrov/') && (!sale || sale === 'short'))
        params.set('height', m.model.value);
      if (active && path === '/uslugi/avtovyshka-dlya-montazha-kondicionerov/' &&
          m.model.selectedOptions[0]?.hasAttribute('data-inquiry')) params.set('spec', 'exact-' + m.model.value);
      if (!params.size) return path;
      return path + (order ? '#order?' : '#') + params.toString();
    }
    for (const {a, path, anchor, roof} of services) {
      const params = new URLSearchParams();
      if (town) params.set('place', town);
      const craneTerm = machines[0].count.value;
      const liftTerm = machines[1].count.value;
      // Запрашиваем срок без переноса ставки, модели, адреса и суммы подачи.
      if (selected('crane') && (term(craneTerm) || craneTerm === 'short')) params.set('shifts', craneTerm);
      if (roof && selected('lift') && (liftTerm === 'short' || (term(liftTerm) && +liftTerm <= 10)))
        params.set('liftShifts', liftTerm);
      a.href = path + anchor + (params.size ? (anchor ? '?' : '#') + params : '');
    }
    for (const {a,path,crane,order,sale,anchor} of links) {
      // У вариантов из примера меняется только город. Время и число машин заданы самой ссылкой.
      if (a.hasAttribute('data-lift-plan') && order && !crane) {
        const plan = new URLSearchParams(anchor.slice('#order?'.length));
        if (town) plan.set('place', town);
        else plan.delete('place');
        a.setAttribute('href', path + '#order?' + plan);
        continue;
      }
      a.setAttribute('href', target(path,crane,order,sale,anchor));
      if (sale && a.dataset.localPick) {
        const length = sale === '1' ? 'одна смена' : 'две смены';
        a.setAttribute('aria-label', (town ? town + ', ' : '') + 'автовышка ' +
          a.dataset.localPick + ' м, ' + length + ', ' + a.textContent);
      }
    }
    for (const machine of machines) {
      const {key,model,count,label,unit} = machine;
      const card = el('local-' + key + '-card');
      const crane = key === 'crane';
      const n = model.value;
      const exact = term(count.value) || (!crane && count.value === 'short');
      card.hidden = blockedRoute(machine) || !(selected(key) && n && !isPair(n) && !model.selectedOptions[0].hasAttribute('data-inquiry') && exact) || !!(crane && drive?.value);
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

  const calcLink = el('kk-details');
  const calc = el('autocrane-estimate');
  function calcRoute() {
    const selected = el('kk-type')?.value;
    if (!calcLink || !/^\/avtokrany\/\d+-tonn\/$/.test(selected)) return;
    const params = new URLSearchParams();
    const place = selectedPlace();
    if (place) params.set('place', place);
    const days = el('kk-shifts').value;
    if (/^(?:[1-9]|[1-5]\d|60)$/.test(days)) {
      params.set('shifts', days);
      const night = el('kk-overnight')?.value;
      if (+days > 1 && ['stay','return'].includes(night)) params.set('night', night);
    }
    calcLink.href = selected + (params.size ? '#rent?' + params : '');
  }
  for (const source of [area, calc].filter(Boolean)) {
    source.addEventListener('input', calcRoute);
    source.addEventListener('change', calcRoute);
  }
  window.addEventListener('pageshow', calcRoute);
  calcRoute();
  const trip = el('local-trip');
  function tripFields() {
    if (!trip) return;
    const active = !!trip.value && !machines[0].group.hidden;
    el('local-second').hidden = !active;
    for (const field of el('local-second').querySelectorAll('[data-trip]')) {
      field.disabled = !active;
      if (active) field.dataset.liftDetail = field.dataset.trip;
      else field.removeAttribute('data-lift-detail');
    }
  }

  const mass = el('f-lift-mass');
  const loads = [...form.querySelectorAll('[data-crane-mass]')];
  const west = el('west-lift');
  const gross = el('f-gross');
  const pairs = {pair:[25,32], heavy:[50,60], container:[40,50], roof:[32,50], courtyard:[25,40]};
  const isPair = value => Object.prototype.hasOwnProperty.call(pairs, value);
  const pairClasses = value => pairs[value];

  function needsReview(limit) {
    if (!limit) return false;
    const read = field => {
      const raw = field?.value.trim();
      if (!raw) return null;
      const m = /^(\d+(?:[.,]\d+)?)\s*(?:т|тонн[ыа]?)?$/i.exec(raw);
      return m ? Number(m[1].replace(',', '.')) : NaN;
    };
    const rigged = read(mass), grossTonnes = read(gross);
    const additional = loads.filter(field => !field.disabled).map(read);
    return [rigged,grossTonnes,...additional].some(n => n !== null && (!n || n > limit)) ||
      (grossTonnes !== null && rigged !== null && grossTonnes > rigged);
  }

  if (calc && mass) {
    const message = document.createElement('p');
    message.setAttribute('role','status');
    message.textContent = 'Сверьте массу груза с выбранным классом крана. Цена по запросу.';
    const line = el('kk-price').parentElement;
    line.after(message);
    const check = () => {
      const choicePath = /^\/avtokrany\/(\d+)-tonn\/$/.exec(el('kk-type').value);
      const blocked = !!choicePath && ['crane','both'].includes(choice.value) && needsReview(+choicePath[1]);
      message.hidden = !blocked;
      line.hidden = blocked;
      calc.toggleAttribute('data-review', blocked);
      const print = el('kk-print');
      if (print) print.disabled = blocked || !choicePath || !el('kk-shifts').checkValidity();
    };
    for (const input of [mass,calc,choice]) {
      input.addEventListener('input', check);
      input.addEventListener('change', check);
    }
    window.addEventListener('pageshow', check);
    check();
  }
  if (west) {
    const lift = machines[1].model;
    for (const event of ['input','change']) {
      lift.addEventListener(event, () => { if (lift.value) west.value = ''; });
      west.addEventListener(event, () => { if (west.value) lift.value = ''; });
    }
    document.querySelectorAll('[data-west]').forEach(link => {
      link.addEventListener('click', event => {
        if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        const crane = link.dataset.west === 'pair';
        if (crane) {
          machines[0].model.value = 'heavy';
          el('f-move-distance').closest('details').open = true;
        } else {
          lift.value = '';
          west.selectedIndex = link.dataset.west === 'basket' ? 1 : 2;
        }
        selectMode(choice.value === 'both' ? 'both' : crane ? 'crane' : 'lift');
        const focus = crane ? machines[0].model : west;
        requestAnimationFrame(() => {
          focus.focus({preventScroll:true});
          focus.scrollIntoView({block:'center',behavior:'instant'});
        });
      });
    });
  }

  function compareCranes(model, count) {
    const rate = tonnes => Number(model.querySelector('option[value="' + tonnes + '"]').dataset.price);
    const days = Number(count.value);
    const [a,b] = pairClasses(model.value);
    const heading = 'Нужен один кран. Сравнить ' + a + ' и ' + b + ' т';
    if (needsReview(a)) return heading + ', срок — ' + count.selectedOptions[0].textContent +
      '. Сверьте массу с оснасткой и класс крана. Нужен подбор, цена по запросу.';
    if (!(days > 0)) return heading + ', срок — ' + count.selectedOptions[0].textContent.toLowerCase() + '. Две сметы по запросу.';
    const line = tonnes => {
      const hours = model.querySelector('option[value="' + tonnes + '"]').dataset.shiftHours;
      const duration = days === 1 ? hours + ' часов' : days + ' × ' + hours + ' часов';
      return tonnes + ' т' + (hours ? ' за ' + duration + ' — ' : ' — от ') + money(days * rate(tonnes));
    };
    return heading + ', смен — ' + days + '.\n' + line(a) +
      '.\n' + line(b) + '.\nРазница без подачи и доплат — ' +
      money(days * (rate(b) - rate(a))) + '.';
  }

  const job = el('site-job');
  const docks = el('dock-first');
  const dockDays = machines[1].count;
  if (docks) {
    const setDays = () => {
      if (job.selectedIndex === 2 && dockDays.value === '1') dockDays.value = '2';
    };
    job.addEventListener('input', setDays);
    job.addEventListener('change', setDays);
  }

  function shiftLabel(count) {
    const n = Number(count.value);
    if (!n) return count.selectedOptions[0].textContent.toLowerCase();
    const last = n % 10;
    const label = n % 100 >= 11 && n % 100 <= 14 ? 'смен'
      : last === 1 ? 'смена' : last >= 2 && last <= 4 ? 'смены' : 'смен';
    return n + ' ' + label;
  }

  // Длительность доступа нужна диспетчеру. По ней нельзя вычислять оплату из сменной ставки.
  const clock = el('crane-clock');
  function craneWindow() {
    if (!clock) return '';
    const active = ['crane','both'].includes(choice.value) && machines[0].count.value === 'short';
    clock.hidden = !active;
    const start = el('clock-from'), stop = el('clock-until');
    start.disabled = stop.disabled = !active;
    const duration = el('clock-duration');
    duration.textContent = '';
    if (!active) return '';
    const a = start.value, b = stop.value;
    let info = '';
    if (a && b && a !== b) {
      const minutes = (1440 + (stop.valueAsNumber - start.valueAsNumber) / 60000) % 1440;
      info = 'Доступ с ' + a + ' до ' + b + (b < a ? ' следующего дня' : '') + ' МСК. На площадке ' +
        Math.floor(minutes / 60) + ' ч ' + minutes % 60 + ' мин.';
    } else if (a && b) {
      info = 'Время въезда и выезда совпадает. Уточнить длительность доступа.';
    } else if (a || b) {
      info = (a ? 'Въезд с ' + a : 'Освободить площадку к ' + b) + ' МСК.';
    }
    duration.textContent = info || 'Время можно уточнить позднее.';
    return (info ? info + ' ' : '') +
      'Для автокрана прошу сравнить короткий выезд и смену по одному адресу. Укажите минимум, подачу, ожидание и итог каждого варианта.';
  }

  function update() {
    if (docks && job.selectedIndex === 2 && dockDays.value === '1') job.selectedIndex = 0;
    if (drive) {
      drive.parentElement.hidden = machines[0].model.value !== '25';
      drive.parentElement.style.display = drive.parentElement.hidden ? 'none' : '';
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
    const route = routeJob?.value;
    if (routeJob) {
      el('route-other').hidden = !route;
      el('route-count').hidden = route !== 'two';
    }
    for (const {key,model} of machines) {
      if (!el('drive-' + key)) continue;
      for (const opt of model.options) {
        if (!opt.dataset.price) continue;
        if (!opt.dataset.standard) opt.dataset.standard = opt.textContent;
        const text = chassis(key) ? opt.dataset.standard.split(' · ')[0] + ' · по запросу' : opt.dataset.standard;
        if (opt.textContent !== text) opt.textContent = text;
      }
    }
    const comparison = el('rt-choice');
    if (comparison) {
      // При сравнении 21 и 28 м класс в основной заявке не выбран.
      const review = liftReview(21) || liftReview(28);
      comparison.dataset.warning = review ? review.warning : '';
    }
    routes();
    if (west && machines[1].model.value) west.value = '';
    const lines = [];
    let sum = 0;
    let complete = true;
    let fixed = true;
    const pair = choice.value !== 'lift' && choice.value !== '' && isPair(machines[0].model.value);
    for (const machine of machines) {
      const {key, label, group, model, count, unit} = machine;
      const active = choice.value === 'both' || choice.value === key;
      group.hidden = !active;
      group.disabled = !active;
      group.querySelectorAll('[data-local-detail]').forEach(field => {
        if (active && !field.disabled && (route || !field.closest('#route-other'))) field.dataset.liftDetail = field.dataset.localDetail;
        else field.removeAttribute('data-lift-detail');
      });
      if (!active) continue;
      if (key === 'crane' && route) {
        lines.push(route === 'two'
          ? 'Два крана одного класса, по одному на каждом адресе. Смен второго крана — ' + routeDays.selectedOptions[0].textContent.toLowerCase() + '.'
          : 'Один кран на два адреса. Переезд, время в пути и подачу уточнить отдельно.');
      }
      const conflict = key === 'lift' && liftReview(Number(model.value));
      const note = el('local-lift-check');
      if (key === 'lift' && note) {
        note.hidden = !conflict;
        note.textContent = conflict ? conflict.warning : '';
      }
      if (chassis(key)) {
        const name = key === 'crane' && pair ? 'Сравнить ' + pairClasses(model.value).join(' и ') + ' т'
          : label + (model.value ? ' ' + model.value + ' ' + unit : ', нужен подбор');
        const period = Number(count.value) > 0 ? 'смен — ' + count.value : count.selectedOptions[0].textContent.toLowerCase();
        lines.push(name + ', ' + period +
          '. ' + chassis(key) + '. Цена по запросу.');
        complete = false;
        continue;
      }
      if (key === 'crane' && pair) {
        if (route === 'two') {
          lines.push('Сравнить ' + pairClasses(model.value).join(' и ') + ' т для двух машин. Смен первой — ' +
            count.selectedOptions[0].textContent + '. Цена по запросу.');
          complete = false;
          continue;
        }
        lines.push(compareCranes(model, count));
        complete = false;
        continue;
      }
      // У полноприводной машины нет подтверждённой ставки за смену.
      if (key === 'crane' && needsReview(Number(model.value))) {
        lines.push('Автокран ' + model.value + ' т, срок — ' + count.selectedOptions[0].textContent +
          '. Сверьте массу с оснасткой и класс крана. Нужен подбор, цена по запросу.');
        complete = false;
        continue;
      }
      const price = conflict || (key === 'crane' && drive?.value) ? 0 : Number(model.selectedOptions[0]?.dataset.price);
      const title = label + (model.value ? ' ' + model.value + ' ' + unit : ', нужен подбор');
      const shifts = Number(count.value);
      if (price && shifts > 0) {
        const hours = model.selectedOptions[0].dataset.shiftHours;
        if (!hours) fixed = false;
        sum += price * shifts;
        lines.push(title + (hours ? ' за ' + hours + ' часов' : '') + ' — ' + money(price) + ' × ' + shifts + ' = ' + money(price * shifts));
        if (key === 'crane' && route === 'two') {
          const extra = Number(routeDays.value);
          if (extra > 0) {
            sum += price * extra;
            lines.push('Второй кран ' + model.value + ' т — ' + money(price) + ' × ' + extra + ' = ' + money(price * extra));
          } else {
            complete = false;
            lines.push('Второй кран — уточнить график и цену.');
          }
        }
      } else {
        complete = false;
        const term = shifts > 0 ? 'смен — ' + shifts : count.selectedOptions[0].textContent.toLowerCase();
        lines.push(title + (conflict ? ', нужен подбор ' + conflict.reason : '') + ', ' + term + '. ' + (count.value === 'short'
          ? 'Уточните минимальную оплату и выезд.' : 'Цена по запросу.'));
      }
    }
    const interval = craneWindow();
    if (interval) lines.push(interval);
    tripFields();
    const showStay = !machines[0].group.hidden &&
      (Number(machines[0].count.value) > 1 || machines[0].count.value === 'long');
    overnight.closest('[data-local-stay]').hidden = !showStay;
    if (showStay) overnight.dataset.liftDetail = 'Кран между сменами';
    else overnight.removeAttribute('data-lift-detail');
    if (complete && lines.length) lines.push('Без подачи и доплат — ' + (fixed ? '' : 'от ') + money(sum) + '.');
    else if (pair && choice.value === 'both') lines.push('Вышку учесть отдельно в каждом варианте.');
    else if (choice.value === 'both' && !compareTime?.checked) lines.push('Общая сумма после уточнения обеих ставок.');
    if (trip && !trip.disabled && trip.value && !machines[0].group.hidden) {
      lines.push('Переезд между адресами и соблюдение графика нужно согласовать отдельно.');
    }
    if (compareTime?.checked) {
      if (choice.value === 'both') lines.push('В обоих вариантах оставьте график автокрана без изменений.');
      lines.push('Прошу два отдельных расчёта для одной вышки по одному адресу — на указанные часы и на полную смену. В каждом укажите минимальную оплату, подачу, время на объекте и итог с доплатами.');
    }
    // Детальная разбивка и текст заявки остаются у контактов. Итог берём из того же расчёта.
    if (summary) {
      const labels = [];
      for (const {key, label, model, unit, count} of machines) {
        if (choice.value !== 'both' && choice.value !== key) continue;
        const size = isPair(model.value) ? pairClasses(model.value).join(' или ') : model.value;
        const name = key === 'crane' && route === 'two' ? 'Два крана' : label;
        const term = key === 'crane' && route === 'two'
          ? shiftLabel(count) + ' и ' + shiftLabel(routeDays) : shiftLabel(count);
        labels.push(name + (size ? ' ' + size + ' ' + unit : ', нужен подбор') + ' · ' + term);
      }
      selection.textContent = labels.join('\n');
      subtotal.textContent = !labels.length ? 'Поможем подобрать технику'
        : complete ? (fixed ? '' : 'От ') + money(sum) + ' без подачи и доплат'
        : pair ? 'Сравнение смет ниже. Подача отдельно.'
        : 'Стоимость и подача по запросу';
    }
    result.textContent = lines.join('\n');
    quote.value = result.textContent;
    if (lines.length && !interval && !compareTime?.checked) quote.value += complete && fixed
      ? '\nПрошу указать стоимость подачи и итог с доплатами.'
      : '\nПрошу указать стоимость подачи, часы в смене и итог с доплатами.';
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
    if (clock?.contains(event.target) || event.target.tagName === 'SELECT' || [liftHeight, distance, load].includes(event.target) || loads.includes(event.target) || event.target === mass || event.target === gross) update();
  });
  form.addEventListener('submit', update, true);
  window.addEventListener('pageshow', update);
  for (const link of document.querySelectorAll('[data-city-pair],[data-second-job]')) {
    link.addEventListener('click', event => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      const second = link.hasAttribute('data-second-job');
      if (second) trip.selectedIndex = 1;
      else machines[0].model.value = 'pair';
      selectMode(['both','lift'].includes(choice.value) ? 'both' : 'crane');
      requestAnimationFrame(() => {
        const focus = second ? el('trip-address') : machines[0].model;
        focus.focus({preventScroll:true});
        focus.scrollIntoView({block:'center',behavior:'instant'});
      });
    });
  }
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
      (summary || lift.model).focus({preventScroll: true});
    });
  });
  document.querySelectorAll('[data-order-crane]').forEach(link => {
    link.addEventListener('click', () => {
      const match = /^Автокран (\d+) т, смен: (\d+)$/.exec(link.dataset.orderCrane);
      if (!match) return;
      const town = link.dataset.orderTown;
      if (town && towns.has(normalize(town))) {
        area.value = towns.get(normalize(town));
        area.dispatchEvent(new Event('input', {bubbles:true}));
        area.dispatchEvent(new Event('change', {bubbles:true}));
      }
      machines[0].model.value = match[1];
      machines[0].count.value = match[2];
      selectMode(choice.value === 'both' ? 'both' : 'crane');
    });
  });
  document.querySelectorAll('[data-local-mode]').forEach(link => {
    link.addEventListener('click', () => {
      const mode = link.dataset.localMode;
      if (job && link.dataset.siteJob) job.selectedIndex = Number(link.dataset.siteJob);
      if (link.dataset.allwheel) el('drive-' + link.dataset.allwheel).selectedIndex = 1;
      if (link.hasAttribute('data-open-schedule')) {
        machines[1].count.value = '';
        machines[1].model.value = '';
      }
      if (routeJob && link.dataset.class && mode !== 'lift') {
        routeJob.value = link.dataset.routeJob || '';
        if (routeJob.value === 'two') routeDays.value = '1';
      }
      if (link.hasAttribute('data-folding')) el('f-basket').selectedIndex = 1;
      if (link.dataset.class) {
        if (drive && mode !== 'lift') drive.selectedIndex = 0;
        const defaults = link.dataset.class.split(',');
        for (const machine of machines) {
          if (mode !== 'both' && mode !== machine.key) continue;
          machine.model.value = defaults.shift();
          machine.count.value = link.dataset.term || '1';
        }
      }
      selectMode(mode);
    });
  });
  document.querySelectorAll('[data-local-plan]').forEach(link => {
    link.parentElement.hidden = false;
    link.addEventListener('click', () => {
      const plan = link.dataset.localPlan.split(',');
      if (job) job.selectedIndex = link.hasAttribute('data-east-request') ? 0 : plan[docks ? 3 : 1] === '2' ? 2 : 1;
      if (routeJob) routeJob.value = '';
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
