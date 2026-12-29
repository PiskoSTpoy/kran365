"""Стоимости классов и запросы точных индексов на страницах марок."""
from html import escape, unescape

import crane_brands
import crane_comparisons
from data_marki import GALICH_35_REQUEST

COMPARE = (
    (crane_comparisons.LTM_REQUEST, "Сравнить три LTM 1100", 100),
    ("Сравнить Liebherr LTM 1150-5.3 и LTM 1150-6.1 по одному заданию",
     "Сравнить две LTM 1150", 150),
)


def classes(slug, name, data, models):
    result = {model: crane_brands.catalog_class(slug, model, i, data)
              for i, model in enumerate(crane_brands.model_names(slug, name, data))}
    for model, tonnes, _ in crane_brands.secondary_models(slug, name, data, models):
        result[model] = tonnes
    result.update({key: tonnes for key, _, tonnes in comparisons(slug)})
    return result


# Эти исполнения 25 т с приводом 6×6 требуют отдельного подтверждения ставки,
# как в форме /avtokrany/25-tonn/. Индексы сверены с таблицами марки и класса.
OFFROAD_25 = frozenset({
    "SANY STC250T5-4R",
    "Ивановец КС-45717К-3Р",
    "КС-55713-5В (Евро-5)", "КС-55713-5В-1 «Графит»", "КС-55713-5В-4 «Графит»",
    "КС-55713-5К-1", "КС-55713-5К-3",
})


def row(model, tonnes, rate, money):
    if not rate or unescape(model) in OFFROAD_25 or model.startswith("KATO "):
        return (f'<small class="model-rate">Ставка по запросу</small>'
                f'<span hidden><a class="model-ask" href="#order" data-request-model="{model}" '
                f'aria-label="Уточнить цену {model}">Запросить цену</a></span>')
    links = []
    for n, duration in [(1, "1 смена"), (2, "2 смены")]:
        price = money(n * rate)
        links.append(f'<a href="#order" data-request-model="{model}" data-model-shifts="{n}" '
                     f'aria-label="{model}, ориентир класса {tonnes} т, {duration} {price}">'
                     f'<span>{duration}</span> <b>{price}</b></a>')
    # Цены доступны без JS. Без сценариев ссылку можно использовать как переход к форме.
    return (f'<small class="model-rate">Ориентир класса {tonnes} т</small>'
            f'<span class="model-cost">{"".join(links)}</span>')


FIELDS = """
    <div id="model-plan" hidden>
      <div class="field">
        <label for="model-shifts">Число смен</label>
        <input class="input" id="model-shifts" inputmode="numeric" autocomplete="off"
          maxlength="4" placeholder="Если известно" data-lift-detail="Число смен">
        <small id="model-error" role="alert" hidden>Укажите от 1 до 9999 целых смен или оставьте поле пустым.</small>
      </div>
      <div class="model-summary">
        <output id="model-total" for="f-crane-model model-shifts f-lift-mass" aria-live="polite"></output>
        <small>Ориентир по классу включает оператора и топливо. Ставку конкретной модели, подачу и доплаты уточним на дату работ.</small>
        <input type="hidden" id="model-result" data-lift-detail="Ориентир без подачи и доплат">
      </div>
      <div class="field" id="model-limit" hidden>
        <label for="model-replace">Возможность замены</label>
        <select class="input" id="model-replace" data-lift-detail="Условия подбора">
          <option value="">Уточнить при расчёте</option>
          <option>Только указанная модель</option>
          <option>Рассмотреть аналог по согласованию</option>
        </select>
      </div>
      <div class="field" id="model-return" hidden>
        <label for="model-repeat">Между сменами</label>
        <select class="input" id="model-repeat" data-lift-detail="Между сменами">
          <option value="">Уточнить по графику</option>
          <option>Возможна стоянка на объекте</option>
          <option>Нужна повторная подача</option>
          <option>Сравнить стоянку и повторную подачу</option>
        </select>
      </div>
      <label class="model-lines"><input type="checkbox" id="model-itemize">
        <span>Попросить разбивку сметы по статьям</span></label>
      <input type="hidden" id="model-lines-result" data-lift-detail="Отдельно в смете">
    </div>"""


def enhance(doc, model_classes, rates, brand):
    start = doc.index('id="f-crane-model"')
    stop = doc.index('</select>', start)
    options = doc[start:stop]
    for name, tonnes in model_classes.items():
        label = escape(name)
        compare = any(name == key for key, _, _ in (*COMPARE, GROVE_PAIR, GALICH_PAIR))
        marker = f'<option value="{label}">' if compare else f'<option>{label}</option>'
        if options.count(marker) != 1:
            raise ValueError(name)
        extra = ' data-multi' if compare else ''
        rate = None if brand == "KATO" else rates.get(tonnes)
        if name in OFFROAD_25:
            rate = None
            extra += ' data-offroad'
        attrs = f' data-tonnes="{tonnes}" data-rate="{rate or 0}"{extra}'
        options = options.replace(marker, marker.replace('<option', '<option' + attrs))
    end = doc.index('</div>', stop) + len('</div>')
    brand_field = f'<input type="hidden" data-lift-detail="Марка автокрана" value="{escape(brand)}">'
    fields = FIELDS
    if brand == "KATO":
        fields = fields.replace("Ориентир по классу включает оператора и топливо. Ставку конкретной модели, подачу и доплаты уточним на дату работ.",
                                "Уточним ставку KATO, минимум оплачиваемых смен, доставку и вывоз.")
        fields = fields.replace("Ориентир без подачи и доплат", "Ставка KATO")
    doc = doc[:start] + options + doc[stop:end] + brand_field + fields + doc[end:]
    doc = doc.replace('Две смены, нужна повторная подача', 'Работа с 9 до 17, въезд с 8')
    doc = doc.replace('Часы на объекте, число смен', 'Часы на объекте и время въезда')
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/model-plan.css?v=1">\n</head>')
    return doc.replace('</body>', '<script src="/assets/model-plan.js?v=3"></script>\n</body>')


def liebherr(rates, money):
    return (
        '<h2 id="ltm-1060-3-1">Сколько стоит аренда Liebherr LTM 1060-3.1 на две смены</h2>'
        f'<p>Для класса 60 т ориентир КРАН365 за смену с оператором и топливом — {money(rates[60])}. '
        f'При одинаковой ставке за два дня по одной смене получается <strong>{money(rates[60] * 2)}</strong>. '
        'Стоимость именно LTM 1060-3.1 зависит от комплектации и даты. Если площадку нужно освобождать вечером, '
        'попросите указать стоимость повторной подачи к утру второго дня.</p>'
        '<h3 id="ltm-60-70">Сравнение аренды Liebherr 60 и 70 т на две смены</h3>'
        '<p>Если по проекту допустимы оба варианта, сравните LTM 1060-3.1 со стрелой до 48 м и '
        '<a href="/avtokrany/70-tonn/#liebherr-1070-4-2-na-vylete-20-m">LTM 1070-4.2 со стрелой до 50 м</a>. '
        f'При двух сменах ориентир для класса 70 т — {money(2 * rates[70])}. '
        f'Разница между стартовыми суммами двух классов — {money(2 * (rates[70] - rates[60]), estimate=True)} '
        'без подачи и доплат. Это ориентиры по классу. Ставку конкретной модели уточняют отдельно.</p>'
        '<p>Например, если для 60 т нужно везти удлинитель, а для 70 т достаточно основной стрелы, '
        'попросите включить в первую смету перевозку и монтаж удлинителя. Уточните для каждой машины '
        '<a href="/avtokrany/60-tonn/#dostavka-protivovesa">состав противовеса в пути и на площадке</a>.</p>'
        '<p>На шинах 16.00 R25 длина LTM 1060-3.1 по чертежу составляет 11,976 м, ширина — 2,55 м. '
        'Если за КПП нужно сразу повернуть, приложите схему поворота. '
        '<a href="/avtokrany/60-tonn/#gabarity-60-t">Сравнить ширину и высоту Liebherr и Grove 60 т на трёх размерах шин</a>.</p>'
        '<p>В заявке укажите, нужен ли гусёк. В карточке 60 т есть '
        '<a href="/avtokrany/60-tonn/#liebherr-1060-3-1-vysota-kryuka-60-m">пример с двумя вариантами '
        'гуська для LTM 1060-3.1</a>. Для сравнения смет передайте одинаковые вылеты, высоту и массу с оснасткой.</p>'
        '<span hidden><a href="#order" data-request-model="Liebherr LTM 1060-3.1" data-model-shifts="2">'
        'Запросить LTM 1060-3.1 на две смены</a></span>'
    )


def pair(rates, money):
    return (
        '<h2 id="liebherr-150-tonn">Какой Liebherr 150 т со стрелой 66 м указан в проекте</h2>'
        '<p>У пятиосного <a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/'
        'ltm-mobile-cranes/ltm-1150-5-3-5387264">LTM 1150-5.3</a> диапазон длины телескопической стрелы '
        '12,3–66 м. У шестиосного <a href="https://www.liebherr.com/CMS/downloads/Gesamtprogramm_DEFISR04.2010.pdf#page=2">'
        'LTM 1150-6.1 из каталога 2010 года</a> он составляет 13,7–66 м. По максимальной длине определить версию нельзя.</p>'
        f'<p>Ориентир класса 150 т за одну смену — {money(rates[150])}. Для сравнения двух машин укажите размеры въезда '
        'и даты. Попросите две сметы с отдельными суммами за аренду, подачу и перевозку противовеса. '
        'Если проект допускает только одно исполнение, выберите точный индекс в форме и отметьте «Только указанная модель».</p>'
        + crane_comparisons.request(COMPARE[1][0], "Сравнить две версии LTM 1150 в одной заявке")
    )


GROVE_PAIR = (
    "Сравнить Grove GMK4100 и GMK4100L-1 по одному заданию. Нужна одна машина. "
    "Для каждой прошу указать размер шин, габариты в пути, число рейсов с противовесом, "
    "стоимость доставки и порядок оплаты времени сборки",
    "Сравнить два Grove 100 т", 100,
)


GALICH_PAIR = (GALICH_35_REQUEST, "Сравнить две модели 35 т", 35)


def comparisons(slug):
    return {"liebherr": COMPARE, "grove": (GROVE_PAIR,), "galichanin": (GALICH_PAIR,)}.get(slug, ())


def grove(rates, money):
    return (
        '<h2 id="grove-100-tonn">Аренда Grove 100 т в Москве и области с подачей</h2>'
        f'<p>Для одного автокрана класса 100 т смена с оператором и топливом стоит {money(rates[100])}. '
        f'При одной и той же ставке две смены стоят {money(2 * rates[100])}. '
        'Подачу и перевозку противовеса рассчитывают отдельно. Если по проекту допустимы обе модели, '
        'запросите две сметы на одну задачу и сравните полную стоимость каждой.</p>'
        '<h3 id="gabarity-grove">Как отличаются GMK4100 и GMK4100L-1 по ширине и высоте</h3>'
        '<p>В заводских чертежах на шинах 14.00 R25 разница по ширине составляет 20 см. '
        'На шинах 16.00 R25 у этих же машин ширина одинаковая. '
        'В таблице указаны ширина B и высота A в транспортном положении без понижения шасси.</p>'
        '<div class="ptable-wrap"><table class="ptable grove-sizes">'
        '<thead><tr><th scope="col">Шины</th><th scope="col">GMK4100</th><th scope="col">GMK4100L-1</th></tr></thead>'
        '<tbody><tr><th scope="row">14.00 R25</th><td>2,75 × 3,94 м</td><td>2,55 × 3,94 м</td></tr>'
        '<tr><th scope="row">16.00 R25</th><td>2,75 × 3,99 м</td><td>2,75 × 3,99 м</td></tr>'
        '<tr><th scope="row">20.5 R25</th><td>2,88 × 3,99 м</td><td>2,88 × 3,99 м</td></tr>'
        '</tbody></table></div>'
        '<p>Чертежи Manitowoc для <a href="https://www.manitowoc.com/sites/default/files/media/divers/file/2020-01/GMK41000813.pdf#page=11">'
        'GMK4100 со стрелой до 52 м, стр. 11</a> и <a href="https://www.manitowoc.com/media/14864/download#page=5">'
        'GMK4100L-1 со стрелой до 60 м, стр. 5</a>. Размеры конкретной машины и возможность проезда '
        'через ворота с поворотом нужно подтвердить по маршруту. Приложите в чате фото въезда и схему поворота.</p>'
        '<p>Для трёхосного <a href="/avtokrany/60-tonn/#gabarity-60-t">Grove GMK3060L-1 грузоподъёмностью 60 т</a> '
        'ширина на шинах 14.00 R25 составляет 2,55 м, а на 20.5 R25 — 2,86 м. '
        'При заказе уточните, какие шины стоят на предлагаемом кране.</p>'
        + crane_comparisons.request(GROVE_PAIR[0], "Запросить две сметы на Grove 100 т")
        + '<p>Укажите одну схему подъёма, адрес и даты. По каждой машине запросите число рейсов с балластом '
        'и уточните, входит ли сборка в оплачиваемое время смены. Когда получите предложения, '
        '<a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">сравните сметы с учётом подачи и переработки</a>.</p>'
    )
