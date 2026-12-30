(() => {
  const byId = id => document.getElementById(id);
  const crane = byId('rc-class');
  const days = byId('rc-days');
  const bid = byId('rc-bid');
  if (!crane || !days || !bid) return;
  for (const link of document.querySelectorAll('a[data-rc-class], a[data-rc-bid]')) {
    link.addEventListener('click', e => {
      if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
      if (link.hasAttribute('data-rc-bid')) {
        bid.selectedIndex = 1;
        return;
      }
      const tonnes = link.dataset.rcClass;
      crane.value = tonnes === '25' ? '25 т, дорожный' : tonnes + ' т';
      days.selectedIndex = Number(link.dataset.rcDays);
    });
  }
})();
