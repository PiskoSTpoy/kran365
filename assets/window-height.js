(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const box = get('window-height');
  const point = get('f-platform-height');
  const apply = get('win-apply');
  if (!box || !point || !apply) return;

  let copied = '';
  let estimate = '';
  function updatePoint(value) {
    point.value = value;
    point.dispatchEvent(new Event('input', { bubbles: true }));
    point.dispatchEvent(new Event('change', { bubbles: true }));
  }
  function centimetres(raw) {
    return /^\d{1,3}(?:[.,]\d{1,2})?$/.test(raw)
      ? Math.round(Number(raw.replace(',', '.')) * 100) : NaN;
  }
  function calculate() {
    const [floor, first, step] = ['floor','first','step'].map(s => get('win-' + s).value.trim());
    const base = centimetres(first);
    const pitch = centimetres(step);
    const result = get('win-result');
    estimate = '';
    apply.hidden = true;
    if (!floor || !first || !step) {
      result.textContent = 'Заполните все три поля для оценки высоты.';
      return;
    }
    if (!/^\d{1,3}$/.test(floor) || Number(floor) < 1 || !(base >= 0) || !(pitch > 0)) {
      result.textContent = 'Введите целый номер этажа от 1, высоту от нуля и положительный шаг. Для метров допустимы две цифры после запятой.';
      return;
    }
    const cm = base + (Number(floor) - 1) * pitch;
    if (!cm) {
      result.textContent = 'Точка находится на уровне стоянки. Проверьте высоту первого окна.';
      return;
    }
    estimate = String(cm / 100).replace('.', ',');
    result.textContent = 'Расчётная высота точки работы — ' + estimate + ' м. ' +
      (cm > 2800 ? 'Рабочей высоты 28 м недостаточно.' : 'Возможность подъёма зависит от вылета, нагрузки и рабочей диаграммы.') +
      ' Перед заказом сверьте результат с чертежом или замером.';
    apply.textContent = point.value && point.value !== estimate
      ? 'Заменить высоту точки в заявке на ' + estimate + ' м' : 'Перенести высоту точки работы в заявку';
    apply.hidden = false;
  }
  point.addEventListener('input', () => {
    copied = '';
    calculate();
  });
  box.addEventListener('input', () => {
    if (copied && point.value === copied) updatePoint('');
    calculate();
  });
  apply.addEventListener('click', event => {
    calculate();
    if (!estimate) return event.preventDefault();
    updatePoint(estimate);
    copied = estimate;
    const details = point.closest('details');
    if (details) details.open = true;
    requestAnimationFrame(() => {
      point.focus({preventScroll: true});
      point.scrollIntoView({block: 'center', behavior: 'instant'});
    });
  });
  window.addEventListener('pageshow', calculate);
  box.hidden = false;
  calculate();
})();
