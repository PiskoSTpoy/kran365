// Расчёт смен по графику заказчика. Класс крана не выводим из числа плит.
(() => {
  const el = id => document.getElementById(id);
  const panel = el('road-estimate');
  const request = el('road-request');
  const selection = el('road-selection');
  if (!panel || !request || !selection) return;
  const rate = Number(panel.dataset.rate);
  if (!Number.isSafeInteger(rate * 60) || rate <= 0 || !Number.isInteger(rate)) return;
  const marks = ['ПДН-14', 'ПДН 2-3', '1П30-18-30', '2П30.18-30', 'ПАГ-14', 'Другая марка'];
  panel.innerHTML = `
    <div class="road-grid">
      <div class="field"><label for="road-mark">Марка плит</label>
        <select class="input" id="road-mark"><option value="">Выберите марку</option></select></div>
      <div class="field"><label for="road-count">Всего плит</label>
        <input class="input" id="road-count" type="number" inputmode="numeric" min="1" step="1"></div>
      <div class="field"><label for="road-stack">Из них через штабель</label>
        <input class="input" id="road-stack" type="number" inputmode="numeric" min="0" step="1" aria-describedby="road-hint"></div>
      <div class="field"><label for="road-shifts">Смен по графику (1–60)</label>
        <input class="input" id="road-shifts" type="number" inputmode="numeric" min="1" max="60" step="1"></div>
    </div>
    <p id="road-hint">Если все плиты укладывают с машины, укажите 0 в поле «Из них через штабель». Каждая плита с промежуточной разгрузкой требует одного дополнительного подъёма.</p>
    <label class="road-check"><input type="checkbox" id="road-25">Условно рассчитать стоимость для дорожного автокрана 25 т</label>
    <p id="road-result" role="status"></p>
    <button type="button" class="btn btn--primary" id="road-apply">Перенести в заявку</button>`;
  const mark = el('road-mark'), count = el('road-count'), stack = el('road-stack');
  const shifts = el('road-shifts'), crane = el('road-25');
  const result = el('road-result'), apply = el('road-apply');
  for (const name of marks) mark.add(new Option(name, name));

  const note = document.createElement('span');
  note.setAttribute('role', 'status');
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.id = 'road-remove';
  remove.textContent = 'Убрать расчёт';
  selection.append(note, remove);

  const integer = field => /^\d+$/.test(field.value) && Number.isSafeInteger(field.valueAsNumber) &&
    field.validity.valid ? field.valueAsNumber : null;
  const rub = n => n.toLocaleString('ru-RU', {maximumFractionDigits:2}).replace(/\s/g, ' ') + ' ₽';
  function transfer(text) {
    selection.hidden = !text;
    note.textContent = text;
    if (request.value === text) return;
    request.value = text;
    request.dispatchEvent(new Event('input', {bubbles:true}));
  }
  function calculate() {
    apply.disabled = true;
    const n = integer(count);
    if (n === null) return 'Укажите общее число плит целым числом от 1.';
    const k = integer(stack);
    if (k === null || k > n) return 'Укажите, сколько плит укладывают через штабель, от 0 до ' + n + '.';
    if (!Number.isSafeInteger(n + k)) return 'Проверьте количество плит.';
    const total = 'Поштучных подъёмов — ' + (n + k) + '.';
    const days = integer(shifts);
    if (days === null) return total + ' Укажите целое число смен от 1 до 60. Срок уточнит диспетчер.';
    if (!marks.includes(mark.value)) return total + ' Выберите марку плит.';
    apply.disabled = false;
    let text = mark.value + '. Плит — ' + n + ', через штабель — ' + k + '. ' + total + ' Смен — ' + days + '. ';
    if (crane.checked) {
      const sum = rate * days;
      text += 'Условно для дорожного автокрана 25 т по 8 часов за смену — ' + rub(sum) +
        ', на плиту ' + (sum % n ? '≈ ' : '') + rub(sum / n) +
        '. Включены машинист и топливо. Подача, доплаты и работа бригады отдельно. ';
    } else text += 'Прошу подобрать автокран и рассчитать стоимость. ';
    return text + 'Класс крана и срок подтвердит диспетчер.';
  }
  function update() {
    transfer('');
    result.textContent = calculate();
  }
  panel.addEventListener('input', update);
  panel.addEventListener('change', update);
  remove.addEventListener('click', () => transfer(''));
  request.form?.addEventListener('reset', () => transfer(''));
  apply.addEventListener('click', () => {
    update();
    if (apply.disabled) return;
    transfer(result.textContent);
    location.hash = 'order';
    el('order')?.scrollIntoView();
  });

  function preset() {
    if (!location.hash.startsWith('#raschet?')) return;
    const params = new URLSearchParams(location.hash.slice('#raschet?'.length));
    const place = params.get('place'), name = params.get('mark');
    if (params.getAll('mark').length === 1 && marks.includes(name)) mark.value = name;
    const area = el('f-order-area');
    if (area && params.getAll('place').length === 1 && ['Мытищи','Подольск'].includes(place)) {
      area.value = place;
      area.dispatchEvent(new Event('input', {bubbles:true}));
      area.dispatchEvent(new Event('change', {bubbles:true}));
    }
    update();
    el('raschet')?.scrollIntoView();
  }
  panel.hidden = false;
  update();
  preset();
  window.addEventListener('hashchange', preset);
})();
