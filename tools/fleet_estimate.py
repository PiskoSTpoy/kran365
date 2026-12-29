"""Прайс и состав заявки для нескольких машин на одном объекте."""
import csv
import confirmed_shifts as shifts
from html import escape
from io import StringIO


def price_groups(cranes, lifts, loaders, excavators, trucks, tasks, trailer):
    task_rates = {row[0]: row[5] for row in tasks}
    groups = [
        ('Автокраны', [(f'Автокран {t} т', p, f'/avtokrany/{t}-tonn/') for t, p in cranes]),
        ('Манипуляторы', [(f'Манипулятор, стрела {t} т', p, f'/manipulyatory/{t}-tonn/') for t, p in loaders]),
        ('Автовышки', [(f'Автовышка {h} м', p, f'/avtovyshki/{h}-metrov/') for h, p in lifts]),
        ('Экскаваторы и погрузчики', [(label, p, f'/ekskavatory/{slug}/') for slug, label, _, p in excavators]),
        ('Самосвалы', [(label, p, f'/samosvaly/{slug}/') for slug, label, _, p in trucks]),
        ('Бурение и уборка', [
            ('Вездеход с КМУ, шнек 150–250 мм', task_rates['ustanovka-stolbov'], '/uslugi/ustanovka-stolbov/'),
            ('МТЗ со щёткой', task_rates['uborka-snega-mtz'], '/uslugi/uborka-snega-mtz/'),
        ]),
        ('Перевозка техники', [('Низкорамный трал 20 т', trailer, '/traly/')]),
    ]
    return groups


def price_csv(groups, date, site, phone):
    """CSV с заголовками для русской локали Excel, числовыми ставками и пустыми ценами по запросу."""
    output = StringIO(newline="")
    writer = csv.writer(output, delimiter=";", lineterminator="\n")
    writer.writerow(["Группа", "Техника", "Ставка за смену, ₽", "Статус цены", "Дата прайса",
                     "Условия", "Карточка техники", "Диспетчер КРАН365"])
    for group, items in groups:
        for label, price, url in items:
            note = ("Оператор и топливо включены. Подача отдельно. " if group in ("Автокраны", "Автовышки")
                    else "Состав смены и подачу уточнить. ")
            if url == "/avtokrany/25-tonn/":
                note += "Ставка для дорожного крана. Для вездехода 25 т с приводом 6×6 ставка и подача по запросу. "
            if url == "/traly/":
                note = "Трал до 20 т. Рейс с грузом, ожидание и обратный пробег уточнить по маршруту. "
            fixed = url in shifts.PRICES
            if fixed:
                note += "Смена 8 часов. Доплаты и НДС по смете."
            else:
                note += "Длительность смены, доплаты и НДС по смете."
            if price is not None and (not isinstance(price, int) or price <= 0):
                raise ValueError(f"Проверьте цену для {label}")
            status = "Ставка за 8 часов" if fixed else "Ориентир" if price else "По запросу"
            row = [group, label, price, status, shifts.DATE if fixed else date,
                   note, site + url, f"Тел. {phone}"]
            if any(str(cell).lstrip().startswith(("=", "-", "+", "@")) for cell in row):
                raise ValueError(f"Недопустимое значение CSV для {label}")
            writer.writerow(row)
    return output.getvalue().encode("utf-8-sig")


def price_section(cranes, lifts, loaders, excavators, trucks, tasks, date, human, trailer):
    groups = price_groups(cranes, lifts, loaders, excavators, trucks, tasks, trailer)
    markup = ''
    for title, rows in groups:
        markup += f'<details class="rate-list"><summary style="cursor:pointer;padding:12px 0"><strong>{title}</strong></summary>'
        markup += ('<div class="ptable-wrap"><table class="ptable"><thead><tr>'
                   '<th>Техника</th><th>Цена за смену</th></tr></thead><tbody>')
        for label, rate, url in rows:
            amount = f'{rate:,} ₽'.replace(',', ' ') if rate else 'По запросу'
            if url in shifts.PRICES:
                assert rate == shifts.PRICES[url]
                amount += ' за 8 часов'
                if url == shifts.CRANE:
                    amount += ', дорожный кран'
            elif rate:
                amount = 'от ' + amount
            markup += (f'<tr data-shift-rate="{rate or ""}"><td><a href="{url}">{escape(label)}</a></td>'
                       f'<td>{amount}</td></tr>')
        markup += '</tbody></table></div></details>'
    base = dict(cranes)[25]
    lift = dict(lifts)[18]
    def rub(value):
        return f'{value:,} ₽'.replace(',', ' ')
    return f"""
    <h2 id="ceny-za-smenu">Цены на аренду спецтехники за смену в Москве и области</h2>
    <p>Дорожный автокран 25 т — {rub(shifts.PRICES[shifts.CRANE])}, автовышка 28 м — {rub(shifts.PRICES[shifts.LIFT])}
    за 8 часов с оператором и топливом без подачи. КРАН365 подтвердил эти ставки {shifts.STAMP}.
    Для вездехода 6×6 нужен отдельный расчёт. Другие цены указаны как ориентиры от <time datetime="{date}">{human}</time> года.
    Откройте нужную группу, чтобы посмотреть ставку и условия конкретной машины.
    Для манипуляторов указан номинал стрелы. Грузоподъёмность борта уточняйте отдельно.</p>
    <p><a href="/kran365-prices.csv" download>Скачать прайс по этим группам техники (CSV)</a>.
    Файл можно открыть в Excel. Пустая ячейка цены означает, что нужен расчёт по заявке.</p>
    {markup}
    <p>У автокрана в смену входят работа оператора и топливо. Ставки относятся к классам техники.
    Длительность смены для других классов, подачу, оснастку, переработку и НДС уточняйте в смете.
    Для <a href="/traly/#skolko-eto-stoit">трала 20 т</a> указана смена. Стоимость перевозки крана или другой техники зависит от массы и габаритов груза, маршрута и обратного пробега. <a href="/pricing.md">Прайс в текстовом формате</a>.</p>
    <h2 id="smeta-na-tehniku">Как посчитать аренду нескольких машин на один объект</h2>
    <p>Например, автокран 25 т нужен на одну смену для разгрузки, а автовышка 18 м на две смены для монтажа.
    По ставкам из таблицы это {rub(base)} + 2 × {rub(lift)} = <strong>{rub(base + 2 * lift)}</strong>
    до подачи и доплат. Состав техники для конкретного объекта проверяют по условиям работ.</p>
    <section id="fleet" class="price-terms" hidden aria-label="Расчёт стоимости смен нескольких машин">
      <p>Добавьте по строке на каждую машину. Число полных смен указывайте отдельно для каждой.
      Повторные выезды согласуйте с диспетчером.</p>
      <div id="fleet-rows"></div>
      <div id="fleet-add-row"><button type="button" class="btn btn--ghost" id="fleet-add" style="color:var(--ink);border:1px solid currentColor">Добавить машину</button></div>
      <p id="fleet-total" role="status" aria-atomic="true" style="margin:16px 0;font-weight:bold"></p>
      <a class="btn btn--primary" href="#order" id="fleet-apply" style="color:white;text-decoration:none">Перенести в заявку</a>
      <p style="margin-top:12px">В заявку попадут названия машин и число смен. В комментарии укажите адрес, даты и задачу.</p>
    </section>
    <script defer src="/assets/fleet.js?v=1"></script>"""


def attach_order(html):
    field = """<div id="fleet-plan" style="margin-top:12px" hidden><div class="field">
      <label for="f-fleet">Техника и смены для расчёта</label>
      <textarea id="f-fleet" class="input" rows="4" data-lift-detail="Техника на объект" readonly></textarea>
      <a href="#smeta-na-tehniku">Изменить состав техники</a>
    </div></div>"""
    marker = '<div class="hp"'
    assert html.count(marker) == 1
    return html.replace(marker, field + marker)
