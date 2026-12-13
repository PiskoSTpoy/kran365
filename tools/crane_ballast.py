"""Factory transport examples and quote fields for the heavy crane rental pages."""

_DELIVERY_150 = """<h2 id="dostavka-protivovesa">Сколько противовеса везут отдельно</h2>
<p>Для расчёта доставки нужны две массы. Сначала уточняют, сколько противовеса требуется для конкретного подъёма. Затем выясняют, какую его часть машина привезёт на себе по согласованному маршруту. Разницу доставляют отдельно.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Модель и данные завода</th><th scope="col">Полный комплект</th><th scope="col">На машине в пути</th><th scope="col">Отдельно при полном комплекте</th></tr></thead><tbody>
<tr><td><a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/ltm-mobile-cranes/ltm-1150-5-3-5387264">Liebherr LTM 1150-5.3</a></td><td>45 т</td><td>9 т при 12 т на ось</td><td>45 − 9 = 36 т</td></tr>
<tr><td><a href="https://www.manitowoc.com/company/news/seven-new-grove-cranes-msg-krandienst">Grove GMK5150L</a></td><td>44,5 т</td><td>10,2 т в исполнении taxi</td><td>44,5 − 10,2 = 34,3 т</td></tr>
</tbody></table></div>
<p>Это примеры для двух заводских комплектаций. Если у Liebherr для работы достаточно тех 9 т, которые уже едут на машине, отдельная доставка балласта не нужна. Для расчёта рейсов перевозчик сверяет состав и размеры плит, остальную оснастку и маршрут. Заранее укажите время въезда и место разгрузки.</p>
<p><a href="#order" data-delivery-choice="roundtrip" style="display:inline-block">Запросить смету с доставкой и вывозом</a> · <a href="/avtokrany/250-tonn/#dostavka-protivovesa">Пример для автокрана 250 т</a></p>
<h3>Пример подачи на 10 км за МКАД</h3>
<p>В <a href="/arkona-price-list-2026-03-19.md">архивном КП «Арконы» от 19 марта 2026 года</a> смена 7+1 для 150 т стоила 174 200 ₽. Пробег за МКАД считали в одну сторону. За смену и 10 км получалось 174 200 + 10 × 1 100 = <b>185 200 ₽</b>. Работа с гуськом добавляла два часа по 21 775 ₽, всего <b>228 750 ₽</b>. В этих суммах нет отдельной перевозки противовеса. Действующую смету КРАН365 уточнит по адресу и дате.</p>"""

_DELIVERY_250 = """<h2 id="dostavka-protivovesa">Как сравнить доставку Liebherr и Grove на 250 т</h2>
<p>У двух пятиосных кранов одного класса масса полного противовеса различается на 8 т. В таблице показан случай, когда нужен весь комплект. По конкретной заявке состав противовеса уточняют по грузовой характеристике выбранной машины.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Пример перевозки</th><th scope="col">Полный комплект</th><th scope="col">На кране в пути</th><th scope="col">Отдельно</th></tr></thead><tbody>
<tr><td><a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/ltm-mobile-cranes/ltm-1250-5-1-5387267">Liebherr LTM 1250-5.1</a>, до 12 т на ось</td><td>88 т</td><td>0 т</td><td>88 т</td></tr>
<tr><td><a href="https://www.manitowoc.com/grove/all-terrain-cranes/gmk5250l-1">Grove GMK5250L-1</a>, до 12 т на ось</td><td>80 т</td><td>0 т</td><td>80 т</td></tr>
<tr><td>Grove GMK5250L-1, до 16,5 т на ось</td><td>80 т</td><td>21,5 т</td><td>58,5 т</td></tr>
</tbody></table></div>
<p>В <a href="https://assets-cdn.liebherr.com/assets/api/1c67d0c6-2331-4125-8396-afa448e50493/Original/#page=10">схемах Liebherr на стр. 10</a> вариант с 16 т балласта относится к движению по стройплощадке. Для дорог завод отдельно показывает кран без балласта. Возможность применения каждой транспортной схемы проверяют по маршруту до объекта.</p>
<h3>Оставить кран на объекте или подавать повторно</h3>
<p>При двух сменах с перерывом запросите две сметы. В первой проверьте расходы на стоянку и возможность оставить плиты на площадке. Во второй уточните, что придётся вывезти после первой смены и завозить повторно. Сравните затраты на транспорт, сборку и ожидание за весь заказ. Число рейсов зависит в том числе от размеров плит и возможности их совместной перевозки.</p>
<p><a href="#order" data-delivery-choice="return" style="display:inline-block">Запросить два варианта подачи</a> · <a href="/avtokrany/150-tonn/#dostavka-protivovesa">Сравнить доставку противовеса для 150 т</a></p>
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


_DELIVERY = {150: _DELIVERY_150, 250: _DELIVERY_250}


def content(tn, section="all"):
    """Return the delivery estimate, the separate site-access section, or both."""
    delivery = _DELIVERY.get(tn, "")
    dimensions = _DIMENSIONS_150 if tn == 150 else ""
    if section == "delivery":
        return delivery
    if section == "dimensions":
        return dimensions
    if section == "all":
        return "\n".join(filter(None, (delivery, dimensions)))
    raise ValueError(f"Unknown heavy crane section: {section}")


def fields(tn):
    """Render additional quote controls for the same crane classes."""
    return _FIELDS if tn in (70, 100, 150, 200, 250) else ""
