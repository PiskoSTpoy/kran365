// Адреса парков служат ориентирами. Точные ворота и КПП указывает заказчик.
(() => {
  const el = id => document.getElementById(id);
  const panel = el('st-choice');
  const park = el('st-park');
  const help = el('st-help');
  const form = el('orderForm');
  const mode = el('local-mode');
  const town = el('f-order-area');
  const address = el('f-order-address');
  if (!panel || !park || !help || !form || !mode || !town || !address) return;

  const sites = {
    city: ['Ступино', 'Парк «Ступино-1», г. Ступино', 'Уточните номер дока или ворот и сторону навеса.'],
    village: ['Шматово', '«Ступино Квадрат», д. Шматово', 'Уточните предприятие и въезд на его участок в Шматове.'],
    other: ['', 'Другой объект Ступинского округа', 'В заявке проверьте населённый пункт и укажите рабочий въезд.']
  };
  const actions = panel.querySelectorAll('[data-st-machine]');
  const initialHelp = help.textContent;
  const selected = document.createElement('div');
  selected.id = 'st-selected';
  selected.hidden = true;
  const text = document.createElement('span');
  text.setAttribute('role', 'status');
  const detail = document.createElement('input');
  detail.type = 'hidden';
  detail.id = 'st-detail';
  detail.dataset.liftDetail = 'Площадка';
  const remove = document.createElement('button');
  remove.type = 'button';
  remove.id = 'st-clear';
  remove.textContent = 'Убрать площадку';
  selected.append(text, detail, remove);
  town.after(selected);

  const warning = document.createElement('a');
  warning.id = 'st-check';
  warning.href = '#industrialnaya';
  warning.hidden = true;
  warning.textContent = 'Уточните площадку на Индустриальной, 4. В округе есть два похожих адреса.';
  address.after(warning);
  function checkAddress() {
    warning.hidden = !!detail.value || !/индустриальн[а-яё]*[^0-9]*4(?![0-9])/i.test(address.value);
  }

  function preview() {
    const site = sites[park.value];
    help.textContent = site ? site[2] : initialHelp;
    for (const action of actions) action.disabled = !site;
  }
  function attach(site) {
    selected.hidden = !site;
    text.textContent = site ? site[1] + '. ' + site[2] : '';
    const value = site ? site[1] : '';
    if (detail.value !== value) {
      detail.value = value;
      detail.dispatchEvent(new Event('input', {bubbles:true}));
    }
    checkAddress();
  }
  function clear() {
    attach(null);
    park.value = '';
    preview();
  }
  for (const event of ['input', 'change']) {
    park.addEventListener(event, preview);
    town.addEventListener(event, clear);
    address.addEventListener(event, checkAddress);
  }
  remove.addEventListener('click', () => { clear(); town.focus(); });
  form.addEventListener('reset', clear);
  for (const button of actions) {
    button.addEventListener('click', () => {
      const key = park.value;
      const site = sites[key];
      if (!site) return;
      if (site[0] && town.value !== site[0]) {
        town.value = site[0];
        town.dispatchEvent(new Event('input', {bubbles:true}));
        town.dispatchEvent(new Event('change', {bubbles:true}));
        park.value = key;
        preview();
      }
      mode.value = button.dataset.stMachine;
      mode.dispatchEvent(new Event('change', {bubbles:true}));
      attach(site);
      const focus = key === 'other' ? town : mode;
      focus.focus({preventScroll:true});
      focus.scrollIntoView({block:'center', behavior:'instant'});
    });
  }
  panel.hidden = false;
  preview();
  checkAddress();
})();
