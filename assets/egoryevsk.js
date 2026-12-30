// Ссылка на стоимость переносит только выбранные класс и количество смен.
(() => {
  const field = id => document.getElementById(id);
  const height = field('f-platform-class');
  const shifts = field('f-platform-shifts');
  const short = field('f-platform-short');
  const option = height && Array.from(height.options).find(o => o.textContent.trim() === '28 м' && o.hasAttribute('data-rate'));
  if (!option || !shifts || !short) return;
  const refresh = el => {
    for (const name of ['input','change']) el.dispatchEvent(new Event(name, {bubbles:true}));
  };
  for (const link of document.querySelectorAll('[data-eg-shifts]')) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.shiftKey || event.altKey || event.metaKey) return;
      short.checked = false;
      refresh(short);
      height.selectedIndex = option.index;
      refresh(height);
      shifts.value = link.dataset.egShifts;
      refresh(shifts);
    });
  }
})();
