(function () {
  'use strict';
  const mode = document.getElementById('f-slab-mode');
  document.querySelectorAll('[data-slab-mode]').forEach(function (link) {
    link.addEventListener('click', function (event) {
      if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      mode.selectedIndex = Number(link.dataset.slabMode);
      mode.dispatchEvent(new Event('input', { bubbles: true }));
      mode.dispatchEvent(new Event('change', { bubbles: true }));
    });
  });
})();
