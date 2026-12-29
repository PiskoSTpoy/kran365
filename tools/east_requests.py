"""Местные примеры расчёта для двух машин. Тарифы берём из подтверждённых смен."""

import confirmed_shifts as shifts
from city_lifts import rub


def example(slug):
    if slug not in {"kolomna", "noginsk"}:
        return ""

    crane = shifts.PRICES[shifts.CRANE]
    lift = shifts.PRICES[shifts.LIFT]
    if slug == "kolomna":
        intro = """<h3 id="kolomna-rampy">Как посчитать разгрузку платформ для двух рамп в Коломне</h3>
<p>У <a href="https://nstar.ru/logistics.html">терминала на проезде Автомобилистов, 8</a>
две рампы и десять уравнительных платформ. Укажите номер рампы и конкретные ворота для каждой поставки.</p>
<p>Условный пример замены платформ. Кран разгружает две партии, вышка нужна для замены указателей над воротами.
Если вторая партия придёт завтра и для разгрузки понадобится полная смена, повторно нужен только кран.</p>"""
        extra = '25,2,28,1'
        label = 'Две смены крана и одна смена вышки'
        total = 2 * crane + lift
    else:
        intro = """<h3 id="noginsk-dva-adresa">Куда подать кран и вышку в Ногинск-Технопарке</h3>
<p><a href="https://ip-bogorodsk.com/contacts/">Индустриальный парк</a> указывает дом 3,
а <a href="https://www.barrier.ru/about/contacts/">производство «БАРЬЕР»</a> — дом 2, в 100 м за КПП слева.
Уточните у получателя въезд для каждой машины и точки работ.</p>
<p>Условный пример для цеха. Кран разгружает вентиляционное оборудование, с вышки монтируют решётки
над двумя доками. Если на следующий день вышка нужна ещё и для осмотра решёток при приёмке, сравните короткий выезд со второй полной сменой.</p>"""
        extra = '25,1,28,2'
        label = 'Одна смена крана и две смены вышки'
        total = crane + 2 * lift

    return f"""<div class="price-terms">
{intro}
<p>Если подходят <a href="{shifts.CRANE}">дорожный автокран 25 т</a> и
<a href="{shifts.LIFT}">автовышка 28 м</a>, считаем смены по 8 часов с операторами и топливом.
Подача и монтаж оплачиваются отдельно.</p>
<p><a href="#order" data-local-plan="25,1,28,1" data-east-request>По одной смене каждой машины — {rub(crane + lift)}</a></p>
<p><a href="#order" data-local-plan="{extra}" data-east-request>{label} — {rub(total)}</a></p>
</div>"""
