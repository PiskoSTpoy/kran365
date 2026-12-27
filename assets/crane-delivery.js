// Условия подачи вводит заказчик. Расчёт остаётся на странице.
(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const panel = get('kk-delivery');
  const plan = get('f-rental-plan');
  if (!plan || !get('plan-sync')) return;
  const type = get('kk-type');
  const catalog = get('catalog-model');
  const multiClass = type.options.length > 1;
  let previousClass = type.value;
  const priced = () => !!panel && !offroad() && Number(type.selectedOptions[0]?.dataset.rate) > 0;
  const shifts = get('kk-shifts');
  const overnight = get('kk-overnight');
  const model = get('f-crane-model');
  const drive = get('f-drive');
  const fullDrive = () => (catalog ? model.dataset : model?.selectedOptions?.[0]?.dataset)?.chassis === '6×6';
  const offroad = () => type.value === '/avtokrany/25-tonn/' && (drive?.value || fullDrive());
  const estimate = get('autocrane-estimate');
  const mode = get('kk-mode');
  const ballast = get('kk-ballast');
  const travel = get('kk-travel');
  const total = get('kk-total');
  const note = get('plan-sync');
  const delivery = get('f-delivery');
  const print = get('kk-print');
  const fmt = n => n.toLocaleString('ru-RU', {minimumFractionDigits:Number.isInteger(n) ? 0 : 2, maximumFractionDigits:2});
  const rub = kopeks => fmt(kopeks / 100) + ' ₽';
  const changed = field => field.dispatchEvent(new Event('input', {bubbles:true}));
  let manual = false;
  let planClass = '';
  let usingCalculator = false;
  let writing = false;

  // Километры и рубли переводим в сотые до умножения.
  function hundredths(id, max) {
    const raw = get(id).value.trim();
    if (!/^\d+(?:[.,]\d{1,2})?$/.test(raw)) return null;
    const value = Math.round(Number(raw.replace(',', '.')) * 100);
    return value <= max * 100 ? value : null;
  }

  function quote() {
    const crane = routeQuote();
    if (!crane || crane.error || !ballast) return crane;
    if (!ballast.value.trim()) {
      return {...crane, text:crane.text + '. Перевозка противовеса не учтена'};
    }
    const extra = hundredths('kk-ballast', 99999999);
    if (extra === null) return {error:'Проверьте сумму за перевозку противовеса. Введите от 0 до 99 999 999 ₽ с точностью до копеек.'};
    return {cost:crane.cost + extra, text:crane.text + '. Доставка и вывоз противовеса за весь заказ — ' + rub(extra)};
  }

  function routeQuote() {
    if (mode.value === 'flat') {
      const cost = hundredths('kk-flat', 99999999);
      if (cost === null) return {error:'Укажите сумму за заказ от 0 до 99 999 999 ₽ с точностью до копеек.'};
      return {cost, text:'За все выезды и возвраты — ' + rub(cost)};
    }
    if (mode.value === 'km') {
      const out = hundredths('kk-out', 9999);
      const back = hundredths('kk-back', 9999);
      const rate = hundredths('kk-rate', 99999);
      const raw = get('kk-trips').value.trim();
      if (out === null || back === null || out + back === 0)
        return {error:'Заполните оба расстояния от 0 до 9 999 км, до двух знаков после запятой. Сумма должна быть больше нуля.'};
      if (!rate) return {error:'Укажите ставку больше нуля, до 99 999 ₽/км с точностью до копеек.'};
      if (!/^[1-9]\d{0,2}$/.test(raw)) return {error:'Укажите целое число выездов от 1 до 999.'};
      const trips = Number(raw);
      if (trips === 1 && shifts.valueAsNumber > 1 && overnight.value === 'return') {
        return {error:'Кран уезжает и возвращается между сменами. Укажите не меньше двух выездов. Если оплачивается только один выезд, выберите «За весь заказ» и введите согласованную сумму.'};
      }
      const cost = Math.round((out + back) * trips * rate / 100);
      if (!cost) return {error:'Проверьте ввод. Стоимость подачи меньше копейки.'};
      return {cost, text:'(' + fmt(out/100) + ' + ' + fmt(back/100) + ') км × ' + trips +
        ' × ' + rub(rate) + '/км = ' + rub(cost)};
    }
    return null;
  }

  const mass = get('f-lift-mass');
  const boom = get('f-required-boom');
  const pickup = get('f-lift-pickup');
  const reach = get('f-lift-reach');
  const review = document.createElement('output');
  review.id = 'crane-review';
  review.hidden = true;
  review.style.cssText = 'padding:10px 12px;background:#fff1de;border-left:3px solid #c85000;color:#682600;line-height:1.45';
  review.dataset.liftDetail = 'Подбор';
  review.setAttribute('role','status');
  get('rental-plan').after(review);

  // Только противоречия исходным данным. Допуск нагрузки по вылету требует таблицы машины.
  function checkRequest() {
    const card = /^\/avtokrany\/(\d+)-tonn\/$/.exec(type.value);
    if (!card) return '';
    const raw = mass?.value.trim();
    if (raw) {
      const parsed = /^(\d+(?:[.,]\d+)?)\s*(?:т|тонн[ыа]?)?$/i.exec(raw);
      if (!parsed || !Number(parsed[1].replace(',', '.')))
        return 'Уточните массу с оснасткой в тоннах. До проверки стоимость по запросу.';
      if (Number(parsed[1].replace(',', '.')) > Number(card[1]))
        return 'Указанная масса превышает класс ' + card[1] + ' т. Нужен подбор другого крана, цена по запросу.';
    }
    if (card[1] !== '60' || !boom) return '';
    const name = model?.value || '';
    const galich = name.includes('КС-65721');
    const maxBoom = galich ? 42 : name.includes('STC600T5') ? 46 : 48;
    const requested = boom.value.trim();
    if (requested) {
      const length = /^(?:основная\s+)?(?:стрела\s*)?(?:от\s*|не менее\s*)?(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(requested);
      if (!length || !Number(length[1].replace(',', '.')))
        return 'Требование к стреле нужно уточнить по проекту. Стоимость по запросу.';
      if (Number(length[1].replace(',', '.')) > maxBoom)
        return 'Запрошенная длина больше ' + maxBoom + ' м основной стрелы ' +
          (name ? 'выбранной модели' : 'в приведённых примерах') + '. Нужен подбор, цена по запросу.';
    }
    if (galich && [pickup,reach].some(field => {
      const raw = field?.value.trim();
      if (!raw) return false;
      const metres = /^(\d+(?:[.,]\d+)?)\s*м?$/i.exec(raw);
      return !metres || Number(metres[1].replace(',', '.')) > 34;
    })) return 'Сверьте оба вылета. В паспорте приведённой версии КС-65721 максимум 34 м. Нужен подбор, цена по запросу.';
    return '';
  }
  for (const a of document.querySelectorAll('[data-move-link]')) {
    const focus = get(a.hash.slice(1));
    if (!focus) continue;
    a.addEventListener('click', event => {
      if (event.button || event.metaKey || event.shiftKey || event.ctrlKey || event.altKey) return;
      requestAnimationFrame(() => {
        focus.focus({preventScroll:true});
        focus.scrollIntoView({block:'center', behavior:'instant'});
      });
    });
  }

  function refresh() {
    const choice = type.selectedOptions[0];
    const ratePerShift = Number(choice?.dataset.rate);
    const special = !!offroad();
    const wasSpecial = estimate.hasAttribute('data-offroad');
    estimate.toggleAttribute('data-offroad', special);
    if (special) {
      get('kk-price').textContent = 'По запросу';
      get('kk-note').textContent = 'Для вездехода 25 т 6×6 уточним ставку и подачу по адресу.';
    } else if (wasSpecial) {
      // Обновить только базовую оценку app.js, не запуская повторный пересчёт подачи.
      type.dispatchEvent(new Event('change'));
    }
    if (panel) panel.hidden = !priced();
    if (catalog) get('kk-details').href = type.value && type.value !== '/avtokrany/'
      ? (choice.dataset.spec ? '#klass-po-tz' : type.value + '#autocrane-estimate') : '#arenda-avtokrana-po-gruzopodyomnosti';
    if (panel && !priced()) {
      total.hidden = true;
      total.textContent = '';
      travel.textContent = '';
    }
    if (priced()) {
      if (ballast) get('kk-ballast-panel').hidden = !mode.value;
      get('kk-flat-panel').hidden = mode.value !== 'flat';
      get('kk-km-panel').hidden = mode.value !== 'km';
    }
    const count = shifts.valueAsNumber;
    const valid = shifts.validity.valid && Number.isInteger(count);
    const deliveryQuote = priced() ? quote() : null;
    const warning = checkRequest();
    const blocked = !!warning;
    review.value = warning || (special ? 'Вездеход 25 т 6×6. Ставку за смену и подачу уточнить по адресу.' : '');
    review.hidden = !review.value;
    review.style.display = review.value ? 'block' : 'none';
    get('kk-price').parentElement.hidden = blocked;
    get('autocrane-estimate').toggleAttribute('data-review', blocked);
    const problem = warning || (!type.value ? 'Сначала выберите класс автокрана.' :
      valid ? deliveryQuote?.error : 'Для расчёта укажите от 1 до 60 полных смен.');
    const complete = !problem && !!deliveryQuote;
    const amount = complete ? rub(ratePerShift * count * 100 + deliveryQuote.cost) : '';
    if (priced()) {
      travel.textContent = problem || deliveryQuote?.text || 'В расчёте пока только смены.';
      total.textContent = complete ? 'Смены и подача по вашим данным — от ' + amount + ' без других доплат.' : '';
      total.hidden = !complete;
    }
    print.disabled = !!problem;
    let description = type.value ? choice.textContent.trim() : '';
    if (usingCalculator && valid && type.value) {
      description += ', смен: ' + count;
      if (count > 1 && overnight.value) description += '; между сменами: ' + overnight.selectedOptions[0].textContent.trim();
    }
    // Сохраняем приписку и число смен, обновляя только префикс, поставленный каталогом.
    const className = type.value ? choice.textContent.trim() : '';
    if (catalog && manual && planClass && className && className !== planClass &&
        plan.value.startsWith(planClass) && /^(?:$|[,;\s])/.test(plan.value.slice(planClass.length))) {
      writing = true;
      plan.value = className + plan.value.slice(planClass.length);
      changed(plan);
      writing = false;
      planClass = className;
    }
    if (!manual) planClass = className;
    get('rental-plan').hidden = multiClass && !description && !manual;
    note.hidden = !manual && !(usingCalculator && problem && !blocked);
    note.textContent = manual
      ? (catalog && className ? 'Выбрано в каталоге — ' + className + '. Сверьте класс и смены с вашим текстом. ' : 'В заявке ваш текст. ') +
        'Чтобы заменить текст расчётом, нажмите «Перенести в заявку».'
      : (multiClass ? problem || '' : (priced() ? 'Проверьте расчёт. Сумма подачи в заявку не добавлена.' : 'Укажите от 1 до 60 полных смен.'));
    if (!manual && plan.value !== description) {
      writing = true;
      plan.value = description;
      changed(plan);
      writing = false;
    }
    const text = complete && !manual ? deliveryQuote.text + '. Смены с подачей от ' + amount + ' без других доплат.' : '';
    if (delivery) get('delivery-request').hidden = !text;
    if (delivery && delivery.value !== text) {
      delivery.value = text;
      changed(delivery);
    }
    return !problem;
  }

  for (const field of [mass, model, boom, pickup, reach].filter(Boolean)) {
    field.addEventListener('input', refresh);
    field.addEventListener('change', refresh);
  }
  plan.form?.addEventListener('submit', refresh, true);
  plan.addEventListener('input', event => {
    // app.js сам меняет это поле при явном переносе и сбросе предыдущего плана.
    if (writing || !event.isTrusted) return;
    manual = true;
    refresh();
  });
  // Тариф на пробег из сметы одной машины не переносим на другой класс.
  function resetRoute() {
    mode.value = '';
    if (ballast) ballast.value = '';
    for (const id of ['kk-flat', 'kk-out', 'kk-back', 'kk-trips', 'kk-rate']) get(id).value = '';
  }
  const other = catalog && type.querySelector('option[value="/avtokrany/"]');
  const generic = other?.textContent;
  function selectModel(label, listed, chassis, tonnes) {
    if (other) other.textContent = tonnes && /^\d+$/.test(tonnes)
      ? 'Автокран ' + tonnes + ' т по запросу' : generic;
    model.dataset.chassis = chassis || '';
    model.value = label;
    model.dataset.catalog = listed && label ? 'listed' : '';
    catalog.hidden = !label;
    get('kk-model').textContent = label ? 'Модель для проверки — ' + label : '';
    get('kk-model').hidden = !label;
    changed(model);
  }
  if (catalog) {
    const mainAction = document.querySelector('main .actions a[href="#order"]');
    if (mainAction) mainAction.href = '#autocrane-estimate';
    get('remove-model').addEventListener('click', () => {
      selectModel('', false);
      if (type.value === '/avtokrany/') {
        type.value = '';
        type.dispatchEvent(new Event('change', {bubbles:true}));
      }
      plan.focus();
    });
    function useModel(tonnage, label, listed, chassis) {
      const path = '/avtokrany/' + tonnage + '-tonn/';
      const next = Array.from(type.options).some(o => o.value === path) ? path : '/avtokrany/';
      const old = model.value;
      if (((old && old !== label) || chassis === '6×6') && mode.value) resetRoute();
      model.dataset.path = next;
      selectModel(label, listed, chassis, next === '/avtokrany/' ? tonnage : '');
      type.value = next;
      type.dispatchEvent(new Event('change', {bubbles:true}));
    }
    document.querySelectorAll('[data-order-crane]').forEach(link => {
      link.addEventListener('click', () => {
        const text = link.dataset.orderCrane;
        const parts = text.match(/^Автокран (\d+) т(?:, (.+))?$/);
        const tonnes = parts ? parts[1] : link.dataset.class;
        useModel(tonnes, parts ? parts[2] || '' : text, true, link.dataset.chassis);
      });
    });
    document.querySelector('.brand-miss a').addEventListener('click', () => {
      const term = document.querySelector('.brand-filter input').value.trim();
      if (term) useModel('', term, false);
    });
  }
  function recalculate() {
    if (multiClass && previousClass !== type.value) {
      if (previousClass) resetRoute();
      if (catalog && model.value && model.dataset.path !== type.value) selectModel('', false);
      previousClass = type.value;
    }
    usingCalculator = true;
    refresh();
  }
  get('autocrane-estimate').addEventListener('input', recalculate);
  get('autocrane-estimate').addEventListener('change', recalculate);
  const transfer = get('kk-request');
  transfer.addEventListener('click', event => {
    usingCalculator = true;
    if (!refresh()) {
      event.preventDefault();
      event.stopImmediatePropagation();
      const target = !type.value ? type : priced() ? travel : shifts;
      target.tabIndex = -1;
      target.focus();
      return;
    }
    manual = false;
    refresh();
  }, true);
  transfer.addEventListener('click', refresh);
  if (drive) {
    const compatible = fullDrive;
    drive.addEventListener('input', refresh);
    drive.addEventListener('change', refresh);
    drive.addEventListener('change', () => {
      if (drive.value && model.value && !compatible()) {
        model.value = '';
        changed(model);
      }
    });
    model.addEventListener('change', () => {
      if (model.value && drive.value && !compatible()) {
        drive.value = '';
        changed(drive);
      }
    });
    document.querySelector('[data-offroad-quote]').addEventListener('click', () => {
      drive.selectedIndex = 1;
      changed(drive);
      drive.dispatchEvent(new Event('change', {bubbles:true}));
    });
  }

  // При первом выборе модели можно оставить общую смету класса.
  // При замене уже выбранной машины или шасси нужен новый расчёт.
  if (!multiClass && model && panel) {
    let selected = model.value || drive?.value || '';
    const resetInfo = document.createElement('p');
    resetInfo.setAttribute('role', 'status');
    resetInfo.hidden = true;
    model.after(resetInfo);
    function syncMachine() {
      const next = model.value || drive?.value || '';
      if ((selected && selected !== next) || (!selected && offroad() && mode.value)) {
        const hadQuote = !!mode.value;
        resetRoute();
        if (hadQuote) {
          resetInfo.textContent = 'Выбор техники изменился. Прежняя сумма подачи снята. Уточните стоимость для новой машины.';
          resetInfo.hidden = false;
        }
        refresh();
        // Разблокировать печать смен, даже если прежний расчёт был неполным.
        changed(mode);
      }
      selected = next;
    }
    model.addEventListener('change', syncMachine);
    drive?.addEventListener('change', syncMachine);
    mode.addEventListener('change', () => { if (mode.value) resetInfo.hidden = true; });
    window.addEventListener('pageshow', syncMachine);
  }

  // При переходе в той же вкладке переносим только выбранную технику, график и числа сметы.
  // Никаких свободных полей, адресов или контактов. В URL остаётся один якорь.
  const handoff = 'crane-card-once';
  const routeFields = ['flat', 'out', 'back', 'rate', 'trips'];
  if (catalog) {
    get('kk-details').addEventListener('click', event => {
      if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey || event.button ||
          !/^\/avtokrany\/\d+-tonn\/$/.test(type.value)) return;
      const data = {path:type.value, at:Date.now(), shifts:shifts.value, overnight:overnight.value};
      if (model.dataset.catalog === 'listed') data.model = model.value;
      if (priced() && mode.value && !quote()?.error) {
        data.mode = mode.value;
        for (const key of routeFields) {
          const value = get('kk-' + key).value.trim();
          if (/^\d{1,8}(?:[.,]\d{1,2})?$/.test(value)) data[key] = value;
        }
      }
      try { sessionStorage.setItem(handoff, JSON.stringify(data)); } catch {}
    });
  } else if (!multiClass && model && location.hash === '#autocrane-estimate') {
    const restore = () => {
      let data;
      try {
        data = JSON.parse(sessionStorage.getItem(handoff));
        sessionStorage.removeItem(handoff);
      } catch { return; }
      if (!data || data.path !== location.pathname || !(Math.abs(Date.now() - data.at) < 60000)) return;
      if (data.model) {
        const norm = s => s.replace(/[«»]/g, '').replace(/\(Евро-5\)/g, 'Евро-5');
        const grafit = /ГРАФИТ КС‑55713‑([15])В‑4,/.exec(data.model);
        const target = grafit ? 'Галичанин КС-55713-' + grafit[1] + 'В-4 «Графит»' : data.model;
        const found = [...model.options].find(o => norm(o.value) === norm(target));
        if (!found) return;
        model.value = found.value;
        model.dispatchEvent(new Event('change', {bubbles:true}));
      }
      if (/^(?:[1-9]|[1-5]\d|60)$/.test(data.shifts)) {
        shifts.value = data.shifts;
        overnight.value = +data.shifts > 1 && ['stay','return'].includes(data.overnight) ? data.overnight : '';
      }
      if (priced() && ['flat','km'].includes(data.mode)) {
        mode.value = data.mode;
        for (const key of routeFields) {
          if (/^\d{1,8}(?:[.,]\d{1,2})?$/.test(data[key])) get('kk-' + key).value = data[key];
        }
      }
      changed(shifts);
    };
    restore();
  }

  window.addEventListener('pageshow', () => {
    if (multiClass && type.value !== previousClass) recalculate();
    else refresh();
  });
  refresh();
})();
