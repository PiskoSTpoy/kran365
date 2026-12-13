// Тоннаж из запроса не подставляем как измеренную массу груза.
(function () {
  'use strict';
  const box = document.querySelector('.capacity[data-tons]');
  const select = document.getElementById('f-capacity');
  if (!box || !select) return;
  const buttons = [...box.querySelectorAll('button')];
  const options = ['Грузоподъёмность борта', 'Масса одного места', 'Класс стрелы'];
  const status = box.querySelector('[role=status]');
  const initial = status.textContent;
  if (!options.every(value => [...select.options].some(o => o.value === value))) return;

  function reflect() {
    const choice = options.indexOf(select.value);
    buttons.forEach((button, i) => button.setAttribute('aria-pressed', i === choice ? 'true' : 'false'));
    status.textContent = choice === -1 ? initial : buttons[choice].dataset.hint;
  }

  buttons.forEach((button, i) => {
    button.addEventListener('click', () => {
      select.value = select.value === options[i] ? '' : options[i];
      select.dispatchEvent(new Event('input', { bubbles: true }));
      select.dispatchEvent(new Event('change', { bubbles: true }));
    });
  });
  select.addEventListener('change', reflect);
  window.addEventListener('pageshow', reflect);
  reflect();
  box.hidden = false;
}());
