// Договорённости у дока относятся только к выбранному месту разгрузки.
(() => {
  const area = document.getElementById('f-order-area');
  const dock = ['ch-arrival', 'ch-ready', 'ch-wait'].map(id => document.getElementById(id));
  if (!area || dock.some(field => !field)) return;
  let town = area.value.trim();
  function update() {
    const next = area.value.trim();
    if (town === next) return;
    town = next;
    for (const field of dock) {
      if (!field.value) continue;
      field.value = '';
      field.dispatchEvent(new Event('input', {bubbles:true}));
    }
  }
  area.addEventListener('input', update);
  area.addEventListener('change', update);
})();
