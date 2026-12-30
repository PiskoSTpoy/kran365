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
  const priced = () => !!panel && !offroad() && !kato() && Number(type.selectedOptions[0]?.dataset.rate) > 0;
  const shifts = get('kk-shifts');
  const overnight = get('kk-overnight');
  const model = get('f-crane-model');
  const drive = get('f-drive');
  const kato = () => catalog && model.dataset.catalog === 'listed' && model.value.startsWith('KATO ');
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

  // В карточке 25 т сопоставляем исполнение с его строкой в паспортной таблице.
  // Высота подъёма из соседнего столбца не определяет длину стрелы.
  const booms25 = new Map();
  if (boom && type.value === '/avtokrany/25-tonn/') {
    for (const link of document.querySelectorAll('.model-list [data-request-model]')) {
      const cell = link.closest('tr')?.cells[2]?.textContent;
      const range = /(\d+(?:[.,]\d+)?)\s*[-–—]\s*(\d+(?:[.,]\d+)?)\s*м\s*$/.exec(cell);
      if (range) booms25.set(link.dataset.requestModel, {
        min: Number(range[1].replace(',', '.')), max: Number(range[2].replace(',', '.'))
      });
    }
  }

  function checkBoom25(request, name) {
    if (!request) return '';
    const text = request.toLowerCase().replace(/\s+без\s+гуська$/, '').trim();
    if (/гус[её]к|гуськ/.test(text))
      return 'Для работы с гуськом уточните комплектацию и доставку. Цена по запросу.';
    const length = /^(?:основная\s+)?(?:стрела\s*)?(?:(от|не менее)\s*)?(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?(?:\s*(?:[-–—]|до)\s*(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?)?$/.exec(text);
    const low = length && Number(length[2].replace(',', '.'));
    const high = length?.[3] ? Number(length[3].replace(',', '.')) : low;
    if (!low || high < low)
      return 'Уточните длину основной стрелы в метрах. Цена по запросу.';
    const limits = booms25.get(name);
    if (name && !limits)
      return 'Длину основной стрелы выбранной модели нужно сверить по паспорту. Цена по запросу.';
    // «От 31 м» допускает более длинную стрелу, а для диапазона нужны обе границы.
    const minimumOnly = length[1] && !length[3];
    const fits = ({min, max}) => (minimumOnly || low >= min) && high <= max;
    if (limits ? fits(limits) : [...booms25.values()].some(fits)) return '';
    return (limits ? 'Основная стрела выбранной модели — ' + limits.min.toLocaleString('ru-RU') + '–' + limits.max.toLocaleString('ru-RU') + ' м.'
      : 'В таблице нет модели с такой длиной основной стрелы.') + ' Нужен подбор, цена по запросу.';
  }

  // Основные стрелы в брошюрах SANY и каталоге Zoomlion Thailand.
  // Высоту крюка и удлинители учитывают отдельно.
  const ranges60 = new Map([
    ['SANY SAC600T', [10.7, 50]],
    ['SANY STC600T5', [11.9, 46]],
    ['Zoomlion ZTC600R532', [11.6, 45]]
  ]);

  // Только противоречия исходным данным. Допуск нагрузки по вылету требует таблицы машины.
  function checkRequest() {
    const card = /^\/avtokrany\/(\d+)-tonn\/$/.exec(type.value);
    const rule14 = catalog && type.value.match(/^\/avtokrany\/#tz-14-(exact|min|cargo)$/)?.[1];
    if (rule14) {
      const weight = mass?.value.trim();
      if (!weight) return '';
      const value = /^(\d+(?:[.,]\d+)?)\s*(?:т|тонн[ыа]?)?$/i.exec(weight);
      const total = Number(value?.[1].replace(',', '.'));
      if (!(total > 0)) return 'Уточните общую массу с оснасткой в тоннах.';
      if (rule14 === 'cargo' && total < 14)
        return 'Масса с оснасткой меньше указанной массы груза 14 т. Сверьте данные.';
      if (rule14 === 'exact' && total > 14)
        return 'Масса с оснасткой превышает 14 т. Согласуйте другой класс с заказчиком.';
      return '';
    }
    if (!card) return '';
    const raw = mass?.value.trim();
    if (raw) {
      const parsed = /^(\d+(?:[.,]\d+)?)\s*(?:т|тонн[ыа]?)?$/i.exec(raw);
      if (!parsed || !Number(parsed[1].replace(',', '.')))
        return 'Уточните массу с оснасткой в тоннах. До проверки стоимость по запросу.';
      if (Number(parsed[1].replace(',', '.')) > Number(card[1]))
        return 'Указанная масса превышает класс ' + card[1] + ' т. Нужен подбор другого крана, цена по запросу.';
    }
    if (!boom) return '';
    const name = model?.value || '';
    const requested = boom.value.trim();
    if (card[1] === '25') {
      const warning = checkBoom25(requested, name);
      if (warning) return warning;
      // Паспорт КС-45717К-1Р, основная стрела. Контроль вылетов не заменяет грузовую характеристику.
      if (name === 'Ивановец КС-45717К-1Р' && [pickup, reach].some(field => {
        const raw = field?.value.trim();
        if (!raw) return false;
        const metres = /^(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(raw);
        const value = metres && Number(metres[1].replace(',', '.'));
        return !value || value < 1.9 || value > 26;
      })) return 'Проверьте вылеты при заборе и установке. Для основной стрелы КС-45717К-1Р завод указывает 1,9–26 м. Нужен подбор, цена по запросу.';
      return '';
    }
    if (card[1] !== '60') return '';
    const galich = name.includes('КС-65721');
    const range = ranges60.get(name);
    const maxBoom = range?.[1] ?? (galich ? 42 : name ? 48 : 50);
    if (requested) {
      const length = /^(?:основная\s+)?(?:стрела\s*)?(?:(от|не менее)\s*)?(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(requested);
      const metres = length && Number(length[2].replace(',', '.'));
      if (!metres)
        return 'Требование к стреле нужно уточнить по проекту. Стоимость по запросу.';
      if (range && metres < range[0] && !length[1])
        return 'Уточните длину основной стрелы. Для ' + name + ' в каталоге указано от ' +
          range[0].toLocaleString('ru-RU') + ' м. Цена по запросу.';
      if (metres > maxBoom)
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
      if (focus === boom && ['31', '50'].includes(a.dataset.boomMinimum)) {
        boom.value = 'основная стрела от ' + a.dataset.boomMinimum + ' м';
        changed(boom);
        boom.dispatchEvent(new Event('change', {bubbles:true}));
      }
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
    const katoQuote = kato();
    const wasSpecial = estimate.hasAttribute('data-offroad') || estimate.hasAttribute('data-kato');
    estimate.toggleAttribute('data-kato', katoQuote);
    const wasBlocked = estimate.hasAttribute('data-review');
    const warning = checkRequest();
    const blocked = !!warning;
    estimate.toggleAttribute('data-offroad', special);
    estimate.toggleAttribute('data-review', blocked);
    if (blocked || special || katoQuote) {
      get('kk-price').textContent = 'По запросу';
      get('kk-note').textContent = warning || (katoQuote
        ? 'Для KATO уточним тариф, минимум смен, доставку и вывоз.'
        : 'Для вездехода 25 т 6×6 уточним ставку и подачу по адресу.');
    } else if (wasSpecial || wasBlocked) {
      // Обновить только базовую оценку app.js, не запуская повторный пересчёт подачи.
      type.dispatchEvent(new Event('change'));
    }
    if (panel) panel.hidden = !priced();
    if (catalog) {
      const specAnchor = type.value.startsWith('/avtokrany/#tz-14-') ? '#avtokran-14-tonn' : '#klass-po-tz';
      get('kk-details').href = type.value && type.value !== '/avtokrany/'
        ? (choice.dataset.spec ? specAnchor : type.value + '#autocrane-estimate') : '#arenda-avtokrana-po-gruzopodyomnosti';
    }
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
    const message = warning || (katoQuote ? 'KATO. Уточнить ставку, минимум смен, доставку и вывоз.' : special ? 'Вездеход 25 т 6×6. Ставку за смену и подачу уточнить по адресу.' : '');
    if (review.value !== message) {
      review.value = message;
      changed(review);
    }
    review.hidden = !review.value;
    review.style.display = review.value ? 'block' : 'none';
    get('kk-price').parentElement.hidden = blocked;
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
    for (const link of document.querySelectorAll('[data-tz14]')) {
      link.addEventListener('click', event => {
        if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
        type.value = '/avtokrany/#tz-14-' + link.dataset.tz14;
        type.dispatchEvent(new Event('change', {bubbles:true}));
        type.focus({preventScroll:true});
      });
    }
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
      if (((old && old !== label) || chassis === '6×6' || label.startsWith('KATO ')) && mode.value) resetRoute();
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
  if (location.pathname === '/avtokrany/25-tonn/') {
    // В оглавлении тот же якорь открывает расчёт без изменения срока.
    const pair = document.querySelector('.crane-terms a[href="#podacha-i-smeny"]');
    pair?.addEventListener('click', event => {
      if (event.ctrlKey || event.shiftKey || event.metaKey || event.altKey || event.button) return;
      shifts.value = '2';
      changed(shifts);
    });
  }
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
      try { sessionStorage.setItem(handoff, JSON.stringify(data)); }
      catch {
        // Если хранилище закрыто, передаём только срок и выбор между сменами.
        if (type.value !== '/avtokrany/25-tonn/' || !shifts.validity.valid ||
            !Number.isInteger(shifts.valueAsNumber)) return;
        const params = new URLSearchParams({shifts: String(shifts.valueAsNumber)});
        if (shifts.valueAsNumber > 1 && ['stay', 'return'].includes(overnight.value)) {
          params.set('night', overnight.value);
        }
        const link = event.currentTarget;
        link.href = type.value + '#podacha-i-smeny?' + params;
        setTimeout(refresh, 0);
      }
    });
  } else if (!multiClass && model && (location.hash === '#autocrane-estimate' ||
      (location.pathname === '/avtokrany/50-tonn/' && location.hash === '#sany-stc500t5-opory'))) {
    const restore = () => {
      let data;
      try {
        const raw = sessionStorage.getItem(handoff);
        sessionStorage.removeItem(handoff);
        data = JSON.parse(raw);
      } catch { return; }
      if (!data || data.path !== location.pathname || !Number.isFinite(data.at) ||
          data.at > Date.now() || Date.now() - data.at >= 60000 ||
          (data.model != null && typeof data.model !== 'string')) return;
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
      const area = get('f-order-area');
      if (data.place && area?.list && [...area.list.options].some(o => o.value === data.place)) {
        area.value = data.place;
        area.dispatchEvent(new Event('change', {bubbles:true}));
        changed(area);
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
