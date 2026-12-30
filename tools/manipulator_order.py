"""Выбор смысла тоннажа и примеры партий на страницах манипуляторов."""
from pathlib import Path
from html import escape
import json
import re

TEMPLATES = Path(__file__).parent / "templates"
EXAMPLES = {
    7: (
        "Бытовка и ступени",
        [("Бытовка", 1, 2800), ("Ступени отдельно", 1, 240)],
        "Бытовка весит 2 800 кг, ступени едут отдельным местом и весят 240 кг. "
        "Уточните, входят ли ступени в массу по документам, чтобы не посчитать их дважды.",
        "/blog/dostavka-bytovki-manipulyatorom-cena/#chto-utochnit-pri-zakaze-chek-list",
        "Что уточнить при перевозке бытовки",
    ),
    8: (
        "Пять блоков ФБС",
        [("ФБС 24.4.6-Т", 4, 1300), ("ФБС 24.6.6-Т", 1, 1960)],
        "В примере четыре блока по 1 300 кг и один блок 1 960 кг. "
        "Сверьте массу каждой марки ФБС с паспортом поставщика и укажите, по сколько блоков будут перемещать за раз.",
        "/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/#massa-blokov-fbs-po-gost-13579-2018",
        "Справочная масса блоков ФБС по маркам",
    ),
    10: (
        "Станок на раме и ящик",
        [("Станок с рамой", 1, 6600), ("Ящик", 1, 900)],
        "Станок весит 6 200 кг без рамы. Рама весом 400 кг остаётся на станке, поэтому это одно место в 6 600 кг. "
        "Ящик с комплектующими весит 900 кг и едет отдельно на той же машине.",
        "/blog/razgruzka-tokarnogo-stanka-avtokranom/#kak-opredelit-sostav-gruzovogo-mesta-stanka",
        "Как учесть раму и снятые узлы станка",
    ),
    12: (
        "Загруженный контейнер",
        [("Контейнер с содержимым", 1, 9150)],
        "Пустой контейнер в этом примере весит 2 350 кг, содержимое с упаковкой и креплениями — 6 800 кг. "
        "Если в документах уже указана масса брутто, тару второй раз не прибавляют. Для заказа сообщите фактическую массу.",
        "/blog/skolko-vesit-morskoy-konteyner-20-40-futov-kakoy-kran-nuzhen/#skolko-vesit-gruzhyonyy-konteyner",
        "Как проверить массу гружёного контейнера",
    ),
    15: (
        "Два чиллера по 6 400 кг",
        [("Чиллер в упаковке", 2, 6400)],
        "Если два чиллера везут по отдельности, на каждый рейс приходится 6 400 кг. "
        "При перевозке вместе масса партии удваивается. Размеры платформы и возможность размещения нужно проверить в обоих случаях. "
        "Отметьте на схеме, где агрегаты передадут такелажникам.",
        "/blog/razgruzka-chillera-avtokranom/#kak-opisat-put-do-mashinnogo-pomescheniya",
        "Как описать путь до машинного помещения",
    ),
}

INTRO = {
    7: "Для доставки бытовки в Москве и области уточните, что означает 7 т в заявке. Для борта важна масса всей партии, для стрелы — масса одного подъёма и вылет на обоих адресах.",
    8: "При перевозке блоков в Москве и области борт на 8 т выбирают по массе партии. Для разгрузки через забор нужны масса одного подъёма, высота ограждения и расстояние до точки установки.",
    10: "Нужен борт на 10 т или манипулятор со стрелой 10 т? Для перевозки КРАН365 уточнит массу всей партии, для подъёма — массу одного места и рабочий вылет.",
    12: "Если нужно перевезти контейнер весом 12 т, сообщите его массу с содержимым и размеры. Класс стрелы для погрузки и выгрузки в Москве и области подберём по вылетам на обоих адресах. Стоимость рассчитаем по заявке.",
    15: "Партия оборудования весом 15 т и один агрегат на 15 т требуют разного расчёта. Для заказа в Москве и области укажите массу каждого места, габариты и маршрут. КРАН365 рассчитает перевозку и монтаж по заявке.",
}

QUESTIONS = {
    7: ("Что нужно для расчёта перевозки бытовки манипулятором 7 т?",
        "Укажите массу модуля и отдельных деталей, размеры, точки забора и установки. Если семь тонн относятся к борту, класс стрелы нужно подобрать по массе каждого подъёма и рабочему вылету."),
    8: ("Как заказать борт на 8 т для доставки блоков?",
        "Передайте количество и массу блоков каждой марки, размеры и схему выгрузки. Грузоподъёмность платформы проверяют по всей партии, а возможности стрелы — по грузу за один подъём с оснасткой и вылету."),
    10: ("Чем отличается борт на 10 т от стрелы 10 т?",
         "Борт на 10 т описывает допустимый груз на платформе. Стрела 10 т — класс крановой установки. Для десяти поддонов по тонне и одного станка на 10 т масса партии одинакова, но при поштучной выгрузке масса одного места отличается в десять раз."),
    12: ("Можно ли заказать манипулятор 12 т для контейнера с грузом?",
         "Для подбора передайте массу брутто, длину, ширину, высоту и оба адреса. Если контейнер поднимают целиком, массу содержимого учитывают и при проверке борта, и при подборе установки. Возможность работ проверяют отдельно на каждой точке."),
    15: ("Когда два рейса меняют требования к борту, но не к стреле?",
         "Если два агрегата перевозят и поднимают по одному, на платформе за рейс будет один агрегат. Масса одного подъёма останется той же, что и при поштучной разгрузке общей партии. Для расчёта сравните вылеты на обоих адресах."),
}


def mass(value):
    return f"{value:,}".replace(",", " ")


def example_html(n):
    title, rows, note, href, label = EXAMPLES[n]
    total = sum(q * kg for _, q, kg in rows)
    largest = max(kg for _, _, kg in rows)
    calc = cargo_markup(rows)
    return (f'<h2 id="massa-partii">{title} — пример расчёта</h2>'
            f'<p>{note}</p><p><strong>Масса партии — {mass(total)} кг. '
            f'Самое тяжёлое место — {mass(largest)} кг.</strong> '
            'Это условный пример без подъёмной оснастки. Для проверки подъёма учитывают и оснастку, и рабочий вылет. '
            f'<a href="{href}">{label}</a>.</p>' + calc)


def capacity_html(n, price):
    rate = (f'{mass(price)} ₽ за смену для стрелы класса {n} т. Подача отдельно.'
            if price else f'Для стрелы класса {n} т стоимость смены и подачи рассчитываем по заявке.')
    choices = [(f'Борт {n} т', 'Укажите массу партии с упаковкой и габариты. Стоимость перевозки рассчитаем по маршруту.'),
               (f'Одно место {n} т', 'Укажите массу с оснасткой и вылет на каждой точке. Проверим, нужен ли отдельный кран. Цена по заявке.'),
               (f'Стрела {n} т', 'Ориентир для расчёта — ' + rate if price else rate)]
    buttons = ''.join(f'<button type="button" aria-pressed="false" data-hint="{escape(hint)}">{title}</button>'
                      for title, hint in choices)
    return (f'<div class="capacity" data-tons="{n}" hidden><strong id="capacity-title">Что означает {n} т в вашей заявке?</strong>'
            f'<div role="group" aria-labelledby="capacity-title">{buttons}</div>'
            '<p role="status" aria-live="polite">Выберите вариант, чтобы указать его в заявке.</p></div>')

def enhance(doc, n, price):
    """Работает с результатом общей разметки, включая FAQ и содержание."""
    def replace(a, b):
        nonlocal doc
        if doc.count(a) != 1:
            raise ValueError((n, a[:65], doc.count(a)))
        doc = doc.replace(a, b)

    def block(pattern, result):
        nonlocal doc
        doc, count = re.subn(pattern, lambda m: result, doc, flags=re.S)
        if count != 1:
            raise ValueError((n, pattern, count))

    replace(f'Манипуляторы · {n} т по стреле', 'Манипуляторы · КМУ')
    lead = INTRO[n]
    if price:
        lead += f' Ориентир за смену с оператором для стрелы {n} т — {mass(price)} ₽. Подача отдельно.'
    lead = re.sub(r"(\d{2}) (\d{3}) ₽", r"\1 \2 ₽", lead)
    block(r'<p class="lead">.*?</p>', '<p class="lead">' + lead + '</p>')
    heading = f'Аренда манипулятора {n} тонн в Москве — борт и стрела | КРАН365'
    title = re.search(r'<title>(.*?)</title>', doc)[1]
    desc = re.search(r'<meta name="description" content="(.*?)"', doc)[1]
    new_desc = (f'Манипулятор {n} т в Москве и области. ' +
                (f'Для стрелы {n} т ориентир за смену {mass(price)} ₽, подача отдельно. ' if price else
                 'Смета по адресам погрузки и выгрузки. ') +
                'Расчёт массы партии и одного места, подбор борта.')
    doc = doc.replace(title, heading).replace(desc, new_desc)
    if price:
        block(r'<div class="price-badge">.*?</div>', '')
    block(r'<aside [^>]*id="order".*?</aside>', (TEMPLATES / "manipulator-form.html.inc").read_text("utf8").strip())
    replace('data-lift-detail="Тоннаж в запросе"', f'data-lift-detail="В запросе {n} т"')
    replace('К чему относится тоннаж в запросе', f'К чему относятся {n} т в запросе')
    if n == 12:
        marker = '<h2 id="tipovye-zadachi">'
        replace(marker, '<p>Если в документах на установку указаны тонно-метры, сравните '
                '<a href="/manipulyatory/#manipulyator-35-tonn">грузовой момент КМУ и массу одного подъёма</a>. '
                'Для контейнера сообщите массу брутто независимо от марки установки.</p>' + marker)
    doc = doc.replace('<div class="actions">', capacity_html(n, price) + '<div class="actions">', 1)
    doc = re.sub(r'<a class="btn btn--primary btn--lg" href="#order">[^<]*<span', '<a class="btn btn--primary btn--lg" href="#order">Рассчитать заказ <span', doc, count=1)
    replace('href="tel:+79055535869">+7 (905) 553-58-69</a></div>\n</div></section>',
            'href="tel:+79055535869">+7 (905) 553-58-69</a><a class="cargo-jump" href="#massa-partii">Рассчитать массу партии</a></div>\n</div></section>')
    a = '<li><a href="#chto-ukazat-v-zayavke">'
    replace(a, '<li><a href="#massa-partii">Масса партии и одного места</a></li>' + a)
    block(r'<h2 id="chto-ukazat-v-zayavke">Что указать в заявке</h2>(?:<p>Если в машине будет несколько грузов,.*?</p>)?',
          example_html(n) + '<h2 id="chto-ukazat-v-zayavke">Что указать в заявке</h2>'
          '<p>Для другой машины можно <a href="/manipulyatory/#massa-partii">сравнить классы и рассчитать новую партию</a> в каталоге.</p>')
    doc = doc.replace('<b>3</b> тонн</a>', '<b>3</b> тонны</a>').replace('Цифра в названии класса относится к стреле.', 'В прайсе КРАН365 классы указаны по стреле.')
    faq = json.loads(re.search(r'<script type="application/ld\+json">([^<]*?"@type":"FAQPage".*?)</script>', doc)[1])
    rows = faq["mainEntity"]
    q, answer = QUESTIONS[n]
    rows.insert(0, {"@type":"Question", "name":q, "acceptedAnswer":{"@type":"Answer","text":answer}})
    if price:
        match = next((r for r in rows if r['name'].startswith('Сколько стоит аренда манипулятора')), None)
        if not match:
            match = {"@type":"Question", "name":f'Сколько стоит аренда манипулятора {n} тонн в Москве?', "acceptedAnswer":{"@type":"Answer"}}
            rows.append(match)
        match["acceptedAnswer"]["text"] = (f'По каталогу КРАН365 от 26 октября 2026 года ориентир за смену с оператором и топливом для стрелы класса {n} т — {mass(price)} ₽. '
            f'Если {n} т — требование к борту или масса груза, стоимость подбираемого транспорта и подачи рассчитываем по адресам и задаче.')
    body = ''.join('<details><summary>' + escape(r["name"]) + '</summary><div>' +
                   r["acceptedAnswer"]["text"] + '</div></details>' for r in rows)
    block(r'<div class="faq">.*?</details></div>', '<div class="faq">' + body + '</div>')
    def metadata(m):
        obj = json.loads(m[1])
        if obj.get("@type") == "FAQPage":
            obj = faq
        elif obj.get("@type") == "Service":
            obj["description"] = lead
        else:
            return m[0]
        return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + '</script>'
    doc = re.sub(r'<script type="application/ld\+json">(.*?)</script>', metadata, doc, flags=re.S)
    replace('</head>', '<link rel="stylesheet" href="/assets/cargo-list.css?v=1">\n<link rel="stylesheet" href="/assets/capacity.css?v=1">\n</head>')
    replace('</body>', '<script src="/assets/cargo-list.js?v=2"></script>\n<script src="/assets/capacity.js?v=1"></script>\n</body>')
    return re.sub(r'(?m)^ +$', '', doc)



def cargo_markup(sample=None):
    template = (TEMPLATES / "manipulator-list.html.inc").read_text("utf8").strip()
    if sample:
        encoded = escape(json.dumps(sample, ensure_ascii=False))
        template = template.replace('id="cargo-list"', f'id="cargo-list" data-sample="{encoded}"')
    return template


def enhance_catalog_or_three(doc, three, rates):
    """Keep the cargo list and both pickup/drop-off field groups on regeneration."""
    def before(marker, html):
        nonlocal doc
        if doc.count(marker) != 1:
            raise ValueError(f"Не найден однозначный элемент страницы КМУ {marker}")
        doc = doc.replace(marker, html + marker)

    before('</head>', '<link rel="stylesheet" href="/assets/cargo-list.css?v=1">\n')
    before('</body>', '<script src="/assets/cargo-list.js?v=2"></script>\n')
    form = (TEMPLATES / 'manipulator-form.html.inc').read_text('utf8').strip()
    toc = '<li><a href="#massa-partii">Масса партии и одного места</a></li>'
    marker = 'href="tel:+79055535869">+7 (905) 553-58-69</a></div>\n</div></section>'
    doc = doc.replace(marker, marker.replace('</a>', '</a><a href="#massa-partii" class="btn btn--ghost">Посчитать массу партии</a>'))
    listing = cargo_markup([("Поддоны с плиткой", 6, 650)] if three else None)
    cargo = """<h2 id="massa-partii">Расчёт массы партии и самого тяжёлого места</h2>
<p>Для перевозки сложите массу всех мест с упаковкой. Для стрелы укажите отдельно массу каждого подъёма с оснасткой и вылет на обоих адресах. Если поднимают несколько мест вместе, сообщите их состав в описании задачи.</p>
""" + listing
    if three:
        doc = re.sub(r'<p class="lead">.*?</p>', '<p class="lead">В каталоге КРАН365 3 т — класс стрелы. Если нужно перевезти 3 тонны на борту, укажите массу партии и самого тяжёлого места. Для Москвы и области рассчитаем работу с оператором, подачу и перевозку по адресам.</p>', doc, count=1, flags=re.S)
        savings = mass(rates[5] - rates[3])
        before('<h2 id="tipovye-zadachi">', f"""<p>Почему поддон массой 910 кг нельзя считать допустимым по строке 930 кг? В <a href="https://uniccrane-global.com/cms/wp-content/uploads/2021/11/catalog_urv340_C-1918.pdf#page=3">примечании 2 к таблицам UNIC</a> указана масса крюка 30 кг. Поддон с крюком весит уже 940 кг, ещё до учёта стропов. На вылете 6 м это превышает приведённый предел для UR-V343. Для другого исполнения нужна его собственная диаграмма.</p><p>Если на объекте нужен другой вылет, сравните <a href="/manipulyatory/5-tonn/#kak-menyaetsya-nagruzka-s-vyletom">два исполнения PALFINGER класса 5 т</a>. Смена класса 3 т по опубликованному ориентиру дешевле на {savings} ₽. Подача и перевозка зависят от адресов.</p>""")
        cargo += """<p>Пример для доставки плитки в Химки. Шесть поддонов по 650 кг весят 3 900 кг. Если их разгружают по одному, для подбора стрелы важны 650 кг плюс оснастка и расстояние до каждого места. Для борта проверяют все 3 900 кг и размеры шести поддонов.</p>
<p>Если в задании указан грузовой момент, пришлите его вместе с единицей измерения.
В каталоге есть <a href="/manipulyatory/#manipulyator-35-tonn">пример сравнения тонн и тонно-метров</a>.</p>"""
        anchor = 'chto-ukazat-v-zayavke'
    else:
        doc = doc.replace('>3 тонн по стреле</a>', '>3 тонны по стреле</a>')
        board = """<h3 id="bort-ili-strela">Как заказать манипулятор с бортом 5 т</h3><p>Напишите «нужен борт под 5 т груза» и укажите массу самого тяжёлого места. По этому запросу диспетчер проверит грузоподъёмность автомобиля с установленной КМУ и размеры платформы. Если нужен подъём одного груза массой 5 т, сообщите также вылет и высоту в обеих точках.</p><p>Для рейса из Москвы в область уточните, как считают подачу, километры за МКАД и обратный путь. Согласуйте минимум часов, ожидание, разгрузку, переработку и НДС. В таблице выше указана работа за смену без расчёта маршрута.</p>"""
        heavy = (TEMPLATES / 'manipulator-heavy.html.inc').read_text('utf8').strip()
        cargo = board + heavy + cargo + """<p>Четыре поддона по 850 кг и ящик 1 100 кг весят вместе 4 500 кг. Если выгружать места по одному, самое тяжёлое весит 1 100 кг до учёта оснастки. Для расчёта рейсов ещё нужны размеры каждого места и схема размещения на борту.</p>"""
        toc = '<li><a href="#manipulyator-35-tonn">Манипулятор 35 т и КМУ 35 т·м</a></li>' + toc
        anchor = 'kak-zakazat-manipulyator-v-moskve-i-oblasti'
        form = form.replace('<option>Масса одного места</option>', '<option>Масса одного места</option>'
                            '<option>Масса всей партии</option><option>Грузовой момент КМУ</option>')
        field = '<div class="field" style="margin-top:8px"><label for="f-cargo-total">'
        montage = (
            '<div class="field" style="margin-top:8px"><label for="f-install-plan">Монтаж на высоте</label>'
            '<select class="input" id="f-install-plan" data-lift-detail="Работа у фасада">'
            '<option value="">Не требуется или уточню позже</option>'
            '<option>Удерживать груз и подать отдельную автовышку для людей</option>'
            '<option>Сначала выгрузка, затем подъём людей</option>'
            '<option>Проверить возможность работы по очереди со штатной люлькой</option>'
            '</select></div>'
            '<div class="field" style="margin-top:8px"><label for="f-install-basket">Для люльки, если нужна</label>'
            '<input class="input ym-disable-keys" id="f-install-basket" maxlength="180" data-lift-detail="Люлька" '
            'placeholder="Высота, вылет, люди, вес с инструментом"></div>'
        )
        if form.count(field) != 1:
            raise ValueError("Проверьте поля заявки на доставку и монтаж")
        form = form.replace(field, montage + field)
        form = form.replace(field, '<div class="field" style="margin-top:8px">'
                            '<label for="f-machine-need">Требования к технике, если известны</label>'
                            '<input class="input" id="f-machine-need" maxlength="160" placeholder="Например, КМУ 35 т·м" '
                            'data-lift-detail="Требования к технике"></div>' + field)
    before(f'<li><a href="#{anchor}">', toc)
    before(f'<h2 id="{anchor}">', cargo)
    return re.sub(r'<aside [^>]*id="order".*?</aside>', lambda _: form, doc, count=1, flags=re.S)


def enhance_five(doc, price):
    """Сохраняем сравнение PALFINGER и расчёт нескольких грузовых мест на 5 т."""
    desc = re.search(r'<meta name="description" content="(.*?)"', doc)[1]
    doc = doc.replace(desc, f'Аренда манипулятора 5 т по стреле в Москве и области. Ориентир {mass(price)} ₽ '
                      'за смену с оператором. Подбор борта и расчёт по двум адресам. Подача отдельно.')
    doc = re.sub(r'<p class="lead">.*?</p>', '<p class="lead">Нужен борт на 5 тонн или стрела класса 5 т? В КРАН365 цена на этой странице относится к стреле. Для перевозки по Москве и области укажите массу партии и размеры груза. Для подъёма нужны масса одного места с оснасткой и вылет на каждом адресе.</p>', doc, count=1)
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/cargo-list.css?v=1">\n</head>')
    doc = doc.replace('</body>', '<script src="/assets/cargo-list.js?v=2"></script>\n</body>')
    marker = 'href="tel:+79055535869">+7 (905) 553-58-69</a></div>\n</div></section>'
    doc = doc.replace(marker, marker.replace('</a>', '</a><a href="#massa-partii" class="btn btn--ghost">Посчитать массу партии</a>'))
    marker = '<li><a href="#chto-ukazat-v-zayavke">'
    doc = doc.replace(marker, '<li><a href="#massa-partii">Масса партии и одного места</a></li>' + marker)
    listing = cargo_markup([("Ящики", 5, 900)])
    cargo = f"""<h2 id="massa-partii">Расчёт массы партии и самого тяжёлого места</h2>
<p>Для перевозки сложите массу всех мест с упаковкой. Для стрелы укажите отдельно массу каждого подъёма с оснасткой и вылет на обоих адресах. Если поднимают несколько мест вместе, сообщите их состав в описании задачи.</p>
{listing}<p>Пять ящиков по 900 кг дают 4 500 кг на борт. Один станок такой же общей массы потребует уже одного подъёма на 4 500 кг плюс оснастка. Стоимость и возможность перевозки этих грузов на одной и той же машине нужно проверять отдельно.</p>"""
    marker = '<h2 id="chto-ukazat-v-zayavke">'
    doc = doc.replace(marker, cargo + marker)
    chart = (
        '<p>У PALFINGER PK 18.001L SLD 3 при одном и том же вылете 8,2 м значения двух исполнений различаются на 180 кг. Проверьте индекс исполнения в предложении на аренду.</p>'
        '<div class="ptable-wrap"><table class="ptable"><thead>'
        '<tr><th scope="col">Исполнение</th><th scope="col">Максимум по диаграмме</th><th scope="col">При 5,7 м</th><th scope="col">При 8,2 м</th></tr></thead><tbody>'
        '<tr><th scope="row">STD SL4</th><td>5 000 кг</td><td>3 100 кг</td><td>2 100 кг</td></tr>'
        '<tr><th scope="row">A SL4</th><td>4 850 кг</td><td>2 900 кг</td><td>1 920 кг</td></tr></tbody></table></div>'
        '<p>Источник — <a href="https://www.palfinger.com/content/dam/palfinger/data/importdata/product-data/loader-cranes/brochures/pk-18-001l-sld-3/pk18001sld3de.pdf#page=2">диаграммы PALFINGER, стр. 2</a>, показанные положения при 20°. Для примера, 2 000 кг на 8,2 м уже превышают значение A SL4 на 80 кг. Для STD SL4 отдельно сверяют массу с оснасткой, характеристики машины и всю траекторию по паспорту.</p>'
        '<p>Если груз разбит на небольшие места, сравните <a href="/manipulyatory/3-tonn/#skolko-podnimaet-manipulyator-3-t-na-vylete">примеры для стрелы 3 т</a>. Для одинаковой партии на борту выбор установки зависит от массы одного подъёма и вылета.</p>'
    )
    start = doc.index('</h2>', doc.index('<h2 id="kak-menyaetsya-nagruzka-s-vyletom"')) + len('</h2>')
    doc = doc[:start] + chart + doc[doc.index('<h2 id="tipovye-zadachi"', start):]
    form = (TEMPLATES / "manipulator-form.html.inc").read_text("utf8").strip()
    doc = re.sub(r'<aside [^>]*id="order".*?</aside>', lambda _: form, doc, flags=re.S)
    for marker in ('id="cargo-list"', 'href="#massa-partii" class="btn', 'id="f-cargo-list"'):
        if doc.count(marker) != 1:
            raise ValueError(f"5 т: {marker}")
    return doc.replace('<b>3</b> тонн</a>', '<b>3</b> тонны</a>')
