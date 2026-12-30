(() => {
  const get = id => document.getElementById(id);
  const panel = get('brand-budget');
  if (!panel) return;
  const days = get('bq-days');
  const result = get('bq-request');
  const diff = get('bq-diff');
  const money = n => n.toLocaleString('ru-RU').replace(/\u00a0/g, ' ') + ' ₽';
  function update() {
    const tons = get('bq-class').value;
    const models = [];
    const totals = [];
    const validDays = days.validity.valid;
    for (const row of panel.querySelectorAll('[data-tons]')) {
      row.hidden = row.dataset.tons !== tons;
      const [choice, rate, trip] = row.querySelectorAll('input');
      choice.disabled = row.hidden;
      const on = choice.checked && !row.hidden;
      row.querySelector('div').hidden = rate.disabled = trip.disabled = !on;
      if (!on) continue;
      models.push(choice.value);
      const output = row.querySelector('output');
      rate.setCustomValidity(rate.value && Number(rate.value) === 0 ? 'Укажите ставку больше нуля или оставьте поле пустым.' : '');
      if (!validDays || !rate.validity.valid || !trip.validity.valid) {
        output.textContent = 'Проверьте число смен и суммы в целых рублях. Ставка должна быть больше нуля.';
      } else if (!rate.value || !trip.value) {
        output.textContent = !rate.value ? 'Уточните стоимость смены.' : 'Уточните стоимость подачи.';
      } else {
        const amount = days.valueAsNumber * Number(rate.value) + Number(trip.value);
        output.textContent = 'За весь заказ с подачей ' + money(amount);
        totals.push(amount);
      }
    }
    result.value = validDays ? tons + ' т, смен по 8 ч — ' + days.value +
      (models.length ? '. Рассчитать отдельно для ' + models.join(', ') : '. Марку уточнить') +
      '. Указать подачу за все выезды.' : '';
    diff.textContent = !validDays ? 'Укажите от 1 до 365 целых смен.' :
      totals.length >= 2 ? 'Разница между максимальной и минимальной суммой по заполненным предложениям — ' +
      money(Math.max(...totals) - Math.min(...totals)) : '';
  }
  panel.closest('form').addEventListener('submit', event => {
    update();
    if (days.reportValidity()) return;
    event.preventDefault();
    event.stopImmediatePropagation();
  }, true);
  panel.hidden = false;
  panel.addEventListener('input', update);
  panel.addEventListener('change', update);
  window.addEventListener('pageshow', update);
  update();
})();
