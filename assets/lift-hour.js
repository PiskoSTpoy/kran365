// Короткий выезд. Условия сторонней сметы остаются только в расчёте на странице.
(() => {
  const byId = id => document.getElementById(id);
  const form = byId('orderForm');
  const short = byId('f-platform-short');
  const duration = byId('f-platform-duration');
  const shifts = byId('f-platform-shifts');
  const compare = byId('f-short-compare');
  const panel = byId('hour-calc');
  const start = byId('hour-start');
  const end = byId('hour-end');
  const pause = byId('hour-break');
  const minimum = byId('hour-minimum');
  const result = byId('hour-result');
  const apply = byId('hour-apply');
  if (!form || !short || !duration || !shifts || !compare || !panel ||
      !start || !end || !pause || !minimum || !result || !apply) return;

  const change = el => el.dispatchEvent(new Event('change', {bubbles: true}));
  function compareShift() {
    if (short.checked && !compare.disabled && !compare.checked) {
      compare.checked = true;
      change(compare);
    }
  }

  // platform-order.js уже восстановил город и явно переданные часы или смены.
  window.addEventListener('pageshow', event => {
    if (event.persisted) return;
    if (!short.checked && !shifts.value.trim()) {
      short.checked = true;
      duration.selectedIndex = 1;
      change(short);
    }
    compareShift();
  });
  window.addEventListener('hashchange', () => {
    if (/[#?&]hours=[0-7](&|$)/.test(location.hash)) compareShift();
  });

  const field = document.createElement('div');
  field.className = 'field ym-hide-content';
  field.hidden = true;
  const label = document.createElement('label');
  label.htmlFor = 'f-hour-window';
  label.textContent = 'Время на объекте';
  const detail = document.createElement('textarea');
  detail.className = 'input ym-disable-keys';
  detail.id = label.htmlFor;
  detail.readOnly = true;
  detail.rows = 3;
  detail.dataset.liftDetail = label.textContent;
  field.append(label, detail);
  byId('platform-duration').after(field);

  function clearWindow() {
    if (!detail.value) return;
    detail.value = '';
    field.hidden = true;
    detail.dispatchEvent(new Event('input', {bubbles: true}));
  }
  for (const el of [duration, shifts, short]) {
    el.addEventListener('input', clearWindow);
    el.addEventListener('change', clearWindow);
  }
  form.addEventListener('reset', clearWindow);

  function time(minutes) {
    const hours = Math.floor(minutes / 60);
    const rest = minutes % 60;
    if (!hours) return rest + ' мин';
    return hours + ' ч' + (rest ? ' ' + rest + ' мин' : '');
  }

  function calculate() {
    function invalid(message) {
      result.textContent = message;
      apply.disabled = true;
      return null;
    }
    if (!start.value || !end.value) return invalid('Укажите время начала и окончания работ.');
    const span = (end.valueAsNumber - start.valueAsNumber) / 60000;
    if (!start.validity.valid || !end.validity.valid || !Number.isInteger(span) || span <= 0) {
      return invalid('Начало и окончание должны быть в один день. Укажите окончание позже начала.');
    }
    const gap = pause.value ? pause.valueAsNumber : 0;
    if (!pause.validity.valid || !Number.isInteger(gap) || gap < 0 || gap >= span) {
      return invalid('Перерыв укажите в целых минутах. Он должен быть короче времени на объекте.');
    }
    const hours = minimum.value ? minimum.valueAsNumber : 0;
    if (!minimum.validity.valid || (minimum.value && (hours <= 0 || !Number.isSafeInteger(hours * 2)))) {
      return invalid('Укажите минимум оплаты в часах с шагом 0,5 в пределах поля или оставьте его пустым.');
    }
    const summary = 'Окно ' + time(span) + '. Работа ' + time(span - gap) + '. Перерыв ' + time(gap) + '.';
    const comparison = hours
      ? ' Если оплачивается всё окно с перерывом, без округления и с минимумом ' + time(hours * 60) +
        ', к оплате ' + time(Math.max(span, hours * 60)) + '.'
      : '';
    result.textContent = summary + comparison;
    apply.disabled = false;
    return {span, summary};
  }

  for (const el of [start, end, pause, minimum]) {
    el.addEventListener('input', () => {
      if (el !== minimum && detail.value) {
        clearWindow();
        duration.selectedIndex = 0;
        change(duration);
      }
      calculate();
    });
  }
  apply.addEventListener('click', () => {
    const data = calculate();
    if (!data) return;
    short.checked = true;
    // Сохраняем полное окно. Дробные часы и длинный выезд согласуем по графику.
    duration.selectedIndex = data.span <= 240 && data.span % 60 === 0 ? data.span / 60 : 0;
    change(short);
    compareShift();
    detail.value = start.value + '–' + end.value + '. ' + data.summary;
    field.hidden = false;
    detail.dispatchEvent(new Event('input', {bubbles: true}));
    detail.focus({preventScroll: true});
    detail.scrollIntoView({block: 'center'});
  });
  calculate();
  panel.hidden = false;
})();
