"""Место подачи в Москве и независимые сроки двух машин."""
from html import escape
import json
from pathlib import Path

from city_lifts import _table, rub

# ОКАТО, раздел 45. Сохраняем действующие коды районов без контрольного числа.
DISTRICTS = json.loads(Path(__file__).with_name('moscow_districts.json').read_text('utf8'))
SOURCE = "https://www.consultant.ru/document/cons_doc_LAW_35363/26a4359173a92cc8277b2e5b358411d2e2121721/"


def location(name, district):
    return f"Москва, {district}, район {name}"


def picker():
    groups, seen = [], set()
    for group in DISTRICTS:
        abbr, title = group['district'], group['name']
        items = []
        for code, name in group['areas']:
            if code in seen or len(code) != 8 or not code.isdigit():
                raise ValueError(code)
            seen.add(code)
            items.append(f'<li><a id="msk-{code}" data-msk-name="{escape(name)}" '
                         f'data-order-area="{escape(location(name, abbr))}" href="#order">{escape(name)}</a></li>')
        groups.append(f'<details class="msk-group" data-msk-district="{abbr}"><summary>'
                      f'<b>{abbr}</b> {title}<small>{len(items)}</small></summary><ul>{"".join(items)}</ul></details>')
    if len(groups) != 12 or len(seen) != 132:
        raise ValueError("Проверьте перечень районов Москвы")
    return f"""
<h2 id="rayony-moskvy">Выбор района для подачи автокрана или автовышки в Москве</h2>
<p>Откройте округ и выберите район. В заявке останется добавить улицу, дом и точку въезда. Если адрес один, а техника нужна в разные дни, укажите график каждой машины отдельно.</p>
<div class="msk-picker" id="msk-picker">
<div id="msk-find" hidden><label for="msk-query">Район или округ</label>
<div class="msk-search"><input class="input" type="search" id="msk-query" autocomplete="off" maxlength="75" placeholder="Например, Печатники или ЮВАО">
<button type="button" id="msk-reset">Сбросить</button></div>
<p class="msk-count" id="msk-count" role="status"></p></div>
<div class="msk-list">{"".join(groups)}</div>
<p id="msk-empty" hidden>Проверьте название или <a href="#order">укажите адрес вручную</a>.</p>
</div>
<p class="small muted">12 округов и 132 района по <a href="{SOURCE}">ОКАТО, раздел «Город Москва»</a>. Если объект находится в области, <a href="/geo/moskovskaya-oblast/#okruga">выберите населённый пункт Подмосковья</a>.</p>"""


def examples():
    return f"""
<h3>Какие ворота или фасад указать в заявке</h3>
<p><strong>Печатники, ЮВАО.</strong> У <a href="https://technomoscow.ru/ploshchadki/pechatniki/">площадки «Печатники»</a> есть подъезды с Волгоградского проспекта и Южнопортовой улицы. Для разгрузки укажите согласованный грузовой КПП, корпус и время прибытия фуры. Уточните у получателя, кто разгружает машину. <a href="#order" data-order-area="{location('Печатники','ЮВАО')}" data-local-mode="crane">Запросить автокран в Печатники</a>.</p>
<p><strong>Щукино, СЗАО.</strong> На первом этаже <a href="https://rg-dev.ru/press/news/2024/1022/">технопарка «Октябрьское поле»</a> для кафе предусмотрена возможность отдельных входов. Для монтажа вывески у такого здания отметьте нужную витрину на фото. Укажите высоту креплений, расстояние от площадки до стены и время до открытия входа. <a href="#order" data-order-area="{location('Щукино','СЗАО')}" data-local-mode="lift">Запросить автовышку в Щукино</a>.</p>
<p><strong>Многоэтажный склад.</strong> В проекте <a href="https://afi-development.com/project/afi-prom-altufevo/">«АФИ Пром Алтуфьево»</a> предусмотрены рампы к зонам разгрузки на этажах. Для похожего объекта укажите, где остановится грузовик и на каком уровне примут груз. Возможность заезда техники нужно отдельно согласовать с площадкой.</p>"""


def prices(lifts, date):
    return f"""
<h3 id="ceny-avtovyshek">Цены на автовышки в Москве за одну и две смены</h3>
<p>Вышка 28 м оплачивается за 8 часов. Для других высот приведены ориентиры по <a href="/pricing.md">прайсу КРАН365 от {date} года</a>. Если работы занимают часть дня, в заявке можно сравнить короткий выезд и полную смену с учётом подачи.</p>""" + _table("Москва", lifts, fixed=True) + """
<p id="vyshka-22-m-moskva"><strong>Сколько стоит автовышка 22 м в Москве?</strong>
Цену <a href="/avtovyshki/22-metra/">аренды автовышки 22 м</a> КРАН365 рассчитывает по запросу.
Ставки для 21 и 28 м к ней не применяются. Если во двор пускают только на несколько часов,
укажите адрес въезда, дату и время доступа. Попросите сравнить минимальную оплату за выезд
и полную смену с подачей по одному адресу.</p>"""


def questions(cranes, lifts):
    return [
        ('Сколько стоит смена автокрана 50 т в Москве с машинистом?',
         f'От {rub(cranes[50])} за смену с машинистом и топливом. За две смены по этой ставке — от {rub(2*cranes[50])}. '
         'Отдельно уточните подачу до рабочего въезда, стоимость возврата и перевозку противовеса, если понадобится отдельная машина.'),
        ('Как сравнить аренду автовышки на несколько часов с полной сменой в Москве?',
         f'Для вышки 32 м ориентир за смену — от {rub(lifts[32])} без подачи. Для короткого выезда укажите, со скольких и до скольких открыт проезд к фасаду. '
         'Выберите «Несколько часов» и отметьте сравнение с полной сменой. В двух сметах проверьте минимальную оплату, подачу и сколько времени останется на объекте.'),
    ]


def header(cranes, lifts):
    return f"""<div class="actions local-actions">
    <div class="local-start">
      <strong>Аренда за смену</strong>
      <div class="local-quick"><a class="local-compare" href="#rayony-moskvy">Выбрать район</a>
      <a class="local-hourly" href="/avtovyshki/#order?place=Москва&amp;hours=0" data-local-pick="" data-shifts="short">Вышка на часы</a></div>
      <a href="#order" data-local-mode="crane" data-class="50"><span>Автокран 50 т</span> <b>от {rub(cranes[50])}</b></a>
      <a href="#order" data-local-mode="lift" data-class="32"><span>Автовышка 32 м</span> <b>от {rub(lifts[32])}</b></a>
      <a href="#order" data-local-mode="both" data-class="50,32"><span>Обе машины</span> <b>от {rub(cranes[50]+lifts[32])}</b></a>
      <small>С операторами и топливом. Подача и доплаты отдельно.</small>
    </div><a class="btn btn--primary btn--lg" href="#order">"""


def move_area(doc):
    start = doc.index('<div id="order-area">')
    stop = doc.index('</div>', doc.index('</div>', start) + 6) + 6
    block = doc[start:stop].replace('Район или населённый пункт подачи', 'Район Москвы')
    block = block.replace('id="f-order-area"', 'id="f-order-area" list="msk-suggestions" placeholder="Район или округ"')
    block += ('<datalist id="msk-suggestions"></datalist>'
              '<a href="#rayony-moskvy" class="msk-back">Выбрать район из списка</a>')
    doc = doc[:start].rstrip() + doc[stop:]
    pos = doc.index('<fieldset class="local-unit"')
    return doc[:pos] + block + doc[pos:]
