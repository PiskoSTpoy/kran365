"""Factory transport examples and quote fields for the heavy crane rental pages."""

_DELIVERY_150 = """<h2 id="dostavka-protivovesa">Сколько противовеса везут отдельно</h2>
<p>Для расчёта доставки нужны две массы. Сначала уточняют, сколько противовеса требуется для конкретного подъёма. Затем выясняют, какую его часть машина привезёт на себе по согласованному маршруту. Разницу доставляют отдельно.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Модель и данные завода</th><th scope="col">Полный комплект</th><th scope="col">На машине в пути</th><th scope="col">Отдельно при полном комплекте</th></tr></thead><tbody>
<tr><td><a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/ltm-mobile-cranes/ltm-1150-5-3-5387264">Liebherr LTM 1150-5.3</a></td><td>45 т</td><td>9 т при 12 т на ось</td><td>45 − 9 = 36 т</td></tr>
<tr><td><a href="https://www.manitowoc.com/company/news/seven-new-grove-cranes-msg-krandienst">Grove GMK5150L</a></td><td>44,5 т</td><td>10,2 т в исполнении taxi</td><td>44,5 − 10,2 = 34,3 т</td></tr>
</tbody></table></div>
<p>Это примеры для двух заводских комплектаций. Если у Liebherr для работы достаточно тех 9 т, которые уже едут на машине, отдельная доставка балласта не нужна. Для расчёта рейсов перевозчик сверяет состав и размеры плит, остальную оснастку и маршрут. Заранее укажите время въезда и место разгрузки.</p>
<p><a href="#order" data-delivery-choice="roundtrip" style="display:inline-block">Запросить смету с доставкой и вывозом</a> · <a href="/avtokrany/250-tonn/#dostavka-protivovesa">Пример для автокрана 250 т</a></p>
<h3>Сколько времени остаётся на монтаж при смене 7+1</h3>
<p>Если в предложении семь часов отведено на площадку и один на подачу, проверьте, с какого момента идут семь часов. Например, при отсчёте от въезда на КПП в 08:00 до 15:00 ожидание транспорта с плитами до 09:30 оставит 5 ч 30 мин на подготовку и работу. Если отсчёт начинается с готовности крана, итог будет другим.</p>
<p>Попросите указать в смете время прибытия крана и транспорта с балластом, оплату ожидания и итог с учётом НДС. Схему 7+1 и стоимость дополнительных часов согласуйте до заказа.</p>
<h3>Пример подачи на 10 км за МКАД</h3>
<p>В <a href="/arkona-price-list-2026-03-19.md">архивном КП «Арконы» от 19 марта 2026 года</a> смена 7+1 для 150 т стоила 174 200 ₽. Пробег за МКАД считали в одну сторону. За смену и 10 км получалось 174 200 + 10 × 1 100 = <b>185 200 ₽</b>. Работа с гуськом добавляла два часа по 21 775 ₽, всего <b>228 750 ₽</b>. В этих суммах нет отдельной перевозки противовеса. Действующую смету КРАН365 уточнит по адресу и дате.</p>"""

_DELIVERY_250 = """<h2 id="dostavka-protivovesa">Как сравнить доставку Liebherr и Grove на 250 т</h2>
<p>У двух пятиосных кранов одного класса масса полного противовеса различается на 8 т. В таблице показан случай, когда нужен весь комплект. По конкретной заявке состав противовеса уточняют по грузовой характеристике выбранной машины.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Пример перевозки</th><th scope="col">Полный комплект</th><th scope="col">На кране в пути</th><th scope="col">Отдельно</th></tr></thead><tbody>
<tr><td><a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/ltm-mobile-cranes/ltm-1250-5-1-5387267">Liebherr LTM 1250-5.1</a>, до 12 т на ось</td><td>88 т</td><td>0 т</td><td>88 т</td></tr>
<tr><td><a href="https://www.manitowoc.com/grove/all-terrain-cranes/gmk5250l-1">Grove GMK5250L-1</a>, до 12 т на ось</td><td>80 т</td><td>0 т</td><td>80 т</td></tr>
<tr><td><a href="https://www.manitowoc.com/media/15016/download#page=8">Grove GMK5250L-1, менее 16,5 т на ось</a></td><td>80 т</td><td>21 т</td><td>80 − 21 = 59 т</td></tr>
</tbody></table></div>
<p>У Grove в последней строке 21 т противовеса. В <a href="https://www.manitowoc.com/media/15016/download#page=9">таблице завода на стр. 9</a> это плиты массой 7 и 4,5 т и две по 4,75 т. Указанные отдельно на стр. 8 дополнительные 500 кг в массу плит не входят.</p>
<p>В <a href="https://assets-cdn.liebherr.com/assets/api/1c67d0c6-2331-4125-8396-afa448e50493/Original/#page=10">схемах Liebherr на стр. 10</a> вариант с 16 т балласта относится к движению по стройплощадке. Для дорог завод отдельно показывает кран без балласта. Возможность применения каждой транспортной схемы проверяют по маршруту до объекта.</p>
<h3>Оставить кран на объекте или подавать повторно</h3>
<p>При двух сменах с перерывом запросите две сметы. В первой проверьте расходы на стоянку и возможность оставить плиты на площадке. Во второй уточните, что придётся вывезти после первой смены и завозить повторно. Сравните затраты на транспорт, сборку и ожидание за весь заказ. Число рейсов зависит в том числе от размеров плит и возможности их совместной перевозки.</p>
<p><a href="#order" data-delivery-choice="return" style="display:inline-block">Запросить два варианта подачи</a> · <a href="/avtokrany/150-tonn/#dostavka-protivovesa">Сравнить доставку противовеса для 150 т</a></p>
<p>Для первой смены уточните, сколько времени займут разгрузка плит и сборка. Для последней согласуйте время демонтажа и выезда транспорта. Попросите показать стоимость ожидания машин и итог за оба дня с учётом НДС.</p>
<h3>Как пробег и гусёк влияют на стоимость</h3>
<p>В <a href="/arkona-price-list-2026-03-19.md">архивном КП «Арконы» от 19 марта 2026 года</a> смена 7+1 для 250 т стоила 263 600 ₽. За 10 км от МКАД в одну сторону добавляли 13 000 ₽. Получалось <b>276 600 ₽</b>. При работе с гуськом добавляли два часа по 32 950 ₽, всего <b>342 500 ₽</b>. Пример не включает отдельную доставку балласта. КРАН365 рассчитывает актуальные расходы по маршруту и комплектации.</p>"""

_DIMENSIONS_150 = """<h2 id="gabarity-ltm-1150-5-3">Габариты Liebherr LTM 1150-5.3 для въезда</h2>
<p>На <a href="https://assets-cdn.liebherr.com/assets/api/fca62a53-f6b3-4153-865f-b2dc70e1ebba/Original/#page=3">заводском чертеже, стр. 3</a>, ширина и высота пятиосного крана зависят от шин. Ниже приведены размеры машины при обычном положении шасси.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Шины</th><th scope="col">Ширина</th><th scope="col">Высота</th></tr></thead><tbody><tr><td>385/95 R25</td><td>2,75 м</td><td>3,95 м</td></tr><tr><td>445/95 R25</td><td>2,75 м</td><td>4,00 м</td></tr><tr><td>525/80 R25</td><td>2,85 м</td><td>4,00 м</td></tr></tbody></table></div>
<p>Для проверки въезда нужны размеры проёма в свету, фото поворота перед воротами и схема проезда до места работы. По ширине шасси нельзя подтвердить проезд. У шестиосного <a href="/avtokrany/marki/liebherr/#primery-modeley-liebherr">LTM 1150-6.1</a> другой чертёж, хотя у обеих моделей стрела до 66 м.</p>"""

_FIELDS = """    <div class="field" style="margin-top:12px">
      <label for="f-ballast-delivery">Доставка противовеса (необязательно)</label>
      <select class="input" id="f-ballast-delivery" name="ballast-delivery" data-lift-detail="Доставка противовеса">
        <option value="">Выберите, если нужно</option>
        <option>Уточнить, нужен ли отдельный транспорт</option>
        <option data-delivery="roundtrip">Выделить доставку и вывоз в смете</option>
        <option data-delivery="return">Сравнить стоянку на объекте с повторным заездом</option>
      </select>
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-unloading">Условия разгрузки (необязательно)</label>
      <input class="input" id="f-unloading" name="unloading" type="text" maxlength="180"
             data-lift-detail="Разгрузка на объекте" placeholder="Где и в какое время принимают машины">
    </div>"""


_DELIVERY_60 = """<h2 id="dostavka-protivovesa">Нужна ли отдельная машина для противовеса крана 60 т</h2>
<p>Это зависит от двух величин. Сколько балласта требуется по грузовой таблице и сколько приедет на самом кране?
На <a href="https://assets-cdn.liebherr.com/versions/30e76b2d-9f92-45cf-93ff-03c53f9278dd/original#page=7">дорожной схеме Liebherr LTM 1060-3.1, стр. 6–7</a>
для полной массы до 36 т показаны два варианта. Возьмём для сравнения <a href="#liebherr-1060-3-1-vysota-kryuka-60-m">подъём с гуськом на вылете 20 м</a>, где в таблице указан противовес 5,5 т.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">На кране в пути</th><th scope="col">До комплекта 5,5 т</th><th scope="col">Что уточнить в смете</th></tr></thead>
<tbody><tr><th scope="row">4,9 т</th><td>Не хватает 600 кг</td><td>Как доставят и увезут недостающую часть, можно ли везти её вместе с оснасткой.</td></tr>
<tr><th scope="row">5,5 т</th><td>Разница 0 кг</td><td>Как привезут гусёк и сколько времени займёт подготовка крана.</td></tr></tbody></table></div>
<p>Это сравнение заводских комплектаций. Для конкретного заказа нужно подтвердить модель, допустимую дорожную комплектацию и маршрут.
Если кран останется на объекте на две смены, а балласт привезут один раз и заберут в конце, учитывайте перевозку за весь заказ один раз.</p>
<p>В <a href="#autocrane-estimate">расчёте подачи</a> выберите способ расчёта и введите стоимость перевозки противовеса туда и обратно.
Если она уже включена в подачу, укажите 0. Если сумма пока неизвестна, оставьте поле пустым и
<a href="#order" data-delivery-choice="roundtrip">запросите доставку и вывоз отдельной строкой</a>.</p>"""


_DELIVERY_90 = """<h2 id="dostavka-protivovesa">Сколько балласта Grove GMK4090 едет отдельно</h2>
<p>У автокрана Grove GMK4090 полный противовес весит 18,3 т. При нагрузке 12 т на ось завод приводит несколько вариантов перевозки. Например, если на кране едет 9,1 т, для работы с полным комплектом нужно отдельно доставить ещё 9,2 т.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">На кране в пути</th><th scope="col">Отдельно до полного комплекта</th></tr></thead><tbody>
<tr><td>8 т</td><td>10,3 т</td></tr><tr><td>9,1 т</td><td>9,2 т</td></tr><tr><td>10,2 т</td><td>8,1 т</td></tr>
</tbody></table></div>
<p>Источники — <a href="https://www.manitowoc.com/media/15013/download#page=6">комплекты противовеса Grove</a> и <a href="https://www.manitowoc.com/media/15013/download#page=7">варианты перевозки</a>. Для расчёта подачи уточните комплектацию под конкретный подъём, маршрут и стоимость вывоза плит. Полный комплект нужен не для каждой задачи.</p>
<p><a href="#order" data-delivery-choice="roundtrip">Запросить доставку и вывоз отдельной строкой</a></p>"""

_DIMENSIONS_90 = """<h2 id="gabarity-gmk4090">Какая ширина и высота у автокрана Grove GMK4090</h2>
<p>По <a href="https://www.manitowoc.com/media/15013/download#page=5">чертежу Grove, стр. 5</a> ширина GMK4090 зависит от шин и составляет от 2,55 до 2,88 м. Высота приведена для обычного положения шасси.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Шины</th><th scope="col">Ширина</th><th scope="col">Высота</th></tr></thead><tbody>
<tr><td>14.00 R25</td><td>2,55 м</td><td>3,94 м</td></tr><tr><td>16.00 R25</td><td>2,75 м</td><td>3,99 м</td></tr><tr><td>20.5 R25</td><td>2,88 м</td><td>3,99 м</td></tr>
</tbody></table></div>
<p>Для проверки въезда укажите в <a href="#f-crane-access">заявке</a> ширину и высоту проёма в свету. Приложите в переписке фото поворота перед воротами. Одних габаритов крана для подтверждения проезда недостаточно.</p>"""

_DELIVERY = {60: _DELIVERY_60, 90: _DELIVERY_90, 150: _DELIVERY_150, 250: _DELIVERY_250}


def content(tn, section="all"):
    """Return the delivery estimate, the separate site-access section, or both."""
    delivery = _DELIVERY.get(tn, "")
    dimensions = {90: _DIMENSIONS_90, 150: _DIMENSIONS_150}.get(tn, "")
    if section == "delivery":
        return delivery
    if section == "dimensions":
        return dimensions
    if section == "all":
        return "\n".join(filter(None, (delivery, dimensions)))
    raise ValueError(f"Unknown heavy crane section: {section}")


def fields(tn):
    """Render additional quote controls for the same crane classes."""
    if tn == 80:
        return _FIELDS.replace('</select>', '<option>Сравнить полную стоимость выезда двух моделей</option></select>', 1)
    return _FIELDS if tn in (60, 70, 90, 100, 120, 150, 160, 200, 250) else ""
