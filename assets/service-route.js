// Только параметры открытой ссылки. Переносим место из справочника и срок каждой машины.
(() => {
  const el = id => document.getElementById(id);
  const hash = location.hash.slice(1);
  const pos = hash.indexOf('?');
  const anchor = pos < 0 ? '' : hash.slice(0, pos);
  const params = new URLSearchParams(hash.slice(pos + 1));
  const get = key => params.getAll(key).length === 1 ? params.get(key) : '';
  const place = get('place');
  const area = el('f-order-area');
  if (place && area && !area.value && Array.from(area.list?.options || []).some(o => o.value === place))
    { area.value = place; area.dispatchEvent(new Event('input', {bubbles:true})); }
  const shifts = get('shifts');
  const period = el('f-lift-window');
  const transferred = period && !period.value;
  if (transferred) {
    if (shifts === 'short') period.value = 'Несколько часов';
    else if (/^(?:[1-9]|[1-5]\d|60)$/.test(shifts)) {
      const plural = new Intl.PluralRules('ru').select(+shifts);
      period.value = shifts + ' ' + ({one:'смена', few:'смены', many:'смен'}[plural]);
    }
  }
  if (period?.value && el('roof-lift') && transferred) {
    period.dataset.routePeriod = period.value;
    period.addEventListener('input', () => { delete period.dataset.routePeriod; }, {once:true});
  }
  const lift = el('roof-lift');
  const term = el('roof-lift-shifts');
  const days = get('liftShifts');
  if (lift && term && !lift.value && !term.value && /^(?:short|[1-9]|10)$/.test(days)) {
    lift.value = 'match';
    term.value = days === 'short' ? 'hours' : days;
    term.dispatchEvent(new Event('input', {bubbles:true}));
  }
  if (/^[a-z][a-z0-9-]*$/.test(anchor) && el(anchor)) {
    history.replaceState(history.state, '', '#' + anchor);
    el(anchor).scrollIntoView();
  }
})();
