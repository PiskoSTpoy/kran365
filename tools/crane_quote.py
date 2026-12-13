"""Cost, model and quote controls shared by the 25 t, 32 t and 50 t pages."""
from html import escape
from pathlib import Path
import re


def delivery_fields():
    return (Path(__file__).parent / 'templates' / 'crane-delivery.html.inc').read_text('utf-8')


def intro(tonnes, lead, price, phone, display):
    weight = f"{tonnes} тонны" if tonnes == 32 else f"{tonnes} тонн"
    return f'''<section class="page-hero crane-intro"><div class="wrap">
  <span class="eyebrow">Автокраны · {weight}</span><h1>Аренда автокрана {weight} в Москве</h1>
  <div class="crane-options">
  <div class="price-badge"><b>{price}</b><span>ориентир за смену</span></div>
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


def enhance(doc, tn):
    doc = doc.replace('Уезжает после смены и возвращается', 'Уезжает и возвращается')
    doc = doc.replace('Выберите при необходимости', 'Пока не решено')
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/crane-class.css?v=1">\n'
                      '<link rel="stylesheet" href="/assets/shift-sheet.css?v=2">\n'
                      '<link rel="stylesheet" href="/assets/crane-delivery.css?v=1">\n</head>')
    doc = doc.replace('</body>', '<script src="/assets/crane-delivery.js?v=1"></script>\n'
                      '<script src="/assets/shift-sheet.js?v=2"></script>\n</body>')
    doc = doc.replace('Укажите технику, адрес и дату работ.', 'Укажите адрес и дату работ. Наличие машины подтвердит диспетчер.')
    doc = doc.replace('<div class="field"><label for="f-phone">',
                      '<p class="order-steps">Скопируйте готовую заявку и отправьте её в Telegram. Можно также позвонить.</p>'
                      '<div class="field"><label for="f-phone">')
    doc = doc.replace('<li><a href="#stoimost-arendy-za-smenu">Стоимость аренды за смену</a></li>',
                      '<li><a href="#stoimost-arendy-za-smenu">Стоимость аренды за смену</a></li>'
                      '<li><a href="#podacha-i-smeny">Расчёт подачи и возврата</a></li>')
    extra = ('<p id="plan-sync" hidden></p><div id="delivery-request" hidden>'
             '<label for="f-delivery">Подача по вашим данным</label>'
             '<textarea class="input" rows="3" id="f-delivery" readonly data-lift-detail="Расчёт подачи для проверки"></textarea></div>')
    if tn == 25:
        extra += ('<div class="field"><label for="f-drive">Шасси</label>'
                  '<select class="input" id="f-drive" data-lift-detail="Шасси">'
                  '<option value="">Подобрать по объекту</option><option>Вездеход 6×6</option></select></div>'
                  '<small>При выборе 6×6 сбрасывается выбор дорожной модели и наоборот.</small>')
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
