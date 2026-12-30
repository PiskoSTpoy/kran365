/* КРАН365 — интерактив главной. Без зависимостей. */
(function () {
  'use strict';

  // Для визита записываем только фиксированные категории. Тексты формы, URL и номер не передаём.
  var craneChosen = false;
  document.addEventListener('change', function (event) {
    if (event.target.id === 'kk-type' || event.target.id === 'kk-shifts') craneChosen = true;
  });

  var home = location.pathname === '/' || location.pathname === '/index.html';
  // У контактов на главной учитываем последний выбор до переноса в заявку.
  // Копия и кнопки рядом с готовым текстом относятся только к самой заявке.
  var homeIntent = '';
  function rememberChoice(event) {
    var field = event.target;
    if (field.id === 'kk-type' || field.id === 'kk-shifts' || field.id === 'kk-overnight') {
      homeIntent = 'calculator';
    } else if (['pk-load', 'pk-height', 'pk-radius'].includes(field.id)) {
      homeIntent = 'picker';
    } else if (field.form && field.form.id === 'orderForm') {
      homeIntent = '';
    }
  }
  if (home) {
    document.addEventListener('change', rememberChoice);
    document.addEventListener('input', rememberChoice);
  }

  function machineSection(value) {
    return ['Автокран', 'Автовышка'].includes(value) ? value : '';
  }

  function rentalSection(directContact) {
    var path = location.pathname;
    if (home) {
      if (directContact && homeIntent === 'calculator') {
        var calc = document.getElementById('kk-type');
        if (calc && calc.value) return machineSection(calc.selectedOptions[0].dataset.orderType);
      }
      if (directContact && homeIntent === 'picker' && ['pk-load', 'pk-height', 'pk-radius'].some(function (id) {
        var field = document.getElementById(id);
        return field && field.value;
      })) return 'Подбор крана';
      var machine = document.getElementById('f-type');
      if (!machine || !machine.value) return 'Главная';
      if (machine.value === 'Не знаю — нужен подбор') {
        var picker = document.getElementById('f-picker');
        return picker && picker.value.trim() ? 'Подбор крана' : 'Подбор техники';
      }
      return machineSection(machine.value);
    }
    if (path === '/dlya-organizaciy/') {
      var plan = document.getElementById('f-company-plan');
      if (!plan || !plan.value) return 'Для организаций';
      var hasCrane = plan.value.includes('Автокран');
      var hasLift = plan.value.includes('Автовышка');
      if (hasCrane && hasLift) return 'Автокран и автовышка';
      return hasCrane ? 'Автокран' : hasLift ? 'Автовышка' : 'Для организаций';
    }
    if (path === '/kontakty/') return 'Контакты';
    if (path.startsWith('/avtovyshki/') || document.getElementById('f-platform-class')) return 'Автовышка';
    if (path.startsWith('/avtokrany/') || path === '/krany-na-spetsshassi-all-terrain/' ||
        path === '/blog/montazh-metallokonstrukciy-avtokranom/') return 'Автокран';
    if ([
      '/uslugi/podem-na-kryshu/', '/uslugi/montazh-angara/', '/uslugi/montazh-metallokonstrukciy/'
    ].includes(path)) {
      var budget = document.getElementById('steel-controls') || document.getElementById('steel-budget');
      var selected = budget && budget.dataset.rentalMode;
      if (selected === 'both') return 'Автокран и автовышка';
      if (selected === 'lift') return 'Автовышка';
      return 'Автокран';
    }
    if (path.startsWith('/blog/') && path !== '/blog/') return 'Статья';
    // Для разгрузки фур и других задач заказчик может выбрать несколько видов техники.
    if (path.startsWith('/uslugi/')) return 'Услуги';
    if (!path.startsWith('/geo/') || !document.getElementById('f-order-area')) return '';
    if (document.getElementById('rc-class')) return 'Автокран';
    var kind = document.getElementById('f-lobnya-kind') || document.getElementById('f-vosk-kind') || document.getElementById('f-nf-kind') || document.getElementById('f-br-kind');
    if (kind && kind.value === 'Обе машины') return 'Автокран и автовышка';
    if (kind && machineSection(kind.value)) return machineSection(kind.value);
    var local = document.getElementById('local-mode');
    if (local) {
      if (local.value === 'crane') return 'Автокран';
      if (local.value === 'lift') return 'Автовышка';
      if (local.value === 'both') return 'Автокран и автовышка';
    }
    var pair = document.getElementById('mo-pair-on');
    if (pair && pair.checked) return 'Автокран и автовышка';
    var model = document.getElementById('kk-type');
    // Предзаполненный пример расчёта ещё не означает выбор автокрана.
    if (!local && craneChosen && model && /^\/avtokrany\/\d+-tonn\/$/.test(model.value)) return 'Автокран';
    return 'Город или область';
  }

  var yandexRequest = 'https://yandex.ru/business/widget/request/company/70687106645';

  function rentalAction(action, category) {
    var section = category === undefined ? rentalSection() : category;
    if (!section) return;
    var params = {};
    params[section] = action;
    // Номер доступен ещё до load. Штатная очередь принимает и первое нажатие.
    try {
      if (typeof window.ym !== 'function' && typeof window.__ymBoot === 'function') window.__ymBoot();
      if (typeof window.ym === 'function') window.ym(111188532, 'params', {'Аренда техники': params});
    } catch (_) {}
  }

  document.addEventListener('click', function (e) {
    if (!e.target.closest) return;
    if (e.target.closest('#kk-request, #mo-crane')) craneChosen = true;
    var a = e.target.closest('a');
    if (!a) return;
    var section = rentalSection(!a.closest('[data-order-next]'));
    if (a.href === yandexRequest) rentalAction('Переход в форму Яндекса', section);
    if (a.href === 'tel:+79055535869') rentalAction('Нажатие на телефон', section);
    if (a.origin === 'https://t.me' && a.pathname === '/usdctrc2o') rentalAction('Переход в Telegram', section);
    if (a.origin === 'https://wa.me' && a.pathname === '/79055535869') rentalAction('Переход в WhatsApp', section);
    if (a.origin === location.origin && a.pathname === '/kran365-avtovyshki.csv') rentalAction('Нажатие на прайс', 'Автовышка');
    if (a.origin === location.origin && a.pathname === '/kran365-avtokrany.csv') rentalAction('Нажатие на прайс', 'Автокран');
  });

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

  /* ---------- Анимация уже видимого контента ---------- */
  if ('IntersectionObserver' in window && window.matchMedia('(prefers-reduced-motion: no-preference)').matches) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          en.target.classList.add('in');
          io.unobserve(en.target);
        }
      });
    });
    document.querySelectorAll('.reveal').forEach(function (el) { io.observe(el); });
  }

  /* ---------- Ленивая загрузка hero-видео ----------
     Загружаем видео при подтверждённой быстрой сети и без ограничений трафика или движения.
     Порог мобильной версии совпадает с порогом обложки. */
  var video = document.querySelector('.hero__video');
  function heroVideo() {
    var connection = navigator.connection;
    if (!connection || connection.saveData || connection.effectiveType !== '4g' ||
        window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    var small = window.matchMedia('(max-width: 760px)').matches;
    video.src = (small && video.dataset.srcM) ? video.dataset.srcM : video.dataset.src;
    video.load();
    var show = function () { video.classList.add('is-playing'); };
    var tryPlay = function () { var p = video.play(); if (p && p.catch) p.catch(function () {}); };
    // как только появились кадры — показываем видео (даже если автоплей стартует чуть позже)
    video.addEventListener('loadeddata', function () { show(); tryPlay(); });
    video.addEventListener('playing', show);
    // Если файл не загрузился или не декодируется, сохраняем обложку.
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
  if (video && video.dataset.src) {
    if ('requestIdleCallback' in window) requestIdleCallback(heroVideo, { timeout: 2500 });
    else setTimeout(heroVideo, 1200);
  }

  /* ---------- Подготовка заявки ---------- */
  var orderFallback = document.getElementById('orderFallback');
  if (orderFallback && orderFallback.querySelector('a[href^="mailto:"]')) {
    orderFallback.innerHTML = 'Для заявки позвоните по номеру ' +
      '<a href="tel:+79055535869">+7 (905) 553-58-69</a> ' +
      'или напишите в <a href="https://t.me/usdctrc2o" target="_blank" rel="noopener">Telegram</a>.';
  }

  var form = document.getElementById('orderForm');
  var phone = document.getElementById('f-phone');
  var copy = form && form.querySelector('[data-order-copy]');
  var copyStatus = copy && copy.querySelector('[data-copy-status]');
  var copyDraft = copy && copy.querySelector('[data-copy-draft]');
  var copyText = copyDraft && copyDraft.querySelector('textarea');
  if (phone && copyStatus && copyText) {
    var fName = document.getElementById('f-name');
    var fType = document.getElementById('f-type');
    var fComment = document.getElementById('f-comment');
    var rentalPlan = document.getElementById('f-rental-plan');

    var delivery = document.getElementById('f-ballast-delivery');
    if (delivery) {
      document.querySelectorAll('[data-delivery-choice]').forEach(function (link) {
        link.addEventListener('click', function () {
          var option = Array.from(delivery.options).find(function (item) {
            return item.dataset.delivery === link.dataset.deliveryChoice;
          });
          if (!option) return;
          delivery.value = option.value;
          delivery.dispatchEvent(new Event('input', { bubbles: true }));
          delivery.dispatchEvent(new Event('change', { bubbles: true }));
        });
      });
    }

    var area = document.getElementById('f-order-area');
    if (area && (area.getAttribute('list') === 'mo-route-towns' || document.getElementById('local-mode') || document.querySelector('[data-order-area]'))) {
      var address = document.getElementById('f-order-address');
      var destination = area.value.trim();
      var savedAddresses = new Map();
      var locationNote = document.createElement('small');
      locationNote.setAttribute('role', 'status');
      address.after(locationNote);

      function updateDestination() {
        var next = area.value.trim();
        if (next === destination) return;
        var mode = document.getElementById('kk-mode');
        var hadQuote = mode && mode.value;
        var hadAddress = !!address.value.trim();
        if (hadAddress) savedAddresses.set(destination, address.value);
        else savedAddresses.delete(destination);
        address.value = savedAddresses.get(next) || '';
        destination = next;
        if (hadQuote) {
          document.querySelectorAll('#kk-delivery input').forEach(function (input) { input.value = ''; });
          mode.value = '';
          mode.dispatchEvent(new Event('change', { bubbles: true }));
        }
        locationNote.textContent = (address.value ? 'Восстановили адрес для выбранного места. Проверьте въезд. ' :
          hadAddress ? 'Место подачи изменилось. Уточните новый адрес и въезд. ' : '') +
          (hadQuote ? 'Сумма подачи по прежнему маршруту снята.' : '');
        address.dispatchEvent(new Event('input', { bubbles: true }));
      }
      area.addEventListener('change', updateDestination);
      document.querySelectorAll('[data-order-area]').forEach(function (link) {
        link.addEventListener('click', function () {
          area.value = link.dataset.orderArea;
          updateDestination();
          document.getElementById('order-area').hidden = false;
          area.dispatchEvent(new Event('input', { bubbles: true }));
        });
      });
    }

    var phoneError = document.createElement('small');
    phoneError.id = 'f-phone-error';
    phoneError.setAttribute('role', 'alert');
    phoneError.hidden = true;
    phone.insertAdjacentElement('afterend', phoneError);
    phone.setAttribute('aria-describedby', [phone.getAttribute('aria-describedby'), phoneError.id].filter(Boolean).join(' '));

    // Разделитель появляется только перед следующей цифрой. При правке
    // внутри номера оставляем курсор после того же количества цифр.
    phone.addEventListener('input', function () {
      var raw = phone.value;
      var before = raw.slice(0, phone.selectionStart).replace(/\D/g, '').length;
      var d = raw.replace(/\D/g, '');
      if (d[0] === '8') d = '7' + d.slice(1);
      if (d && d[0] !== '7') {
        d = '7' + d;
        if (before) before++;
      }
      d = d.slice(0, 11);
      var out = d ? '+7' : '';
      if (d.length > 1) out += ' (' + d.slice(1, 4);
      if (d.length > 4) out += ') ' + d.slice(4, 7);
      if (d.length > 7) out += '-' + d.slice(7, 9);
      if (d.length > 9) out += '-' + d.slice(9, 11);
      phone.value = out;
      var pos = 0;
      while (pos < out.length && before > 0) {
        if (/\d/.test(out[pos])) before--;
        pos++;
      }
      phone.setSelectionRange(pos, pos);
      phone.classList.remove('err');
      phone.removeAttribute('aria-invalid');
      phoneError.hidden = true;
      phoneError.textContent = '';
    });

    // Согласие на обработку ПД. Форма помечена novalidate, поэтому браузер
    // required не проверит — проверяем согласие до подготовки текста заявки.
    var consent = document.getElementById('f-consent');
    var consentErr = document.getElementById('f-consent-err');
    if (consent) {
      consent.addEventListener('change', function () {
        consent.classList.remove('err');
        consent.removeAttribute('aria-invalid');
        if (consentErr) consentErr.hidden = true;
      });
    }

    function orderMessage() {
      // Ловушка для ботов: поле уведено за экран и недоступно с клавиатуры,
      // человек его не заполнит. Заполнено — значит форму отправил робот.
      // Молча отбрасываем: ни отправки, ни сообщения, чтобы не подсказывать.
      var hp = form.querySelector('input[name="site-url"]');
      if (hp && hp.value !== '') return;

      var digits = phone.value.replace(/\D/g, '');
      if (digits.length < 11) {
        phone.classList.add('err');
        phone.setAttribute('aria-invalid', 'true');
        phoneError.hidden = false;
        phoneError.textContent = 'Введите номер полностью — после +7 нужны 10 цифр.';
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
      var bodyLines = ['Телефон: ' + phone.value];
      if (fName && fName.value) bodyLines.push('Имя: ' + fName.value);
      if (fType && fType.value) bodyLines.push('Техника: ' + fType.value);
      if (rentalPlan && rentalPlan.value.trim()) bodyLines.push('Техника и смены: ' + rentalPlan.value.trim());
      if (fComment && fComment.value) bodyLines.push('Задача: ' + fComment.value);
      form.querySelectorAll('[data-lift-detail]').forEach(function (field) {
        var value = field.value.trim();
        if (value) bodyLines.push(field.getAttribute('data-lift-detail') + ': ' + value);
      });
      var canonical = document.querySelector('link[rel="canonical"]');
      var source = canonical && canonical.href;
      if (source && source.startsWith('https://kran365.ru/')) {
        bodyLines.push('Страница: ' + source.split(/[?#]/, 1)[0]);
      }
      return bodyLines.join('\n');
    }

    var legacyCopyButton = copy.querySelector('button[type="button"]');
    if (legacyCopyButton) {
      legacyCopyButton.remove();
      var legacySubmit = form.querySelector('button[type="submit"]');
      if (legacySubmit) legacySubmit.textContent = 'Скопировать заявку';
      var legacyHelp = form.querySelector('#order-help');
      if (legacyHelp) legacyHelp.textContent = 'Форма подготовит текст заявки для копирования.';
      var legacyStatus = form.querySelector('#formOk');
      if (legacyStatus) legacyStatus.remove();
    }

    // Только локальная копия. Текст заявки и телефон не добавляем в URL.
    var nextStep = form.querySelector('[data-order-next]');
    // На старых страницах берём те же контакты, что доступны без JavaScript.
    if (!nextStep && orderFallback) {
      var chat = orderFallback.querySelector('a[href="https://t.me/usdctrc2o"]');
      var call = orderFallback.querySelector('a[href^="tel:"]');
      if (chat && call) {
        nextStep = document.createElement('div');
        nextStep.setAttribute('data-order-next', '');
        nextStep.hidden = true;
        nextStep.style.marginTop = '12px';
        var openChat = chat.cloneNode(false);
        openChat.className = 'btn btn--primary';
        openChat.textContent = 'Открыть Telegram';
        var note = document.createElement('p');
        note.style.margin = '10px 0';
        note.append('Или позвоните ', call.cloneNode(true), '. Копирование не отправляет заявку.');
        nextStep.append(openChat, note);
        copy.append(nextStep);
      }
    }
    // Внешняя форма открывается пустой. Только сам клиент вставляет и отправляет текст.
    if (nextStep) {
      var orderHelp = form.querySelector('#order-help');
      if (orderHelp) orderHelp.textContent = 'Скопируйте текст, затем отправьте его через Telegram или форму Яндекса.';
      var sendOptions = document.createElement('div');
      sendOptions.style.cssText = 'display:flex;flex-wrap:wrap;gap:10px';
      var telegram = nextStep.querySelector('a[href="https://t.me/usdctrc2o"]');
      var yandexLink = document.createElement('a');
      yandexLink.href = yandexRequest;
      yandexLink.target = '_blank';
      yandexLink.rel = 'noopener noreferrer';
      yandexLink.className = 'btn btn--ghost';
      yandexLink.textContent = 'Открыть форму Яндекса';
      if (telegram) sendOptions.append(telegram);
      sendOptions.append(yandexLink);
      for (var option of sendOptions.children) {
        option.style.cssText = 'flex:1 1 190px;white-space:normal;text-align:center;justify-content:center;padding:12px 10px';
      }
      var instruction = document.createElement('p');
      instruction.style.margin = '10px 0';
      instruction.textContent = 'Вставьте текст в чат Telegram или в поле «Комментарий» в Яндексе. В Яндексе укажите имя, телефон и почту, затем нажмите «Отправить заявку».';
      nextStep.prepend(sendOptions, instruction);
    }
    var copyRevision = 0;
    function resetCopy() {
      copyRevision += 1;
      copyStatus.textContent = '';
      copyDraft.hidden = true;
      if (nextStep) {
        nextStep.hidden = true;
        if (nextStep.nextElementSibling === copyDraft) copyDraft.after(nextStep);
        if (orderFallback) orderFallback.hidden = false;
      }
      copyText.value = '';
    }
    form.addEventListener('input', resetCopy);
    // Поле телефона может потерять фокус при переходе к ручному копированию.
    form.addEventListener('change', function (event) {
      if (event.target.tagName === 'SELECT') resetCopy();
    });
    form.addEventListener('reset', resetCopy);

    form.addEventListener('submit', async function (e) {
      e.preventDefault();
      var message = orderMessage();
      if (!message) return;

      homeIntent = '';
      resetCopy();
      var revision = copyRevision;
      try {
        await navigator.clipboard.writeText(message);
        if (revision !== copyRevision) return;
        rentalAction('Заявка скопирована');
        copyStatus.textContent = nextStep ? 'Текст скопирован. Выберите, куда его вставить.' : 'Заявка скопирована.';
        if (nextStep) {
          if (orderFallback) orderFallback.hidden = true;
          copyText.value = message;
          copyDraft.hidden = false;
          nextStep.hidden = false;
          // После копирования статус и ссылка могут оказаться под мобильной панелью.
          var chatLink = sendOptions;
          if (chatLink) {
            var statusTop = copyStatus.getBoundingClientRect().top;
            var chatBottom = chatLink.getBoundingClientRect().bottom;
            if (chatBottom - statusTop > window.innerHeight - 170) {
              // На невысоком экране показываем ссылку перед уже скопированным текстом.
              copyDraft.before(nextStep);
              statusTop = copyStatus.getBoundingClientRect().top;
              chatBottom = chatLink.getBoundingClientRect().bottom;
            }
            if (statusTop < 80 || chatBottom > window.innerHeight - 90) {
              window.scrollBy({top: (statusTop + chatBottom - window.innerHeight) / 2, behavior: 'instant'});
            }
          }
        }
      } catch {
        if (revision !== copyRevision) return;
        rentalAction('Предложено ручное копирование');
        copyStatus.textContent = 'Скопируйте текст вручную.';
        if (nextStep) {
          if (orderFallback) orderFallback.hidden = true;
          nextStep.hidden = false;
        }
        copyText.value = message;
        copyDraft.hidden = false;
        copyText.focus();
        copyText.select();
      }
    });

    copy.hidden = false;
    form.hidden = false;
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
    var pickerPlan = document.getElementById('picker-plan');
    var pickerText = document.getElementById('f-picker');
    var previousDetails = '';

    function transferPicker() {
      if (!pickerText || !pickerPlan) return;
      previousDetails = pickerDetails.textContent;
      pickerText.value = previousDetails;
      pickerPlan.hidden = !previousDetails;
      pickerText.dispatchEvent(new Event('input', { bubbles: true }));
    }

    function updatePicker() {
      var values = pickerFields.map(function (field) { return field.value; });
      var complete = values.every(Boolean);
      pickerResult.hidden = !complete;
      pickerHint.hidden = complete;
      pickerDetails.textContent = complete
        ? 'Масса: ' + values[0] + ' · высота: ' + values[1] + ' · вылет: ' + values[2]
        : '';
      if (previousDetails && pickerText.value === previousDetails) transferPicker();
    }

    pickerFields.forEach(function (field) { field.addEventListener('change', updatePicker); });
    function keepLiftSelection() {
      return !fType || !fType.value || /кран|манипулятор|подбор/i.test(fType.value);
    }
    if (fType) fType.addEventListener('change', function () {
      if (!keepLiftSelection() && previousDetails && pickerText.value === previousDetails) {
        previousDetails = pickerText.value = '';
        pickerPlan.hidden = true;
        pickerText.dispatchEvent(new Event('input', { bubbles: true }));
      }
    });
    pickerRequest.addEventListener('click', function () {
      if (fType && (!fType.value || !keepLiftSelection())) {
        fType.value = 'Не знаю — нужен подбор';
        fType.dispatchEvent(new Event('change', { bubbles: true }));
      }
      transferPicker();
    });
    updatePicker();
  }

  /* ---------- Год в футере при необходимости ---------- */
})();

/* ---------- Ориентир аренды по сменам ---------- */
(function () {
  var type = document.getElementById('kk-type');
  var details = document.getElementById('kk-details');
  var shiftsInput = document.getElementById('kk-shifts');
  var overnight = document.getElementById('kk-overnight');
  var overnightField = document.getElementById('kk-overnight-field');
  var price = document.getElementById('kk-price');
  var note = document.getElementById('kk-note');
  var estimate = document.getElementById('autocrane-estimate');
  var request = document.getElementById('kk-request');
  var rentalPlan = document.getElementById('f-rental-plan');
  var rentalPlanContainer = document.getElementById('rental-plan');
  var calculatorPlan = '';

  function validShiftCount() {
    return shiftsInput.validity.valid && Number.isInteger(shiftsInput.valueAsNumber);
  }

  function estimatePlan(selected, shifts) {
    var plan = selected.textContent.trim() + ', смен: ' + shifts;
    if (shifts > 1 && overnight && overnight.value) {
      plan += '; между сменами: ' + overnight.options[overnight.selectedIndex].textContent.trim();
    }
    return plan;
  }

  function setRentalPlan(plan) {
    rentalPlan.value = plan;
    rentalPlanContainer.hidden = !plan;
    rentalPlan.dispatchEvent(new Event('input', { bubbles: true }));
  }

  // В каталоге синхронизацией класса, модели и графика управляет crane-delivery.js.
  var catalog = !!document.getElementById('catalog-model');
  if (!catalog && rentalPlan && rentalPlanContainer) {
    document.querySelectorAll('[data-order-crane]').forEach(function (link) {
      link.addEventListener('click', function () {
        calculatorPlan = '';
        setRentalPlan(link.getAttribute('data-order-crane'));
      });
    });
  }
  var modelInput = document.getElementById('f-crane-model');
  if (modelInput) {
    document.querySelectorAll('[data-request-model]').forEach(function (link) {
      var model = link.getAttribute('data-request-model');
      if (!Array.from(modelInput.options).some(function (opt) { return opt.value === model; })) return;
      link.parentElement.hidden = false;
      link.addEventListener('click', function () {
        modelInput.value = model;
        modelInput.dispatchEvent(new Event('input', { bubbles: true }));
        modelInput.dispatchEvent(new Event('change', { bubbles: true }));
      });
    });
  }
  if (!type || !shiftsInput || !price || !note) return;
  var defaultDetails = details && details.getAttribute('href');

  function updateEstimate() {
    var selected = type.options[type.selectedIndex];
    var selectedPath = selected && selected.value;
    var rate = selectedPath ? Number(selected.dataset.rate) : 0;
    var shifts = shiftsInput.valueAsNumber;
    var validShifts = validShiftCount();
    if (details) {
      var target = selectedPath || defaultDetails;
      // Карточки уже читают число смен из фрагмента. Свободные поля туда не попадают.
      if (validShifts && (location.pathname === '/' || location.pathname === '/index.html')) {
        if (selectedPath === '/avtokrany/25-tonn/') target += '#rent?shifts=' + shifts;
        if (selectedPath === '/avtovyshki/28-metrov/') target += '#shifts=' + shifts;
      }
      details.href = target;
    }
    if (overnightField) overnightField.hidden = !validShifts || shifts <= 1;

    if (calculatorPlan && (!selectedPath || !validShifts || calculatorPlan !== estimatePlan(selected, shifts))) {
      if (rentalPlan.value === calculatorPlan) setRentalPlan('');
      calculatorPlan = '';
    }

    if (!selectedPath) {
      price.textContent = '—';
      note.textContent = 'Выберите технику';
    } else if (!validShifts) {
      price.textContent = '—';
      note.textContent = 'Укажите целое число смен от 1 до 60.';
    } else if (!rate) {
      price.textContent = 'По запросу';
      note.textContent = 'Стоимость уточним по адресу и задаче.';
    } else {
      var hours = selected.dataset.shiftHours;
      price.textContent = (hours ? '' : 'от ') + (rate * shifts).toLocaleString('ru-RU') + ' ₽';
      note.textContent = rate.toLocaleString('ru-RU') + (hours ? ' ₽ за ' + hours + ' часов × ' : ' ₽ за смену × ') + shifts;
    }
  }

  var offroad = document.querySelector('[data-city-offroad]');
  if (offroad) {
    var chassis = document.getElementById('f-drive');
    function updateChassis() {
      var applicable = type.value === '/avtokrany/25-tonn/';
      chassis.parentElement.hidden = !applicable;
      if (!applicable) {
        chassis.value = '';
        chassis.dispatchEvent(new Event('input', { bubbles: true }));
      }
    }
    offroad.addEventListener('click', function () {
      type.value = '/avtokrany/25-tonn/';
      type.dispatchEvent(new Event('change', { bubbles: true }));
      chassis.selectedIndex = 1;
      chassis.dispatchEvent(new Event('input', { bubbles: true }));
      if (!rentalPlan.value.trim() || rentalPlan.value === calculatorPlan) {
        calculatorPlan = validShiftCount() ? estimatePlan(type.selectedOptions[0], shiftsInput.valueAsNumber) : 'Автокран 25 т';
        setRentalPlan(calculatorPlan);
      }
    });
    type.addEventListener('change', updateChassis);
    updateChassis();
  }
  type.addEventListener('change', updateEstimate);
  shiftsInput.addEventListener('input', updateEstimate);
  if (overnight) overnight.addEventListener('change', updateEstimate);

  if (!catalog && request && rentalPlan && rentalPlanContainer) {
    var orderType = document.getElementById('f-type');
    if (orderType) {
      orderType.addEventListener('change', function () {
        if (calculatorPlan && orderType.value !== type.options[type.selectedIndex].dataset.orderType) {
          calculatorPlan = '';
          setRentalPlan('');
        }
      });
    }
    rentalPlan.addEventListener('input', function () {
      if (rentalPlan.value !== calculatorPlan) calculatorPlan = '';
    });
    request.addEventListener('click', function (event) {
      var selected = type.options[type.selectedIndex];
      var selectedPath = selected && selected.value;
      if (!selectedPath || !validShiftCount()) {
        event.preventDefault();
        (selectedPath ? shiftsInput : type).focus();
        return;
      }
      calculatorPlan = estimatePlan(selected, shiftsInput.valueAsNumber);
      if (orderType && selected.dataset.orderType) {
        orderType.value = selected.dataset.orderType;
        orderType.dispatchEvent(new Event('change', { bubbles: true }));
      }
      setRentalPlan(calculatorPlan);
    });
  }

  updateEstimate();
  if (estimate) {
    estimate.hidden = false;
    var shortcut = document.querySelector('[data-shift-link]');
    if (shortcut) {
      shortcut.href = '#autocrane-estimate';
      shortcut.textContent = 'Расчёт по сменам';
    }
  }
})();
