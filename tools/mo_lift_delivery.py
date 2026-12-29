"""Аренда автовышки за МКАД. Стоимость поездок только по данным заявки."""
from urllib.parse import quote
import confirmed_shifts as shifts

URL = '/avtovyshki/moskovskaya-oblast/'
FILE = URL[1:] + 'index.html'
H1 = 'Аренда автовышки в Московской области'
TITLE = H1 + ' — цены с подачей | КРАН365'
PRICE = shifts.PRICES[shifts.LIFT]
CITIES = {
    "noginsk": "Для работы у двух доков в Ногинске уточните, считается ли выезд через КПП новой подачей.",
    "podolsk": "Если у склада в Подольске два окна для разгрузки, сравните стоянку и повторный выезд.",
    "ramenskoe": "Для обшивки ангара в Игумнове укажите, можно ли оставить машину у корпуса между сменами.",
}


def rub(value):
    return f"{value:,} ₽".replace(",", " ")


LEAD = (f'Автовышка 28 м в КРАН365 стоит {rub(PRICE)} за 8 часов с оператором и топливом. '
        'Подачу до объекта и возврат рассчитываем отдельно. Сравните два варианта на одном маршруте по вашей смете.')
DESC = (f'Аренда автовышки в Подмосковье. 28 м — {rub(PRICE)} за 8 часов с оператором и топливом без подачи. '
        'Расчёт за МКАД по километрам или за выезд, с учётом стоянки.')
SUMMARY = (f'- [Аренда автовышки в Московской области]({URL}) — 28 м за 8 часов с оператором и топливом '
           f'{rub(PRICE)}, без подачи. Сравнение ежедневной подачи и стоянки по условиям заказчика.')


def city_link(slug, place):
    if slug not in CITIES:
        return ''
    suffix = '#place=' + quote(place)
    extra = (f' <a href="/avtovyshki/s-lyulkoy/{suffix}">Уточнить размер и поворот люльки для монтажа панелей</a>.'
             if slug == 'ramenskoe' else '')
    return (f'<p>{CITIES[slug]} <a href="{URL}{suffix}">Рассчитать аренду автовышки с подачей за МКАД</a>.'
            f'{extra}</p>')


LINK = f'<p><a href="{URL}">Рассчитать аренду автовышки в Московской области с подачей</a> по километрам или по цене выезда туда и обратно.</p>'
FAQ = [
    ('Сколько стоят две смены автовышки 28 м в Московской области?',
     f'В КРАН365 две смены по 8 часов стоят {rub(PRICE * 2)} с оператором и топливом. '
     'К сумме добавляют согласованную подачу и возврат. Если машина остаётся на объекте, отдельно уточните расходы на стоянку и ожидание.'),
    ('Как считают подачу, если машина возвращается другой дорогой?',
     'Укажите оплачиваемый пробег отдельно до объекта и обратно. Если обратная дорога уже включена в стоимость подачи, в поле возврата поставьте ноль. '
     'Если у двух направлений разные ставки, запросите общую сумму за поездку и выберите расчёт за выезд.'),
    ('Можно ли заказать автовышку в область на два часа?',
     'Укажите населённый пункт, время доступа и высоту работ. Минимальную оплату и подачу уточним по адресу. '
     'Деление ставки за смену на восемь не даёт цену короткого заказа.'),
]


def content(rates):
    assert PRICE == rates[28]
    rows = ''
    for h in (18, 21, 28, 32, 40, 45, 50):
        price = rates[h]
        prefix = '' if h == 28 else 'от '
        one, two = (prefix + rub(price), prefix + rub(2 * price)) if price else ('по запросу', 'по запросу')
        rows += (f'<tr><th scope="row"><a href="/avtovyshki/{h}-metrov/">{h} м</a></th>'
                 f'<td>{one}</td><td>{two}</td></tr>')
    return f"""
<h2 id="podacha">Сколько стоит автовышка с подачей за МКАД</h2>
<p>За две смены по 8 часов работа <a href="/avtovyshki/28-metrov/">вышки 28 м</a> стоит <strong>{rub(2 * PRICE)}</strong>. Предположим, в смете указано 18 оплачиваемых километров до ворот и 22 обратно. Если вышка приезжает дважды, к цене работы добавится оплата за 80 км. Если остаётся на объекте, оплачиваются 40 км и согласованные расходы за перерыв.</p>
<p>Укажите только те километры, которые оплачиваются по вашей смете. Откуда их считать, уточните у диспетчера. Если сумма за поездку известна целиком, выберите «За выезд».</p>
<section id="road" class="price-terms" hidden aria-label="Расчёт выездов">
<div class="price-terms__cols">
<div class="field"><label for="road-place">Город или посёлок</label><input id="road-place" list="platform-towns" maxlength="70" class="input" placeholder="Например, Ногинск"></div>
<div class="field"><label for="road-height">Автовышка</label><select class="input" id="road-height"></select></div>
<div class="field"><label for="road-shifts">Число смен</label><input id="road-shifts" inputmode="numeric" maxlength="4" class="input"></div>
<div class="field"><label for="road-mode">Как считают подачу</label><select class="input" id="road-mode">
<option value="km">За километр</option><option value="trip">За выезд</option></select></div>
<div class="field"><label for="road-out">До объекта, км</label><input id="road-out" inputmode="decimal" maxlength="9" class="input"></div>
<div class="field"><label for="road-back">Обратно, км</label><input id="road-back" inputmode="decimal" maxlength="9" class="input"></div>
<div class="field"><label for="road-rate">Ставка из сметы, ₽/км</label><input id="road-rate" inputmode="decimal" maxlength="13" class="input"></div>
<div class="field" hidden><label for="road-trip">Выезд с возвратом, ₽</label><input id="road-trip" inputmode="decimal" maxlength="13" class="input"></div>
<div class="field"><label for="road-stay">Стоянка и ожидание за весь перерыв, ₽</label><input id="road-stay" inputmode="decimal" maxlength="13" class="input" placeholder="0, если бесплатно"></div>
</div>
<div aria-live="polite">
<p id="road-work"></p>
<p><strong id="road-daily"></strong></p>
<p><strong id="road-once"></strong></p>
<p id="road-diff"></p>
</div>
<p><button type="button" class="btn btn--primary" id="road-apply" disabled>Добавить расчёт в заявку</button></p>
<small id="road-info" role="status">В заявке отметим, что вы указали расходы на поездку. Диспетчер проверит сумму по адресу и дате.</small>
</section>
<p>Если условия подачи неизвестны, <a href="#order">запросите расчёт по адресу</a>. Для нескольких смен у одного корпуса уточните, разрешена ли стоянка, где будет находиться техника и входит ли ожидание в оговорённую сумму. При разных маршрутах по дням присылайте список адресов.</p>
<h2 id="ceny">Цены на одну и две смены без подачи</h2>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Высота</th><th scope="col">1 смена</th><th scope="col">2 смены</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>Ставка для 28 м подтверждена на 8 часов. Цены со словом «от» служат ориентиром. Длительность смены, комплектацию и условия по НДС для каждого варианта уточняйте при заказе. {shifts.sheet_link()}.</p>
<h2 id="goroda">Что уточнить для подачи в Подмосковье</h2>
<ul>
<li><a href="/geo/noginsk/#avtovyshka">Ногинск и Обухово.</a> Для замены светильников у двух доков отметьте ворота на схеме. Если между ними есть внутренний проезд, уточните, доступен ли он вышке в рабочее время.</li>
<li><a href="/geo/podolsk/#avtovyshka">Подольск.</a> Для работы над складскими воротами укажите время, когда освободится площадка перед доком. Сообщите, можно ли оставить там машину до следующей смены.</li>
<li><a href="/geo/ramenskoe/#avtovyshka">Раменское и Игумново.</a> Для обшивки ангара отметьте, в какие дни понадобится <a href="/avtovyshki/s-lyulkoy/">люлька с поворотом</a> и в какой день работает только кран.</li>
</ul>
<p><a href="/geo/moskovskaya-oblast/#okruga" data-platform-district>Выбрать округ Московской области</a> или <a href="/avtovyshki/na-chas/">запросить короткий выезд</a>.</p>"""
