(() => {
  'use strict';
  const id = key => document.getElementById(key);
  const box = id('dp-plan');
  const apply = id('dp-apply');
  const result = id('dp-result');
  const detail = id('dp-detail');
  const short = id('f-platform-short');
  const compare = id('f-short-compare');
  const place = id('f-platform-place');
  const duration = id('f-platform-duration');
  if (!box || !apply || !result || !detail || !short || !compare || !place || !duration) return;
  const fields = ['start','end','setup','exit','moves','unit','count'].map(k => id('dp-' + k));
  const notify = el => el.dispatchEvent(new Event('change', {bubbles:true}));
  function clear() {
    if (!detail.value) return;
    id('dp-request').hidden = true;
    id('dp-summary').textContent = detail.value = '';
    detail.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function preview() {
    apply.disabled = true;
    if (fields.some(el => !el.validity.valid)) {
      result.textContent = 'Заполните часы въезда и выезда, минуты и количество светильников целыми числами.';
      return;
    }
    const [start, end, setup, exit, moves, unit, count] = fields.map(el => el.valueAsNumber);
    const windowMinutes = (end - start) / 60000;
    if (windowMinutes <= 0) {
      result.textContent = 'Выезд должен быть позже въезда в тот же день.';
      return;
    }
    const available = windowMinutes - setup - exit - moves;
    const spare = available - count * unit;
    const done = Math.max(0, Math.min(count, Math.floor(available / unit)));
    const balance = spare < 0 ? 'Не хватает ' + (-spare) + ' мин.' :
      spare ? 'Запас ' + spare + ' мин.' : 'Время рассчитано без запаса.';
    result.textContent = 'На замену остаётся ' + Math.max(0, available) + ' мин. По плану успеете ' +
      done + ' из ' + count + '. ' + balance;
    if (windowMinutes >= 480) {
      result.textContent += ' При доступе от восьми часов запросите смену в форме ниже.';
      return;
    }
    apply.disabled = false;
    return 'Доступ ' + fields[0].value + '–' + fields[1].value + '. Подготовка ' + setup +
      ' мин, перестановки ' + moves + ' мин, выезд ' + exit + ' мин. Нужно заменить ' +
      count + ' шт. по ' + unit + ' мин. ' + result.textContent;
  }
  function update() {
    const attached = !!detail.value;
    clear();
    preview();
    if (attached) result.textContent += ' График изменён. Перенесите его в заявку ещё раз.';
  }
  box.addEventListener('input', update);
  id('dp-example').addEventListener('click', () => {
    const example = ['08:00','10:00','30','20','10','15','6'];
    fields.forEach((el, n) => { el.value = example[n]; });
    update();
  });
  apply.addEventListener('click', () => {
    const plan = preview();
    if (!plan) return;
    const machine = id('f-platform-class');
    if (id('f-platform-two')?.checked || machine.selectedOptions[0]?.dataset.pair) {
      result.textContent += ' Для сравнения сроков выберите одну вышку или подбор по задаче.';
      machine.focus();
      return;
    }
    short.checked = true;
    notify(short);
    if (compare.disabled) return;
    compare.checked = true;
    notify(compare);
    duration.value = '';
    notify(duration);
    detail.value = plan;
    id('dp-summary').textContent = plan;
    id('dp-request').hidden = false;
    detail.dispatchEvent(new Event('input', {bubbles:true}));
    machine.focus({preventScroll:true});
    id('dp-request').scrollIntoView({block:'center'});
  });
  id('dp-clear').addEventListener('click', clear);
  place.addEventListener('input', clear);
  place.addEventListener('change', clear);
  duration.addEventListener('change', clear);
  short.addEventListener('change', clear);
  id('orderForm').addEventListener('reset', clear);
  box.hidden = false;
})();
