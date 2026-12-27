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
    return '''<section class="lift-spec" id="avtovyshka-22-m">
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
<a href="#order" data-lift-need="point-30">Точка работы на 30 м</a></p></section>'''


def nearby(h):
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
    doc = doc.replace(marker, marker + '''
          <option data-spec="exact" data-metres="22" value="Именно 22 м по ТЗ, ставка по запросу">22 м по ТЗ</option>
          <option data-spec="min" data-metres="22" value="От 22 м по ТЗ, ставка по запросу">От 22 м по ТЗ</option>
          <option data-spec="exact" data-metres="30" value="Именно 30 м по ТЗ, ставка по запросу">30 м по ТЗ</option>
          <option data-spec="min" data-metres="30" value="От 30 м по ТЗ, ставка по запросу">От 30 м по ТЗ</option>''')
    doc = doc.replace(start, '''<label for="f-platform-boom">Тип стрелы по заданию</label>
        <select class="input" id="f-platform-boom" data-lift-detail="Обязательный тип стрелы">
          <option value="">Без ограничений</option>
          <option>Телескопическая</option>
          <option>Коленчатая</option>
          <option>Комбинированная</option>
        </select>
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
    return doc.replace('platform-quote.js?v=6', 'platform-quote.js?v=7')
