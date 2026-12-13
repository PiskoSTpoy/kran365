// Выбранное исполнение передаётся в текст заявки только через видимое поле формы.
(function () {
  'use strict';
  const site = document.getElementById('f-gantry-site');
  if (!site) return;

  document.querySelectorAll('[data-gantry-choice]').forEach(link => {
    const option = site.querySelector('option[data-choice="' + link.dataset.gantryChoice + '"]');
    if (!option) return;
    if (link.parentElement.matches('span[hidden]')) link.parentElement.hidden = false;
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      site.value = option.value;
      site.dispatchEvent(new Event('input', { bubbles: true }));
      site.dispatchEvent(new Event('change', { bubbles: true }));
    });
  });
})();
