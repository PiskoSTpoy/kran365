(() => {
  const get = id => document.getElementById(id);
  const panel = get('pair-budget');
  if (!panel) return;
  const money = n => n.toLocaleString('ru-RU').replace(/\u00a0/g, ' ') + ' ₽';
  const result = get('pair-result');
  const output = get('pair-total');
  function update() {
    const lines = [];
    let base = 0;
    let dispatch = 0;
    const missing = [];
    result.value = '';
    for (const key of ['crane', 'lift']) {
      const days = get(key + '-days');
      const trip = get(key + '-trip');
      if (!days.checkValidity() || !trip.checkValidity()) {
        output.textContent = 'Укажите от 1 до 60 целых смен и цену подачи в целых рублях или оставьте подачу пустой.';
        return;
      }
      const amount = Number(panel.dataset[key]) * days.valueAsNumber;
      base += amount;
      lines.push((key === 'crane' ? 'Кран ' : 'Вышка ') + money(amount));
      if (trip.value === '') missing.push(key === 'crane' ? 'крана' : 'вышки');
      else dispatch += Number(trip.value);
    }
    lines.push('Смены без подачи ' + money(base));
    if (missing.length < 2) {
      lines.push((missing.length ? 'С подачей одной из машин ' : 'С указанными расходами на подачу ') + money(base + dispatch));
    }
    if (missing.length) lines.push('Уточнить подачу ' + missing.join(' и '));
    output.textContent = result.value = lines.join('. ') + '.';
  }
  panel.addEventListener('input', update);
  window.addEventListener('pageshow', update);
  panel.closest('form').addEventListener('reset', () => setTimeout(update, 0));
  update();
})();
