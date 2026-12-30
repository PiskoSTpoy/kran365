"""Аренда двух машин в Бронницах с последовательным въездом на объект."""
from urllib.parse import quote

import confirmed_shifts as shifts
import moscow_quote
from mo_locations import rub

TOWN = "Бронницы"
STATION = "посёлок станции Бронницы, Раменский муниципальный округ"
URL = "/geo/bronnitsy/"
FILE = URL[1:] + "index.html"
H1 = "Аренда автокрана и автовышки в Бронницах"
TITLE = H1 + " — цены за смену"
CRANE, LIFT = shifts.PRICES[shifts.CRANE], shifts.PRICES[shifts.LIFT]
DESC = (f"Автокран 25 т за {rub(CRANE)} и автовышка 28 м за {rub(LIFT)} в Бронницах. "
        "Смена 8 часов с оператором и топливом. Подача отдельно. Расчёт графика для одних ворот.")
LEAD = (f"Дорожный автокран 25 т стоит {rub(CRANE)}, автовышка 28 м — {rub(LIFT)} "
        "за 8 часов с оператором и топливом. КРАН365 принимает заявки круглосуточно. "
        "Подачу каждой машины рассчитаем отдельно до рабочего въезда. Наличие уточним на вашу дату.")
FAQ = [
    ("Сколько стоит заказать автокран и автовышку в Бронницах в разные дни?",
     f"Если в первый день нужен дорожный автокран 25 т, а во второй — автовышка 28 м, две смены по 8 часов стоят {rub(CRANE + LIFT)}. "
     f"В эту сумму входят {rub(CRANE)} за кран и {rub(LIFT)} за вышку с операторами и топливом. "
     "Укажите в заявке КРАН365 обе даты и рабочий въезд. Подачу каждой машины рассчитаем отдельно."),
    ("Нужно ли заказывать две смены, если обе машины вместе заняты девять часов?",
     "Время считают для каждой машины отдельно. Например, три часа для крана и шесть для вышки помещаются в одну смену каждой машины. Если въезд один, понадобится как минимум девять часов доступа, плюс пауза между машинами. Стоимость ожидания и условия короткого выезда уточните при заказе."),
    ("Что делать, если кран задержится при разгрузке?",
     "Укажите, кто сообщит диспетчеру, что кран освободил проезд. До выезда уточните, до какого момента можно перенести подачу вышки и как оплачивается ожидание, если машина уже в пути."),
    ("Можно ли запросить только автовышку в Бронницах?",
     "Да. В заявке выберите автовышку, укажите высоту точки, расстояние до неё по горизонтали, число людей и общий вес с инструментом. Для подбора приложите фото возможной стоянки со стороны фасада."),
]


def _planner():
    minutes = "".join(
        f'<div class="field"><label for="br-{key}">{label}, мин</label>'
        f'<input class="input ym-disable-keys" id="br-{key}" type="number" inputmode="numeric" '
        f'min="{minimum}" max="1440" step="1" placeholder="{example}"></div>'
        for key, label, minimum, example in (
            ("crane", "От въезда до выезда автокрана", 1, 150),
            ("gap", "Пауза между машинами", 0, 30),
            ("lift", "От въезда до выезда автовышки", 1, 270),
        )
    )
    return f"""
<h2 id="grafik">Успеют ли кран и вышка по очереди заехать и выехать через одни ворота</h2>
<p>Допустим, во дворе помещается только одна машина. Ворота открыты с 09:00 до 17:00. Кран разгружает оборудование и выезжает в 11:30. Полчаса уходит на освобождение проезда. Вышка заедет в 12:00 и за четыре с половиной часа закончит работу и выедет. До закрытия останется 30 минут.</p>
<div id="br-calc" class="ym-hide-content price-terms" hidden>
<p>Время в Москве. Если ворота закрываются после полуночи, укажите время следующего утра. Для каждой машины включите в расчёт подготовку, перестановки и выезд. Если проезд свободен сразу, поставьте в поле паузы 0.</p>
<div class="field"><label for="br-start">Во сколько впустят кран</label><input class="input ym-disable-keys" id="br-start" type="time" step="60"></div>
<div class="field"><label for="br-end">К какому времени нужно освободить двор</label><input class="input ym-disable-keys" id="br-end" type="time" step="60"></div>
{minutes}
<p><output id="br-result" for="br-start br-end br-crane br-gap br-lift" style="white-space:pre-line" aria-live="polite"></output></p>
<button type="button" id="br-apply" class="btn btn--primary" style="white-space:normal;max-width:100%" disabled>Добавить график в заявку</button>
<p id="br-status" role="status"></p>
</div>
<p>Это план по вашим данным. Дорога до объекта в расчёт не входит. Если времени не хватает, запросите более ранний въезд или перенос работы вышки на другой день. Согласуйте с диспетчером время подачи, ожидание и оплату дополнительных часов.</p>
"""


def prose(terms):
    city = quote(TOWN)
    return f"""
<section id="adres">
<h2 id="gorod-ili-stanciya">Куда подавать технику — в город или к станции Бронницы</h2>
<p><a href="https://welcome.mosreg.ru/directions/bronnicy">Город Бронницы</a> и <a href="https://yandex.ru/maps/1/moscow-and-moscow-oblast/stops/station__lh_9601978/">посёлок станции Бронницы</a> в Раменском муниципальном округе — разные места. Сверьте адрес с <a href="https://mosreg.ru/download/document/1365888">перечнем населённых пунктов Московской области (PDF)</a>. Если в накладной указана станция, откройте <a href="/geo/ramenskoe/">условия подачи в Раменском</a> или укажите посёлок вместо города в заявке ниже. Приложите к сообщению точку рабочих ворот на карте.</p>
<div id="br-destination" class="field" hidden><label for="br-place">Место подачи для заявки</label>
<select class="input" id="br-place"><option value="city" data-town="{TOWN}">Город Бронницы</option><option value="station" data-town="{STATION}">Посёлок станции Бронницы</option></select>
<p id="br-location-note" role="status"></p></div>
</section>
<h2 id="ceny">Цены на автокран и автовышку в Бронницах</h2>
<div class="ptable-wrap"><table class="ptable">
<thead><tr><th scope="col">Техника</th><th scope="col">Задача</th><th scope="col">8 часов без подачи</th></tr></thead>
<tbody>
<tr><td><a data-br-card href="/avtokrany/25-tonn/#rent?place={city}&amp;shifts=1">Дорожный автокран 25 т</a></td><td>Снять оборудование с машины</td><td>{rub(CRANE)}</td></tr>
<tr><td><a data-br-card href="/avtovyshki/28-metrov/#order?place={city}&amp;shifts=1">Автовышка 28 м</a></td><td>Дать монтажникам доступ к фасаду</td><td>{rub(LIFT)}</td></tr>
<tr><td><a href="#grafik">По одной смене каждой машины</a></td><td>Сначала разгрузка, затем работа у фасада</td><td>{rub(CRANE + LIFT)}</td></tr>
</tbody></table></div>
{terms}
<p>При последовательном въезде уточните, с какого момента считают смену каждой машины. Если вышка нужна только на несколько часов, попросите указать минимальную оплату и сравните итог с полной сменой с учётом подачи. {shifts.sheet_link()}.</p>
{_planner()}
<h2 id="kran">Заказ автокрана для разгрузки в Бронницах</h2>
<p>Если фура займёт единственный проезд, отметьте на схеме, где кран может встать до её прибытия и останется ли место для выезда тягача после разгрузки. Укажите время, к которому водитель должен уехать, и кто откроет ворота.</p>
<p>Для <a href="/uslugi/razgruzka-fur/">расчёта разгрузки фуры</a> нужны размеры и масса каждого места с оснасткой, высота установки и расстояния от оси вращения крана до груза на прицепе и в точке установки. Возможность подъёма проверим по грузовой таблице конкретной машины.</p>
<h2 id="vyshka">Аренда автовышки для работы у фасада в Бронницах</h2>
<p>Если после разгрузки нужно подключить оборудование у стены, покажите на фото, где останутся ящики и поддоны. Измерьте расстояние до стены от свободного места для вышки. Добавьте высоту креплений, вынос козырька, число монтажников и общий вес людей с инструментом.</p>
<p>Для <a href="/uslugi/avtovyshka-dlya-montazha-kondicionerov/">монтажа наружных блоков</a> укажите отдельно массу оборудования для крана и нагрузку на люльку для доступа бригады. Сроки работ и обе подачи можно согласовать в <a href="#order">одной заявке</a> или по телефону <a href="tel:+79055535869">+7 (905) 553-58-69</a>.</p>
"""


def enhance(doc):
    doc = moscow_quote.add_location_fields(doc, city=TOWN)
    address = '<div id="order-area">'
    task = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    if any(doc.count(marker) != 1 for marker in (address, task, "</body>")):
        raise ValueError("Проверьте форму заказа в Бронницах")
    kind = """<div class="field" style="margin-top:12px"><label for="f-br-kind">Какая техника нужна?</label>
    <select id="f-br-kind" class="input" data-lift-detail="Техника"><option value="">Нужен подбор</option><option>Автокран</option><option>Автовышка</option><option>Обе машины</option></select></div>
    <div id="br-applied" hidden><label for="f-br-plan">График въезда через одни ворота</label>
    <textarea class="input ym-disable-keys" id="f-br-plan" data-lift-detail="График въезда" readonly rows="7"></textarea>
    <button class="btn btn--ghost" type="button" id="br-remove" style="white-space:normal">Убрать график</button></div>"""
    extra = """<div class="field" style="margin-top:12px"><label for="f-br-gate">Как проехать на объект?</label>
    <input class="input ym-disable-keys" id="f-br-gate" data-lift-detail="Условия въезда" maxlength="240" placeholder="Ширина и высота ворот, пропуск"></div>"""
    return (doc.replace(address, kind + address).replace(task, extra + task)
            .replace('>Техника и задача<', '>Что нужно сделать?<')
            .replace('Например, разгрузить фуру', 'Груз, масса, вылет или высота фасада и отступ')
            .replace('</body>', '<script src="/assets/bronnitsy.js?v=1"></script>\n</body>'))
