(() => {
  const byId = id => document.getElementById(id);
  const panel = byId('short-order');
  if (!panel) return;
  const result = byId('short-result');
  const rub = amount => new Intl.NumberFormat('ru-RU').format(amount) + ' ₽';
  const hours = byId('short-hours');

  function refresh() {
    const minimum = byId('short-min');
    const rate = byId('short-rate');
    const delivery = byId('short-delivery');
    const shift = byId('short-shift');
    const paid = Math.max(hours.valueAsNumber, minimum.valueAsNumber);
    if (![hours, minimum].every(field => field.validity.valid && field.value)) {
      result.textContent = 'Укажите время и минимум в целых часах от 1 до 24.';
      return;
    }
    const time = 'К оплате ' + paid + ' ч. ';
    if (!rate.value || !rate.validity.valid) {
      result.textContent = time + 'Укажите цену часа целым числом от 1 до 1 000 000 ₽.';
      return;
    }
    const work = paid * rate.valueAsNumber;
    if (!delivery.validity.valid || !delivery.value) {
      result.textContent = time + 'Работа без подачи — ' + rub(work) +
        '. Укажите подачу от 0 до 10 000 000 ₽ в целых рублях.';
      return;
    }
    const total = work + delivery.valueAsNumber;
    const cost = time + 'По часам с подачей — ' + rub(total) + '. ';
    if (!shift.validity.valid || !shift.value) {
      result.textContent = cost + 'Для сравнения укажите полную цену смены с подачей от 1 до 10 000 000 ₽.';
      return;
    }
    const diff = total - shift.valueAsNumber;
    result.textContent = cost + (diff === 0 ? 'Суммы совпадают.' :
      (diff < 0 ? 'Почасовой заказ дешевле на ' : 'Смена дешевле на ') + rub(Math.abs(diff)) + '.');
  }
  panel.addEventListener('input', refresh);
  window.addEventListener('pageshow', refresh);
  refresh();
  panel.hidden = false;
})();
