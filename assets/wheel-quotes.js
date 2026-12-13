// Расчёт по двум сметам клиента. Данные о ценах остаются на странице.
(() => {
  const form = document.getElementById('wheel-quotes');
  if (!form) return;
  const [shifts, aRate, aTrip, bRate, bTrip] = form.querySelectorAll('input');
  const output = form.querySelector('output');
  const rub = value => value.toLocaleString('ru-RU', {maximumFractionDigits: 2}) + ' ₽';

  function refresh() {
    const second = [bRate, bTrip].some(f => f.value || f.validity.badInput);
    const fields = second ? [aRate, aTrip, bRate, bTrip] : [aRate, aTrip];
    if (!shifts.validity.valid || !shifts.value) {
      output.textContent = 'Укажите от 1 до 365 полных смен.';
      return;
    }
    if (fields.some(f => !f.validity.valid || !f.value)) {
      output.textContent = 'Укажите ставку за смену и разовые расходы для каждой заполненной сметы. Введите целые рубли до 99 999 999 ₽. Если всё включено в ставку, в расходах поставьте 0.';
      return;
    }
    const n = shifts.valueAsNumber;
    const [rateA, tripA, rateB, tripB] = fields.map(f => f.valueAsNumber);
    const totalA = n * rateA + tripA;
    const describe = (name, total) => name + ' — ' + rub(total) + ', в среднем ' + rub(total / n) + ' за смену.';
    let text = describe('Смета А', totalA);
    if (second) {
      const totalB = n * rateB + tripB;
      text += ' ' + describe('Смета Б', totalB);
      text += totalA === totalB ? ' Итоги совпадают.' :
        ' На этот срок смета ' + (totalA < totalB ? 'А' : 'Б') + ' дешевле на ' + rub(Math.abs(totalA - totalB)) + '.';
      const gap = tripA - tripB;
      const saving = rateB - rateA;
      if (gap * saving > 0) {
        const first = Math.floor(gap / saving) + 1;
        text += ' При неизменных ставках и разовых расходах смета ' + (saving > 0 ? 'А' : 'Б') +
          ' дешевле при числе смен от ' + first.toLocaleString('ru-RU') + '.';
      }
    }
    output.textContent = text;
  }

  form.addEventListener('input', refresh);
  form.addEventListener('reset', () => setTimeout(refresh, 0));
  form.addEventListener('submit', e => e.preventDefault());
  window.addEventListener('pageshow', refresh);
  refresh();
  form.hidden = false;
})();
