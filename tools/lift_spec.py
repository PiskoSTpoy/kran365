"""Условия аренды автовышки, для которых нет ставки в прайсе."""


QUESTION_20 = (
    "Сколько стоит аренда автовышки 20 метров с оператором?",
    "КРАН365 уточняет цену смены 20 м и стоимость подачи по адресу на дату заказа. "
    "Если на высоте 20 м должен находиться пол люльки, сообщите об этом отдельно. "
    "Приложите фото фасада, укажите расстояние до стены и вес людей с инструментом.",
)


QUESTION = (
    "Сколько стоит аренда автовышки 22 метра в Москве?",
    "У КРАН365 нет отдельной ставки на 22 м. Для сметы укажите, нужны ли именно 22 м по техзаданию "
    "или на этой высоте находится место работы. Добавьте адрес, срок, расстояние от машины до точки "
    "и общий вес людей с инструментом. Цену и наличие уточним на дату работ.",
)


QUESTION_30 = (
    "Сколько стоит аренда автовышки 30 метров в Москве и области?",
    "Для класса 30 м КРАН365 рассчитывает стоимость по запросу. Уточните, нужна ли машина именно 30 м "
    "или допустима большая высота. Если 30 м — отметка места работы, укажите расстояние до фасада "
    "и общую нагрузку в люльке. Смену и подачу рассчитаем для подходящей модели.",
)


def catalog():
    return '''<section class="lift-spec" id="avtovyshka-16-m">
<h2 id="arenda-avtovyshki-16-m-dlya-uzkogo-dvora">Аренда автовышки 15 или 16 м для узкого двора</h2>
<p>Для заказа мини-автовышки в Москве или области укажите ширину и высоту ворот в самом узком месте,
расстояние от ворот до поворота и размеры свободной площадки под опоры. Машина может пройти
в арку, а места для установки у фасада окажется мало. Если есть фото, приложите его в чате.</p>
<p>Если по проекту нужна автовышка 15 м, отметьте, можно ли заменить её более высокой. Если 16 м — высота окна,
укажите её в поле «Высота точки работы» и добавьте расстояние до стены.
Возможность подачи и цену проверим по запросу. Ставка для 18 м здесь не применяется.</p>
<p><a href="/avtovyshki/16-metrov/">Сравните мини-автовышки 15 и 16 м</a> по высоте пола, размерам люльки и условиям въезда во двор.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-15">Именно 15 м</a>
<a href="#order" data-lift-need="min-15">От 15 м</a>
<a href="#order" data-lift-need="exact-16">Именно 16 м</a>
<a href="#order" data-lift-need="min-16">От 16 м</a>
<a href="#order" data-lift-need="compact">Нужна компактная вышка</a></p></section>
<section class="lift-spec" id="avtovyshka-20-m">
<h2>Аренда автовышки 20 м в Москве и области</h2>
<p>Смену с оператором и подачу рассчитаем по адресу. Для 20 м цена по запросу. <a href="/avtovyshki/20-metrov/">Сравните высоту пола и нагрузку для вышек 20 и 21 м</a>.
Если в проекте указан класс машины, выберите «Именно 20 м» или «От 20 м».</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-20">Именно 20 м</a>
<a href="#order" data-lift-need="min-20">От 20 м</a></p>
<h3>На высоте 20 м должна быть люлька или вывеска?</h3>
<p>У <a href="https://www.palfinger.com/africa/en/our-products/aerial-platforms/aerial-work-platforms/models/p-200-txe-e-smart-plus.html" target="_blank" rel="noopener">PALFINGER P 200 TXE-E Smart Plus</a>
рабочая высота до 20 м, пол люльки поднимается до 18 м. У
<a href="/avtovyshki/21-metrov/">Multitel MX 210</a> эти значения составляют 21,2 и 19,2 м.
Если пол нужен на отметке 20 м, обеим моделям по паспортным данным не хватает высоты.</p>
<p>Для крепежа на высоте 20 м укажите расстояние от машины до стены, выступ козырька
и общий вес людей с инструментом. Проверим доступ по рабочей диаграмме конкретной вышки.
Модели приведены для сравнения, наличие уточним на дату работ.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="point-20">Крепёж на 20 м</a>
<a href="#order" data-lift-need="floor-20">Пол люльки на 20 м</a></p></section>
<section class="lift-spec" id="avtovyshka-22-m">
<h2>Аренда автовышки 22 м в Москве и области</h2>
<p>Аренду автовышки 22 м с оператором рассчитываем по запросу. Для сравнения смет укажите адрес и срок.
Отдельно уточним минимальную оплату на объекте, подачу и стоимость дополнительного часа.</p>
<p>Если в проекте указан класс машины, выберите, допустима ли вышка выше 22 м.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact">Именно 22 м</a>
<a href="#order" data-lift-need="min-22">От 22 м</a></p>
<h3>На высоте 22 м находится водосток или нужен пол люльки?</h3>
<p>Для водостока укажите высоту кромки, отступ от стены и выступ карниза.
Если на отметке 22 м должен находиться пол люльки, укажите это отдельно.
Одной рабочей высоты в названии машины для такого подбора недостаточно.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="point">Точка работы на 22 м</a>
<a href="#order" data-lift-need="floor-22">Пол люльки на 22 м</a></p>
<h3 id="teleskopicheskaya">Нужна телескопическая автовышка?</h3>
<p><a href="/avtovyshki/teleskopicheskaya/">Аренда телескопической автовышки с оператором</a> — сравните работу с одной и двух стоянок. Для примера, у телескопической
<a href="https://www.nzsa.ru/catalog/avtovyshki/avtogidropodemnik_pss_131_22e_na_baze_gaz_s41r33/" target="_blank" rel="noopener">ПСС-131.22Э на ГАЗ-С41R33 по данным НЗСА</a>
рабочая высота 22 м. Завод указывает вылет 9 м при 250 кг и 13 м при 120 кг.
Эти значения не подтверждают вылет на высоте 22 м. Для конкретной задачи нужна рабочая диаграмма машины.</p>
<p>Въезд через арку или ворота? <a href="/avtovyshki/22-metra/">Сравните габариты автовышки 22 м с размерами проезда</a>.
Наличие конкретной модели и стоимость согласуем отдельно.</p>
<p>
Если нужно мыть два фасада одновременно, отметьте две вышки и укажите смены для каждой.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="scope">Указать телескопическую стрелу</a>
<a href="#order" data-lift-need="two">Запросить две вышки</a></p></section>
<section class="lift-spec" id="kolenchataya">
<h2>Аренда коленчатой автовышки в Москве и области</h2>
<p>Если под окном пристройка, а вдоль фасада идёт навес, запросите коленчатую автовышку на автомобильном шасси с оператором. Подберём машину по высоте препятствия, глубине пристройки и расстоянию до окна. Наличие, стоимость смены и подачу до объекта уточним по адресу и дате.</p>
<h3>Как узнать, пройдёт ли стрела над навесом</h3>
<p>У коленчатой вышки есть отдельная характеристика — высота перегиба стрелы. Например, у <a href="https://multitelgroup.com/en/Piattaforme/mxe-170/">Multitel MXE 170 на Piaggio Porter</a> рабочая высота 17,1 м, а высота перегиба (UP &amp; OVER) — 6,8 м. Это пример из каталога производителя. Для вашего объекта проверим траекторию стрелы и люльки по диаграмме конкретной машины.</p>
<p>Пример заявки из Химок. «Нужна вышка для ремонта окна на высоте 12 м. От оси поворота до края навеса 4 м, от края до стены ещё 3 м по той же прямой. Верх навеса на высоте 5 м. В люльке два человека с инструментом, всего 190 кг».</p>
<p>В этом примере до окна по горизонтали 7 м. Для проверки приложите фото сбоку и укажите размеры свободной площадки под опоры. Если проект требует именно 22 м, <a href="/avtovyshki/22-metra/">проверьте проезд для автовышки 22 м</a>.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="articulated">Заказать коленчатую автовышку</a></p></section>
<section class="lift-spec" id="avtovyshka-24-25-m">
<h2>Аренда автовышки 24 или 25 м в Москве и области</h2>
<p>Если по заданию нужна машина определённого класса, выберите «Именно». Если можно подать вышку выше, выберите «От».
Наличие, цену смены и подачу уточним по адресу и дате. Ставка 28 м к этой заявке не применяется.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-24">Именно 24 м</a>
<a href="#order" data-lift-need="min-24">От 24 м</a>
<a href="#order" data-lift-need="exact-25">Именно 25 м</a>
<a href="#order" data-lift-need="min-25">От 25 м</a></p>
<p><a href="/avtovyshki/24-metra/">Аренда автовышки 24 метра с оператором</a> — сравните ВИПО на КАМАЗе и CTE на Iveco для заезда во двор. Если допустима замена, запросите две сметы на один адрес.</p>
<p><a href="/avtovyshki/25-metrov/">Аренда автовышки 25 метров с оператором</a> — сравните стоимость короткого выезда и смены с подачей, проверьте нагрузку для двух монтажников.</p>
<h3>Как проверить высоту и вылет для вывески</h3>
<p>Укажите высоту верхнего крепления, расстояние от стоянки до стены и вес людей с инструментом.
Если над входом есть козырёк, добавьте его размеры. Когда проект задаёт высоту пола люльки, выберите её отдельно.</p>
<ul>
<li>У <a href="https://socage.it/scheda/24D%20speed.pdf" target="_blank" rel="noopener">SOCAGE 24D SPEED</a>
рабочая высота до 23,6 м. Для требования «от 24 м» не хватает 40 см. У
<a href="https://ctelift.com/en/nuovi-prodotti-cte-2021/" target="_blank" rel="noopener">CTE MP 24 C</a>
рабочая высота 24 м. Для работы в стороне от машины нужно проверить её рабочую диаграмму.</li>
<li>У <a href="https://multitelgroup.com/en/Piattaforme/mz-250/" target="_blank" rel="noopener">Multitel MZ 250</a>
рабочая высота до 25,1 м. При вылете 14,35 м допустимая нагрузка 80 кг, при 10,35 м — 250 кг.
Бригаде с инструментом общим весом 180 кг первый вариант не подходит. Для второго нужно проверить доступ к креплению на нужной высоте.</li>
</ul>
<p>Модели приведены для сравнения. Если 24 или 25 м обозначают место работы, выберите нужную отметку вместо класса машины.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="point-24">Крепление на 24 м</a>
<a href="#order" data-lift-need="floor-24">Пол люльки на 24 м</a>
<a href="#order" data-lift-need="point-25">Крепление на 25 м</a>
<a href="#order" data-lift-need="floor-25">Пол люльки на 25 м</a></p></section>
<section class="lift-spec" id="avtovyshka-30-m">
<h2>Когда выбирать автовышку 30 м</h2>
<p><a href="/avtovyshki/30-metrov/">Аренда автовышки 30 метров</a> для обслуживания фасада. Сравните вылет при разной нагрузке на люльку.</p>
<p>Цена и наличие по запросу. Если в техзадании разрешена машина выше 30 м, выберите «От 30 м».
Если на отметке 30 м находится вывеска, укажите расстояние от стоянки до стены, выступ козырька
и вес людей с инструментом. Рабочую зону проверим по диаграмме конкретной вышки.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-30">Именно 30 м</a>
<a href="#order" data-lift-need="min-30">От 30 м</a>
<a href="#order" data-lift-need="point-30">Точка работы на 30 м</a></p></section>
<section class="lift-spec" id="avtovyshka-vyshe-50-m">
<h2>Можно ли заказать автовышку выше 50 м?</h2>
<p>Для автовышек 60 и 70 м наличие и стоимость проверяем по запросу. Если в техзадании
разрешена большая высота, выберите в форме вариант «От 60 м» или «От 70 м».
Для другой высоты укажите требуемый класс в описании задачи.</p>
<p>Для работы за парапетом нужны отметка точки работы, высота парапета, отступ от края кровли
и расстояние от места стоянки до фасада. Укажите вес людей с инструментом и свободное место
под опоры. Доступ к точке нужно проверить по рабочей диаграмме конкретной модели.</p>
<p><a href="/avtovyshki/60-70-metrov/">Аренда автовышек 60 и 70 м в Москве и области</a>. Как сравнить вылет 41 и 43 м, проверить въезд и посчитать восьмой час работы.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-60">Именно 60 м</a>
<a href="#order" data-lift-need="min-60">От 60 м</a>
<a href="#order" data-lift-need="exact-70">Именно 70 м</a>
<a href="#order" data-lift-need="min-70">От 70 м</a></p></section>'''


def compare_28(rates):
    def rub(n):
        return f"{n:,} ₽".replace(",", " ")

    return f'''<section class="lift-spec" id="vysota-28-ili-32">
<h2>Автовышка 28 или 32 метра для работы у фасада?</h2>
<p>Если вывеска находится на высоте 28 м, отметьте высоту точки работы.
Если по проекту на этой отметке должен быть пол люльки, приведённый ниже пример вышки 28 м
не подходит. Для подбора укажите ещё расстояние до фасада и массу людей с инструментом.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="point-28">Точка работы на 28 м</a>
<a href="#order" data-lift-need="floor-28">Пол люльки на 28 м</a></p>
<p>В проекте задана прямая стрела? <a href="/avtovyshki/teleskopicheskaya/">Сравните ISOLI PT 280 и PALFINGER P 280 B</a> по высоте и вылету. Цену на обязательный тип стрелы уточняем отдельно.</p>
<p>У <a href="https://www.palfinger.com/content/dam/palfinger/data/importdata/product-data/access-platforms/brochures/p-280-ck/KP-P280CKM1%2BEN_Ansicht.pdf#page=3" target="_blank" rel="noopener">PALFINGER P 280 CK</a>
пол люльки поднимается до 26 м. На заводской диаграмме рабочие зоны для 100 и 300 кг различаются.
Максимальный вылет 18,8 м нельзя считать доступным на любой высоте и при любой нагрузке.</p>
<p>Для сравнения, у <a href="https://multitelgroup.com/en/Piattaforme/mj-320/" target="_blank" rel="noopener">Multitel Pagliero MJ 320</a>
высота платформы до 30,2 м. Завод указывает максимальный вылет 23 м при 280 кг и 24,7 м при 120 кг.
Это примеры двух моделей. Доступ к точке проверяем по диаграмме конкретной машины с учётом шасси и препятствий.</p>
<p>Аренда автовышки 28 м стоит {rub(rates[28])} за 8 часов с оператором и топливом. Ориентир для <a href="/avtovyshki/32-metrov/">32 м</a> — от {rub(rates[32])}.
При одинаковой продолжительности смены разница по этим ставкам составит {rub(abs(rates[32] - rates[28]))} без подачи и доплат.
Наличие и стоимость согласуем на дату работ.</p>
<p>Если в задании указано 30 м, <a href="/avtovyshki/32-metrov/#vysota-30-ili-32">сравните вышки 30 и 32 м при нагрузке 280 кг</a>.
Отдельно уточните, относится ли отметка к светильнику или к полу люльки.</p>
<p>Для обшивки ангара в Раменском две смены вышки 28 м по 8 часов стоят {rub(2 * rates[28])}.
Если монтажникам нужна люлька ещё и в день приёмки ферм, три смены обойдутся в {rub(3 * rates[28])}. Оператор и топливо включены. Подача и доплаты отдельно.
<a href="/geo/ramenskoe/#avtovyshka">Сравнить графики вышки в Раменском</a>. Работу крана для разгрузки считают отдельно.</p>
<p class="lift-spec-links"><a href="#order" data-pair-request="28-32">Сравнить 28 и 32 м на свой срок</a></p>
</section><!-- section-toc -->'''


def nearby(h, rates):
    if h == 18:
        return ('<p class="lift-spec">Для узкого двора <a href="#order" data-lift-need="compact">'
                'укажите размеры проезда и места под опоры</a>. Если по заданию нужен '
                '<a href="/avtovyshki/16-metrov/">класс 16 м</a>, '
                '<a href="#order" data-lift-need="exact-16">запросите отдельную смету</a>.</p>'
                '<h2 id="gabarity-18">Размеры автовышки 18 м для въезда во двор</h2>'
                '<p>У <a href="https://megadrive.ru/catalog/avtovyshki/avtogidropodemnik-pss-131-18-na-shassi-gazon-sadko-next-p-obraznye-autrigery/">'
                'ПСС-131.18 на шасси САДКО NEXT 4×4 с П-образными опорами</a> длина 6,90 м, ширина 2,50 м и высота 3,50 м. '
                'Например, при ограничении под аркой 3,40 м эту машину через неё подать нельзя. '
                'Если высота 18 м обязательна, укажите другой въезд или расстояние до фасада от стоянки за аркой.</p>'
                '<p>Для исполнения с артикулом 1265 производитель указывает грузоподъёмность люльки 250 кг и максимальный вылет 13,9 м. '
                'Допустимую нагрузку на нужном вылете уточняют по диаграмме. Полноприводную машину и подачу '
                'рассчитываем отдельно от ставки обычной вышки. <a href="/avtovyshki/vezdehod/">Условия аренды автовышки-вездехода</a>.</p>')
    if h == 50:
        return ('<p class="lift-spec">Для работы выше 50 м '
                '<a href="/avtovyshki/#avtovyshka-vyshe-50-m">уточните требования к площадке</a>. '
                '<a href="/avtovyshki/60-70-metrov/">Как сравнить вылет вышек от 60 м</a>. Проверить наличие по заданию можно для вышки '
                '<a href="#order" data-lift-need="exact-60">60 м</a> или '
                '<a href="#order" data-lift-need="exact-70">70 м</a>. Цена по запросу.</p>')
    extra = (
        '<p class="lift-spec">Если в задании указана вышка 30 м, '
        '<a href="#order" data-lift-need="exact-30">запросите класс 30 м</a> или '
        '<a href="#order" data-lift-need="min-30">машину от 30 м</a>. '
        'Если на этой высоте находится место работ, '
        '<a href="#order" data-lift-need="point-30">укажите отметку 30 м</a>. '
        f'Стоимость уточним отдельно от ставки {h} м.</p>'
    ) if h in (28, 32) else ''
    if h == 32:
        price = f"{rates[32]:,} ₽".replace(",", " ")
        return f'''<section class="lift-spec" id="vysota-30-ili-32">
<h2>Автовышка 30 или 32 метра — на какой высоте будет люлька?</h2>
<p>Для работ над воротами <a href="/avtovyshki/30-metrov/#zona-30">проверьте, хватит ли одной стоянки вышки 30 м</a>.</p>
<p>Если по проекту пол люльки нужен на отметке 30 м, у Multitel MZ 300 не хватит двух метров.
У MJ 320 пол поднимается до 30,2 м. Разница с заданной отметкой всего 20 см.
Подтвердить доступ к фасаду можно только по рабочей диаграмме конкретной машины.</p>
<div class="ptable-wrap"><table class="ptable">
<thead><tr><th scope="col">Параметр</th><th scope="col"><a href="https://multitelgroup.com/en/Piattaforme/mz300/">MZ 300</a></th>
<th scope="col"><a href="https://multitelgroup.com/en/Piattaforme/mj-320/">MJ 320</a></th></tr></thead>
<tbody><tr><td>Рабочая высота</td><td>30 м</td><td>32,2 м</td></tr>
<tr><td>Высота пола люльки</td><td>28 м</td><td>30,2 м</td></tr>
<tr><td>Вылет при 280 кг</td><td>11,8 м</td><td>23 м</td></tr>
<tr><td>Смена по классу</td><td>По запросу</td><td>от {price}</td></tr></tbody>
</table></div>
<p>В таблице указаны отдельные максимумы по данным Multitel Pagliero.
Рабочая высота и вылет могут отличаться на ±5% в зависимости от шасси.
Ставка КРАН365 относится к классу 32 м, включает оператора и топливо. Подачу рассчитываем отдельно.
Модель и наличие согласуем на дату заказа.</p>
{extra}
<p>Для меньшей высоты <a href="#order" data-pair-request="28-32">сравните стоимость вышек 28 и 32 м</a>
или <a href="/avtovyshki/28-metrov/#vysota-28-ili-32">сверьте высоту пола люльки</a>.</p>
</section><!-- section-toc -->'''
    if h not in (21, 28):
        return extra
    reason = ('Для работы на отметке 22 м укажите фактическую высоту. Тариф 21 м в эту заявку не войдёт.'
              if h == 21 else 'Если по техзаданию нужна вышка 22 м, запросите отдельный расчёт без ставки 28 м.')
    action, label = (('point', 'Указать точку на 22 м') if h == 21 else ('exact', 'Запросить класс 22 м'))
    lead = compare_28(rates) if h == 28 else ''
    if h == 21:
        lead = ('<section class="lift-spec" id="vysota-20-m"><h2>Если в заявке указано 20 м</h2>'
                '<p>При монтаже у края кровли уточните, на какой отметке нужна сама люлька. '
                'У MX 210 пол поднимается до 19,2 м. Для пола на высоте 20 м нужна другая машина. '
                'Если в проекте указан класс автовышки 20 м, цену проверим отдельно.</p>'
                '<p class="lift-spec-links"><a href="#order" data-lift-need="exact-20">Запросить класс 20 м</a>'
                '<a href="#order" data-lift-need="floor-20">Пол люльки на 20 м</a>'
                '<a href="/avtovyshki/20-metrov/">Сравнить 20 и 21 м</a></p></section>')
    return lead + (f'<p class="lift-spec">{reason} <a href="#order" data-lift-need="{action}">{label}</a> '
            'или <a href="/avtovyshki/#teleskopicheskaya">уточнить требования к телескопической стреле</a>. '
            '<a href="/avtovyshki/22-metra/">Проверить габариты вышки 22 м для проезда во двор</a>.</p>' + extra)


def fields(doc, multiple_stops=False, *, include_35=False):
    marker = '<option value="Подобрать по задаче">Нужен подбор</option>'
    start = '<label for="f-platform-shifts">'
    assert doc.count(marker) == 1 and doc.count(start) == 1
    heights = (15, 16, 20, 22, 24, 25, 30) + ((35,) if include_35 else ()) + (60, 70)
    options = ''.join(f'''
          <option data-spec="exact" data-metres="{m}" value="Именно {m} м по ТЗ, ставка по запросу">{m} м по ТЗ</option>
          <option data-spec="min" data-metres="{m}" value="От {m} м по ТЗ, ставка по запросу">От {m} м по ТЗ</option>'''
                      for m in heights)
    if 'data-pair-request="18-21"' in doc:
        end = doc.index('</select>', doc.index('id="f-platform-class"'))
        doc = (doc[:end] + '<option data-pair="18-21" value="Сравнить 18 и 21 м. Нужна одна вышка. '
               'Укажите время на объекте, стоимость перестановки, продления и подачи для обоих вариантов.">'
               'Сравнить 18 и 21 м</option>' + doc[end:])
    if 'data-pair-request="28-32"' in doc:
        end = doc.index('</select>', doc.index('id="f-platform-class"'))
        doc = (doc[:end] + '<option data-pair="28-32" value="Сравнить 28 и 32 м, нужна одна вышка на выбор">'
               'Сравнить 28 и 32 м</option>' + doc[end:])
    doc = doc.replace(marker, marker + '<optgroup label="По заданию, цена по запросу">' + options + '</optgroup>')
    doc = doc.replace(start, '''<label for="f-platform-boom">Тип стрелы по заданию</label>
        <select class="input" id="f-platform-boom" data-lift-detail="Обязательный тип стрелы">
          <option value="">Без ограничений</option>
          <option>Телескопическая</option>
          <option>Коленчатая</option>
          <option>Комбинированная</option>
        </select>
      </div>
      <label class="platform-short"><input type="checkbox" id="f-platform-compact"
        value="Компактная автовышка, проверить проезд и опоры, цена по запросу">Нужна компактная вышка</label>
      <div class="field">
        <label for="f-platform-terrain">Условия подъезда</label>
        <select class="input" id="f-platform-terrain">
          <option value="">Без особых требований</option>
          <option value="Нужна автовышка-вездеход, наличие и цена по запросу">Нужен вездеход</option>
          <option value="Сравнить две сметы с подачей — работа с твёрдого покрытия или заезд автовышки-вездехода, цена по запросу">Сравнить два варианта</option>
        </select>
      </div>
      <div id="platform-approach" hidden>
        <p>Для сравнения посчитаем отдельно работу с проезда и заезд автовышки-вездехода ближе к фасаду. Уточним цену и наличие по адресу.</p>
        <div class="field">
          <label for="f-platform-soil">Как проехать к месту работы</label>
          <input class="input" id="f-platform-soil" maxlength="180" placeholder="Например, 80 м по грунту, въезд по пропуску">
        </div>
        <div class="field">
          <label for="f-platform-road-distance">От края твёрдого покрытия до точки работы по горизонтали, м</label>
          <input class="input" id="f-platform-road-distance" maxlength="60" placeholder="Например, 5 м до светильника">
        </div>
      </div>
      <div id="platform-clearance" hidden>
        <div class="field">
          <label for="f-platform-gate">Ширина и высота проезда, м</label>
          <input class="input" id="f-platform-gate" maxlength="100" placeholder="Арка 2,8 × 3,4 м, затем поворот">
        </div>
        <div class="field">
          <label for="f-platform-pads">Свободное место под опоры, м</label>
          <input class="input" id="f-platform-pads" maxlength="100" placeholder="Размер площадки, препятствия">
        </div>
      </div>
      <label class="platform-short"><input type="checkbox" id="f-platform-two"
        value="Две вышки одновременно. Срок указан на каждую">Две вышки одновременно</label>
      <div class="field">
        ''' + start)
    doc = doc.replace('<output id="platform-total"', '<output id="platform-total" aria-live="polite"')
    for field in ('floor', 'height', 'load', 'offset'):
        key = f'id="f-platform-{field}"'
        doc = doc.replace(key, key + ' aria-describedby="platform-check"')
    doc = doc.replace('<label for="f-platform-offset">', '<p id="platform-check" role="status" hidden></p><label for="f-platform-offset">')
    doc = doc.replace('platform-quote.css?v=1', 'platform-quote.css?v=3')
    doc = doc.replace('</head>', '''<style media="print">
body.print-platform > :not(#platform-sheet) { display:none !important }
#platform-sheet { white-space:pre-wrap; overflow-wrap:anywhere; font:12pt/1.5 sans-serif; color:#111 }
</style>
</head>''')
    version = 16
    return doc.replace('platform-quote.js?v=6', f'platform-quote.js?v={version}')
