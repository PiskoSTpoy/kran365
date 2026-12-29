// Груз и место передачи остаются в форме. Выбор операции не назначает технику и тариф.
(() => {
  const id = key => document.getElementById(key);
  const entry = id('oz-handoff');
  const form = id('orderForm');
  const area = id('f-order-area');
  const box = id('oz-attached');
  if (!entry || !form || !area || !box) return;
  const town = id('oz-town');
  const add = id('oz-add');
  const point = id('oz-point');
  const detail = id('oz-operation');
  const task = () => entry.querySelector('input:checked')?.value;
  const jobs = {
    truck: 'Снять груз с машины и передать складу на площадке.',
    next: 'Склад разгрузит машину. Рассчитать только последующий подъём с площадки.'
  };
  const fire = (field, name) => field.dispatchEvent(new Event(name, {bubbles: true}));

  function detach() {
    point.value = '';
    point.removeAttribute('data-lift-detail');
    box.hidden = true;
    id('oz-summary').textContent = '';
    if (!detail.value) return;
    detail.value = '';
    fire(detail, 'input');
  }
  function refresh() {
    const action = task();
    add.hidden = !town.value || !jobs[action];
    id('oz-tip').textContent = action === 'done'
      ? 'Отдельная разгрузка краном не нужна. Эту задачу в заявку не добавляем.'
      : action === 'unknown'
      ? 'Уточните у склада, кто снимет груз с машины и где закончится приёмка.'
      : !town.value ? 'Выберите место подачи.' : !action ? 'Укажите, какая часть работы нужна.'
      : 'В заявке укажите точку передачи. Проверьте ранее выбранные машины и сроки.';
  }
  function reset() {
    detach();
    town.value = '';
    for (const input of entry.querySelectorAll('input')) input.checked = false;
    refresh();
  }
  function checkTown() {
    const place = area.value.trim();
    if (!box.hidden && place !== town.value) reset();
    if (box.hidden && !task()) {
      town.value = [...town.options].some(opt => opt.value === place) ? place : '';
      refresh();
    }
  }
  entry.addEventListener('change', () => {
    detach();
    refresh();
  });
  add.addEventListener('click', () => {
    const job = jobs[task()];
    if (!job || !town.value) return;
    area.value = town.value;
    fire(area, 'change');
    fire(area, 'input');
    id('oz-summary').textContent = detail.value = job;
    point.dataset.liftDetail = 'Точка передачи груза';
    box.hidden = false;
    fire(detail, 'input');
    point.focus({preventScroll:true});
    box.scrollIntoView({block:'center', behavior:'instant'});
  });
  id('oz-clear').addEventListener('click', () => {
    reset();
    area.focus();
  });
  area.addEventListener('change', checkTown);
  area.addEventListener('input', checkTown);
  form.addEventListener('reset', reset);
  form.addEventListener('submit', checkTown, true);
  window.addEventListener('pageshow', () => {
    checkTown();
    refresh();
  });
  refresh();
  entry.hidden = false;
})();
