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
  const pair = height.querySelector('[data-pair]');
  for (const link of document.querySelectorAll('[data-pair-request],[data-floor-request]')) {
    link.addEventListener('click', () => {
      const compare = link.hasAttribute('data-pair-request');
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

  function update() {
    const rate = Number(height.selectedOptions[0]?.dataset.rate);
    const shifts = count.value.trim();
    const valid = /^[1-9][0-9]{0,3}$/.test(shifts);
    const short = hourly.checked;
    const comparing = pair && pair.selected;
    if (compareTime) {
      const available = short && !comparing;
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
      if (comparing) {
        result.textContent = 'Запросим две отдельные сметы на одну задачу. Цена 50 м по запросу.';
      } else if (!height.selectedOptions[0]?.hasAttribute("data-rate")) {
        result.textContent = 'Выберите высоту для расчёта или запросите подбор.';
      } else if (!rate) {
        result.textContent = 'Для 50 м стоимость смены и подачу уточним по заявке.';
      } else {
        const rub = n => n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, '\u00a0');
        result.textContent = valid
          ? 'Ориентир без подачи и доплат — ' + rub(rate) + '\u00a0₽ × ' + shifts + ' = ' + rub(rate * Number(shifts)) + '\u00a0₽.'
          : 'За смену от ' + rub(rate) + '\u00a0₽ без подачи и доплат.';
      }
    }
  }
  for (const field of [height, count, hourly, compareTime].filter(Boolean)) {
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
