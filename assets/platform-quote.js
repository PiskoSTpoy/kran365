// Ставки берём из того же прайса, что и статическая таблица.
(() => {
  const form = document.getElementById('orderForm');
  const height = document.getElementById('f-platform-class');
  const count = document.getElementById('f-platform-shifts');
  const hourly = document.getElementById('f-platform-short');
  const result = document.getElementById('platform-total');
  if (!form || !height || !count || !hourly || !result) return;

  const duration = document.getElementById('f-platform-duration');
  document.querySelectorAll('[data-hour-plan]').forEach(link => {
    link.addEventListener('click', () => {
      if (!duration) return;
      hourly.checked = true;
      duration.value = link.dataset.hourPlan;
      hourly.dispatchEvent(new Event('change', {bubbles: true}));
    });
  });

  const compareTime = document.getElementById('f-short-compare');
  const parking = document.getElementById('f-platform-return');
  const rates = new Map(Array.from(height.querySelectorAll('[data-rate]'),
    o => [o.value.split(' ')[0], Number(o.dataset.rate)]));
  const confirmed = new Set(Array.from(height.querySelectorAll('[data-shift-hours="8"]'),
    o => o.value.split(' ')[0]));
  const rub = n => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');
  for (const link of document.querySelectorAll('[data-pair-request],[data-floor-request]')) {
    link.addEventListener('click', () => {
      const compare = link.hasAttribute('data-pair-request');
      const pair = Array.from(height.options).find(o => o.dataset.pair === link.dataset.pairRequest);
      if (compare && !pair) return;
      height.selectedIndex = compare ? pair.index : 0;
      height.dispatchEvent(new Event('change', {bubbles:true}));
      if (!compare) {
        const floor = document.getElementById('f-platform-floor');
        floor.closest('details').open = true;
        requestAnimationFrame(() => {
          floor.focus({preventScroll:true});
          floor.scrollIntoView({block:'center',behavior:'instant'});
        });
      }
    });
  }

  const point = document.getElementById('f-platform-height');
  const floorHeight = document.getElementById('f-platform-floor');
  const reach = document.getElementById('f-platform-offset');
  const load = document.getElementById('f-platform-load');
  const boom = document.getElementById('f-platform-boom');
  const basket = document.getElementById('f-basket-turn');
  // Сравнение только каталожных габаритов. Доступ к точке проверяет диспетчер.
  const side = document.getElementById('basket-side');
  const size = side && document.getElementById('f-basket-size');
  if (size) {
    const block = document.getElementById('basket-width');
    const check = block.querySelector('output');
    const use = block.querySelector('button');
    const models = Array.from(block.querySelectorAll('[data-side-mm]'));
    const metres = mm => (mm / 1000).toLocaleString('ru-RU', {maximumFractionDigits: 3});
    let previous = '';
    function compare() {
      const raw = side.value.trim();
      const mm = /^\d{1,2}(?:[.,]\d{1,3})?$/.test(raw) ? Math.round(Number(raw.replace(',', '.')) * 1000) : 0;
      use.disabled = !mm;
      side.setAttribute('aria-invalid', String(!mm));
      for (const model of models) {
        const diff = Number(model.dataset.sideMm) - mm;
        model.querySelector('span').textContent = !mm ? '' : !diff ? ' — ровно по размеру' :
          diff > 0 ? ' — больше на ' + metres(diff) + ' м' : ' — не хватает ' + metres(-diff) + ' м';
      }
      check.textContent = !mm ? 'Введите размер в метрах, например 3,2.' :
        models.some(row => row.dataset.sideMm >= mm)
          ? 'Уточним внутренний размер, вылет и нагрузку для вашей точки.'
          : 'У всех примеров сторона короче. Запросите подбор другой платформы.';
      return mm;
    }
    use.addEventListener('click', () => {
      const mm = compare();
      if (!mm) return;
      const request = 'Сторона люльки вдоль фасада от ' + metres(mm) + ' м';
      const custom = size.value.trim() && size.value !== previous;
      if (!custom) {
        size.value = previous = request;
        size.dispatchEvent(new Event('input', {bubbles: true}));
      }
      const note = document.getElementById('basket-requirement');
      note.textContent = custom && size.value !== request
        ? 'Сохранили ваш текст. Для добавления требования укажите вручную «' + request + '».'
        : 'Проверьте размер и укажите высоту точки, вылет и вес людей с инструментом.';
      for (let el = size.parentElement; el; el = el.parentElement) {
        if (el.tagName === 'DETAILS') el.open = true;
      }
      size.focus({preventScroll:true});
      size.scrollIntoView({block:'center'});
    });
    size.addEventListener('input', () => { document.getElementById('basket-requirement').textContent = ''; });
    side.addEventListener('input', compare);
    side.addEventListener('keydown', e => {
      if (e.key === 'Enter') { e.preventDefault(); use.click(); }
    });
    block.hidden = false;
    compare();
  }

  const two = document.getElementById('f-platform-two');
  const compact = document.getElementById('f-platform-compact');
  const access = document.getElementById('f-platform-terrain');
  const soil = document.getElementById('f-platform-soil');
  const offset = document.getElementById('f-platform-road-distance');
  const clearance = document.getElementById('platform-clearance');
  const yard = document.getElementById('f-footprint');
  const gate = document.getElementById('f-platform-gate');
  const pads = document.getElementById('f-platform-pads');
  const check = document.getElementById('platform-check');
  const fieldLabel = height.dataset.liftDetail;
  const pairRequests = Array.from(height.querySelectorAll('[data-pair]'), option => [option, option.value]);
  const route = form.querySelector('#light-zones, #winter-route');
  // Нестандартную запись (например, диапазон) передаём диспетчеру без расчёта.
  function exceeds(field, limit, floor) {
    const raw = field?.value.trim();
    if (!raw || !limit) return false;
    const number = /^(\d+(?:[.,]\d+)?)\s*(?:м|метр(?:а|ов)?)?$/i.exec(raw);
    if (!number) return true;
    const n = Number(number[1].replace(',', '.'));
    return !n || (floor ? n >= limit : n > limit);
  }
  // В шаблонах зон и домов разные названия полей. Проверяем каждую заполненную точку.
  function stopOver(selector, limit) {
    if (!route || !limit) return '';
    for (const field of route.querySelectorAll(selector)) {
      if (exceeds(field, limit, false)) return field.closest('fieldset').querySelector('legend').textContent;
    }
    return '';
  }
  // Сверка только с примерами из каталогов заводов. Разрешение на работу она не даёт.
  function modelWarning(classes) {
    if (!classes.some(n => [21, 28, 30, 32, 45].includes(n))) return '';
    const raw = load?.value.trim();
    const weight = raw ? /^(\d+(?:[.,]\d+)?)\s*(?:кг)?$/i.exec(raw) : null;
    const kg = weight ? Number(weight[1].replace(',', '.')) : 0;
    if (classes.includes(30)) {
      const reach30 = kg === 280 ? 11.8 : 15.8;
      const stop = stopOver('[data-part="offset"], [data-part="отступ, м"]', reach30);
      if (stop || exceeds(reach, reach30, false) || kg > 280) {
        return (stop ? stop + '. ' : '') +
          'Задание выходит за пределы примера Multitel MZ 300. Нужна другая стоянка или машина. ' +
          'Проверим высоту, вылет и нагрузку по рабочей диаграмме. Цена по запросу.';
      }
    }
    if (classes.includes(45)) {
      // Для SKY450SQ указана рабочая высота, отдельного предела для пола нет.
      const stop = stopOver('[data-part="height"], [data-part="высота, м"]', 45) ||
        stopOver('[data-part="offset"], [data-part="отступ, м"]', 29.5);
      if (stop || exceeds(point, 45, false) || exceeds(reach, 29.5, false) || kg > 400) {
        return (stop ? stop + '. ' : '') +
          'У заводского примера Horyong SKY450SQ-A45H0 отдельные пределы — высота 45 м, радиус 29,5 м, нагрузка 400 кг. ' +
          'Сочетание параметров проверим по диаграмме конкретной машины. Цена по запросу.';
      }
    }
    if (raw && !kg) return 'Уточните общий вес людей и снаряжения в килограммах. Цена по запросу.';
    for (const [size, name, floor, distance, capacity] of [
      [21, 'Multitel MX 210', 19.2, 9.8, 200],
      [28, 'PALFINGER P 280 CK', 26, 18.8, 300],
      [32, 'Multitel MJ 320', 30.2, 24.7, 280]
    ]) {
      if (!classes.includes(size)) continue;
      const maxReach = size === 32 && kg === 280 ? 23 : distance;
      if (exceeds(floorHeight, floor, false) || exceeds(reach, maxReach, false) || kg > capacity) {
        return 'Нужна проверка по диаграмме. Сверьте высоту пола, вылет и нагрузку с примером ' + name +
          '. Для вашей задачи подберём машину отдельно, цена по запросу.';
      }
      const stop = stopOver('[data-part="offset"], [data-part="отступ, м"]', maxReach);
      if (stop) return stop + '. Проверьте отступ по диаграмме ' + name + '. Нужен подбор, цена по запросу.';
    }
    return '';
  }
  let preset = null;
  for (const field of [point, floorHeight].filter(Boolean)) {
    field.addEventListener('input', () => { if (preset === field) preset = null; });
  }
  function clearPreset() {
    if (preset) preset.value = '';
    preset = null;
  }
  for (const link of document.querySelectorAll('[data-lift-need]')) {
    link.addEventListener('click', event => {
      if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      const [need, metres = '22'] = link.dataset.liftNeed.split('-');
      let focus = height;
      if (need === 'exact' || need === 'min') {
        const option = Array.from(height.options).find(o => o.dataset.spec === need && (o.dataset.metres || '22') === metres);
        if (!option) return;
        height.selectedIndex = option.index;
        clearPreset();
      } else if (need === 'point' || need === 'floor') {
        clearPreset();
        if (metres === '28') height.value = '28 м';
        else height.selectedIndex = 0;
        focus = need === 'floor' ? floorHeight : point;
        focus.value = metres;
        focus.closest('details').open = true;
      } else if (need === 'offroad' || need === 'access') {
        access.selectedIndex = need === 'offroad' ? 1 : 2;
        access.dispatchEvent(new Event('input', {bubbles:true}));
        focus = soil;
      } else if (need === 'footprint' && yard) {
        yard.checked = true;
        yard.dispatchEvent(new Event('input', {bubbles:true}));
        focus = gate;
      } else if (need === 'compact') {
        compact.checked = true;
        compact.dispatchEvent(new Event('input', {bubbles:true}));
        focus = gate;
      } else if (need === 'scope' || need === 'articulated') {
        boom.value = need === 'scope' ? 'Телескопическая' : 'Коленчатая';
        focus = boom;
      } else if (need === 'two') {
        two.checked = true;
        focus = two;
      }
      focus.dispatchEvent(new Event('input', {bubbles:true}));
      if (focus === point || focus === floorHeight) preset = focus;
      focus.dispatchEvent(new Event('change', {bubbles:true}));
      requestAnimationFrame(() => {
        focus.focus({preventScroll:true});
        focus.scrollIntoView({block:'center',behavior:'instant'});
      });
    });
  }

  function update() {
    const rate = Number(height.selectedOptions[0]?.dataset.rate);
    const shifts = count.value.trim();
    const valid = /^[1-9][0-9]{0,3}$/.test(shifts);
    const short = hourly.checked;
    // Текст копируется из option.value. Выбор двух машин меняет все варианты
    // сравнения, а при снятии отметки возвращается исходный текст.
    for (const [option, single] of pairRequests) {
      const classes = option.dataset.pair.replace('-', ' и ');
      const request = two?.checked
        ? 'Сравнить автовышки ' + classes + ' м для одновременной работы двух машин. ' +
          'Укажите модель, часы работы, подачу, минимальную оплату, стоимость дополнительного часа и НДС для каждого варианта.'
        : single;
      if (option.value !== request) option.value = request;
    }
    const pair = height.selectedOptions[0]?.dataset.pair;
    const comparing = !!pair;
    const option = height.selectedOptions[0];
    const spec = option?.dataset.spec;
    const limit = pair ? Math.min(...pair.split('-').map(Number)) :
      spec === 'exact' ? Number(option.dataset.metres || '22') : option?.hasAttribute('data-rate') ? parseInt(option.value, 10) : 0;
    const classes = pair ? pair.split('-').map(Number) : [limit];
    const model = modelWarning(classes);
    const highStop = stopOver('[data-part="height"], [data-part="высота, м"]', limit);
    const repeatHeight = form.dataset.reviewHeight === '1' && !point?.value.trim() && !floorHeight?.value.trim();
    const conflict = repeatHeight || !!model || !!highStop || exceeds(point, limit, false) || exceeds(floorHeight, limit, true);
    if (basket?.checked) basket.dataset.liftDetail = 'Требование к люльке';
    else if (basket) basket.removeAttribute('data-lift-detail');
    if (yard?.checked) yard.dataset.liftDetail = 'Проверка';
    else if (yard) yard.removeAttribute('data-lift-detail');
    const review = !!basket || size?.value.trim() || yard?.checked || conflict || spec || boom?.value || two?.checked || compact?.checked || access?.value;
    if (access) {
      const needed = !!access.value;
      document.getElementById('platform-approach').hidden = !needed;
      soil.disabled = offset.disabled = !needed;
      for (const [field, title] of [[access,'Подъезд'], [soil,'Последний участок пути'], [offset,'От твёрдого покрытия до точки по горизонтали (м)']]) {
        if (needed) field.dataset.liftDetail = title;
        else field.removeAttribute('data-lift-detail');
      }
    }
    if (compact) {
      const show = clearance.hasAttribute('data-show-clearance') || yard?.checked || compact.checked || !!spec || !!access?.value;
      clearance.hidden = !show;
      gate.disabled = pads.disabled = !show;
      if (compact.checked) compact.dataset.liftDetail = 'Требование к машине';
      else compact.removeAttribute('data-lift-detail');
      if (show) {
        gate.dataset.liftDetail = 'Проезд (м)';
        pads.dataset.liftDetail = 'Место под опоры (м)';
      } else {
        gate.removeAttribute('data-lift-detail');
        pads.removeAttribute('data-lift-detail');
      }
    }
    const warning = repeatHeight
      ? 'Введённые вручную высоты остались на предыдущей странице. Укажите их снова для проверки. Цена по запросу.'
      : model || (highStop
      ? highStop + '. Проверьте высоту точки для выбранного класса. Нужен подбор по диаграмме, цена по запросу.'
      : 'Проверьте высоту точки и пола люльки для выбранного класса. Нужен подбор по диаграмме, цена по запросу.');
    if (check) {
      check.hidden = !conflict;
      check.textContent = conflict ? warning : '';
    }
    if (two) {
      if (two.checked) two.dataset.liftDetail = 'Количество машин';
      else two.removeAttribute('data-lift-detail');
      document.querySelector('label[for="f-platform-shifts"]').textContent = two.checked
        ? 'Смен на каждую вышку' : 'Сколько смен нужно';
    }
    if (fieldLabel) height.dataset.liftDetail = model && classes.includes(45)
      ? 'Пределы указаны только для заводского примера Horyong SKY450SQ-A45H0. Прошу проверить по диаграмме выбранной машины. Класс, цена по запросу'
      : model ? 'Класс на проверку по диаграмме, цена по запросу' :
      conflict ? 'Класс на проверку по высоте, нужен подбор' : fieldLabel;
    result.toggleAttribute('data-review', !!review);
    const pricedPair = !review && comparing && pair.split('-').every(n => rates.get(n));
    result.toggleAttribute('data-priced-pair', pricedPair && !short && (!shifts || valid));
    if (parking) {
      const available = !short && valid && Number(shifts) >= 2;
      document.getElementById('platform-return').hidden = !available;
      parking.disabled = !available;
      if (available) parking.dataset.liftDetail = 'Между сменами';
      else {
        parking.selectedIndex = 0;
        parking.removeAttribute('data-lift-detail');
      }
    }
    if (compareTime) {
      const available = short && !comparing && !two?.checked;
      document.getElementById('short-compare').hidden = !available;
      compareTime.disabled = !available;
      if (!available) compareTime.checked = false;
      if (available && compareTime.checked) compareTime.dataset.liftDetail = 'Сравнение сроков';
      else compareTime.removeAttribute('data-lift-detail');
    }
    count.disabled = short;
    if (duration) {
      document.getElementById('platform-duration').hidden = !short;
      duration.disabled = !short;
      if (short) duration.dataset.liftDetail = 'Планируемая работа';
      else duration.removeAttribute('data-lift-detail');
    }
    count.setAttribute('aria-invalid', String(!short && !!shifts && !valid));
    // app.js читает значения всех полей с data-lift-detail, включая скрытые.
    count.removeAttribute('data-lift-detail');
    hourly.removeAttribute('data-lift-detail');
    if (short) {
      hourly.dataset.liftDetail = 'Срок';
      result.textContent = compareTime?.checked
        ? 'Запросим два итога с подачей по одному адресу. Для короткого выезда уточним минимальную оплату.'
        : comparing
        ? 'Уточним минимальную оплату и подачу для каждого варианта на указанные часы.'
        : 'Укажите время начала и окончания. Уточним минимальную оплату и подачу.';
    } else if (shifts && !valid) {
      result.textContent = 'Введите целое число смен от 1 до 9999 или оставьте поле пустым.';
    } else {
      if (valid) count.dataset.liftDetail = 'Число смен';
      if (review) {
        result.textContent = conflict ? warning : two?.checked
          ? 'Запросим смету на две машины одновременно. Срок укажите для каждой. Цена по запросу.'
          : yard?.checked ? 'Для проверки въезда и опор нужны размеры площадки и проезда. Цена по запросу.'
          : size?.value.trim() ? 'Размеры, нагрузку и наличие проверим для конкретной машины. Цена по запросу.'
          : basket ? 'Размеры, нагрузку, наличие и стоимость уточним для выбранной люльки.'
          : 'Комплектацию, наличие и цену уточним по заданию. Ставка из таблицы не применяется.';
      } else if (comparing) {
        const [a, b] = pair.split('-');
        const amount = n => rub(n * (valid ? Number(shifts) : 1)) + '\u00a0₽';
        const term = valid ? 'Количество смен — ' + shifts : 'За одну смену';
        const price = metres => metres + ' м — ' + (confirmed.has(metres)
          ? amount(rates.get(metres)) + ' (смена 8 часов)'
          : 'от ' + amount(rates.get(metres)));
        result.textContent = pricedPair
          ? term + '. ' + price(a) + ', ' + price(b) + '. Разница — ' +
            amount(Math.abs(rates.get(a) - rates.get(b))) + '. Без подачи и доплат.'
          : pair === '30-32'
            ? 'Запросим две отдельные сметы на одну машину. Для 30 и 32 м уточним стоимость смены и подачи по адресу.'
            : 'Запросим две отдельные сметы на одну задачу. Цена 50 м по запросу.';
      } else if (!height.selectedOptions[0]?.hasAttribute("data-rate")) {
        result.textContent = 'Выберите высоту для расчёта или запросите подбор.';
      } else if (!rate) {
        result.textContent = 'Для 50 м стоимость смены и подачу уточним по заявке.';
      } else if (option.dataset.shiftHours === '8') {
        result.textContent = 'Смена 8 часов с оператором и топливом без подачи и доплат — ' +
          rub(rate) + '\u00a0₽' + (valid ? ' × ' + shifts + ' = ' + rub(rate * Number(shifts)) + '\u00a0₽.' : '.');
      } else {
        result.textContent = valid
          ? 'Ориентир без подачи и доплат — ' + rub(rate) + '\u00a0₽ × ' + shifts + ' = ' + rub(rate * Number(shifts)) + '\u00a0₽.'
          : 'За смену от ' + rub(rate) + '\u00a0₽ без подачи и доплат.';
      }
      if (!review && classes.includes(45) && [point, floorHeight, reach, load].filter(f => f?.value.trim()).length > 1) {
        result.textContent += ' Сочетание высоты, вылета и нагрузки проверим по диаграмме машины.';
      }
    }
  }
  // Удаление точки вызывает input на скрытом списке внутри route.
  for (const field of [height, count, hourly, compareTime, point, floorHeight, reach, load, boom, basket, size, yard, two, compact, access, route].filter(Boolean)) {
    field.addEventListener('input', update);
    field.addEventListener('change', update);
  }
  // Проверяем до обработчика копирования. Остальные поля по-прежнему необязательны.
  form.addEventListener('submit', event => {
    update();
    if (count.getAttribute('aria-invalid') === 'true') {
      event.preventDefault();
      event.stopImmediatePropagation();
      count.focus();
    }
  }, true);
  window.addEventListener('pageshow', update);
  update();
})();
