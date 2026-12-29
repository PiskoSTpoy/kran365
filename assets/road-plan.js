// Расстояние на плане. Не определяем допустимую рабочую зону по максимумам.
(() => {
  const id = key => document.getElementById(key);
  const plan = id('road-plan');
  const result = id('road-result');
  const apply = id('road-apply');
  const terrain = id('f-platform-terrain');
  const edge = id('f-platform-road-distance');
  const offset = id('f-platform-offset');
  if (!plan || !apply || !terrain || !edge || !offset) return;
  const fields = [...plan.querySelectorAll('input')];
  const metres = value => value.toLocaleString('ru-RU', {maximumFractionDigits: 2});
  function read() {
    const raw = fields.map(field => field.value.trim());
    const values = raw.map(value => /^\d{1,4}([.,]\d{1,2})?$/.test(value) ? Number(value.replace(',', '.')) : NaN);
    if (!values.every(Number.isFinite)) return null;
    const [gap, axis, side] = values;
    const distance = Math.hypot(gap + axis, side);
    return distance ? {gap, distance} : null;
  }
  function update() {
    const data = read();
    apply.hidden = !data;
    if (!data) {
      result.value = fields.some(field => !field.value.trim()) ? 'Заполните все три расстояния.' :
        'Проверьте значения. Нужны неотрицательные числа до 9999,99 м. Все три не могут быть нулевыми.';
      return;
    }
    const {distance} = data;
    const limit = distance > 22 ? 'Расстояние больше максимального вылета обеих моделей в таблице.' :
      distance > 10.7 ? 'Расстояние больше максимального вылета ВЕЛМАШ BA180T SF.' : '';
    result.value = ['От оси до точки по горизонтали ≈ ' + metres(distance) + ' м.', limit,
      'Проверку по высоте и нагрузке выполняют отдельно.'].filter(Boolean).join(' ');
    apply.textContent = edge.value || offset.value ?
      'Заменить расстояния в заявке и сравнить варианты' : 'Перенести расстояния и сравнить два варианта';
  }
  apply.addEventListener('click', event => {
    if (event.defaultPrevented || event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;
    const data = read();
    if (!data) return;
    terrain.selectedIndex = 2;
    terrain.dispatchEvent(new Event('input', {bubbles:true}));
    for (const [field, value] of [[edge, data.gap], [offset, data.distance]]) {
      field.value = metres(value).replace(/\s/g, '');
      field.dispatchEvent(new Event('input', {bubbles:true}));
    }
    update();
  });
  plan.addEventListener('input', update);
  for (const field of [edge, offset]) field.addEventListener('input', update);
  window.addEventListener('pageshow', update);
  update();
  plan.hidden = false;
})();
