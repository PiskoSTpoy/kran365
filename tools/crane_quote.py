"""Cost, model and quote controls shared by all mobile crane classes."""
from html import escape
from pathlib import Path
import re


SHORT_LINK = '<p><a href="/avtokrany/25-tonn/#avtokran-na-2-ili-4-chasa">Автокран 25 т на 2 или 4 часа. Сравнить стоимость со сменой</a></p>'


def hourly_comparison():
    return (Path(__file__).parent / 'templates' / 'hourly-comparison.html.inc').read_text('utf-8').rstrip()


def short_order(shift_price):
    template = Path(__file__).parent / 'templates' / 'short-order.html.inc'
    return template.read_text('utf-8').format(shift_price=escape(shift_price), calculator=hourly_comparison())


def delivery_fields():
    return (Path(__file__).parent / 'templates' / 'crane-delivery.html.inc').read_text('utf-8')


def catalog_order(doc):
    # Порядок важен. Сначала калькулятор записывает текущую сумму, затем её читает печатный лист.
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/crane-delivery.css?v=1">\n</head>')
    doc = doc.replace('<script src="/assets/shift-sheet.js?v=2"></script>',
                      '<script src="/assets/crane-delivery.js?v=15"></script>\n'
                      '<script src="/assets/shift-sheet.js?v=5"></script>')
    doc = doc.replace('Что нужно и на какой объект</label>', 'Задача и требования к крану</label>')
    doc = doc.replace('Техника или задача, адрес и дата', 'Например, монтаж фермы, нужен гусёк')
    extra = """
    <div id="catalog-model" hidden>
      <label for="f-crane-model">Модель для проверки наличия и ставки</label>
      <textarea id="f-crane-model" rows="2" class="input" readonly data-lift-detail="Желаемая модель"></textarea>
      <button class="btn btn--ghost" type="button" id="remove-model">Убрать модель</button>
    </div>
    <p id="plan-sync" hidden></p>
    <div id="delivery-request" hidden>
      <label for="f-delivery">Подача по вашим данным</label>
      <textarea id="f-delivery" class="input" rows="3" readonly data-lift-detail="Расчёт подачи для проверки"></textarea>
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-order-address">Адрес и точка въезда</label>
      <input class="input" id="f-order-address" maxlength="200" data-lift-detail="Адрес и въезд" placeholder="Улица, дом, корпус, КПП">
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-order-window">Дата и время подачи</label>
      <input class="input" id="f-order-window" maxlength="120" data-lift-detail="Дата и время" placeholder="Дата и удобное время въезда">
    </div>
    """
    doc = doc.replace('<div id="rental-plan"', extra + '<div id="rental-plan"')
    doc = doc.replace('Уезжает после смены и возвращается', 'Уезжает и возвращается')
    doc = doc.replace('Выберите при необходимости', 'Пока не решено')
    doc = doc.replace('Укажите технику, адрес и дату работ.',
                      'Укажите адрес, дату и условия работ. <a href="#raschyot-odnoy-ili-neskolkih-smen">'
                      'Изменить график и подачу</a>.')
    return doc.replace('id="order">', 'id="order" style="position:static">')


def intro(tonnes, lead, price, phone, display, two_shifts=None):
    badge = f'<b>{price}</b> <span>ориентир за смену</span>' if price else '<b>Цена по запросу</b>'
    terms = (f'<p class="crane-terms"><a href="#podacha-i-smeny">Две смены {two_shifts}</a>. '
             'Крановщик и топливо включены. Подача отдельно. Длительность смены и НДС уточним в смете.</p>'
             if price and two_shifts else "")
    if tonnes == 25:
        badge = f'<b>{price.removeprefix("от ")}</b> <span>за 8 часов, дорожный кран</span>'
        terms = (f'<p class="crane-terms"><a href="#podacha-i-smeny">Две смены {two_shifts.removeprefix("от ")}</a>. '
                 'Крановщик и топливо включены. Подача отдельно. Условия по НДС уточним в смете.</p>')
        terms += ('<p class="crane-terms"><a href="#avtokran-vezdehod-25-t-6x6">'
                  'Вездеход 25 т 6×6</a> — смена и подача по запросу.</p>')
    weight = f"{tonnes} тонны" if tonnes == 32 else f"{tonnes} тонн"
    return f'''<section class="page-hero crane-intro"><div class="wrap">
  <span class="eyebrow">Автокраны · {weight}</span><h1>Аренда автокрана {weight} в Москве</h1>
  <div class="crane-options">
  <div class="price-badge">{badge}</div>{terms}
  <div class="actions"><a class="btn btn--primary btn--lg" href="#order">Подготовить заявку <span class="arr">→</span></a>
  <a class="btn btn--ghost btn--lg" href="tel:{phone}">{display}</a></div>
  <nav class="crane-links" aria-label="К расчёту и моделям"><a href="#stoimost-arendy-za-smenu" data-shift-link>Условия аренды</a><a href="#pasportnye-harakteristiki-modeley">Модели и стрелы</a></nav></div>
  <p class="lead">{escape(lead)}</p>
</div></section>'''


def models(rows, tn):
    headers = ('Модель и источник', 'Макс. груз', 'Основная стрела', 'Особенности')
    title = 'Шесть моделей автокранов 50 т и длина стрелы' if tn == 50 else 'Паспортные характеристики моделей'
    note = ('Полосы показывают максимальную длину основной стрелы по шкале до 45 м. '
            'Вылет и допустимую массу груза проверяют отдельно. В таблице примеры из каталогов производителей. '
            'Наличие на дату уточним по заявке.' if tn == 50 else
            'В таблице приведены примеры из каталогов производителей. Комплектацию и доступность машины подтверждаем на дату заказа.')
    if tn == 32:
        title = 'Автокран-вездеход 32 т на шасси 6×6 или 8×8'
        note = ('У «Клинцов» 6×6 после <a href="https://oaokaz.ru/news/f6e0fhrj31-modernizatsiya-ks-55729-5k-3-i-ks-55729">модернизации</a> '
                'основная стрела длиннее на 3,8 м, чем у «Галичанина» 8×8 из таблицы. '
                'У «Галичанина» меньше полный опорный контур. '
                'Для расчёта двух вариантов выберите в заявке «Сравнить 6×6 и 8×8 с подачей» и укажите размеры площадки. '
                'Чтобы запросить конкретную модель, выберите её в таблице. Наличие и стоимость подачи уточним на дату работ.')
    parts = [f'<h2 id="pasportnye-harakteristiki-modeley">{title}</h2><p>{note}</p>',
             '<div class="ptable-wrap"><table class="ptable model-list" role="table" aria-labelledby="pasportnye-harakteristiki-modeley">',
             '<thead role="rowgroup"><tr role="row">',
             *(f'<th scope="col" role="columnheader">{s}</th>' for s in headers),
             '</tr></thead><tbody role="rowgroup">']
    for row in rows:
        parts.append('<tr role="row">')
        for i, value in enumerate(row):
            parts.append('<td role="cell">')
            if i in (1, 2):
                parts.append(f'<span class="mobile-label" aria-hidden="true">{headers[i]}</span>')
            parts.append(value if value.startswith('<') else '<br>'.join(escape(s) for s in value.splitlines()))
            if i == 2 and tn == 50:
                length = max(float(x.replace(',', '.')) for x in re.findall(r'\d+(?:,\d+)?', value))
                parts.append(f'<span class="boom-length" style="--ratio:{length / 45:.2%}" aria-hidden="true"></span>')
            parts.append('</td>')
        parts.append('</tr>')
    return ''.join(parts) + '</tbody></table></div>'


def comparison(rates, date):
    def rub(value):
        return f"{value:,} ₽".replace(',', ' ')
    rows = []
    for tn in (40, 50, 60, 70):
        title = '50 т' if tn == 50 else f'<a href="/avtokrany/{tn}-tonn/">{tn} т</a>'
        delta = rates[tn] - rates[50]
        label = ('Дешевле на ' if delta < 0 else 'Дороже на ') + rub(abs(delta)) if delta else 'База сравнения'
        rows.append(f'<tr><th scope="row">{title}</th><td>от {rub(rates[tn])}</td><td>{label}</td></tr>')
    return f'''<div class="crane-hours"><h3 id="chasy-na-obekte">Сколько времени нужно на объекте</h3>
<p>Допустим, монтаж идёт с 9:00 до 17:00 два дня подряд. Это 16 часов на площадке. Если смена включает 7 часов работы и час подачи каждый день, в двух сменах оплачено 14 рабочих часов. Остаётся согласовать ещё 2 часа. Если подача занимает час только в первую смену, а вторая даёт полные 8 часов, останется 1 час.</p>
<p>Это пример сравнения условий. <a href="#order">Укажите график работ в заявке</a>, чтобы диспетчер уточнил длительность смены и доплаты.</p></div>
<h3 id="sravnenie-smen">Сколько стоит смена автокрана 40, 50, 60 и 70 т</h3>
<p>Если по расчёту подъёма подходят несколько классов, сравните стоимость работы за одинаковое число смен. Например, за две смены разница между ориентирами для 50 и 60 т составит {rub(2 * abs(rates[60] - rates[50]))}. Затраты на подачу и перевозку противовесов могут изменить итог.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Класс</th><th scope="col">За смену</th><th scope="col">Разница с 50 т за смену</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p>Ориентиры КРАН365 от {date} года. Для сравнения предложений запросите длительность смены, минимальный заказ, доплаты и условия по НДС. В <a href="#stoimost-arendy-za-smenu">расчёте по сменам</a> можно распечатать лист с полями для этих условий.</p>'''


def enhance(doc, tn=None):
    """Общая форма расчёта подачи. Без фиксированного класса — выбор на странице области."""
    doc = doc.replace('Уезжает после смены и возвращается', 'Уезжает и возвращается')
    doc = doc.replace('Выберите при необходимости', 'Пока не решено')
    version_css = 2 if 'class="crane-terms"' in doc else 1
    doc = doc.replace('</head>', f'<link rel="stylesheet" href="/assets/crane-class.css?v={version_css}">\n'
                      '<link rel="stylesheet" href="/assets/shift-sheet.css?v=2">\n'
                      '<link rel="stylesheet" href="/assets/crane-delivery.css?v=1">\n</head>')
    sheet = 5 if tn else 4
    if tn in (60, 90, 150, 250):
        # Доставка плит за весь заказ не зависит от числа выездов самого крана.
        marker = '<div role="status" aria-atomic="true">\n    <p id="kk-travel">'
        assert marker in doc
        doc = doc.replace(marker, """<div class="field" id="kk-ballast-panel" hidden>
    <label for="kk-ballast">Доставка и вывоз противовеса за весь заказ, ₽</label>
    <input class="input" id="kk-ballast" inputmode="decimal" aria-describedby="kk-ballast-note">
    <small id="kk-ballast-note">Введите сумму из сметы, если перевозка оплачивается отдельно. Если она включена или не нужна, укажите 0. Оставьте поле пустым, если стоимость неизвестна.</small>
  </div>
  """ + marker)
    doc = doc.replace('</body>', f'<script src="/assets/crane-delivery.js?v={16 if tn == 50 else 14}"></script>\n'
                      f'<script src="/assets/shift-sheet.js?v={sheet}"></script>\n</body>')
    doc = doc.replace('Укажите технику, адрес и дату работ.', 'Укажите адрес и дату работ. Наличие машины подтвердит диспетчер.')
    doc = doc.replace('<div class="field"><label for="f-phone">',
                      '<p class="order-steps">Скопируйте готовую заявку и отправьте её в Telegram. Можно также позвонить.</p>'
                      '<div class="field"><label for="f-phone">')
    if 'id="podacha-i-smeny"' in doc:
        doc = doc.replace('<li><a href="#stoimost-arendy-za-smenu">Стоимость аренды за смену</a></li>',
                      '<li><a href="#stoimost-arendy-za-smenu">Стоимость аренды за смену</a></li>'
                      '<li><a href="#podacha-i-smeny">Расчёт подачи и возврата</a></li>')
    extra = ('<p id="plan-sync" hidden></p><div id="delivery-request" hidden>'
             '<label for="f-delivery">Подача по вашим данным</label>'
             '<textarea class="input" rows="3" id="f-delivery" readonly data-lift-detail="Расчёт подачи для проверки"></textarea></div>')
    if 'id="kk-delivery"' not in doc:
        extra = '<p id="plan-sync" hidden></p>'
    if tn == 25:
        extra += ('<div class="field"><label for="f-drive">Шасси</label>'
                  '<select class="input" id="f-drive" data-lift-detail="Шасси">'
                  '<option value="">Подобрать по объекту</option><option>Вездеход 6×6</option></select></div>'
                  '<small>Для вездехода 6×6 уточним цену смены и подачи отдельно. Если выбрать дорожную модель, отметка 6×6 снимется.</small>')
    else:
        doc = doc.replace('График работы</label>', 'Часы работы на объекте по дням</label>')
        doc = doc.replace('Часы на объекте, число смен', 'Например, 2 дня с 9:00 до 17:00')
    if tn == 50:
        doc = doc.replace('>Шесть моделей автокранов 50 т и длина стрелы</a></li>',
                          '>Шесть моделей и длина стрелы</a></li><li><a href="#transportnye-gabarity-galichanin-50-t">Габариты для въезда</a></li>')
        doc = doc.replace('<li><a href="#chto-vhodit-v-smetu-po-adresu">',
                          '<li><a href="#chasy-na-obekte">Рабочие часы и время подачи</a></li>'
                          '<li><a href="#sravnenie-smen">Цены на 40, 50, 60 и 70 т</a></li>'
                          '<li><a href="#chto-vhodit-v-smetu-po-adresu">')
    return doc.replace('<div id="rental-plan"', extra + '<div id="rental-plan"')


def site_examples(tn, rates):
    """What to compare before submitting a shift enquiry for this class."""
    if tn == 16:
        return (
            '<h3 id="razgruzka-so-sklada">Сколько стоит разгрузка одной фуры краном 16 т</h3>'
            '<p>Если у вас есть предложение другого подрядчика, укажите итог с подачей и число рабочих часов. '
            'КРАН365 проверит, можно ли выполнить тот же заказ дешевле. Пришлите условия без реквизитов и личных данных.</p>'
            '<p><strong>Пример сравнения за восемь часов.</strong> Допустим, вам предложили 18 800 ₽ за семь часов работы '
            'и час подачи. Если за восьмой час на объекте в смете указано 2 000 ₽, работа с 09:00 до 17:00 обойдётся '
            'в 20 800 ₽ с подачей. Чтобы сэкономить 1 000 ₽, нужна вторая смета не дороже 19 800 ₽ со всеми такими же расходами. '
            'Это пример расчёта бюджета, не тариф КРАН365.</p>'
            '<p><a href="#f-other-quote">Проверить, можно ли снизить цену заказа</a> · '
            '<a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">Сравнить две сметы на свой график</a></p>'
            '<p>Для короткой разгрузки уточните минимальное время заказа, '
            'стоимость подачи и с какого момента оплачивается ожидание машины.</p>'
            '<p>Например, фура встанет у ворот склада, а груз надо перенести за ограждение. '
            'Отметьте на плане место крана, положение груза в кузове и точку выгрузки. '
            'В заявке укажите <a href="/avtokrany/#raschet-vyleta">оба горизонтальных вылета</a>, '
            'массу одной позиции с оснасткой, высоту ограждения и время въезда. '
            'Если фур несколько, приложите <a href="/uslugi/razgruzka-fur/#kak-soglasovat-podachu-na-sklad">график разгрузки на складе</a>.</p>'
        )
    if tn == 200:
        return (
            '<h3 id="podacha-komplekta-200-t">Как запросить цену на кран 200 т с доставкой комплекта</h3>'
            '<p>Стоимость смены автокрана 200 т в Москве и области КРАН365 рассчитывает по заявке. '
            'Для сравнения смет запросите отдельно смены крана, подачу и возврат, доставку и вывоз '
            'противовеса, сборку и время ожидания.</p>'
            '<p>Например, кран может въехать на площадку утром, а грузовой транспорт принимают только после обеда. '
            'Сообщите оба окна, адреса КПП и место разгрузки. Уточните, с какого момента считают смену '
            'и когда кран будет готов к первому подъёму. '
            '<a href="#order" data-delivery-choice="roundtrip">Выделить доставку противовеса в заявке</a>.</p>'
        )
    if not rates.get(tn):
        return ""
    if tn in (40, 100):
        terms = (
            'Для разгрузки с последующим монтажом отметьте, когда прибудут машины и когда бригада сможет принять груз. '
            'Если у крана две стоянки, приложите <a href="/avtokrany/#raschet-vyleta">расчёт вылетов</a> для каждой. '
            'Для выезда за МКАД уточните <a href="/geo/moskovskaya-oblast/#kak-proveryaem-marshrut-i-platnye-uchastki">платные участки маршрута</a>.'
            if tn == 40 else
            'При заказе крана 100 т согласуйте время на подготовку машины и разгрузку противовеса. '
            'Транспорт для балласта может приехать отдельно. Укажите доступное окно для второй машины. '
            'Смотрите <a href="#liebherr-ltm-1100-5-3-protivoves">пример комплектации Liebherr</a> или '
            '<a href="#order" data-delivery-choice="roundtrip">запросите отдельную строку на доставку и вывоз</a>.'
        )
        return (
            '<h3 id="chasy-na-ploschadke">Сколько часов смены останется на площадке</h3>'
            '<p>Уточните начало отсчёта смены, входит ли в неё дорога и как оплачивается ожидание. '
            'Например, при восьми оплаченных часах и одном часе на дорогу внутри смены '
            'на объект остаётся семь часов. Если за проезд платят отдельно, уточните, '
            'все ли восемь часов доступны на объекте. Это пример сравнения условий, график согласуют для конкретного заказа.</p>'
            f'<p>{terms}</p>'
        )
    if tn in (60, 70, 90):
        other, task = {
            60: (50, 'Для подачи на кровлю сравните <a href="#liebherr-1060-3-1-vysota-kryuka-60-m">высоту крюка и рабочий вылет</a>. '
                     'Для Liebherr LTM 1060-3.1 посмотрите <a href="#dostavka-protivovesa">два варианта перевозки противовеса</a>.'),
            70: (60, 'Для дальнего пролёта приложите схему стоянки. '
                     'Сначала проверьте <a href="#liebherr-1070-4-2-na-vylete-20-m">условия подъёма на заданном вылете</a>.'),
            90: (100, 'Для установки оборудования за зданием важна вся траектория. '
                      'Согласуйте время въезда, оформление пропусков, оплату ожидания и итог с учётом НДС. К заявке приложите план с высотой препятствий и <a href="#liebherr-1090-4-2-na-vylete-40-m">вылетом до места установки</a>.')
        }[tn]
        if not rates.get(other):
            return f'<p>{task}</p>'
        delta = format(abs(rates[tn] - rates[other]) * 2, ',').replace(',', ' ')
        return (f'<p>{task} Если по проекту подходят оба класса, сравните расходы за две смены. '
                f'Разница между {tn} т и <a href="/avtokrany/{other}-tonn/#stoimost-arendy-za-smenu">{other} т</a> '
                f'по опубликованным ставкам составляет {delta} ₽ без подачи и доплат.</p>')
    if tn in (150, 250):
        return ('<p>Укажите подачу крана и отдельно стоимость перевозки плит за весь заказ. Если противовес едет '
                'отдельно, уточните стоимость его перевозки в <a href="#dostavka-protivovesa">смете на комплект</a>. '
                'При сравнении с <a href="/avtokrany/200-tonn/#podacha-komplekta-200-t">краном 200 т</a> '
                'запросите расчёт по той же схеме объекта и графику.</p>')
    return ""
