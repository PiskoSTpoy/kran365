"""Местные ориентиры и выбор места подачи для двух машин."""
from html import escape
import re

from city_lifts import _table, rub
from mo_locations import AREAS
import district_jobs


def section(slug, city, prep, lifts, date):
    heading = f'<h2 id="avtovyshka">Аренда автовышки в {prep} с оператором</h2>'
    if slug in district_jobs.PLANS:
        heading = ''
        example = district_jobs.section(slug, city, prep, lifts)
    elif slug == 'istra':
        example = (
            '<h3 id="vodostok-22">Вышка для водостока на высоте 22 м</h3>'
            '<p>У дома с пристройкой важно, где сможет остановиться машина. Если от стоянки до стены 7 м, '
            'а водосток находится на отметке 22 м, передайте диспетчеру обе цифры. Уточните, где измерена высота — '
            'у стены или от уровня стоянки. Добавьте высоту и выступ пристройки, число людей и вес инструмента.</p>'
            '<p><a href="#order" data-istra-need="lift">Запросить подбор к водостоку на отметке 22 м</a>. '
            'В форме уточните высоту и впишите расстояние до стены. Подачу коленчатой или телескопической машины '
            'подтвердим после проверки рабочей зоны с нужной нагрузкой.</p>')
    elif slug == 'himki':
        example = (
            '<p>В <a href="https://greentown-group.ru/projects/khimki/">описании комплекса «Заводская 1»</a> '
            'в Химках у каждой складской секции свои ворота. Одного адреса для подачи мало. '
            'Укажите здание, секцию и номер ворот. Если у одних ворот разгружают фуру, а над другими '
            'меняют вывеску, отметьте обе точки и время, когда можно занять проезд.</p>'
            '<p>Для работы в Подрезкове или Сходне выберите нужное место в форме. '
            'Для автовышки укажите высоту креплений и расстояние до фасада от места стоянки. '
            'Для крана отдельно укажите, куда нужно перенести груз от фуры.</p>')
    elif slug == 'lyubercy':
        example = (
            '<p>Например, в <a href="https://www.tp-lider.ru/contacts/">контактах технопарка «Лидер»</a> '
            'указана Малаховка, улица Лесопитомник, 10/1. Если вывеску меняют на территории парка, '
            'к адресу добавьте корпус и фото нужных ворот. Для работ снаружи укажите сторону фасада, '
            'чтобы диспетчер мог уточнить, нужен ли заезд за КПП.</p>'
            '<p>Если управляющая компания планирует работы на нескольких домах, '
            '<a href="/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/#order?place=%D0%9B%D1%8E%D0%B1%D0%B5%D1%80%D1%86%D1%8B">'
            'укажите адреса и часы доступа к карнизам</a>. Сколько понадобится смен, зависит от графика и переездов.</p>')
    elif slug == 'krasnogorsk':
        example = (
            '<p>В Путилкове при работе во дворе отделите въезд к дому от места стоянки вышки. '
            'На <a href="https://krasnogorsk-adm.ru/deyatelnost/transport/scheme/">странице схем движения '
            'администрации Красногорска</a> можно поискать свой участок. У принимающей стороны уточните, '
            'какой проезд открыт в день заказа. На схеме отметьте подъезд, козырёк и нужное окно.</p>'
            '<p>Если для монтажа также нужен автокран, укажите место разгрузки. '
            'Время работы у фасада можно задать отдельно от времени приёмки груза.</p>')
    elif slug == 'odincovo':
        example = (
            '<p>Например, бригада меняет водостоки с двух сторон дома в Немчиновке. Со стороны улицы '
            'можно подъехать к стене, а со двора между машиной и домом стоит навес. Укажите его ширину '
            'и высоту и отметьте, где можно поставить вышку для второго участка. '
            'Для подачи в Барвиху выберите её в форме и укажите точный въезд.</p>'
            f'<p>Если работу на вышке 21 м придётся разделить на два полных дня, '
            f'две смены стоят от {rub(lifts[21]*2)} без подачи. Стоимость второго выезда уточните отдельно.</p>')
    elif slug == 'ramenskoe':
        example = (
            '<p>Для монтажа ангара в Игумнове и работы вдоль фасада задайте графики крана и вышки отдельно. '
            'Если фермы привозят в первый день, а обшивку крепят ещё два дня, уточните, '
            'нужна ли люлька в день разгрузки. От этого зависит число оплачиваемых смен вышки.</p>'
            f'<p>Например, две смены вышки 28 м стоят от {rub(lifts[28]*2)}, '
            f'три — от {rub(lifts[28]*3)}. Автокран, подача каждой машины и доплаты считаются отдельно.</p>')
    else:
        return ""
    return (heading + example +
            f'<h3 id="ceny-avtovyshek">Сколько стоит автовышка в {prep} на одну или две смены</h3>'
            f'<p>Ориентиры без подачи по <a href="/kran365-avtovyshki.csv" download>прайсу КРАН365 '
            f'от {escape(date)} года</a>.</p>' + _table(city, lifts))


def move_location(doc):
    marker = '<div id="order-area">'
    if doc.count(marker) != 1:
        raise ValueError("Проверьте поле города для аренды")
    start = doc.index(marker)
    stop = doc.index('</div>', doc.index('</div>', start) + 6) + 6
    block = doc[start:stop]
    city = re.search(r'id="f-order-area"[^>]*value="([^"]+)"', block)[1]
    towns = {name: aliases for group in AREAS.values() for _, _, name, _, aliases in group}
    nearby = [city, *towns[city]]
    names = sorted(set(towns).union(*towns.values()))
    options = ''.join(f'<option value="{escape(t)}"></option>' for t in names)
    block = block.replace('id="f-order-area"', 'id="f-order-area" list="local-towns"')
    block += f'<datalist id="local-towns">{options}</datalist>'
    if len(nearby) > 1:
        buttons = ''.join(f'<button type="button" data-local-town="{escape(t)}">{escape(t)}</button>' for t in nearby)
        block += ('<details class="local-near" hidden><summary>Выбрать место в округе</summary>'
                  f'<div>{buttons}</div></details>')
    block += '<small id="local-transfer" role="status"></small>'
    doc = doc[:start].rstrip() + doc[stop:]
    pos = doc.index('<fieldset class="local-unit"')
    return doc[:pos] + block + doc[pos:]
