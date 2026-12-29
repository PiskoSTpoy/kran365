// Обмен между расчётом освещения и примером у рампы. Без адресов, контактов и сумм.
(() => {
  const el = id => document.getElementById(id);
  const link = el('lyubercy-ramp');
  const anchor = '#okno-rampy';
  const shifts = /^[1-9]\d{0,3}$/;
  const hours = /^[0-7]$/;
  const height = /^(18|21|28|32|40|45|50)$/;

  const preset = /^(point|floor)-(20|22|24|25|28|30|50)$/;
  const bySpec = /^(exact|min)-(15|16|20|22|24|25|30|60|70)$/;

  if (link) {
    const form = el('orderForm');
    const base = '/geo/lyubercy/' + anchor;
    function refresh() {
      const town = el('f-platform-place').value.trim().toLowerCase();
      const own = !town || town === 'люберцы';
      const params = new URLSearchParams();
      const model = el('f-platform-class').selectedOptions[0];
      const candidate = /^(\d+) м$/.exec(model.value)?.[1];
      // Только готовые отметки, подтверждённые platform-order.js для переходов в карточки.
      // После ручного ввода остаётся лишь просьба перепроверить высоту.
      const card = document.querySelector('a[href^="/avtovyshki/"][href*="need="]');
      const need = preset.exec(new URLSearchParams(card?.hash.split('?').pop()).get('need'));
      const point = el('f-platform-height').value.trim();
      const floor = el('f-platform-floor').value.trim();
      const known = need && (need[1] === 'point' ? point === need[2] && !floor : floor === need[2] && !point);
      const review = form.dataset.reviewHeight === '1' || !el('platform-check').hidden || point || floor;
      const two = el('f-platform-two').checked;
      const spec = model.dataset.spec + '-' + model.dataset.metres;
      const needsReview = review || two || el('platform-total').hasAttribute('data-review') ||
        !el('platform-check').hidden || !model.hasAttribute('data-rate') || !height.test(candidate);
      if (own) {
        params.set('height', needsReview ? 'match' : candidate);
        if (known) params.set('need', need[0]);
        else if (review) params.set('review', 'height');
        if (two) params.set('two', '1');
        if (bySpec.test(spec)) params.set('spec', spec);
        if ((review || two) && height.test(candidate)) params.set('requested', candidate);
        const n = el('f-platform-shifts').value.trim();
        if (el('f-platform-short').checked) {
          const duration = String(el('f-platform-duration').selectedIndex);
          params.set('hours', hours.test(duration) ? duration : '0');
        } else if (shifts.test(n)) params.set('shifts', n);
      }
      link.href = base + (params.size ? '?' + params : '');
      el('ramp-transfer').textContent = !own ? 'Выбрано другое место. Откроется только пример.' :
        (needsReview ? 'Класс вышки нужно подобрать заново.' : 'Выбранный класс сохранится.') +
        (two ? ' Сохраним запрос на две вышки.' : '') +
        (review ? ' Высоту нужно проверить.' : '') +
        (params.has('shifts') || params.has('hours') ? ' Срок сохранится.' : ' Уточните срок в заявке.') +
        ' Адрес, зоны работ и контакты останутся здесь.';
    }
    form.addEventListener('input', refresh);
    form.addEventListener('change', refresh);
    form.addEventListener('reset', () => queueMicrotask(refresh));
    window.addEventListener('hashchange', refresh);
    window.addEventListener('pageshow', refresh);
    refresh();
    return;
  }

  if (!location.hash.startsWith(anchor + '?')) return;
  const section = el('okno-rampy');
  const mode = el('local-mode');
  const model = el('local-lift-class');
  const term = el('local-lift-shifts');
  if (!section || !mode || !model || !term) return;
  const params = new URLSearchParams(location.hash.slice(anchor.length + 1));
  history.replaceState(history.state, '', anchor);
  section.scrollIntoView();
  if (mode.value || el('f-order-area').value !== 'Люберцы') return;
  const keys = [...params.keys()];
  const size = params.get('height');
  const count = params.get('shifts');
  const time = params.get('hours');
  const need = preset.exec(params.get('need'));
  const spec = bySpec.exec(params.get('spec'));
  const review = params.get('review') === 'height';
  const two = params.get('two') === '1';
  const requested = params.get('requested');
  if (keys.some(key => !['height','shifts','hours','two','need','review','spec','requested'].includes(key)) ||
      (params.has('need') && (!need || review)) || (params.has('review') && !review) ||
      (params.has('two') && !two) || (params.has('spec') && !spec) ||
      (requested !== null && (!height.test(requested) || spec || !(two || review || need))) ||
      ((review || need || two || spec) && size !== 'match') ||
      keys.length !== new Set(keys).size || (count !== null && time !== null) ||
      (size !== 'match' && !height.test(size)) || (count !== null && !shifts.test(count)) ||
      (time !== null && !hours.test(time))) return;

  model.value = size === 'match' ? '' : size;
  if (model.selectedIndex < 0) model.value = '';
  term.value = time !== null ? 'short' : Number(count) > 60 ? 'long' : count || '';
  // Сохраняем точную длительность для черновика. При изменении срока возвращаем обычную подпись.
  if (+time > 0 || +count > 60) {
    const option = term.selectedOptions[0];
    const title = option.textContent;
    const unit = ['','час','часа','часа','часа','часов','часов','часов'];
    option.textContent = +time > 0 ? time + ' ' + unit[+time] : 'Смен — ' + count;
    term.addEventListener('change', () => { option.textContent = title; }, {once:true});
  }
  const conditions = [];
  if (two) conditions.push('Две вышки одновременно. Срок указан на каждую.');
  if (need) conditions.push((need[1] === 'point' ? 'Высота рабочей точки ' : 'Высота пола люльки ') + need[2] + ' м.');
  if (review || need) conditions.push('Проверить высоту перед подбором вышки.');
  if (spec) conditions.push('По ТЗ нужна вышка ' + (spec[1] === 'min' ? 'от ' : 'именно ') + spec[2] + ' м.');
  if (requested) conditions.push('На проверку выбран класс ' + requested + ' м.');
  if (conditions.length) {
    // Не считать одну машину по ставке за смену, пока действуют условия подбора.
    const box = document.createElement('div');
    box.id = 'ramp-conditions';
    const detail = document.createElement('input');
    detail.type = 'hidden';
    detail.dataset.localDetail = 'Освещение у рампы';
    detail.value = conditions.join(' ');
    const clear = document.createElement('button');
    clear.type = 'button';
    clear.className = 'btn';
    clear.textContent = 'Снять условия подбора';
    box.append(detail.value + ' Цена по запросу. ', detail, clear);
    model.closest('.field').before(box);
    model.disabled = true;
    const resetModel = () => { model.value = ''; };
    const form = el('orderForm');
    form.addEventListener('change', resetModel, true);
    clear.addEventListener('click', () => {
      form.removeEventListener('change', resetModel, true);
      box.remove();
      model.disabled = false;
      mode.dispatchEvent(new Event('change', {bubbles:true}));
      model.focus();
    });
  }
  mode.value = 'lift';
  mode.dispatchEvent(new Event('change', {bubbles:true}));
  const current = document.createElement('a');
  current.href = '#order';
  current.textContent = 'Указать док и время доступа к рампе';
  const note = document.createElement('p');
  const heading = model.value ? 'Вышка ' + model.value + ' м' : 'Вышка, нужен подбор';
  const period = +count > 0 ? 'смен — ' + count : term.selectedOptions[0].textContent.toLowerCase();
  note.append('Из расчёта освещения. ' + heading + ', ' + period + '. ' + conditions.join(' ') + ' ', current);
  section.after(note);
  // Не навязываем типовой выезд 28 м на несколько часов поверх перенесённого выбора.
  const example = document.querySelector('a[data-local-mode="lift"][data-class="28"][data-term="short"]');
  if (example) example.hidden = true;
  el('orderForm').addEventListener('change', () => {
    note.remove();
    if (example) example.hidden = false;
  }, {once:true});
})();
