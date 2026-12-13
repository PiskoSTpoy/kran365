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
    const road = byId('short-road');
    road.max = minimum.validity.valid && minimum.value ? minimum.value : '24';
    if (![hours, minimum].every(field => field.validity.valid && field.value)) {
      result.textContent = 'Укажите время и минимум в целых часах от 1 до 24.';
      return;
    }
    if (!road.validity.valid || !road.value) {
      result.textContent = 'Укажите часы подачи целым числом от 0 до ' + minimum.valueAsNumber + '.';
      return;
    }
    const paid = Math.max(hours.valueAsNumber + road.valueAsNumber, minimum.valueAsNumber);
    const excess = paid - minimum.valueAsNumber;
    const time = 'К оплате ' + paid + ' ч. ' +
      (road.valueAsNumber ? 'Из них на подачу — ' + road.valueAsNumber + ' ч. ' : '') +
      (excess ? 'Сверх минимума — ' + excess + ' ч. ' : '');
    if (!rate.value || !rate.validity.valid) {
      result.textContent = time + 'Укажите цену часа целым числом от 1 до 1 000 000 ₽.';
      return;
    }
    const work = paid * rate.valueAsNumber;
    if (!delivery.validity.valid || !delivery.value) {
      result.textContent = time + 'По часовому тарифу — ' + rub(work) +
        '. Укажите доплату за подачу от 0 до 10 000 000 ₽ в целых рублях.';
      return;
    }
    const total = work + delivery.valueAsNumber;
    const cost = time + 'По часам с подачей — ' + rub(total) + '. ';
    if (!shift.validity.valid || !shift.value) {
      result.textContent = cost + 'Для сравнения укажите полную цену смены с подачей и переработкой от 1 до 10 000 000 ₽.';
      return;
    }
    const diff = total - shift.valueAsNumber;
    result.textContent = cost + (diff === 0 ? 'Суммы совпадают.' :
      (diff < 0 ? 'Почасовой заказ дешевле на ' : 'Смена дешевле на ') + rub(Math.abs(diff)) + '.') +
      ' Час работы с учётом подачи обходится в ' +
      rub(Math.round(total / hours.valueAsNumber)) + ' при почасовой оплате и ' +
      rub(Math.round(shift.valueAsNumber / hours.valueAsNumber)) + ' при оплате смены (округлено до рубля).';
  }
  panel.addEventListener('input', refresh);
  window.addEventListener('pageshow', refresh);
  refresh();
  panel.hidden = false;
})();
