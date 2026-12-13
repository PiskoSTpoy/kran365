// Условия подачи вводит заказчик. Расчёт остаётся на странице.
(() => {
  'use strict';
  const get = id => document.getElementById(id);
  const panel = get('kk-delivery');
  const plan = get('f-rental-plan');
  if (!plan || !get('plan-sync')) return;
  const choice = get('kk-type').selectedOptions[0];
  // Для классов без ставки сохраняем график, не показывая итог по одной подаче.
  const ratePerShift = Number(choice.dataset.rate);
  const priced = panel && Number.isFinite(ratePerShift) && ratePerShift > 0;
  const shifts = get('kk-shifts');
  const overnight = get('kk-overnight');
  const model = get('f-crane-model');
  const drive = get('f-drive');
  const mode = get('kk-mode');
  const travel = get('kk-travel');
  const total = get('kk-total');
  const note = get('plan-sync');
  const delivery = get('f-delivery');
  const print = get('kk-print');
  const fmt = n => n.toLocaleString('ru-RU', {minimumFractionDigits:Number.isInteger(n) ? 0 : 2, maximumFractionDigits:2});
  const rub = kopeks => fmt(kopeks / 100) + ' ₽';
  const changed = field => field.dispatchEvent(new Event('input', {bubbles:true}));
  let manual = false;
  let usingCalculator = false;
  let writing = false;

  // Километры и рубли переводим в сотые до умножения.
  function hundredths(id, max) {
    const raw = get(id).value.trim();
    if (!/^\d+(?:[.,]\d{1,2})?$/.test(raw)) return null;
    const value = Math.round(Number(raw.replace(',', '.')) * 100);
    return value <= max * 100 ? value : null;
  }

  function quote() {
    if (mode.value === 'flat') {
      const cost = hundredths('kk-flat', 99999999);
      if (cost === null) return {error:'Укажите сумму за заказ от 0 до 99 999 999 ₽ с точностью до копеек.'};
      return {cost, text:'За все выезды и возвраты — ' + rub(cost)};
    }
    if (mode.value === 'km') {
      const out = hundredths('kk-out', 9999);
      const back = hundredths('kk-back', 9999);
      const rate = hundredths('kk-rate', 99999);
      const raw = get('kk-trips').value.trim();
      if (out === null || back === null || out + back === 0)
        return {error:'Заполните оба расстояния от 0 до 9 999 км, до двух знаков после запятой. Сумма должна быть больше нуля.'};
      if (!rate) return {error:'Укажите ставку больше нуля, до 99 999 ₽/км с точностью до копеек.'};
      if (!/^[1-9]\d{0,2}$/.test(raw)) return {error:'Укажите целое число выездов от 1 до 999.'};
      const trips = Number(raw);
      const cost = Math.round((out + back) * trips * rate / 100);
      if (!cost) return {error:'Проверьте ввод. Стоимость подачи меньше копейки.'};
      return {cost, text:'(' + fmt(out/100) + ' + ' + fmt(back/100) + ') км × ' + trips +
        ' × ' + rub(rate) + '/км = ' + rub(cost)};
    }
    return null;
  }

  function refresh() {
    if (priced) {
      get('kk-flat-panel').hidden = mode.value !== 'flat';
      get('kk-km-panel').hidden = mode.value !== 'km';
    }
    const count = shifts.valueAsNumber;
    const valid = shifts.validity.valid && Number.isInteger(count);
    const deliveryQuote = priced ? quote() : null;
    const problem = valid ? deliveryQuote?.error : 'Для расчёта укажите от 1 до 60 полных смен.';
    const complete = !problem && !!deliveryQuote;
    const amount = complete ? rub(ratePerShift * count * 100 + deliveryQuote.cost) : '';
    if (priced) {
      travel.textContent = problem || deliveryQuote?.text || 'В расчёте пока только смены.';
      total.textContent = complete ? 'Смены и подача по вашим данным — от ' + amount + ' без других доплат.' : '';
      total.hidden = !complete;
    }
    print.disabled = !!problem;
    let description = choice.textContent.trim();
    if (usingCalculator && valid) {
      description += ', смен: ' + count;
      if (count > 1 && overnight.value) description += '; между сменами: ' + overnight.selectedOptions[0].textContent.trim();
    }
    get('rental-plan').hidden = false;
    note.hidden = !manual && !(usingCalculator && problem);
    note.textContent = manual
      ? 'В заявке ваш текст. Чтобы заменить его расчётом, нажмите «Перенести в заявку».'
      : (priced ? 'Проверьте расчёт. Сумма подачи в заявку не добавлена.' : 'Укажите от 1 до 60 полных смен.');
    if (!manual && plan.value !== description) {
      writing = true;
      plan.value = description;
      changed(plan);
      writing = false;
    }
    const text = complete && !manual ? deliveryQuote.text + '. Смены с подачей от ' + amount + ' без других доплат.' : '';
    if (delivery) get('delivery-request').hidden = !text;
    if (delivery && delivery.value !== text) {
      delivery.value = text;
      changed(delivery);
    }
    return !problem;
  }

  plan.addEventListener('input', event => {
    // app.js сам меняет это поле при явном переносе и сбросе предыдущего плана.
    if (writing || !event.isTrusted) return;
    manual = true;
    refresh();
  });
  function recalculate() {
    usingCalculator = true;
    refresh();
  }
  get('autocrane-estimate').addEventListener('input', recalculate);
  get('autocrane-estimate').addEventListener('change', recalculate);
  const transfer = get('kk-request');
  transfer.addEventListener('click', event => {
    usingCalculator = true;
    if (!refresh()) {
      event.preventDefault();
      event.stopImmediatePropagation();
      const target = priced ? travel : shifts;
      target.tabIndex = -1;
      target.focus();
      return;
    }
    manual = false;
  }, true);
  transfer.addEventListener('click', refresh);
  if (drive) {
    drive.addEventListener('change', () => {
      if (drive.value && model.value) {
        model.value = '';
        changed(model);
      }
    });
    model.addEventListener('change', () => {
      if (model.value && drive.value) {
        drive.value = '';
        changed(drive);
      }
    });
    document.querySelector('[data-offroad-quote]').addEventListener('click', () => {
      drive.selectedIndex = 1;
      changed(drive);
      drive.dispatchEvent(new Event('change', {bubbles:true}));
    });
  }
  if (panel) panel.hidden = !priced;
  window.addEventListener('pageshow', refresh);
  refresh();
})();
