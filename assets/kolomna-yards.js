// Список дворов хранится в текущей вкладке и попадает только в текст заявки.
(() => {
  const id = key => document.getElementById(key);
  const panel = id('ky-panel');
  const form = id('orderForm');
  const summary = id('local-summary');
  const city = id('f-order-area');
  const mode = id('local-mode');
  const model = id('local-lift-class');
  const shifts = id('local-lift-shifts');
  if (!panel || !form || !summary || !city || !mode || !model || !shifts) return;

  const count = id('ky-count');
  const request = id('ky-mode');
  const preference = id('ky-preference');
  const apply = id('ky-apply');
  const hint = id('ky-hint');
  const yards = [...panel.querySelectorAll('fieldset')];
  const local = () => city.value.trim().toLowerCase() === 'коломна';
  const active = () => yards.slice(0, Number(count.value));
  const value = (yard,key) => id(yard.id + '-' + key).value.trim();
  const selected = document.createElement('div');
  selected.id = 'ky-selected';
  selected.className = 'ym-hide-content';
  selected.hidden = true;
  const text = document.createElement('span');
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.id = 'ky-detail';
  detail.dataset.liftDetail = 'Автовышка по дворам Коломны';
  const edit = document.createElement('a');
  edit.href = '#dvory';
  edit.textContent = 'Изменить дворы';
  const remove = document.createElement('button');
  remove.id = 'ky-remove';
  remove.type = 'button';
  remove.textContent = 'Убрать дворы из заявки';
  const notice = document.createElement('p');
  notice.id = 'ky-notice';
  notice.tabIndex = -1;
  notice.hidden = true;
  selected.append(notice,text,detail,edit,remove);
  document.querySelectorAll('[data-local-pick]').forEach(link => {
    link.addEventListener('click', event => {
      if (!detail.value || event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      event.stopImmediatePropagation();
      const pick = link.dataset.localPick;
      const rate = pick ? 'Вышка ' + pick + ' м на ' + (link.dataset.shifts === '2' ? 'две смены' : 'одну смену') : 'Короткий выезд';
      notice.textContent = rate + ' — отдельный расчёт. В заявке остался маршрут по дворам. ' +
        'Чтобы изменить класс вышки, нажмите «Изменить дворы». Для расчёта по таблице уберите дворы из заявки и снова выберите строку.';
      notice.hidden = false;
      notice.focus({preventScroll:true});
      notice.scrollIntoView({block:'center'});
    }, true);
  });
  summary.after(selected);

  function attach(message) {
    notice.hidden = true;
    if (message === detail.value) return;
    text.textContent = detail.value = message;
    selected.hidden = !message;
    model.disabled = shifts.disabled = !!message;
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function clear(yard) {
    yard.querySelectorAll('input').forEach(field => { field.value = ''; });
  }
  function check() {
    if (!local()) return 'В общей заявке выберите город Коломна.';
    for (const yard of active()) {
      const name = yard.querySelector('legend').textContent + '. ';
      if (!value(yard,'address') || !value(yard,'job')) return name + 'Заполните адрес и задачу.';
      for (const field of yard.querySelectorAll('[inputmode="decimal"]')) {
        const raw = field.value.trim();
        if (!raw) continue;
        const n = Number(raw.replace(',', '.'));
        if (!/^\d+(?:[.,]\d+)?$/.test(raw) || (!n && !field.id.endsWith('-distance')))
          return name + field.parentElement.firstChild.textContent.trim() + ' — проверьте число или оставьте поле пустым.';
      }
    }
    return '';
  }
  function refresh() {
    attach('');
    yards.forEach((yard,i) => {
      yard.disabled = yard.hidden = i >= Number(count.value);
      if (yard.hidden) clear(yard);
    });
    const error = check();
    apply.disabled = !!error;
    hint.textContent = error || 'Можно добавить маршрут в заявку. Если измените данные, добавьте его заново.';
  }
  function reset() {
    yards.forEach(clear);
    count.selectedIndex = request.selectedIndex = preference.selectedIndex = 0;
    refresh();
  }
  function line(yard) {
    const parts = [yard.querySelector('legend').textContent + ' — ' + value(yard,'address'),value(yard,'job')];
    for (const [key,label,unit] of [
      ['height','высота',' м'], ['distance','по горизонтали',' м'],
      ['access','въезд',''], ['time','доступ',''], ['hours','на работу',' ч']
    ]) {
      const entry = value(yard,key);
      if (entry) parts.push(label + ' — ' + entry + unit);
    }
    return parts.join('. ');
  }

  // Обработать и выбор по быстрым ссылкам до пересчёта в local-rental.js.
  function guard() {
    if (!local() || !['both','lift'].includes(mode.value)) {
      reset();
    } else if (detail.value) {
      model.value = shifts.value = '';
      request.value = mode.value;
    }
  }
  for (const event of ['input','change']) {
    panel.addEventListener(event, refresh);
    city.addEventListener(event, reset);
    mode.addEventListener(event, guard);
  }
  form.addEventListener('reset',reset);
  document.addEventListener('submit', event => { if (event.target === form) guard(); }, true);
  window.addEventListener('pageshow', () => {
    if (!local()) reset();
    else if (detail.value) guard();
    else refresh();
  });
  remove.addEventListener('click',refresh);
  apply.addEventListener('click', () => {
    if (check()) return refresh();
    mode.value = request.value;
    const lines = active().map(line);
    if (preference.value) lines.push('Желаемый класс вышки — ' + preference.value + ' м. Проверьте, подходит ли он для всех дворов.');
    lines.push('Прошу уточнить класс вышки, график, число смен и стоимость с учётом подачи и переездов.');
    attach(lines.join('\n'));
    mode.dispatchEvent(new Event('change', {bubbles:true}));
    hint.textContent = 'Дворы добавлены. После правок добавьте их заново.';
    summary.focus({preventScroll:true});
    id('order').scrollIntoView({block:'start'});
  });
  // Ссылка из каталога задаёт только начальные пожелания. Не читаем адреса,
  // высоты точек и график из URL и не заменяем введённые данные при возврате.
  if (location.hash === '#dvory-18' && count.value === '1' && !preference.value &&
      !Array.from(panel.querySelectorAll('input')).some(field => field.value)) {
    count.value = '2';
    preference.value = '18';
  }
  panel.hidden = false;
  refresh();
})();
