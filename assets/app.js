/* КРАН365 — интерактив главной. Без зависимостей. */
(function () {
  'use strict';

  /* ---------- Навбар: класс scrolled ---------- */
  var nav = document.getElementById('nav');
  function onScroll() {
    if (window.scrollY > 40) nav.classList.add('scrolled');
    else nav.classList.remove('scrolled');
  }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- Бургер-меню (моб.) ---------- */
  var burger = document.getElementById('burger');
  var menu = document.getElementById('menu');
  if (burger && menu) {
    burger.addEventListener('click', function () {
      menu.classList.toggle('open');
    });
    menu.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') menu.classList.remove('open');
    });
  }

  /* ---------- Живой парк: рендер из park.json (сюда пишет выгрузка из 1С) ---------- */
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
  }); }
  var liveGrid = document.getElementById('liveGrid');
  if (liveGrid && liveGrid.dataset.park && 'fetch' in window) {
    var STATUS = { free: ['s--free', 't--free'], part: ['s--part', 't--part'], busy: ['s--busy', 't--busy'] };
    fetch(liveGrid.dataset.park, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw 0; return r.json(); })
      .then(function (data) {
        if (!data || !Array.isArray(data.machines) || !data.machines.length) return;
        liveGrid.innerHTML = data.machines.map(function (m) {
          var st = STATUS[m.status] || STATUS.free;
          var specs = (m.specs || []).map(function (s) { return '<span>' + esc(s) + '</span>'; }).join('');
          var price = m.unit ? '<b>' + esc(m.price) + '</b> <span>' + esc(m.unit) + '</span>' : '<b>' + esc(m.price) + '</b>';
          return '<article class="mach reveal in">' +
              '<div class="mach__ph">' +
                (m.img ? '<img class="mach__img" src="' + esc(m.img) + '" alt="' + esc(m.name) + '" loading="lazy">'
                       : '<svg><use href="#' + esc(m.icon || 'i-crane') + '"/></svg>') +
                '<span class="mach__tag">' + esc(m.type) + '</span></div>' +
              '<div class="mach__body">' +
                '<h3>' + esc(m.name) + '</h3>' +
                '<div class="mach__specs">' + specs + '</div>' +
                '<div class="mach__status"><span class="s ' + st[0] + '"></span><span class="' + st[1] + '">' + esc(m.status_text) + '</span></div>' +
                '<div class="mach__foot"><span class="mach__price">' + price + '</span><a class="mach__btn" href="#order">' + esc(m.cta || 'Забронировать') + '</a></div>' +
              '</div>' +
            '</article>';
        }).join('');
      })
      .catch(function () { /* park.json недоступен — остаются демо-карточки из HTML */ });
  }

  /* ---------- Reveal-on-scroll ---------- */
  var reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -8% 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else {
    reveals.forEach(function (el) { el.classList.add('in'); });
  }
  // Подстраховка: элементы, уже попавшие во вьюпорт при загрузке или переходе по #якорю
  // (deep-link из поиска, клик по меню), показываем сразу — без ожидания скролла.
  function revealInView() {
    var vh = window.innerHeight || document.documentElement.clientHeight;
    reveals.forEach(function (el) {
      if (el.classList.contains('in')) return;
      if (el.getBoundingClientRect().top < vh * 0.98) el.classList.add('in');
    });
  }
  window.addEventListener('scroll', revealInView, { passive: true });
  window.addEventListener('load', revealInView);
  window.addEventListener('hashchange', function () { setTimeout(revealInView, 60); });
  // несколько попыток — поймать позицию после перехода по #якорю на свежей загрузке
  [100, 400, 800, 1400].forEach(function (t) { setTimeout(revealInView, t); });

  /* ---------- Ленивая загрузка hero-видео ----------
     Грузим mp4 при быстрой сети и без reduce-motion; на телефоне — облегчённая копия.
     Пока файла нет / условия не выполнены — остаётся SVG-постер с Ken Burns. */
  var video = document.querySelector('.hero__video');
  function heroVideo() {
    if (!video || !video.dataset.src) return;
    var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var conn = navigator.connection || {};
    var saveData = conn.saveData === true;
    var slow = /(2g|slow-2g)/.test(conn.effectiveType || '');
    var small = window.matchMedia('(max-width: 640px)').matches;
    if (reduce || saveData || slow) return;

    // на телефоне — лёгкая копия (0,9 МБ вместо 4,8 МБ), на десктопе — полная
    video.src = (small && video.dataset.srcM) ? video.dataset.srcM : video.dataset.src;
    video.load();
    var show = function () { video.classList.add('is-playing'); };
    var tryPlay = function () { var p = video.play(); if (p && p.catch) p.catch(function () {}); };
    // как только появились кадры — показываем видео (даже если автоплей стартует чуть позже)
    video.addEventListener('loadeddata', function () { show(); tryPlay(); });
    video.addEventListener('playing', show);
    // если файл не найден/не декодируется — тихо остаёмся на SVG-постере
    video.addEventListener('error', function () { video.classList.remove('is-playing'); }, { once: true });
    tryPlay();
    // если политика автоплея заблокировала — запустить при первом действии пользователя
    var kick = function () {
      tryPlay();
      window.removeEventListener('scroll', kick);
      window.removeEventListener('pointerdown', kick);
      window.removeEventListener('touchstart', kick);
    };
    window.addEventListener('scroll', kick, { passive: true });
    window.addEventListener('pointerdown', kick);
    window.addEventListener('touchstart', kick);
  }
  if ('requestIdleCallback' in window) requestIdleCallback(heroVideo, { timeout: 2500 });
  else setTimeout(heroVideo, 1200);

  /* ---------- Валидация и отправка формы ---------- */
  var form = document.getElementById('orderForm');
  if (form) {
    var phone = document.getElementById('f-phone');
    var ok = document.getElementById('formOk');
    var fName = document.getElementById('f-name');
    var fType = document.getElementById('f-type');
    var fComment = document.getElementById('f-comment');

    // мягкая маска телефона
    phone.addEventListener('input', function () {
      var d = phone.value.replace(/\D/g, '');
      if (d[0] === '8') d = '7' + d.slice(1);
      if (d[0] !== '7') d = '7' + d;
      d = d.slice(0, 11);
      var out = '+7';
      if (d.length > 1) out += ' (' + d.slice(1, 4);
      if (d.length >= 4) out += ') ' + d.slice(4, 7);
      if (d.length >= 7) out += '-' + d.slice(7, 9);
      if (d.length >= 9) out += '-' + d.slice(9, 11);
      phone.value = out;
      phone.classList.remove('err');
      phone.removeAttribute('aria-invalid');
    });

    // Согласие на обработку ПД. Форма помечена novalidate, поэтому браузер
    // required не проверит — проверяем сами, иначе заявка уйдёт без согласия.
    var consent = document.getElementById('f-consent');
    var consentErr = document.getElementById('f-consent-err');
    if (consent) {
      consent.addEventListener('change', function () {
        consent.classList.remove('err');
        consent.removeAttribute('aria-invalid');
        if (consentErr) consentErr.hidden = true;
      });
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();

      // Ловушка для ботов: поле уведено за экран и недоступно с клавиатуры,
      // человек его не заполнит. Заполнено — значит форму отправил робот.
      // Молча отбрасываем: ни отправки, ни сообщения, чтобы не подсказывать.
      var hp = form.querySelector('input[name="site-url"]');
      if (hp && hp.value !== '') return;

      var digits = phone.value.replace(/\D/g, '');
      if (digits.length < 11) {
        phone.classList.add('err');
        phone.setAttribute('aria-invalid', 'true');
        phone.focus();
        return;
      }
      if (consent && !consent.checked) {
        consent.classList.add('err');
        consent.setAttribute('aria-invalid', 'true');
        if (consentErr) consentErr.hidden = false;
        consent.focus();
        return;
      }
      // Посетитель отправляет письмо в своём почтовом приложении.
      var subject = encodeURIComponent('Заявка с сайта kran365.ru');
      var bodyLines = ['Телефон: ' + phone.value];
      if (fName && fName.value) bodyLines.push('Имя: ' + fName.value);
      if (fType && fType.value) bodyLines.push('Техника: ' + fType.value);
      if (fComment && fComment.value) bodyLines.push('Задача: ' + fComment.value);
      form.querySelectorAll('[data-lift-detail]').forEach(function (field) {
        var value = field.value.trim();
        if (value) bodyLines.push(field.getAttribute('data-lift-detail') + ': ' + value);
      });
      var mailtoUrl = 'mailto:info@kran365.ru?subject=' + subject +
        '&body=' + encodeURIComponent(bodyLines.join('\n'));
      ok.innerHTML = 'Отправьте письмо из почтового приложения. Если оно не открылось, ' +
        'позвоните по номеру <a href="tel:+79055535869">+7 (905) 553-58-69</a> ' +
        'или напишите в <a href="https://t.me/usdctrc2o" target="_blank" rel="noopener">Telegram</a>.';
      ok.style.display = 'block';
      window.location.href = mailtoUrl;
    });
  }

  /* ---------- Анимация счётчиков в герое ---------- */
  var counters = document.querySelectorAll('[data-count]');
  function krCount(el) {
    var target = parseFloat(el.getAttribute('data-count'));
    var suffix = el.getAttribute('data-suffix') || '';
    var dur = 1200, t0 = null;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min((ts - t0) / dur, 1);
      var eased = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(target * eased) + suffix;
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = target + suffix;
    }
    requestAnimationFrame(step);
  }
  if (counters.length && 'IntersectionObserver' in window &&
      !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var cio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { krCount(e.target); cio.unobserve(e.target); } });
    }, { threshold: 0.6 });
    counters.forEach(function (c) { cio.observe(c); });
  }

  /* ---------- Параллакс фона героя ---------- */
  var heroBg = document.querySelector('.hero__bg');
  if (heroBg && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var pTicking = false;
    window.addEventListener('scroll', function () {
      if (pTicking) return;
      pTicking = true;
      requestAnimationFrame(function () {
        var y = window.scrollY || window.pageYOffset || 0;
        if (y < 900) heroBg.style.transform = 'translate3d(0,' + (-y * 0.08) + 'px,0)';
        pTicking = false;
      });
    }, { passive: true });
  }

  /* ---------- Параметры подбора крана ---------- */
  if (document.getElementById('pk-radius')) {
    var pickerFields = ['pk-load', 'pk-height', 'pk-radius'].map(function (id) {
      return document.getElementById(id);
    });
    var pickerHint = document.getElementById('pk-hint');
    var pickerResult = document.getElementById('pk-result');
    var pickerDetails = document.getElementById('pk-details');
    var pickerRequest = document.getElementById('pk-request');
    var previousDetails = '';

    function updatePicker() {
      var values = pickerFields.map(function (field) { return field.value; });
      var complete = values.every(Boolean);
      pickerResult.hidden = !complete;
      pickerHint.hidden = complete;
      pickerDetails.textContent = complete
        ? 'Масса: ' + values[0] + ' · высота: ' + values[1] + ' · вылет: ' + values[2]
        : '';
    }

    pickerFields.forEach(function (field) { field.addEventListener('change', updatePicker); });
    pickerRequest.addEventListener('click', function () {
      var comment = document.getElementById('f-comment');
      var details = pickerDetails.textContent;
      if (!comment || !details || comment.value.includes(details)) return;
      if (previousDetails && comment.value.includes(previousDetails)) {
        comment.value = comment.value.replace(previousDetails, details);
      } else {
        comment.value = [comment.value.trim(), details].filter(Boolean).join(' · ');
      }
      previousDetails = details;
    });
    updatePicker();
  }

  /* ---------- Год в футере при необходимости ---------- */
})();

/* ---------- Ориентир аренды по сменам ---------- */
(function () {
  var type = document.getElementById('kk-type');
  var details = document.getElementById('kk-details');
  if (!type || !details) return;
  var shiftsInput = document.getElementById('kk-shifts');
  var price = document.getElementById('kk-price');
  var note = document.getElementById('kk-note');

  function updateEstimate() {
    var selected = type.options[type.selectedIndex];
    var rate = Number(selected.dataset.rate);
    var shifts = shiftsInput.valueAsNumber;
    details.href = selected.value || '/avtokrany/';

    if (!selected.value) {
      price.textContent = '—';
      note.textContent = 'Выберите технику';
    } else if (!rate) {
      price.textContent = 'По запросу';
      note.textContent = 'Стоимость уточним по адресу и задаче.';
    } else if (!shiftsInput.validity.valid || !Number.isInteger(shifts)) {
      price.textContent = '—';
      note.textContent = 'Укажите целое число смен от 1 до 60.';
    } else {
      price.textContent = 'от ' + (rate * shifts).toLocaleString('ru-RU') + ' ₽';
      note.textContent = rate.toLocaleString('ru-RU') + ' ₽ за смену × ' + shifts;
    }
  }

  type.addEventListener('change', updateEstimate);
  shiftsInput.addEventListener('input', updateEstimate);
  updateEstimate();
})();
