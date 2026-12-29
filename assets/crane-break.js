(() => {
  // Класс, заданный проектом, и масса изделия требуют разных заявок.
  const task = document.getElementById('f-160-task');
  const model = document.getElementById('f-crane-model');
  const type = document.getElementById('kk-type');
  const option = type.selectedOptions[0];
  const initial = option.textContent;
  function updateTask() {
    const selected = task.options[task.selectedIndex] || task.options[0];
    const cargo = selected.hasAttribute('data-cargo');
    if (cargo) model.value = '';
    model.disabled = cargo;
    document.querySelectorAll('[data-request-model]').forEach(link => {
      link.style.display = cargo ? 'none' : 'inline-block';
    });
    option.textContent = cargo ? 'Подбор автокрана по массе груза' :
      selected.hasAttribute('data-minimum') ? 'Автокран не менее 160 т' : initial;
    type.dispatchEvent(new Event('change', { bubbles: true }));
  }
  task.addEventListener('change', updateTask);
  window.addEventListener('pageshow', updateTask);

  const panel = document.getElementById('break-costs');
  if (!panel) return;
  const out = panel.querySelector('output');
  const blank = out.textContent;
  const format = new Intl.NumberFormat('ru-RU');
  function compare() {
    const costs = Array.from(panel.querySelectorAll('input'), field => field.value.replace(/\s/g, ''));
    if (costs.some(s => s && !/^\d+$/.test(s))) {
      out.textContent = 'Укажите суммы целыми числами без знака и копеек.';
    } else if (costs.includes('')) {
      out.textContent = blank;
    } else {
      const diff = Number(costs[0]) - Number(costs[1]);
      out.textContent = !diff ? 'Расходы одинаковы.' :
        (diff > 0 ? 'Второй выезд дешевле на ' : 'Стоянка дешевле на ') +
        format.format(Math.abs(diff)) + ' ₽.';
    }
  }
  panel.addEventListener('input', compare);
  compare();
  panel.hidden = false;
})();
