"""Местные примеры для заказа автокрана с учётом партии и способа разгрузки."""
from urllib.parse import quote


def _rub(value):
    return f"{value:,.2f}".rstrip("0").rstrip(".").replace(",", " ").replace(".", ",") + " ₽"


def _estimate(city, mark):
    return ("/uslugi/ukladka-dorozhnyh-plit-avtokranom/#raschet"
            f"?place={quote(city)}&amp;mark={quote(mark)}")


def section(slug, cranes):
    if slug == "podolsk":
        return f"""
<h2 id="plity-podolsk">Аренда автокрана в Подольске для укладки восьми дорожных плит</h2>
<p>В <a href="https://podolsk.zhbi77.ru/dorozhnaya-plita-1p-30-18-30">каталоге «Монолит ЖБИ» для Подольска</a>
плита 1П30-18-30 размером 3 × 1,75 м весит 2,23 т. Восемь плит весят 17,84 т.
При поштучной укладке с машины потребуется <strong>8 подъёмов</strong>.
Если сначала выгрузить плиты в штабель, а затем переложить их на основание, получится <strong>16 подъёмов</strong>.</p>
<p>Укажите в заявке, когда будет готово основание и сможет ли машина с плитами подъехать к месту укладки.
На плане отметьте вылет от оси вращения крана до каждой точки разгрузки. Массу одной плиты сверьте с паспортом партии и добавьте массу оснастки.</p>
<p>Если специалист подтвердит, что подходит дорожный автокран 25 т и достаточно одной смены,
за 8 часов с машинистом и топливом вы заплатите {_rub(cranes[25])}.
Это <strong>{_rub(cranes[25] / 8)} за плиту</strong> только за аренду. Подачу и доплаты считаем отдельно.</p>
<p><a href="{_estimate('Подольск', '1П30-18-30')}">Рассчитать свою партию 1П30-18-30</a> или
<a href="#order" data-local-mode="crane" data-class="25">запросить кран 25 т в Подольске</a>.</p>
"""
    if slug == "mytishchi":
        return f"""
<h2 id="plity-mytishchi">Какой автокран заказать в Мытищах для укладки 24 м² дорожных плит</h2>
<p>В <a href="https://xn----9sbojba0a2cwdr.xn--p1ai/zhbi/dorozhnye-plity/">каталоге дорожных плит завода ЖБИ в Мытищах</a>
есть две марки, на примере которых видно, зачем диспетчеру нужна спецификация заказа.</p>
<ul>
<li><a href="{_estimate('Мытищи', 'ПДН-14')}">Рассчитать ПДН-14</a> — две плиты 6 × 2 м по 4,2 т.</li>
<li><a href="{_estimate('Мытищи', 'ПДН 2-3')}">Рассчитать ПДН 2-3</a> — четыре плиты 3 × 2 м по 2,1 т.</li>
</ul>
<p>В обоих примерах площадь плит составляет 24 м², масса партии — 8,4 т.
При укладке по одной плите с кузова во втором случае подъёмов вдвое больше, зато каждый элемент вдвое легче.
Марку берите из проекта. Для подбора крана приложите схему раскладки, укажите массу оснастки, место стоянки машины с грузом и вылет до дальней плиты.</p>
<p>Если специалист подтвердит возможность выполнить заказ за одну смену на дорожном автокране 25 т,
аренда на 8 часов с машинистом и топливом стоит <strong>{_rub(cranes[25])}</strong> без подачи и доплат.
<a href="#order" data-local-mode="crane" data-class="25">Проверить кран 25 т для своей раскладки</a>.</p>
"""
    if slug == "balashiha":
        return f"""
<h2 id="kirpich-balashiha">Когда нужен автокран для разгрузки кирпича в Балашихе</h2>
<p>У поставщика реставрационного кирпича со складом в Балашихе, мкр. Железнодорожный, ул. Автозаводская, 50а,
на поддоне по 336 кирпичей М150. Разница в высоте всего 5 мм меняет массу партии на поддоне на 164,64 кг.</p>
<ul>
<li><a href="https://restkirpich.ru/catalog/restavraczionnyj-kirpich-m150-260h120h75-1-20nf/">260 × 120 × 75 мм</a> — 4,12 кг × 336 = 1 384,32 кг нетто.</li>
<li><a href="https://restkirpich.ru/catalog/restavraczionnyj-kirpich-m150-260h120h80-1-28nf/">260 × 120 × 80 мм</a> — 4,61 кг × 336 = 1 548,96 кг нетто.</li>
</ul>
<p>Запросите массу брутто с поддоном и упаковкой. Уточните, будет ли
<a href="/blog/skolko-vesit-poddon-kirpicha-kakoy-manipulyator-nuzhen/">манипулятор у поставщика</a>
и сможет ли он поставить поддоны в дальний ряд. Если груз приедет обычной фурой или манипулятору не хватит вылета, запросите отдельный автокран.</p>
<p>В Балашихе аренда дорожного автокрана 25 т на 8 часов стоит <strong>{_rub(cranes[25])}</strong> с машинистом и топливом. Подача и доплаты отдельно. Запросить подбор крана для разгрузки можно по телефону <a href="tel:+79055535869">+7 (905) 553-58-69</a> или <a href="#order" data-local-mode="crane" data-class="25">в заявке</a>.</p>
<div id="brick-rows" hidden>
<h3>Разгрузка поддонов в два ряда</h3>
<p>Для каждого ряда возьмите из накладной массу одного поддона брутто. Укажите вылет от оси вращения крана до груза на машине и до места разгрузки. Если все поддоны идут в один ряд, оставьте второй ряд пустым.</p>
<div class="brick-grid">
<fieldset><legend>Ряд 1</legend>
<div class="field"><label for="brick-1-qty">Количество поддонов, шт.</label><input class="input ym-disable-keys" id="brick-1-qty" inputmode="numeric" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-1-gross">Один поддон с упаковкой, кг</label><input class="input ym-disable-keys" id="brick-1-gross" inputmode="decimal" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-1-gear">Оснастка для одного подъёма, кг</label><input class="input ym-disable-keys" id="brick-1-gear" inputmode="decimal" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-1-truck">Вылет до поддона на машине, м</label><input class="input ym-disable-keys" id="brick-1-truck" inputmode="decimal" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-1-reach">Вылет до места разгрузки, м</label><input class="input ym-disable-keys" id="brick-1-reach" inputmode="decimal" maxlength="12" autocomplete="off"></div>
</fieldset>
<fieldset><legend>Ряд 2</legend>
<div class="field"><label for="brick-2-qty">Количество поддонов, шт.</label><input class="input ym-disable-keys" id="brick-2-qty" inputmode="numeric" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-2-gross">Один поддон с упаковкой, кг</label><input class="input ym-disable-keys" id="brick-2-gross" inputmode="decimal" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-2-gear">Оснастка для одного подъёма, кг</label><input class="input ym-disable-keys" id="brick-2-gear" inputmode="decimal" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-2-truck">Вылет до поддона на машине, м</label><input class="input ym-disable-keys" id="brick-2-truck" inputmode="decimal" maxlength="12" autocomplete="off"></div>
<div class="field"><label for="brick-2-reach">Вылет до места разгрузки, м</label><input class="input ym-disable-keys" id="brick-2-reach" inputmode="decimal" maxlength="12" autocomplete="off"></div>
</fieldset></div>
<p>Сумма учитывает один поддон и оснастку за один подъём. Возможность работы на каждом вылете проверит специалист. Если часть данных неизвестна, <a href="#order" data-local-mode="crane">запросите подбор без расчёта</a>.</p>
<div id="brick-result" role="status"></div>
<div class="brick-actions"><button type="button" class="btn btn--primary" id="brick-apply">Перенести ряды в заявку</button>
<button type="button" class="btn btn--ghost" id="brick-clear">Очистить ряды</button></div>
</div>
"""
    return ""
