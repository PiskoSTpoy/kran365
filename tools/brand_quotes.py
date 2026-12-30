"""Аренда автокрана по списку допустимых моделей."""
from html import escape
from data_marki import MARKI_DATA
from local_dispatch import insert

URL = '/avtokrany/kitayskie/'
FILE = URL[1:] + 'index.html'
TITLE = 'Аренда автокранов SANY, XCMG и Zoomlion в Москве — 25 и 50 т'
H1 = 'Аренда китайских автокранов 25 и 50 т в Москве и области'
LEAD = ('Если на объект допускают несколько марок, запросите у КРАН365 расчёт для каждой на одни и те же даты. '
        'Отметьте подходящие модели SANY, XCMG и Zoomlion. Диспетчер уточнит наличие, стоимость смены с машинистом и топливом и подачу по адресу.')
DESC = ('Сравните шесть автокранов SANY, XCMG и Zoomlion по длине основной стрелы. Запросите цену аренды и посчитайте расходы на несколько смен с подачей.')
MODELS = {
    'SANY': ('STC250T5-8', 'STC500T5'),
    'XCMG': ('XCT25L5_S1', 'XCT50G5-1S'),
    'Zoomlion': ('ZTC250R531', 'ZTC500A562-3'),
}
FAQ = [
    ('Сколько стоит смена SANY 25 т?',
     'Цену конкретной модели, например STC250T5-8, уточняем на дату заказа. Для сравнения, дорожный автокран 25 т без условия по марке стоит 23 880 ₽ за 8 часов с машинистом и топливом. Подачу считаем отдельно.'),
    ('Как запросить две модели, если третью заказчик не согласовал?',
     'Отметьте в форме только два допустимых индекса. В комментарии укажите, кто согласует замену. Если в документах указан один индекс без права замены, оставьте только его.'),
    ('Как сравнить предложение 7 + 1 и восемь часов работы?',
     'Если один час уходит на подачу, на объекте остаётся семь часов. Для восьми часов работы узнайте цену дополнительного часа и прибавьте её к ставке за каждую такую смену. Включённую подачу повторно не прибавляйте.'),
]


def prose():
    text = '<h2 id="sravnenie">Какая основная стрела у каждой модели</h2>'
    text += '<p>Например, у SANY STC250T5-8 основная стрела до 41 м, у XCMG XCT25L5_S1 того же класса — до 43 м. По одной длине стрелы нельзя определить рабочий вылет, высоту подъёма или допустимую массу груза. Для проверки нужны грузовая таблица конкретной машины и схема работ.</p>'
    for i, tons in enumerate((25, 50)):
        text += f'<h3>Автокраны {tons} т</h3><table><thead><tr><th scope="col">Модель и источник</th><th scope="col">Основная стрела</th></tr></thead><tbody>'
        for brand, models in MODELS.items():
            model = models[i]
            data = MARKI_DATA[brand.lower()]
            length = next(row[2] for row in data['lineup'] if row[0] == model)
            source = next(row[1] for row in data['sources'] if model in row[0])
            text += f'<tr><td><a href="{escape(source)}">{brand} {model}</a></td><td>{length}</td></tr>'
        text += f'</tbody></table><p><a href="/avtokrany/{tons}-tonn/">Условия аренды крана {tons} т без привязки к марке</a></p>'
    return text + """
<p>Другие исполнения и размеры машин смотрите в каталогах <a href="/avtokrany/marki/sany/">SANY</a>, <a href="/avtokrany/marki/xcmg/">XCMG</a> и <a href="/avtokrany/marki/zoomlion/">Zoomlion</a>. Модели в таблицах приведены для сравнения. Наличие на объекте к нужному часу подтверждаем отдельно.</p>
<h2>Когда разница в подаче меняет итоговую цену</h2>
<p>Допустим, за смену первого крана просят на 2 000 ₽ меньше, зато подача за весь заказ дороже на 5 000 ₽. За два дня первый вариант обойдётся на 1 000 ₽ дороже, а за три дня даст экономию 1 000 ₽. Это пример расчёта при одинаковом составе работ и одной подаче.</p>
<p>Если между сменами кран уезжает, уточните, сколько выездов оплатить. Сложите стоимость всех подач и прибавьте к стоимости смен. Сравнивайте суммы на одинаковых условиях по НДС и продолжительности работы.</p>
<p><a href="#brand-budget">Выбрать модели и сравнить суммы за весь заказ</a></p>"""


def fields():
    text = """<div id="brand-budget" hidden>
    <h3>Какие автокраны рассчитать</h3>
    <label for="bq-class">Класс крана</label>
    <select class="input" id="bq-class"><option value="25">25 т</option><option value="50">50 т</option></select>
    <label for="bq-days">Число смен по 8 часов</label>
    <input class="input" id="bq-days" type="number" required min="1" max="365" value="1">
    <p>Отметьте одну или несколько моделей. Если цены уже известны, впишите их для себя. Суммы останутся в браузере и в заявку не попадут. Укажите 0, если подача включена.</p>"""
    for i, tons in enumerate((25, 50)):
        for brand, models in MODELS.items():
            key = f'bq-{tons}-{brand.lower()}'
            text += f"""
    <div data-tons="{tons}" style="margin:14px 0">
      <label><input type="checkbox" value="{brand} {models[i]}"> <b>{brand} {models[i]}</b></label>
      <div hidden>
        <label for="{key}-rate">Смена за 8 часов, ₽</label>
        <input class="input ym-disable-keys" id="{key}-rate" type="text" inputmode="numeric" pattern="[0-9]+" maxlength="9" placeholder="Уточнить">
        <label for="{key}-trip">Подача за все выезды, ₽</label>
        <input class="input ym-disable-keys" id="{key}-trip" type="text" inputmode="numeric" pattern="[0-9]+" maxlength="9" placeholder="Уточнить">
        <output></output>
      </div>
    </div>"""
    return text + """
    <p id="bq-diff" aria-live="polite"></p>
    <input id="bq-request" type="hidden" data-lift-detail="Запрос стоимости аренды">
    </div>"""


def enhance(path, doc):
    if path == FILE:
        doc = insert(doc, '<div class="field" style="margin-top:12px"><label for="f-comment">', fields())
        return insert(doc, '</body>', '<script src="/assets/brand-quotes.js?v=1"></script>')
    anchors = {
        'avtokrany/index.html': ('arenda-avtokrana-po-gruzopodyomnosti', 'Нужен китайский автокран для объекта в Москве или области?'),
        'avtokrany/25-tonn/index.html': ('pasportnye-harakteristiki-modeley', 'Для класса 25 т можно запросить отдельные предложения по трём маркам.'),
        'avtokrany/50-tonn/index.html': ('pasportnye-harakteristiki-modeley', 'Если в проекте допускаются разные краны 50 т, укажите согласованные индексы.'),
    }
    for brand, models in MODELS.items():
        slug = brand.lower()
        anchors[f'avtokrany/marki/{slug}/index.html'] = (
            f'primery-modeley-{slug}', f'Допускается замена {brand} {models[0]} или {models[1]} на другую марку?')
    if path in anchors:
        anchor, intro = anchors[path]
        doc = insert(doc, f'<h2 id="{anchor}"', f'<p>{intro} <a href="{URL}">Сравните SANY, XCMG и Zoomlion</a> по длине стрелы и расходам за все смены с подачей.</p>')
    return doc
