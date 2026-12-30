"""Подача в Лобню. Схема конкретного склада и два фасада с разными часами доступа."""
from urllib.parse import quote

import confirmed_shifts as shifts
import lobnya_facade
import moscow_quote
from mo_locations import rub

TOWN = "Лобня"
URL = "/geo/lobnya/"
FILE = URL[1:] + "index.html"
H1 = "Аренда автокрана и автовышки в Лобне"
TITLE = H1 + " — цены за 8 часов | КРАН365"
CRANE = shifts.PRICES[shifts.CRANE]
LIFT = shifts.PRICES[shifts.LIFT]
LEAD = (f"В Лобне за 8 часов работы дорожный автокран 25 т стоит {rub(CRANE)}, автовышка 28 м — {rub(LIFT)}. "
        "Оператор и топливо включены. Подачу считаем отдельно до грузовых ворот или места работы во дворе. "
        "Принимаем заявки и выезжаем круглосуточно по согласованию.")
DESC = (f"Лобня. Автокран 25 т — {rub(CRANE)}, вышка 28 м — {rub(LIFT)} за 8 часов с оператором и топливом. "
        "Подача отдельно. Расчёт разгрузки на складе и работы у двух фасадов.")
FACADE_SOURCE = ("https://mosreg.ru/sobytiya/novosti/myn-obrazovaniya/lobnya/"
                 "teplye-shvy-i-yarkie-steny-v-lobne-uteplili-pyatietazhku-1967-goda-postroiki")
FAQ = [
    ("Какие данные нужны для разгрузки фуры в Лобне?",
     "Укажите грузовой въезд, номер ворот, время прибытия фуры и порядок пропуска машин. Нужны масса и размеры самого тяжёлого места, точка захвата, место установки и расстояния до них от предполагаемой стоянки крана."),
    ("Можно ли заказать автовышку в микрорайон Катюшки на несколько часов?",
     "Укажите дом, подъезд, сторону здания и часы свободного доступа. Запросите минимальную оплату и стоимость подачи. Цену короткого выезда и наличие машины на нужное время уточняем отдельно."),
    ("Как запросить кран и вышку на разные даты?",
     "В заявке выберите «Обе машины» и укажите свой день для каждой. Например, в первый день автокран разгружает оборудование, во второй вышка нужна монтажникам у фасада. Подачу считаем для каждого выезда."),
]


def prose(terms):
    place = quote(TOWN)
    facade = lobnya_facade.section(LIFT)
    intro = (f'<p>В <a href="{FACADE_SOURCE}">сообщении правительства Московской области от 11 ноября 2026 года</a> '
             'о ремонте дома № 12 на улице 9 Квартал упомянуты межпанельные швы и козырьки над входами. '
             'Это местный пример задач на фасаде. Сведения о применении вышки на том доме не приводятся.</p>'
             '<p>Если во двор заезжают только после вывоза мусора, а уличную сторону нужно освободить к определённому часу, '
             'запишите оба ограничения. Даже при одинаковой высоте дома условия для вышки могут отличаться.</p>')
    assert facade.count("</h2>") == 1
    facade = facade.replace("</h2>", "</h2>" + intro, 1)
    return f"""
<h2 id="ceny">Сколько стоит смена с оператором в Лобне</h2>
<div class="ptable-wrap"><table class="ptable">
<thead><tr><th>Техника</th><th>Работа на объекте</th><th>Без подачи</th></tr></thead>
<tbody>
<tr><td><a href="/avtokrany/25-tonn/#rent?place={place}&amp;shifts=1">Дорожный автокран 25 т</a></td><td>1 смена</td><td>{rub(CRANE)}</td></tr>
<tr><td><a href="/avtovyshki/28-metrov/#order?place={place}&amp;shifts=1">Автовышка 28 м</a></td><td>1 смена</td><td>{rub(LIFT)}</td></tr>
<tr><td><a href="/avtovyshki/28-metrov/#order?place={place}&amp;shifts=2">Вышка 28 м на два дня</a></td><td>2 смены</td><td>{rub(2 * LIFT)}</td></tr>
<tr><td>Кран 25 т и вышка 28 м</td><td>По 1 смене</td><td>{rub(CRANE + LIFT)}</td></tr>
</tbody></table></div>{terms}
<p>Оснастку и дополнительные работы согласуем отдельно. {shifts.sheet_link()}.</p>
<h2 id="gruzovoy-vezd">Аренда автокрана в Лобне для разгрузки у склада</h2>
<p>Для расчёта подачи нужен адрес грузовых ворот. Например, для склада на Батарейной, стр. 8г/1, компания «Морена» опубликовала
<a href="https://morena.ru/news/89526/">отдельную схему проезда для грузовиков</a>. В сообщении от 6 февраля 2026 года она рекомендует Северный обход Лобни и предупреждает об ограничении высоты до 4 м на проезде через железнодорожные пути.</p>
<p>Это схема конкретного склада. Перед выездом нужно уточнить у принимающей стороны действующий маршрут и проверить его для выбранного крана. Если противовес привезут отдельно, укажите, где примут вторую машину.</p>
<h3>Кран и фура у одних ворот</h3>
<p>Допустим, фура приедет к 10:00, а доступ к рампе откроют в 10:30. Если кран тоже вызван к десяти, в графике появляется полчаса до открытия рампы. Спросите склад, можно ли в этот промежуток поставить кран и заедет ли фура после него. Если въезд только по очереди, попросите рассчитать ожидание отдельно.</p>
<p><a href="#f-lobnya-kind">Запросить автокран к грузовым воротам</a> или <a href="/uslugi/razgruzka-fur/">сравнить интервалы для двух фур</a>.</p>
{facade}
<h2 id="zakaz">Как заказать подачу в Лобню и Катюшки</h2>
<p>Отправьте диспетчеру дату, адрес, схему въезда и фото места работы. Для крана добавьте массу груза с оснасткой и вылет, для вышки — число людей и общий вес в люльке с инструментом. Для короткого заказа <a href="/avtovyshki/na-chas/">сравните минимальную оплату с полной сменой</a>.</p>
<p>Если следующий адрес за пределами города, откройте <a href="/geo/moskovskaya-oblast/#okruga?place={place}">расчёт по области и смените город</a> или уточните условия выезда в <a href="/geo/himki/">Химки</a> и <a href="/geo/dolgoprudny/">Долгопрудный</a>.</p>
<p><a href="#order">Подготовить заявку</a> или <a href="tel:+79055535869">позвонить диспетчеру +7 (905) 553-58-69</a>.</p>
"""


def enhance(doc):
    doc = moscow_quote.add_location_fields(doc, city=TOWN)
    marker = '<div id="order-area">'
    assert doc.count(marker) == 1
    fields = """<div class="field" style="margin-top:12px">
      <label for="f-lobnya-kind">Какая техника нужна?</label>
      <select class="input" id="f-lobnya-kind" style="scroll-margin-top:105px" data-lift-detail="Техника">
        <option value="">Уточнить по задаче</option><option>Автокран</option>
        <option>Автовышка</option><option>Обе машины</option>
      </select>
      <input type="hidden" id="f-lobnya-plan" data-lift-detail="График фасадных работ">
    </div>
    """
    entry = """<div class="field" style="margin-top:12px">
      <label for="f-lobnya-entry">Условия въезда и время доступа</label>
      <input class="input" id="f-lobnya-entry" maxlength="180" data-lift-detail="Доступ" placeholder="Ворота, пропуск, часы работы рампы">
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-lobnya-load">Параметры груза или рабочей точки</label>
      <input class="input" id="f-lobnya-load" maxlength="180" data-lift-detail="Параметры работы" placeholder="Масса, высота и расстояние до точки">
    </div>
    """
    task = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    assert doc.count(task) == 1
    return (doc.replace(marker, fields + marker)
            .replace(task, entry + task)
            .replace('Например, разгрузить фуру', 'Например, осмотреть швы со двора')
            .replace('</body>', '<script src="/assets/lobnya-facade.js?v=1"></script>\n</body>'))
