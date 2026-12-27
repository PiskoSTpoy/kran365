"""Заявки на сравнение конкретных исполнений. Цены относятся к классу."""
from html import escape

# В статье и в тексте заявки оставляем заводской индекс целиком.
PAIRS = {
    "avtokran-16-ili-25-tonn": (
        (16, "Ивановец КС-35714"), (25, "Ивановец КС-45717К-1Р"),
        'Укажите, нужен ли кран на шасси Урал. Для 25 т проверьте '
        '<a href="/avtokrany/marki/ivanovec/#ivanovec-25-t-1v-1r-3r">разницу между версиями 1В, 1Р и 3Р</a>.'),
    "avtokran-16-tonn-4x2-ili-6x6-chto-vybrat": (
        (16, "Ивановец КС-35714К-3 (4×2)"), (16, "Ивановец КС-35714К-2 (6×6)"),
        'Приложите фото последнего участка подъезда и размеры ворот. '
        'Сравните <a href="/avtokrany/marki/ivanovec/#primery-modeley-ivanovets">транспортные размеры двух «Ивановцев»</a>.'),
    "avtokran-25-ili-32-tonny": (
        (25, "Галичанин КС-55713-5В-1"), (32, "Галичанин КС-55729-5В-3"),
        'Для расчёта по серии «Графит» укажите последние цифры индекса. '
        'В <a href="/avtokrany/marki/galichanin/#primery-modeley-galichanin">таблице «Галичанина»</a> '
        'также встречается КС-55729-5В. Это другое исполнение.'),
    "avtokran-32-ili-50-tonn-chto-vybrat": (
        (32, "Галичанин КС-55729-5В"), (50, "Галичанин КС-65713-5"),
        'Сравните <a href="/avtokrany/marki/galichanin/#primery-modeley-galichanin">обе модели «Галичанина»</a>. '
        'Если проект требует стрелу около 34 м, отдельно проверьте '
        '<a href="/avtokrany/strela-34-metrov/#zavodskie-primery-avtokranov">индекс, высоту машины и место для опор</a>.'),
}

LTM_REQUEST = "Сравнить варианты Liebherr 100 т по одной схеме: LTM 1100-5.2, LTM 1100-4.2 и LTM 1100-5.3"


def choices(slug):
    if slug not in PAIRS:
        return ()
    first, second, _ = PAIRS[slug]
    both = f"Сравнить по одной схеме: {first[1]} и {second[1]}"
    return (first[1], second[1], (both, "Сравнить оба варианта"))


def request(value, label):
    return (f'<span hidden><a href="#order" data-request-model="{escape(value)}" '
            f'aria-label="{escape(label)}. {escape(value)}">{escape(label)}</a></span>')


def comparison(slug, rates, date, money, table):
    first, second, details = PAIRS[slug]
    def price(value):
        if not value:
            return "По запросу"
        # На телефоне число и знак рубля должны оставаться на одной строке.
        return money(value).replace(" ", "\u202f").replace("от\u202f", "от ")

    rows = []
    special = slug == "avtokran-25-ili-32-tonny"
    for t, model in (first, second):
        rate = rates[t]
        label = (f'<a href="/avtokrany/{t}-tonn/">{t} т</a> · {escape(model)}'
                 f'<br>{request(model, "Указать в заявке")}')
        if special:
            rows.append((label, "По запросу", "По запросу"))
        elif first[0] == second[0]:
            rows.append((label, "По запросу"))
        else:
            rows.append((label, price(rate), price(2 * rate if rate else None)))
    a, b = first[0], second[0]
    if a == b:
        difference = ('Запросите стоимость обеих машин на одну дату и одинаковое число смен. '
                      'Попросите отдельно указать подачу каждого шасси до рабочих ворот.')
    elif not rates[a]:
        difference = ('Разницу в стоимости можно определить после расчёта для 16 т. '
                      'Сравните минимальный заказ и подачу к одному въезду на одинаковое время.')
    else:
        diff = rates[b] - rates[a]
        difference = (f"Разница между ориентирами для двух классов составляет {diff:,} ₽ "
                      f"за смену и {2 * diff:,} ₽ за две. Подачу и доставку противовеса сравните отдельно.").replace(",", " ")
    price_note = (
        "Ставку для обоих исполнений 16 т уточняем на дату заказа."
        if a == b else
        'Две смены рассчитаны без скидки. Стоимость конкретной машины зависит от комплектации.'
    )
    if special:
        price_note = ('Для <a href="https://www.gakz.ru/rus/catalog/25tonn/ks-55713-5v-1">КС-55713-5В-1 на шасси 6×6</a> '
                      'действует отдельный расчёт. Запросите ставки на оба исполнения для своего объекта.')
        difference = ('Сравнить общие ставки классов без привязки к этим моделям можно в '
                      '<a href="/avtokrany/#arenda-avtokrana-po-gruzopodyomnosti">каталоге автокранов</a>. '
                      'Для вездехода 25 т базовый ориентир класса не применяется. '
                      'См. <a href="/pricing.md">условия расчёта по прайсу КРАН365</a>.')
    caption = '' if a == b or special else (
        '<caption style="padding:12px;text-align:left">'
        f'<a href="/pricing.md">Ориентиры КРАН365 по классам на {date} года</a>. '
        'Крановщик и топливо включены. Подачу рассчитываем отдельно.</caption>'
    )
    return (
        f'<h2 id="sravnit-varianty">Стоимость смены для {a} и {b} т в Москве и области</h2>'
        if a != b else '<h2 id="sravnit-varianty">Как сравнить цену двух автокранов 16 т</h2>'
    ) + (
        f'<p>{details}</p>'
        f'<p>{price_note} Модель, наличие и длительность смены подтвердим по заявке.</p>'
        + table(rows, ["Модель", "Ставка"] if a == b else ["Класс и пример модели", "Смена", "Две смены"]).replace(
            '<table class="ptable">', '<table class="ptable" style="min-width:0">' + caption)
        + f'<p>{difference}</p>'
        '<p>Укажите адрес, массу груза с оснасткой, оба вылета и высоту. '
        'Диспетчер проверит каждое исполнение по схеме работ. Если допустимы оба варианта, запросите две сметы.</p>'
        + request(choices(slug)[-1][0], "Сравнить оба варианта в одной заявке")
    )


def liebherr(rates, money):
    return (
        '<h2 id="liebherr-100-tonn">Аренда Liebherr 100 т в Москве и области</h2>'
        f'<p>Ориентир за смену <a href="/avtokrany/100-tonn/">автокрана класса 100 т</a> с крановщиком и топливом — '
        f'{money(rates[100])}. Подачу, комплектацию и перевозку противовеса считаем отдельно. '
        'Для проверки наличия укажите полный индекс LTM 1100 или запросите сравнение трёх исполнений.</p>'
        '<ul><li>У LTM 1100-5.2 пять осей и основная стрела до 52 м.</li>'
        '<li>У LTM 1100-4.2 четыре оси и <a href="https://www.liebherr.com/shared/media/corporate/news/news-2016/04/25/lwe/liebherr-press-information-ltm-1100-4-2-zimmermann-20160425.pdf#page=1">стрела до 60 м</a>.</li>'
        '<li>У LTM 1100-5.3 пять осей и стрела до 62 м. Проверьте, '
        '<a href="/avtokrany/100-tonn/#liebherr-ltm-1100-5-3-protivoves">какой противовес нужен по грузовой таблице</a>.</li></ul>'
        '<p>Если в задании указано «Либхер 100 т, 60 м», уточните, что измерено. '
        'Для высоты крюка нужны отметка установки и габариты груза с оснасткой. '
        'Для вылета нужны расстояния по горизонтали от оси вращения до точек забора и установки. '
        'Длину стрелы и нагрузку сверяют по диаграмме конкретной машины.</p>'
        + request(LTM_REQUEST, "Запросить сравнение трёх LTM 1100")
    )
