(function () {
  'use strict';
  const el = name => document.getElementById('tree-' + name);
  const calc = el('calc');
  const plan = document.getElementById('f-tree-plan');
  const apply = el('apply');
  if (!calc || !plan || !plan.form || !apply) return;

  function write(text) {
    el('applied').hidden = !text;
    if (plan.value === text) return;
    plan.value = text;
    plan.dispatchEvent(new Event('input', {bubbles: true}));
    plan.dispatchEvent(new Event('change', {bubbles: true}));
    el('status').textContent = text ? 'Расчёт добавлен в заявку.' :
      'Прежний расчёт убран из заявки. Чтобы добавить новый, сформируйте текст ещё раз.';
  }

  function update() {
    const two = el('count').value === '2';
    el('second').hidden = !two;
    const times = two ? ['min-1', 'move', 'min-2'] : ['min-1'];
    const sizes = ['load', 'height-1', 'reach-1'];
    if (two) sizes.push('height-2', 'reach-2');
    const value = key => el(key).value.trim();
    const invalid = times.find(key => !/^\d+$/.test(value(key)) || !el(key).validity.valid);
    const badSize = sizes.find(key => value(key) &&
      (!/^\d+([.,]\d+)?$/.test(value(key)) || (!key.startsWith('reach') && !Number(value(key).replace(',', '.')))));
    let result, text = '';
    if (invalid) {
      result = 'Введите от 1 до 1 440 минут на каждой стоянке.' +
        (two ? ' Для переезда и ожидания укажите от 0 до 1 440 минут.' : '');
    } else if (badSize) {
      result = 'Проверьте поле «' + el(badSize).labels[0].textContent +
        '». Укажите число без единиц измерения или оставьте поле пустым.';
    } else {
      const minutes = times.reduce((total, key) => total + Number(value(key)), 0);
      const delta = minutes - 480;
      const balance = delta === 0 ? 'ровно 8 часов' :
        (delta > 0 ? 'сверх 8 часов на ' + delta : 'запас ' + (-delta)) + ' мин';
      const comparison = delta < 0 ?
        'Прошу сравнить короткий выезд и смену 8 часов с подачей. Уточните минимальную оплату.' :
        delta > 0 ? 'Прошу рассчитать подачу и сравнить доплату за дополнительное время с отдельным выездом.' :
          'Прошу рассчитать смену 8 часов с подачей и уточнить условия оплаты ожидания.';
      result = 'На участке ' + minutes + ' мин, ' + balance + '.';
      const stop = i => [
        'Стоянка ' + i + ' — ' + value('min-' + i) + ' мин',
        value('height-' + i) && 'высота ветвей ' + value('height-' + i) + ' м',
        value('reach-' + i) && 'боковой вылет ' + value('reach-' + i) + ' м'
      ].filter(Boolean).join(', ') + '.';
      text = [
        'Нужна автовышка с оператором для работы нашей бригады с деревьями.',
        value('address') && 'Адрес и въезд — ' + value('address'),
        value('when') && 'Время доступа — ' + value('when'),
        value('load') && 'Люди и инструмент в люльке — ' + value('load') + ' кг.',
        stop(1),
        two && 'Переезд и ожидание — ' + value('move') + ' мин.',
        two && stop(2),
        result + ' ' + comparison
      ].filter(Boolean).join('\n');
      result += ' ' + (delta < 0 ? 'Можно запросить цену короткого выезда и полной смены.' :
        delta > 0 ? 'Уточните стоимость дополнительного времени или второго выезда.' :
          'Уточните, входит ли ожидание в смену.');
    }
    el('result').textContent = result;
    apply.disabled = !text;
    if (plan.value && plan.value !== text) write('');
    return text;
  }

  calc.addEventListener('input', update);
  calc.addEventListener('change', update);
  apply.addEventListener('click', () => {
    const text = update();
    if (!text) return;
    write(text);
    plan.focus({preventScroll:true});
    plan.scrollIntoView({block:'center'});
  });
  el('remove').addEventListener('click', () => {
    write('');
    document.getElementById('f-comment').focus();
  });
  plan.form.addEventListener('submit', update, true);
  plan.form.addEventListener('reset', () => write(''));
  window.addEventListener('pageshow', update);
  calc.hidden = false;
  update();
})();
