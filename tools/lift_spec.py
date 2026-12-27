"""Условия аренды автовышки, для которых нет ставки в прайсе."""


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
<h2>Аренда автовышки 16 м для узкого двора</h2>
<p>Для заказа мини-автовышки в Москве или области укажите ширину и высоту ворот в самом узком месте,
расстояние от ворот до поворота и размеры свободной площадки под опоры. Машина может пройти
в арку, а места для установки у фасада окажется мало. Если есть фото, приложите его в чате.</p>
<p>Уточните, нужен ли именно класс 16 м или допустима вышка выше. Если 16 м — высота окна,
укажите её в поле «Высота точки работы» и добавьте расстояние до стены.
Возможность подачи и цену проверим по запросу. Ставка для 18 м здесь не применяется.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-16">Именно 16 м</a>
<a href="#order" data-lift-need="min-16">От 16 м</a>
<a href="#order" data-lift-need="compact">Нужна компактная вышка</a></p></section>
<section class="lift-spec" id="avtovyshka-22-m">
<h2>Аренда автовышки 22 м в Москве и области</h2>
<p>Цена и подача по запросу. Если в задании указан класс 22 м, отметьте это в форме.
Если на высоте 22 м находится водосток, укажите расстояние до фасада и насколько выступает карниз.
Для подъёма пола люльки на эту отметку есть отдельное поле.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="exact">Нужна вышка 22 м</a>
<a href="#order" data-lift-need="point">Точка работы на 22 м</a></p>
<h3 id="teleskopicheskaya">Нужна телескопическая автовышка?</h3>
<p>Если тип стрелы обязателен, отметьте его в заявке. Для примера, у телескопической
<a href="https://www.nzsa.ru/catalog/avtovyshki/avtogidropodemnik_pss_131_22e_na_baze_gaz_s41r33/" target="_blank" rel="noopener">ПСС-131.22Э на ГАЗ-С41R33 по данным НЗСА</a>
рабочая высота 22 м. Завод указывает вылет 9 м при 250 кг и 13 м при 120 кг.
Эти значения не подтверждают вылет на высоте 22 м. Для конкретной задачи нужна рабочая диаграмма машины.</p>
<p>Это пример из каталога завода. Модель и стоимость согласуем отдельно.
Если нужно мыть два фасада одновременно, отметьте две вышки и укажите смены для каждой.</p>
<p class="lift-spec-links"><a href="#order" data-lift-need="scope">Указать телескопическую стрелу</a>
<a href="#order" data-lift-need="two">Запросить две вышки</a></p></section>
<section class="lift-spec" id="avtovyshka-30-m">
<h2>Аренда автовышки 30 метров в Москве и области</h2>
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
<p class="lift-spec-links"><a href="#order" data-lift-need="exact-60">Именно 60 м</a>
<a href="#order" data-lift-need="min-60">От 60 м</a>
<a href="#order" data-lift-need="exact-70">Именно 70 м</a>
<a href="#order" data-lift-need="min-70">От 70 м</a></p></section>'''


def nearby(h):
    if h == 18:
        return ('<p class="lift-spec">Для узкого двора <a href="#order" data-lift-need="compact">'
                'укажите размеры проезда и места под опоры</a>. Если по заданию нужен '
                '<a href="/avtovyshki/#avtovyshka-16-m">класс 16 м</a>, '
                '<a href="#order" data-lift-need="exact-16">запросите отдельную смету</a>.</p>')
    if h == 50:
        return ('<p class="lift-spec">Для работы выше 50 м '
                '<a href="/avtovyshki/#avtovyshka-vyshe-50-m">уточните требования к площадке</a>. '
                'Проверить наличие по заданию можно для вышки '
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
    if h not in (21, 28):
        return extra
    reason = ('Для работы на отметке 22 м укажите фактическую высоту. Тариф 21 м в эту заявку не войдёт.'
              if h == 21 else 'Если по техзаданию нужна вышка 22 м, запросите отдельный расчёт без ставки 28 м.')
    action, label = (('point', 'Указать точку на 22 м') if h == 21 else ('exact', 'Запросить класс 22 м'))
    return (f'<p class="lift-spec">{reason} <a href="#order" data-lift-need="{action}">{label}</a> '
            'или <a href="/avtovyshki/#teleskopicheskaya">уточнить требования к телескопической стреле</a>.</p>' + extra)


def fields(doc):
    marker = '<option value="Подобрать по задаче">Нужен подбор</option>'
    start = '<label for="f-platform-shifts">'
    assert doc.count(marker) == 1 and doc.count(start) == 1
    options = ''.join(f'''
          <option data-spec="exact" data-metres="{m}" value="Именно {m} м по ТЗ, ставка по запросу">{m} м по ТЗ</option>
          <option data-spec="min" data-metres="{m}" value="От {m} м по ТЗ, ставка по запросу">От {m} м по ТЗ</option>'''
                      for m in (16, 22, 30, 60, 70))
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
    doc = doc.replace('id="f-platform-floor"', 'id="f-platform-floor" aria-describedby="platform-check"')
    doc = doc.replace('id="f-platform-height"', 'id="f-platform-height" aria-describedby="platform-check"')
    doc = doc.replace('<label for="f-platform-offset">', '<p id="platform-check" role="status" hidden></p><label for="f-platform-offset">')
    doc = doc.replace('platform-quote.css?v=1', 'platform-quote.css?v=3')
    doc = doc.replace('</head>', '''<style media="print">
body.print-platform > :not(#platform-sheet) { display:none !important }
#platform-sheet { white-space:pre-wrap; overflow-wrap:anywhere; font:12pt/1.5 sans-serif; color:#111 }
</style>
</head>''')
    return doc.replace('platform-quote.js?v=6', 'platform-quote.js?v=9')
