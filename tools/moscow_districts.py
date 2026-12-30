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
<h3 id="novokosino">Заказ автокрана и автовышки в Новокосино, ВАО</h3>
<p>Если ориентир — метро «Новокосино», укажите полный адрес с городом и точку въезда во двор. Для объекта в <a href="/geo/reutov/">Реутове</a> выберите городскую заявку. Если разгрузка в Москве, а монтаж в области, сообщите оба адреса и время доступа по каждому.</p>
<p>Например, кран нужен для разгрузки витрин, а автовышка — для вывески над ними. Для крана сообщите массу витрины с упаковкой и вылет до места установки. Для вышки укажите высоту креплений и глубину козырька. Если обе машины занимают один участок двора, уточните время освобождения площадки после разгрузки.</p>
<p><a href="#order" data-order-area="{location('Новокосино','ВАО')}" data-local-mode="crane">Заказать автокран в Новокосино</a> · <a href="#order" data-order-area="{location('Новокосино','ВАО')}" data-local-mode="lift">Запросить автовышку в Новокосино</a></p>
<h3>Разгрузка на рампе</h3>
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
        ('Сколько стоят автокран 25 т и автовышка 28 м на один день в Москве?',
         f'Дорожный автокран 25 т стоит {rub(cranes[25])}, вышка 28 м — {rub(lifts[28])}. '
         f'За одну восьмичасовую смену каждой машины получится {rub(cranes[25]+lifts[28])} с операторами и топливом. '
         'Подачу каждой машины рассчитываем отдельно. Для крана 6×6 ставка по запросу.'),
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
      <strong>Аренда на 8 часов</strong>
      <div class="local-quick"><a class="local-compare" href="#rayony-moskvy">Выбрать район</a>
      <a class="local-hourly" href="/avtovyshki/#order?place=Москва&amp;hours=0" data-local-pick="" data-shifts="short">Вышка на часы</a></div>
      <a href="#order" data-local-mode="crane" data-class="25"><span>Автокран 25 т</span> <b>{rub(cranes[25])}</b></a>
      <a href="#order" data-local-mode="lift" data-class="28"><span>Автовышка 28 м</span> <b>{rub(lifts[28])}</b></a>
      <a href="#order" data-local-mode="both" data-class="25,28"><span>Обе машины</span> <b>{rub(cranes[25]+lifts[28])}</b></a>
      <small>Кран дорожный. Операторы и топливо включены. Подача и доплаты отдельно.</small>
    </div><a class="btn btn--primary btn--lg" href="#order">"""


def delivery(cranes, lifts):
    return f"""<h2 id="podacha-v-centr">Сколько стоит подача автокрана и автовышки в центр Москвы?</h2>
<p>Подачу рассчитываем по адресу и времени въезда. Для объекта внутри ТТК или Садового кольца укажите рабочие ворота, часы доступа и место ожидания. Адрес здания и въезд во двор могут находиться на разных улицах. Условия въезда проверяем для каждой машины.</p>
<p>Пример для Пресненского района. В понедельник дорожный <a href="/avtokrany/25-tonn/#ttk">автокран 25 т</a> разгружает рамы во дворе, во вторник и среду нужна <a href="/avtovyshki/28-metrov/#smena-28">автовышка 28 м</a> для монтажа со стороны улицы. По ставкам КРАН365 одна смена крана и две смены вышки по 8 часов стоят <strong>{rub(cranes[25]+2*lifts[28])}</strong> с операторами и топливом, без подачи и доплат.</p>
<p>Если вышку можно оставить на объекте, запросите сумму за один выезд и возврат. Если парковки нет, попросите посчитать два выезда. К стоимости трёх смен добавьте согласованную подачу крана и выбранный вариант для вышки. Если выезд или возврат уже включён, второй раз его не прибавляйте.</p>
<p><a href="#order" data-local-plan="25,1,28,2">Рассчитать одну смену крана и две смены вышки</a> · <a href="#f-route-quote">Уточнить подачу по адресу</a></p>
<p>Для работы с улицы <a href="#avtokran-na-proezzhey-chasti">проверьте условия установки техники</a>. Въезд на объект согласуйте с принимающей стороной.</p>
<h3 id="kran-50-vyshka-32">Если по расчёту нужны кран 50 т и вышка 32 м</h3>
<p>Ориентиры за смену с операторами и топливом. Срок работы и подачу согласуем по каждой машине отдельно.</p>
<div class="local-start">
<a href="#order" data-local-mode="crane" data-class="50"><span>Автокран 50 т</span> <b>от {rub(cranes[50])}</b></a>
<a href="#order" data-local-mode="lift" data-class="32"><span>Автовышка 32 м</span> <b>от {rub(lifts[32])}</b></a>
<a href="#order" data-local-mode="both" data-class="50,32"><span>Обе машины</span> <b>от {rub(cranes[50]+lifts[32])}</b></a>
</div>"""


def route_quote(doc, path):
    if path not in ("geo/moskva/index.html", "avtokrany/25-tonn/index.html", "avtovyshki/28-metrov/index.html"):
        return doc
    marker = 'id="f-platform-address"' if path.startswith('avtovyshki/') else 'id="f-order-address"'
    assert doc.count(marker) == 1
    pos = doc.index('</div>', doc.index(marker)) + 6
    return doc[:pos] + """
    <div class="field" style="margin-top:12px">
      <label for="f-route-quote">Что уточнить по подаче</label>
      <select class="input" id="f-route-quote" data-lift-detail="Расчёт подачи">
        <option value="">Выбрать при необходимости</option>
        <option value="Проверить маршрут к рабочему въезду в центре Москвы. Указать цену подачи и возврата, время работы на объекте и условия ожидания.">Въезд в центр Москвы</option>
        <option value="Сравнить подачу с ночной стоянкой и с ежедневным выездом. Отдельно указать обратный путь и общую сумму за весь срок.">Стоянка или повторная подача</option>
        <option value="Уточнить, как считается перенос до выезда, после отправления машины и при задержке у КПП. Указать расходы на возврат и повторный выезд.">Перенос работ или задержка на КПП</option>
      </select>
    </div>""" + doc[pos:]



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
