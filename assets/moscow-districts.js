// Район остаётся в заявке. Запрос поиска не передаём в адрес страницы или аналитику.
(() => {
  const byId = id => document.getElementById(id);
  const picker = byId('msk-picker');
  const field = byId('f-order-area');
  if (!picker || !field) return;
  const query = byId('msk-query');
  const status = byId('msk-count');
  const suggestions = byId('msk-suggestions');
  const clean = s => s.toLowerCase().replace(/ё/g, 'е').replace(/[^а-я0-9]+/g, ' ').trim();
  const groups = Array.from(picker.querySelectorAll('.msk-group'), group => {
    const name = group.dataset.mskDistrict;
    const alias = name === 'ЗелАО' ? ' Зеленоград' :
      ['ТАО', 'НАО'].includes(name) ? ' Новая Москва ТиНАО' : '';
    const key = clean(group.querySelector('summary').textContent.replace(/\d+$/, '') + alias);
    const rows = Array.from(group.querySelectorAll('[data-msk-name]'), link => {
      suggestions.append(new Option(link.dataset.mskName, link.dataset.orderArea));
      return {link, area:clean(link.dataset.mskName)};
    });
    return {group, rows, key, code:clean(name), title:clean(group.querySelector('summary').childNodes[1].textContent)};
  });

  const codes = new Set(groups.map(g => g.code));
  let matches = [];
  function filter() {
    const input = clean(query.value).split(' ');
    const tokens = input.filter(word => word && !['район','округ','административный'].includes(word));
    const phrase = tokens.join(' ');
    const exact = !input.includes('округ') && groups.some(g => g.rows.some(r => r.area === phrase));
    const district = !exact && groups.some(g => g.title === phrase);
    matches = [];
    for (const {group, rows, key, code, title} of groups) {
      let count = 0;
      for (const {link, area} of rows) {
        const visible = exact ? area === phrase : district ? title === phrase : tokens.every(t => {
          if (codes.has(t)) return code === t;
          return (!input.includes('округ') && area.includes(t)) ||
            (!input.includes('район') && key.split(' ').some(word => word.startsWith(t)));
        });
        link.parentElement.hidden = !visible;
        if (visible) {
          count++;
          matches.push(link);
        }
      }
      group.hidden = count === 0;
      group.querySelector('small').textContent = count;
      group.open = !!count && !!tokens.length;
    }
    status.textContent = tokens.length ? 'Найдено районов — ' + matches.length : '12 округов · 132 района';
    byId('msk-empty').hidden = matches.length !== 0;
  }
  query.addEventListener('input', filter);
  query.addEventListener('keydown', event => {
    if (event.key === 'Enter' && matches.length === 1) {
      event.preventDefault();
      matches[0].click();
    }
  });
  byId('msk-reset').addEventListener('click', () => {
    query.value = '';
    filter();
    query.focus();
  });
  function selected() {
    for (const {rows} of groups) {
      for (const {link} of rows) {
        if (link.dataset.orderArea === field.value) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      }
    }
  }
  field.addEventListener('change', selected);
  picker.addEventListener('click', event => {
    if (!event.target.closest('[data-msk-name]')) return;
    selected();
    byId('local-mode').focus({preventScroll:true});
  });
  byId('msk-find').hidden = false;
  filter();
  selected();
})();
