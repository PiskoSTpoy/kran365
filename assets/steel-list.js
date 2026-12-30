// Локальная ведомость для сметы. Сеть и постоянное хранилище не используются.
(function () {
  'use strict';
  const list = document.getElementById('steel-list');
  const form = document.getElementById('orderForm');
  if (!list || !form) return;

  const template = list.querySelector('template');
  const labels = Array.from(template.content.querySelectorAll('label span'), el => el.textContent);
  const rows = list.querySelector('[data-rows]');
  const summary = list.querySelector('[data-summary]');
  const undo = list.querySelector('[data-undo]');
  const add = list.querySelector('[data-add]');
  const columns = list.querySelector('[data-columns]');
  let removed;

  const preview = document.createElement('details');
  preview.className = 'ym-hide-content';
  const title = document.createElement('summary');
  const detail = document.createElement('textarea');
  detail.readOnly = true;
  detail.rows = 6;
  detail.className = 'input ym-disable-keys';
  detail.setAttribute('aria-label', 'Перечень позиций для расчёта');
  detail.setAttribute('data-lift-detail', 'Ведомость подъёмов');
  const edit = document.createElement('a');
  edit.href = '#vedomost';
  edit.textContent = 'Изменить ведомость';
  preview.append(title, detail, edit);
  form.querySelector('#f-comment').closest('.field').after(preview);

  function values() {
    return Array.from(rows.children, row =>
      Array.from(row.querySelectorAll('input'), el => el.value.trim())
    ).filter(row => row.some(Boolean));
  }

  function sync() {
    const filled = values();
    if (columns) columns.hidden = filled.length > 0 || rows.children.length > 1;
    const text = filled.map((row, i) => {
      const fields = row.map((v, j) => v ? labels[j] + ' — ' + v : '').filter(Boolean);
      return (i + 1) + ') ' + fields.join(' · ');
    }).join('\n');
    if (text !== detail.value) {
      detail.value = text;
      detail.dispatchEvent(new Event('input', { bubbles: true }));
    }
    preview.hidden = !text;
    title.textContent = 'Ведомость в заявке (' + filled.length + ')';
    const status = text ? 'Позиций в заявке — ' + filled.length : 'Можно скачать пустой шаблон.';
    if (summary.textContent !== status) summary.textContent = status;
  }

  function refresh() {
    Array.from(rows.children).forEach((row, i) => {
      row.querySelector('legend').textContent = 'Позиция ' + (i + 1);
      row.querySelector('button').setAttribute('aria-label', 'Убрать строку ' + (i + 1));
    });
    undo.style.display = removed ? '' : 'none';
    undo.hidden = !removed;
    sync();
  }

  function appendRow() {
    const row = template.content.querySelector('fieldset').cloneNode(true);
    row.querySelector('button').addEventListener('click', () => {
      removed = { row, next: row.nextElementSibling };
      row.remove();
      refresh();
      undo.focus();
    });
    rows.append(row);
    refresh();
    return row;
  }

  if (columns) columns.querySelector('[data-add-columns]').addEventListener('click', () => {
    if (values().length || rows.children.length > 1) return;
    const first = rows.firstElementChild || appendRow();
    for (const [i, row] of [first, appendRow(), appendRow()].entries()) {
      const fields = row.querySelectorAll('input');
      fields[0].value = i < 2 ? 'Колонна' : 'Ферма';
      fields[7].placeholder = ['Первый ряд', 'Второй ряд', 'Пролёт фермы'][i];
    }
    sync();
    first.querySelector('input').focus();
  });
  rows.addEventListener('input', sync);
  add.addEventListener('click', () => appendRow().querySelector('input').focus());
  undo.addEventListener('click', () => {
    const { row, next } = removed;
    rows.insertBefore(row, next);
    removed = null;
    refresh();
    row.querySelector('input').focus();
  });

  function csvCell(value) {
    // Значения из полей открываются в таблицах как текст, а не формулы.
    const safe = /^[=+@\-\t\r\n]/.test(value) ? "'" + value : value;
    return '"' + safe.replace(/"/g, '""') + '"';
  }

  list.querySelector('[data-save]').addEventListener('click', () => {
    const data = values();
    if (!data.length) data.push(labels.map(() => ''));
    const csv = [labels, ...data].map(row => row.map(csvCell).join(';')).join('\r\n');
    const url = URL.createObjectURL(new Blob(['\uFEFF', csv], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'kran365-vedomost.csv';
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  });

  appendRow();
  list.hidden = false;

  // Расчёт хранится в этой вкладке.
  const budget = document.getElementById('steel-controls') || document.getElementById('steel-budget');
  if (!budget) return;
  const stages = Array.from(budget.querySelectorAll('[data-stage]'), stage => ({
    get label() { return stage.querySelector('legend').textContent; },
    crane: stage.querySelector('select'),
    shifts: stage.querySelector('input')
  }));
  const answer = budget.querySelector('[data-budget-result]');
  const sheet = document.createElement('div');
  sheet.className = 'ym-hide-content';
  const quote = document.createElement('textarea');
  quote.className = 'input ym-disable-keys';
  quote.rows = 4;
  quote.readOnly = true;
  quote.setAttribute('aria-label', 'Смены по этапам для проверки');
  quote.setAttribute('data-lift-detail', 'Ориентир по сменам без подачи');
  const back = document.createElement('a');
  back.href = '#steel-budget';
  back.textContent = 'Изменить расчёт смен';
  sheet.append(quote, back);
  preview.after(sheet);

  function rub(x) {
    return x.toLocaleString('ru-RU') + ' ₽';
  }
  const joint = budget.querySelector('[data-joint-shift]');
  const jointPanel = budget.querySelector('[data-joint-panel]');
  const jointCrane = jointPanel && jointPanel.querySelector('select');

  // Для каждого этапа своя карточка. Цена и свободные поля остаются в исходной вкладке.
  const area = document.getElementById('f-order-area');
  const towns = new Set(Array.from(area?.list?.options || [], o => o.value));
  const cards = new Map();
  const ktp = labels.includes('Масса одного места, т');
  for (const panel of ktp ? [] : budget.querySelectorAll('[data-stage], [data-joint-panel]')) {
    const link = document.createElement('a');
    link.target = '_blank';
    link.rel = 'noopener';
    const repeat = link.cloneNode(false);
    repeat.dataset.stageRepeat = '';
    repeat.textContent = 'Рассчитать с повторным выездом';
    repeat.style.cssText = 'display:block;margin-top:8px';
    link.dataset.stageCard = '';
    link.hidden = true;
    panel.append(link);
    cards.set(panel.querySelector('select'), {link, repeat});
  }
  const cardNote = document.createElement('small');
  cardNote.hidden = true;
  answer.before(cardNote);

  function updateCards(items, allowed) {
    if (!cards.size) return;
    for (const {link, repeat} of cards.values()) {
      repeat.removeAttribute('href');
      link.hidden = true;
      link.removeAttribute('href');
      link.removeAttribute('aria-label');
      link.textContent = '';
    }
    let shown = false;
    let extended = false;
    const town = area?.value.trim();
    if (allowed) for (const {crane, shifts, label} of items) {
      const tonnes = crane.selectedOptions[0]?.dataset.tonnes;
      if (!tonnes) continue;
      const count = shifts ? shifts.value.trim() : '1';
      if (+count > 60) {
        extended = true;
        continue;
      }
      if (!/^[1-9]\d?$/.test(count)) continue;
      const params = new URLSearchParams({shifts:count});
      if (towns.has(town)) params.set('place', town);
      const {link, repeat} = cards.get(crane);
      link.href = '/avtokrany/' + tonnes + '-tonn/#stoimost-arendy-za-smenu?' + params;
      link.textContent = 'Рассчитать подачу автокрана ' + tonnes + ' т на ' + count + ' ' +
        ({one:'смену', few:'смены', many:'смен'}[new Intl.PluralRules('ru').select(+count)]);
      link.setAttribute('aria-label', label + '. ' + link.textContent + ' в новой вкладке');
      link.hidden = false;
      // Отдельный вариант для этого этапа. Число оплачиваемых выездов вводят в карточке.
      if (+count > 1) {
        repeat.href = link.href + '&night=return';
        repeat.setAttribute('aria-label', label + '. ' + repeat.textContent + ' в новой вкладке');
        if (!repeat.isConnected) link.after(repeat);
      }
      shown = true;
    }
    for (const {repeat} of cards.values()) {
      if (!repeat.hasAttribute('href')) repeat.remove();
    }
    cardNote.hidden = !shown && !extended;
    cardNote.textContent = (shown ? 'В новой вкладке откроется расчёт только для этого крана' +
      (towns.has(town) ? ' с выбранным местом подачи' : '') + '. Ведомость и адрес останутся здесь. ' : '') +
      (extended ? 'Если этап дольше 60 смен, запросите расчёт подачи в заявке на этой странице.' : '');
  }
  area?.addEventListener('input', calculate);
  area?.addEventListener('change', calculate);

  const operation = document.getElementById('f-roof-operation');
  const work = document.getElementById('roof-work');
  const lift = document.getElementById('roof-lift');
  const term = document.getElementById('roof-lift-shifts');
  const point = document.getElementById('roof-lift-point');
  const liftFields = !!(lift && term && point);
  const liftSpecs = Array.from(budget.querySelectorAll('[data-lift-spec]'));
  const liftDistances = ['roof-lift-distance', 'roof-lift-other'].map(id => document.getElementById(id));
  const roof = !!(operation && work && liftFields);
  const batch = budget.querySelector('#steel-batch');
  const share = budget.querySelector('[data-batch-result]');
  const pieces = budget.querySelector('#steel-pieces');
  const unitShare = budget.querySelector('[data-pieces-result]');
  const deduction = budget.querySelector('#steel-deduction');
  const threshold = budget.querySelector('[data-deduction-result]');
  const saved = new Map();
  let mode;

  function setTask(source) {
    const next = source.value;
    work.value = operation.value = next;
    const key = next || 'Подъём оборудования';
    if (key === mode) return;
    if (mode) {
      saved.set(mode, {
        stages: stages.map(s => [s.crane.value, s.shifts.value]),
        joint: joint.checked,
        crane: jointCrane.value
      });
    }
    mode = key;
    const prior = saved.get(mode);
    const [one, two, hint] = mode === 'Спуск оборудования'
      ? ['Спуск с кровли', 'Погрузка на машину', 'Если кран ставит груз с крыши сразу на машину, заполните только спуск.']
      : mode === 'Замена оборудования'
      ? ['Спуск старого блока', 'Подъём нового блока', 'Если обе операции выполняет один кран за смену, отметьте общую смену. Укажите массу каждого блока в ведомости.']
      : ['Разгрузка на объекте', 'Подъём на кровлю', 'При подаче с машины прямо на крышу заполните только подъём.'];
    document.getElementById('roof-help').textContent = hint;
    stages.forEach((stage, i) => {
      stage.crane.closest('fieldset').querySelector('legend').textContent = i ? two : one;
      stage.crane.value = prior?.stages[i][0] || '';
      stage.shifts.value = prior?.stages[i][1] || '';
    });
    joint.checked = !!prior?.joint;
    jointCrane.value = prior?.crane || '';
  }
  if (roof) {
    work.replaceChildren(...Array.from(operation.options, o => o.cloneNode(true)));
    const down = document.getElementById('roof-down');
    if (down) {
      // Оставляем данные в форме при смене задачи. В заявку попадают только видимые условия.
      const groups = [down, ...['f-receive', 'f-install'].map(id => document.getElementById(id).closest('.field'))];
      const labelsByField = new Map(groups.flatMap(group =>
        Array.from(group.querySelectorAll('[data-lift-detail]'), field => [field, field.dataset.liftDetail])));
      function showRoute() {
        const lower = operation.value === 'Спуск оборудования';
        const swap = operation.value === 'Замена оборудования';
        for (const group of groups) {
          const active = group === down ? lower || swap : !lower;
          group.hidden = !active;
          group.style.display = active ? '' : 'none';
          for (const field of group.querySelectorAll('input')) {
            if (active) field.dataset.liftDetail = labelsByField.get(field);
            else delete field.dataset.liftDetail;
          }
        }
      }
      document.querySelectorAll('[data-roof-task]').forEach(link => {
        link.addEventListener('click', event => {
          if (event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
          operation.value = link.dataset.roofTask;
          operation.dispatchEvent(new Event('input', {bubbles:true}));
        });
      });
      for (const event of ['input', 'change']) operation.addEventListener(event, showRoute);
      window.addEventListener('pageshow', showRoute);
      showRoute();
    }
    setTask(operation);
    work.addEventListener('input', () => {
      setTask(work);
      operation.dispatchEvent(new Event('input', {bubbles:true}));
    });
    for (const event of ['change', 'input']) {
      operation.addEventListener(event, () => { setTask(operation); calculate(); });
    }
  }

  function addLift(lines, warnings) {
    const enabled = !!lift.value;
    document.getElementById('roof-lift-term').hidden = !enabled;
    document.getElementById('roof-lift-site').hidden = !enabled;
    if (!enabled) return 0;
    const rate = Number(lift.selectedOptions[0].dataset.rate);
    const count = Number(term.value);
    const name = lift.value === 'match' ? 'Автовышка, нужен подбор' : 'Автовышка ' + lift.value + ' м';
    const length = count ? 'смен — ' + count : term.value === 'hours' ? 'несколько часов' : 'срок уточнить';
    const details = liftSpecs.filter(field => field.value.trim())
      .map(field => field.dataset.liftSpec + ' — ' + field.value.trim());
    if (point.value.trim()) details.unshift('Место и время работы вышки — ' + point.value.trim());
    if (liftDistances.every(field => field && field.value.trim())) {
      details.push('Сравнить две стоянки для вышки по рабочей диаграмме и стоимости выезда');
    }
    const location = details.length ? '. ' + details.join('. ') : '';
    const draft = name + ', ' + length + location;
    if (!rate || !count) {
      warnings.push('Для вышки уточним ' + (!term.value ? 'срок и цену.' : 'стоимость по заявке.'));
      lines.push({draft});
      return 0;
    }
    const amount = count * rate;
    const priced = name + (lift.value === '28' ? ' по 8 часов' : '') + ' — ' + count + ' × ' + rub(rate) + ' = ' + rub(amount) + location;
    lines.push({draft, priced});
    return amount;
  }

  // Проверяем только превышение номинала. Меньшая масса не подтверждает работу на вылете.
  const loadField = document.getElementById('f-lift-mass');
  function readKg(value) {
    const match = /^(\d{1,3}(?:[ \u00a0\u202f]\d{3})+|\d+)(?:[.,](\d{1,2}))?\s*(?:кг)?$/i.exec(value);
    return match ? Number(match[1].replace(/\s/g, '') + '.' + (match[2] || '0')) : NaN;
  }
  function massWarning(items, together) {
    const limits = items.map(({crane}) => crane.value ?
      parseInt(crane.selectedOptions[0].text, 10) * 1000 : 0);
    const chosen = limits.filter(Boolean);
    if (!chosen.length) return '';
    const replacement = mode === 'Замена оборудования' && !together;

    function check(label, weight, stage) {
      const limit = stage === undefined ? Math.min(...chosen) : limits[stage];
      if (!limit) return '';
      if (!weight || !Number.isFinite(weight)) return label + (roof ? '. Уточните массу в килограммах.' : '. Уточните массу в тоннах.');
      if (weight <= limit) return '';
      if (stage === undefined && (replacement || weight <= Math.max(...chosen))) {
        return label + '. Уточните, к какому этапу относится груз, и проверьте класс крана.';
      }
      return label + '. Масса больше номинала выбранного крана. Нужен подбор по заявке.';
    }

    // Ведомость на кровле заполняется в кг, на монтаже — в тоннах.
    const weightKg = raw => {
      if (roof) return readKg(raw);
      const match = /^(\d+)(?:[.,](\d{1,3}))?\s*(?:т|тонн[аы]?)?$/i.exec(raw);
      return match ? Number(match[1]) * 1000 + Number((match[2] || '').padEnd(3, '0')) : NaN;
    };
    const single = loadField.value.trim();
    const issue = single && check('Груз с оснасткой', weightKg(single));
    if (issue) return issue;
    const massIndex = labels.indexOf(roof ? 'Масса одного места, кг' : ktp ? 'Масса одного места, т' : 'Масса одного элемента, т');
    const gearIndex = labels.indexOf(roof ? 'Масса оснастки, кг' : ktp ? 'Оснастка и её масса, т' : 'Масса оснастки, т');
    if (massIndex < 0 || gearIndex < 0) return 'Проверьте массу груза и оснастки в ведомости.';
    for (const row of rows.children) {
      const fields = row.querySelectorAll('input');
      const cargo = fields[massIndex].value.trim();
      const gear = fields[gearIndex].value.trim();
      if (!cargo && !gear) continue;
      // Для замены в ведомости предложены две точные подписи. Текст других строк не угадываем.
      const name = fields[0].value.trim().toLowerCase().replace(/ё/g, 'е');
      let stage;
      if (replacement && name === 'спуск старого') stage = 0;
      if (replacement && name === 'подъем нового') stage = 1;
      const kilograms = weightKg(cargo);
      const warning = check(row.querySelector('legend').textContent,
        kilograms ? kilograms + (gear ? weightKg(gear) : 0) : NaN, stage);
      if (warning) return warning;
    }
    return '';
  }
  loadField.addEventListener('input', calculate);
  detail.addEventListener('input', calculate);

  function calculate() {
    const together = !!(joint && joint.checked);
    if (jointPanel) jointPanel.hidden = !together;
    for (const stage of stages) stage.crane.closest('fieldset').hidden = together;
    const items = together ? [{
      label: 'Общая смена (' + stages.map(s => s.label).join(' и ') + ')',
      crane: jointCrane,
      shifts: null
    }] : stages;
    let total = 0;
    let fixedCrane = !!columns;
    const warnings = [];
    const lines = [];
    items.forEach(({ label, crane, shifts }) => {
      const count = shifts ? shifts.value.trim() : '1';
      const used = !!(crane.value || count);
      const valid = /^[1-9]\d{0,2}$/.test(count);
      crane.setAttribute('aria-invalid', String(used && !crane.value));
      if (shifts) shifts.setAttribute('aria-invalid', String(used && !valid));
      if (!used) return;
      const model = crane.value ? crane.selectedOptions[0].text : 'класс крана уточнить';
      const time = valid ? 'полных смен — ' + count : 'число смен уточнить';
      const fixed = columns && crane.selectedOptions[0]?.dataset.tonnes === '25';
      if (!fixed) fixedCrane = false;
      const line = label + ', ' + model + (fixed ? ' (дорожный, 8 часов)' : '');
      if (!crane.value || !valid) {
        const missing = [];
        if (!crane.value) missing.push('выберите класс крана');
        if (!valid) missing.push('укажите от 1 до 999 полных смен');
        warnings.push(label + ' — ' + missing.join(', ') + '.');
        lines.push({ draft: line + ', ' + time });
        return;
      }
      const amount = Number(count) * Number(crane.value);
      total += amount;
      lines.push({
        draft: line + ', ' + time,
        priced: line + ' — ' + count + ' × ' + rub(Number(crane.value)) + ' = ' + rub(amount)
      });
    });
    // При расчёте по этапам заменяем только срок из города. Ручной график сохраняем.
    const period = roof && document.getElementById('f-lift-window');
    if (period && period.dataset.routePeriod) {
      const explicit = together || stages.some(s => s.shifts.value.trim());
      period.value = explicit ? '' : period.dataset.routePeriod;
    }
    const hasCrane = lines.length > 0;
    const hasLift = liftFields && !!lift.value;
    budget.dataset.rentalMode = hasLift ? (hasCrane ? 'both' : 'lift') : (hasCrane ? 'crane' : '');
    const craneCost = total;
    const massIssue = hasCrane && massWarning(items, together);
    updateCards(items, hasCrane && !warnings.length && !massIssue);
    if (liftFields) total += addLift(lines, warnings);
    if (massIssue) {
      warnings.unshift(massIssue);
      lines.push({draft: massIssue});
    }
    const ready = total > 0 && !warnings.length;
    if (roof) {
      const swap = mode === 'Замена оборудования';
      const same = together || stages.every(stage => stage.shifts.value.trim() === '1' &&
        stage.crane.value === stages[0].crane.value);
      const crane = same && swap && hasCrane ? items[0].crane.selectedOptions[0] : null;
      budget.dispatchEvent(new CustomEvent('roof-visits', {detail: {
        swap, ready, tonnes: crane?.dataset.tonnes, rate: Number(crane?.value) || 0
      }}));
    }
    const costLabel = hasLift
      ? (hasCrane ? 'Кран и вышка вместе от ' : 'Только вышка от ')
      : (together ? 'За общую смену от ' : 'За смены от ');
    const fixedOnly = (!hasCrane || fixedCrane) && (!hasLift || lift.value === '28');
    const result = (fixedOnly ? costLabel.replace(/от $/, '— ') : costLabel) + rub(total) + ' без подачи и дополнительных работ.';
    let message = ready ? lines.map(x => x.priced).concat(result).join('\n') :
      lines.map(x => x.draft).join('\n');
    if (batch && share) {
      const raw = batch.value.trim();
      const tonnes = Number(raw.replace(',', '.'));
      const valid = /^\d{1,8}([,.]\d{1,3})?$/.test(raw) && tonnes > 0;
      batch.setAttribute('aria-invalid', String(!!raw && !valid));
      let note = '';
      if (raw && !valid) note = 'Введите массу в тоннах больше нуля, до трёх знаков после запятой.';
      else if (raw && (!ready || !hasCrane)) note = 'Для расчёта на тонну заполните смены крана и проверьте выбранные сроки.';
      else if (raw) {
        const perTonne = (craneCost / tonnes).toLocaleString('ru-RU', {maximumFractionDigits: 2});
        note = 'На партию ' + tonnes.toLocaleString('ru-RU') + (fixedCrane ? ' т аренда крана — ' : ' т аренда крана от ') +
          rub(craneCost) + ', примерно ' + perTonne + ' ₽/т без вышки, подачи и монтажных работ.';
        message += '\n' + note;
      }
      share.hidden = !note;
      share.textContent = note;
      if (pieces && unitShare) {
        const amount = pieces.value.trim();
        const ok = /^[1-9]\d{0,6}$/.test(amount);
        pieces.setAttribute('aria-invalid', String(!!amount && !ok));
        let info = '';
        if (amount && !ok) info = 'Введите целое число деталей от 1.';
        else if (amount && (!ready || !hasCrane)) info = 'Для расчёта на деталь проверьте класс крана и число смен.';
        else if (amount) {
          const cost = (craneCost / Number(amount)).toLocaleString('ru-RU', {maximumFractionDigits: 2});
          info = 'Деталей в партии — ' + amount + '. Доля аренды крана на деталь ' +
            (fixedCrane ? '≈ ' : 'ориентировочно от ') + cost + ' ₽ без вышки, подачи и монтажа.';
          message += '\n' + info;
        }
        unitShare.textContent = info;
        unitShare.hidden = !info;
      }
      if (deduction && threshold) {
        const value = deduction.value.trim();
        const cut = Number(value.replace(',', '.'));
        const ok = /^\d{1,8}([,.]\d{1,2})?$/.test(value) && cut > 0;
        deduction.setAttribute('aria-invalid', String(!!value && !ok));
        let info = 'Введите разницу в цене за тонну.';
        if (value && !ok) info = 'Укажите положительную сумму в рублях с точностью до копеек.';
        else if (ok && (!valid || !ready || !hasCrane)) info = 'Укажите массу партии и проверьте смены автокрана.';
        else if (ok) {
          const margin = Math.round(tonnes * cut * 100) / 100 - craneCost;
          const prefix = fixedCrane ? '' : 'По ориентиру стоимости смен. ';
          info = prefix + (margin > 0
            ? 'Если подача и все доплаты вместе меньше ' + rub(margin) + ', отдельная аренда дешевле. При равенстве расходы одинаковы.'
            : margin === 0 ? 'Стоимость смен равна снижению сметы. Любая доплата сделает отдельную аренду дороже.'
            : 'Отдельная аренда уже дороже на ' + rub(-margin) + ' без подачи и доплат.');
        }
        threshold.textContent = info;
      }
    }
    sheet.hidden = !message;
    quote.setAttribute('data-lift-detail', ready ? (fixedOnly ? 'Смены по 8 часов без подачи' : 'Ориентир по сменам без подачи') : 'Этапы для уточнения');
    if (quote.value !== message) {
      quote.value = message;
      quote.dispatchEvent(new Event('input', { bubbles: true }));
    }
    answer.textContent = ready ? result + ' Расчёт добавлен в заявку.' :
      (warnings.length ? warnings.join(' ') + ' Этапы добавлены в заявку без итоговой цены.' :
        'Стоимость смен появится здесь и в заявке.');
  }
  budget.addEventListener('input', event => {
    if (event.target === joint && joint.checked) {
      const selected = new Set(stages.map(s => s.crane.value).filter(Boolean));
      jointCrane.value = selected.size === 1 ? [...selected][0] : '';
    }
    calculate();
  });
  budget.querySelector('[data-reset-budget]').addEventListener('click', () => {
    if (batch) batch.value = '';
    if (pieces) pieces.value = '';
    if (deduction) deduction.value = '';
    if (liftFields) {
      saved.clear();
      lift.value = term.value = point.value = '';
      liftSpecs.forEach(field => { field.value = ''; });
    }
    stages.forEach(({ crane, shifts }) => { crane.value = ''; shifts.value = ''; });
    if (joint) joint.checked = false;
    if (jointCrane) jointCrane.value = '';
    calculate();
    stages[0].crane.focus();
  });
  if (liftFields) {
    form.addEventListener('submit', calculate, true);
    window.addEventListener('pageshow', () => { if (roof) setTask(operation); calculate(); });
  }
  calculate();
  budget.hidden = false;
})();
