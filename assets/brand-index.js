// Без JavaScript остаются ссылки на все десять карточек марок.
(function () {
  'use strict';
  const index = document.querySelector('.brand-index');
  if (!index || !document.getElementById('f-rental-plan')) return;
  const filter = index.querySelector('.brand-filter');
  const input = filter.querySelector('input');
  const status = filter.querySelector('[role=status]');
  const miss = index.querySelector('.brand-miss');
  const fold = text => text.toLowerCase().replace(/ё/g, 'е')
    .replace(/[а-я]/g, ch => ({'к':'k','с':'c','х':'x','а':'a','т':'t','м':'m',
      'р':'p','в':'b','о':'o','н':'h','е':'e'}[ch] || ch))
    .replace(/[^a-zа-я0-9]/g, '');
  const groups = Array.from(index.querySelectorAll('.brand-tile'), tile => {
    const details = tile.querySelector('details');
    const brand = tile.querySelector('strong').textContent;
    details.hidden = false;
    const aliases = [brand, ...tile.dataset.alias.split(' ')].map(fold);
    const rows = Array.from(details.querySelectorAll('[data-order-crane]'), a => {
      const label = fold(a.dataset.orderCrane);
      const code = label.startsWith(aliases[0]) ? label.slice(aliases[0].length) : label;
      const keys = [label, code, ...aliases.map(alias => alias + code)];
      const nickname = a.dataset.orderCrane.match(/«([^»]+)»$/);
      if (nickname) keys.push(...aliases.map(alias => alias + fold(nickname[1])));
      // КС на русской раскладке также часто набирают латиницей как KS.
      if (code.startsWith('kc')) {
        // В документах и ссылках завода Р/В передаются как R/V, визуально — как P/B.
        const suffix = code.slice(2);
        const translit = suffix.replace(/(\d)p/g, '$1r').replace(/(\d)b/g, '$1v');
        for (const key of new Set(['ks' + suffix, 'ks' + translit, 'kc' + translit])) {
          keys.push(key, ...aliases.map(alias => alias + key));
        }
      }
      return {a, keys};
    });
    return {tile, details, rows, aliases};
  });
  function parseQuery(text) {
    // Фильтры отделяем от индекса до нормализации. В STC250T5 и КС-55713
    // числа — часть модели, а не класс грузоподъёмности.
    let rest = text.toLowerCase().replace(/ё/g, 'е');
    const drive = rest.match(/(?:^|[\s,])(\d{1,2})\s*[×xх*]\s*(\d{1,2})(?=$|[\s,])/);
    if (drive) rest = rest.replace(drive[0], ' ');
    const tonnes = rest.match(/(?:^|[\s,])(\d{1,3})\s*(?:т(?:онн[аы]?)?|t)\.?(?=$|[\s,])/);
    if (tonnes) rest = rest.replace(tonnes[0], ' ');
    const offroad = rest.match(/(?:^|[\s,-])(?:вездеход(?:ы|ный|ные)?|полноприводн(?:ый|ые)|полный\s+привод)(?=$|[\s,-])/);
    if (offroad) rest = rest.replace(offroad[0], ' ');
    // Убираем только отдельные слова, не части заводского индекса.
    rest = rest.replace(/(?:^|[\s,-])(?:аренд[ауе]|заказать|(?:авто)?кран(?:ы|а|ов)?|(?:на\s+)?шасси|в\s+москве)(?=$|[\s,-])/g, ' ');
    return {key: fold(rest), chassis: drive && drive[1] + '×' + drive[2],
      tonnes: tonnes && tonnes[1], offroad: Boolean(offroad)};
  }
  function update() {
    const {key, chassis, tonnes, offroad} = parseQuery(input.value);
    const active = Boolean(key || chassis || tonnes || offroad);
    let total = 0;
    for (const {tile, details, rows, aliases} of groups) {
      const all = !key || aliases.some(alias => alias.includes(key));
      let count = 0;
      for (const {a, keys} of rows) {
        a.hidden = (!all && !keys.some(k => k.includes(key))) ||
          !!(tonnes && a.dataset.class !== tonnes) ||
          !!(chassis && a.dataset.chassis !== chassis) ||
          (offroad && !['6×6', '8×8'].includes(a.dataset.chassis));
        if (!a.hidden) count++;
      }
      tile.hidden = count === 0;
      details.open = active && count > 0;
      total += count;
    }
    status.textContent = active ? (total ? 'Выберите модель для заявки. Найдено вариантов — ' + total : 'Совпадений нет.') :
      'Выберите марку для сравнения или модель для заявки.';
    miss.hidden = total > 0;
  }
  input.addEventListener('input', update);
  filter.querySelector('button').addEventListener('click', () => {
    input.value = '';
    update();
    input.focus();
  });
  filter.hidden = false;
  update();
}());
