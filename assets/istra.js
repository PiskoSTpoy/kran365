// Условия подбора не меняют ставки каталога. Форму и черновик обновляет local-rental.js.
(() => {
  const el = id => document.getElementById(id);
  const request = el('istra-crane');
  if (!request) return;
  const mode = el('local-mode');
  const crane = el('local-crane-class');
  const term = el('local-crane-shifts');
  const lift = el('local-lift-class');
  const height = el('f-local-height');
  const changed = field => field.dispatchEvent(new Event('change', {bubbles:true}));

  function resetPrice() {
    if (request.value) {
      crane.value = '';
      if (request.selectedIndex === 2) term.value = '';
    }
  }
  request.addEventListener('input', resetPrice);
  request.addEventListener('change', resetPrice);
  for (const event of ['input', 'change']) {
    crane.addEventListener(event, () => {
      if (crane.value) request.value = '';
    });
    term.addEventListener(event, () => {
      if (term.value && request.selectedIndex === 2) request.value = '';
    });
  }
  // При выборе готовой сметы теряет силу предыдущее сравнение классов.
  for (const link of document.querySelectorAll('[data-local-plan], [data-local-mode][data-class]')) {
    link.addEventListener('click', () => {
      if (link.dataset.localMode !== 'lift') request.value = '';
    }, true);
  }
  for (const link of document.querySelectorAll('[data-istra-need]')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.altKey || event.metaKey || event.shiftKey || event.button) return;
      const key = link.dataset.istraNeed;
      let focus;
      if (key === 'crane') {
        request.selectedIndex = 1;
        resetPrice();
        focus = request;
      } else {
        lift.value = '';
        if (!height.value.trim()) height.value = '22';
        height.closest('details').open = true;
        focus = height;
      }
      mode.value = key;
      changed(mode);
      requestAnimationFrame(() => {
        focus.focus({preventScroll:true});
        focus.scrollIntoView({block:'center'});
      });
    });
  }
})();
