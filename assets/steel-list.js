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

  // Расчёт хранится в этой вкладке. Поля ведомости и расчёта независимы.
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

  const operation = document.getElementById('f-roof-operation');
  const work = document.getElementById('roof-work');
  const lift = document.getElementById('roof-lift');
  const term = document.getElementById('roof-lift-shifts');
  const point = document.getElementById('roof-lift-point');
  const liftFields = !!(lift && term && point);
  const roof = !!(operation && work && liftFields);
  const batch = budget.querySelector('#steel-batch');
  const share = budget.querySelector('[data-batch-result]');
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
    const location = point.value.trim() ? '. Место и время работы вышки — ' + point.value.trim() : '';
    const draft = name + ', ' + length + location;
    if (!rate || !count) {
      warnings.push('Для вышки уточним ' + (!term.value ? 'срок и цену.' : 'стоимость по заявке.'));
      lines.push({draft});
      return 0;
    }
    const amount = count * rate;
    const priced = name + ' — ' + count + ' × ' + rub(rate) + ' = ' + rub(amount) + location;
    lines.push({draft, priced});
    return amount;
  }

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
      const line = label + ', ' + model;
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
    const hasCrane = lines.length > 0;
    const hasLift = liftFields && !!lift.value;
    budget.dataset.rentalMode = hasLift ? (hasCrane ? 'both' : 'lift') : (hasCrane ? 'crane' : '');
    const craneCost = total;
    if (liftFields) total += addLift(lines, warnings);
    const ready = total > 0 && !warnings.length;
    const costLabel = hasLift
      ? (hasCrane ? 'Кран и вышка вместе от ' : 'Только вышка от ')
      : (together ? 'За общую смену от ' : 'За смены от ');
    const result = costLabel + rub(total) + ' без подачи и дополнительных работ.';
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
        note = 'На партию ' + tonnes.toLocaleString('ru-RU') + ' т аренда крана от ' +
          rub(craneCost) + ', примерно ' + perTonne + ' ₽/т без вышки, подачи и монтажных работ.';
        message += '\n' + note;
      }
      share.hidden = !note;
      share.textContent = note;
    }
    sheet.hidden = !message;
    quote.setAttribute('data-lift-detail', ready ? 'Ориентир по сменам без подачи' : 'Этапы для уточнения');
    if (quote.value !== message) {
      quote.value = message;
      quote.dispatchEvent(new Event('input', { bubbles: true }));
    }
    answer.textContent = ready ? result + ' Расчёт добавлен в заявку.' :
      (warnings.length ? warnings.join(' ') + ' Этапы добавлены в заявку без итоговой цены.' :
        'Стоимость смен появится здесь и в заявке.');
  }
  budget.addEventListener('input', event => {
    if (event.target === joint && joint.checked && !jointCrane.value) {
      const selected = new Set(stages.map(s => s.crane.value).filter(Boolean));
      jointCrane.value = selected.size === 1 ? [...selected][0] : '';
    }
    calculate();
  });
  budget.querySelector('[data-reset-budget]').addEventListener('click', () => {
    if (batch) batch.value = '';
    if (liftFields) {
      saved.clear();
      lift.value = term.value = point.value = '';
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
