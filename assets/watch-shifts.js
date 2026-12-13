(() => {
  const player = document.getElementById('video');
  const links = [...document.querySelectorAll('.shift-video [data-start]')];
  function seek(link, play) {
    player.currentTime = Number(link.dataset.start);
    if (play) {
      player.scrollIntoView({ block: 'nearest' });
      player.focus({ preventScroll: true });
      player.play().catch(() => { /* Native controls remain available. */ });
    }
  }
  const start = new URLSearchParams(location.search).get('t');
  const link = links.find(item => item.dataset.start === start);
  if (link) {
    if (player.readyState >= 1) seek(link, false);
    else player.addEventListener('loadedmetadata', () => seek(link, false), {once:true});
  }
  links.forEach(item => item.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
    event.preventDefault();
    seek(item, true);
    history.replaceState(null, '', item.href);
  }));
})();
