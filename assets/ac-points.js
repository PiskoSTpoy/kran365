(function () {
  'use strict';
  var list = document.getElementById('ac-list');
  var add = document.getElementById('ac-add');
  var points = document.getElementById('ac-points');
  var extra = document.getElementById('ac-extra');
  var time = document.getElementById('ac-time');
  if (!list || !add || !points || !extra || !time) return;

  // Используем только города из списка выездов. Адрес, который ввёл клиент, сохраняем.
  var address = document.getElementById('ac-address');
  var machine = document.getElementById('ac-equipment');
  var mini = document.getElementById('ac-mini');
  var billing = document.getElementById('ac-billing');
  if (mini && machine) {
    function updateClass() {
      var craneOnly = machine.selectedIndex === 1;
      mini.closest('.field').hidden = craneOnly;
      if (craneOnly) mini.removeAttribute('data-lift-detail');
      else mini.dataset.liftDetail = 'Автовышка по заданию';
    }
    machine.addEventListener('change', updateClass);
    updateClass();
  }
  if (address && location.hash.startsWith('#order?')) {
    var params = new URLSearchParams(location.hash.slice(7));
    var town = params.get('place');
    var served = Array.from(document.querySelectorAll('a[href^="/geo/"]')).some(function (link) {
      return /^\/geo\/[a-z-]+\/$/.test(link.getAttribute('href')) && link.textContent.trim() === town;
    });
    if (!address.value && town && served) address.value = town;
    var days = document.getElementById('ac-days');
    var size = (params.get('spec') || '').replace(/^exact-/, '') || params.get('height');
    if (size && mini && !mini.value && /^\d{2}$/.test(size)) mini.value = size + ' м по заданию';
    if (billing && !billing.value && params.has('hours')) billing.selectedIndex = 1;
    if (days && !days.value && !params.has('hours') && /^(?:[1-9]|[1-5]\d|60)$/.test(params.get('shifts'))) {
      days.value = params.get('shifts');
      if (billing && !billing.value && days.value === '1') billing.selectedIndex = 2;
    }
    document.getElementById('order').scrollIntoView();
  }

  function showPlan() {
    var durations = list.querySelectorAll('[id$="-duration"]');
    var total = 0;
    for (var i = 0; i < durations.length; i++) {
      var minutes = durations[i].value.trim();
      if (!/^\d{1,5}$/.test(minutes) || Number(minutes) < 1) {
        time.value = 'Для расчёта укажите в точке ' + (i + 1) + ' время работы в целых минутах от 1.';
        return;
      }
      total += Number(minutes);
    }
    if (!/^\d{1,5}$/.test(extra.value.trim())) {
      time.value = 'Укажите общее время на въезд, установку, перестановки, ожидание и выезд в целых минутах от 0.';
      return;
    }
    total += Number(extra.value);
    var remaining = 480 - total;
    var difference = remaining > 0 ? 'До конца смены 8 ч остаётся ' + remaining + ' мин.' :
      remaining < 0 ? 'Превышение смены 8 ч на ' + (-remaining) + ' мин.' : 'Ровно 8 ч, без запаса.';
    time.value = 'Итого ' + total + ' мин. ' + difference;
  }

  points.addEventListener('input', showPlan);
  points.addEventListener('change', showPlan);
  showPlan();

  var blank = list.firstElementChild.cloneNode(true);
  blank.querySelectorAll('[data-lift-detail]').forEach(function (field) {
    field.value = '';
  });

  function renumber() {
    Array.from(list.children).forEach(function (point, index) {
      var n = index + 1;
      var title = 'Точка ' + n;
      point.querySelector('legend').textContent = title;
      point.querySelectorAll('[data-lift-detail]').forEach(function (field) {
        field.id = field.id.replace(/^ac-\d+-/, 'ac-' + n + '-');
        field.parentElement.querySelector('label').htmlFor = field.id;
        field.dataset.liftDetail = field.dataset.liftDetail.replace(/^Точка \d+/, title);
      });
      var remove = point.querySelector('button');
      remove.id = 'ac-' + n + '-remove';
      remove.setAttribute('aria-label', 'Удалить точку ' + n);
      remove.parentElement.hidden = list.children.length === 1;
    });
    // app.js invalidates the previous copy when the form changes.
    list.dispatchEvent(new Event('input', { bubbles: true }));
  }

  add.parentElement.hidden = false;
  if (add.form) {
    add.form.addEventListener('reset', function (event) {
      // Native controls are cleared after the reset event.
      setTimeout(function () {
        if (event.defaultPrevented) return;
        while (list.children.length > 1) list.lastElementChild.remove();
        renumber();
      }, 0);
    });
  }

  add.addEventListener('click', function () {
    var point = blank.cloneNode(true);
    list.appendChild(point);
    renumber();
    point.querySelector('input').focus();
  });

  list.addEventListener('click', function (event) {
    var button = event.target.closest('button');
    if (!button || list.children.length <= 1) return;
    var point = button.closest('[data-ac-point]');
    var next = point.nextElementSibling;
    point.remove();
    renumber();
    (next ? next.querySelector('input') : add).focus();
  });
})();
