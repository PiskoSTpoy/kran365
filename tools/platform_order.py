"""Адрес подачи и перенос сметы в заявку на автовышку."""

from html import escape
import confirmed_shifts as shifts
from mo_locations import route_places


def enhance(doc, height, rates):
    """Используем готовые поля времени, класса и срока из aside_form."""
    def replace_once(old, new):
        nonlocal doc
        if doc.count(old) != 1:
            raise ValueError(f"Проверьте шаблон заявки на автовышку {height}: {old[:60]}")
        doc = doc.replace(old, new)

    if height is not None and height not in rates:
        raise ValueError(f"Нет в каталоге высот: {height}")
    for meters, rate in rates.items():
        selected = ' selected' if height == meters else ''
        option = f'<option data-rate="{rate or ""}"{selected}>{meters} м</option>'
        if doc.count(option) != 1:
            raise ValueError(f"Проверьте ставку и выбранную высоту {meters} м")
        if meters == 28:
            if rate != shifts.PRICES[shifts.LIFT]:
                raise ValueError("Сверьте ставку за 8 часов для автовышки 28 м")
            replace_once(option, option.replace('data-rate=', 'data-shift-hours="8" data-rate='))

    replace_once('<label for="f-comment">Что нужно и на какой объект</label>',
                 '<label for="f-comment">Какая работа нужна</label>')
    replace_once('placeholder="Задача и адрес объекта"', 'placeholder="Например, монтаж вывески"')
    marker = '<div class="platform-plan">'
    replace_once(marker, '''<div class="platform-location">
      <div class="field">
        <label for="f-platform-place">Район Москвы или населённый пункт</label>
        <input class="input" id="f-platform-place" data-lift-detail="Место подачи"
               placeholder="Например, Одинцово" maxlength="70" aria-describedby="platform-place-hint">
        <p id="platform-place-hint">В ссылках на другие высоты сохраняется только место подачи. Улицу и дом впишите ниже.</p>
      </div>
      <div class="field">
        <label for="f-platform-address">Адрес и въезд на объект</label>
        <input class="input" id="f-platform-address" data-lift-detail="Адрес и въезд"
               placeholder="Улица, дом, корпус, КПП" maxlength="180">
      </div>
    </div>
    ''' + marker)
    replace_once('</output>\n    </div>\n    <div class="field">\n      <label for="f-platform-time">',
                 '''</output>
      <input type="hidden" id="f-platform-estimate" data-lift-detail="Расчёт смен">
    </div>
    <div class="field">
      <label for="f-platform-time">''')
    places = route_places()
    options = ''.join(f'<option value="{escape(name)}"></option>' for name in sorted(places))
    replace_once('id="f-platform-place"', 'id="f-platform-place" list="platform-towns"')
    replace_once('<p id="platform-place-hint">', f'<datalist id="platform-towns">{options}</datalist>'
                 '<p id="platform-place-hint" role="status">')
    replace_once('В ссылках на другие высоты сохраняется только место подачи. Улицу и дом впишите ниже.',
                 'При смене высоты сохраняются срок аренды и место из списка. Точный адрес укажите в выбранной карточке.')
    replace_once('</head>', '<link rel="stylesheet" href="/assets/platform-order.css?v=1">\n</head>')
    replace_once('</body>', '<script src="/assets/platform-order.js?v=22"></script>\n</body>')
    return doc
