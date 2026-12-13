/* Стоимость проекта по данным из предложения заказчика. */
(function () {
  var box = document.getElementById('tower-budget');
  if (!box) return;
  var fields = Array.from(box.querySelectorAll('input'));
  var result = box.querySelector('output');
  var rub = new Intl.NumberFormat('ru-RU', { maximumFractionDigits: 2 });
  var transfer = box.querySelector('a');
  var period = document.getElementById('f-tower-rental-period');
  var hours = document.getElementById('f-tower-hours');
  var previous = ['', ''];

  function update() {
    [period, hours].forEach(function (field, i) {
      var source = fields[i ? 3 : 0];
      if (previous[i] && field.value === previous[i] &&
          (!source.validity.valid || field.value !== source.value + (i ? ' ч за весь срок' : ' мес.'))) {
        field.value = previous[i] = '';
        field.dispatchEvent(new Event('input', { bubbles: true }));
      }
    });
    var valid = fields.every(function (f) { return f.validity.valid; });
    transfer.hidden = !valid;
    if (!valid) {
      result.textContent = 'Заполните все поля целыми числами. Срок — от 1 до 120 месяцев, часы — за весь срок. Если услуга включена в аренду, укажите 0.';
      return;
    }
    var values = fields.map(function (f) { return f.valueAsNumber; });
    var rent = values[0] * values[1];
    var operator = values[3] * values[4];
    var total = rent + values[2] + operator;
    result.textContent = 'За проект ' + rub.format(total) + ' ₽. В среднем за месяц ' +
      rub.format(total / values[0]) + ' ₽. Аренда ' + rub.format(rent) +
      ' ₽, разовые работы ' + rub.format(values[2]) + ' ₽, машинист ' + rub.format(operator) + ' ₽.';
  }
  fields.forEach(function (f) { f.addEventListener('input', update); });
  transfer.addEventListener('click', function () {
    var changed = false;
    [period, hours].forEach(function (field, i) {
      if (field.value.trim() && field.value !== previous[i]) return;
      previous[i] = fields[i ? 3 : 0].value + (i ? ' ч за весь срок' : ' мес.');
      field.value = previous[i];
      field.dispatchEvent(new Event('input', { bubbles: true }));
      changed = true;
    });
    if (!changed) period.focus();
  });
  box.querySelector('button').addEventListener('click', function () {
    fields.forEach(function (f) { f.value = ''; });
    update();
    fields[0].focus();
  });
  update();
  box.hidden = false;
})();
