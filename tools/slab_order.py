"""Цены из каталога и заявка на разгрузку плит перекрытия."""
SLUG = "razgruzka-plit-perekrytiya-kranom"
PRICE_ID = "skolko-stoit-razgruzka-plit-kranom-ili-manipulyatorom"


def prices(rates, day, *, article_url=None):
    def rub(n):
        return f"{n:,}".replace(",", " ") + " ₽"

    rate = rates[25]
    assert rate == 23880  # Согласованная ставка в первом абзаце статьи.
    calculator = (
        f'<p><a href="{article_url}#dolya-arendy">Рассчитать аренду крана на одну плиту для своей партии</a>.</p>'
        if article_url else
        f'<div id="slab-cost" hidden data-rate="{rate}" style="max-width:38rem;margin:18px 0">'
        '<div class="field"><label for="slab-count">Всего плит в партии, шт.</label>'
        '<input id="slab-count" class="input ym-disable-keys" inputmode="numeric" autocomplete="off" '
        'placeholder="Например, 12" aria-describedby="slab-result"></div>'
        '<p id="slab-result" role="status" style="min-height:1.5em"></p>'
        '<a id="slab-transfer" href="#order" hidden>Указать количество плит в заявке</a></div>'
    )
    rows = "".join(
        f'<tr><td><a href="/avtokrany/{t}-tonn/">{label}</a></td>'
        f'<td>{prefix}{rub(rates[t])}</td><td>{prefix}{rub(2 * rates[t])}</td></tr>'
        for t, label, prefix in ((25, "Дорожный 25 т", ""), (32, "32 т", "от "))
    )
    return (
        f'<p>Если подходит дорожный автокран 25 т, за 8 часов аренды с машинистом и топливом '
        f'в Москве и области вы заплатите {rub(rate)}. Две смены по 8 часов стоят {rub(rate * 2)}. '
        'Подачу считаем отдельно до рабочего въезда. Для крана 32 т цену и длительность смены уточните при заказе. '
        f'<a href="/kran365-avtokrany.csv">Прайс КРАН365 от {day} года</a>.</p>'
        '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Автокран</th><th>Одна смена</th>'
        f'<th>Две смены</th></tr></thead><tbody>{rows}</tbody></table></div>'
        '<h3 id="dolya-arendy">Сколько аренды крана приходится на одну плиту</h3>'
        '<p>Допустим, две фуры привезут по 6 плит. Если обе партии удастся разгрузить за одну смену '
        f'крана 25 т, на каждую из 12 плит придётся {rub(rate // 12)} аренды. Если вторая фура приедет '
        f'на следующий день и понадобится вторая полная смена, доля составит {rub(2 * rate // 12)}.</p>'
        '<p>Делите стоимость всех смен на количество плит в обеих машинах. '
        'Это распределение расходов по партии. По количеству плит нельзя определить, хватит ли одной смены. '
        'Подачу, ожидание, оснастку и условия по НДС согласуйте отдельно.</p>'
        + calculator +
        '<p>Для выгрузки рядом с машиной можно также <a href="/manipulyatory/">сравнить цены на манипуляторы</a>.</p>'
        '<p>Подойдёт ли конкретная машина, зависит от массы подъёма и вылета в обеих точках. '
        '<a href="/geo/balashiha/#kran-25-32">Как сравнить два крана для объекта в Балашихе</a>.</p>'
    )


def options():
    return (
        '<p>Куда подать плиты с фуры? Выберите вариант, чтобы указать его в заявке.</p>'
        '<div style="display:flex;flex-wrap:wrap;gap:10px">'
        + ''.join(f'<a href="#order" class="btn" style="background:#183448;color:#fff;text-decoration:none;'
                  f'font-size:1rem" data-slab-mode="{i}">{name}</a>'
                  for i, name in enumerate(("В штабель", "Сразу на монтаж"), 1))
        + '</div>'
    )


def enhance(doc):
    marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    if doc.count(marker) != 1:
        raise ValueError("Проверьте форму разгрузки плит")
    fields = """
    <fieldset style="border:0;margin:14px 0;padding:0;min-width:0">
      <legend>Разгрузка плит перекрытия</legend>
      <div id="slab-attached" hidden>
        <input type="hidden" id="f-slab-count" data-lift-detail="Всего плит в партии" autocomplete="off">
        <strong id="slab-attached-text"></strong>
        <a href="#dolya-arendy">Изменить количество</a>
        <button id="slab-remove" class="btn btn--ghost" type="button">Убрать из заявки</button>
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-slab-mode">Куда подать плиты</label>
        <select id="f-slab-mode" class="input ym-disable-keys" data-lift-detail="Разгрузка плит">
          <option value="">Пока не решили</option>
          <option>В штабель</option>
          <option>Сразу на монтаж</option>
          <option>Оба варианта</option>
        </select>
      </div>
      <div class="field" style="margin-top:10px">
        <label for="f-slab-load">Марка, количество и масса одной плиты по паспорту</label>
        <textarea class="input" id="f-slab-load" style="font:inherit" rows="2" maxlength="400" data-lift-detail="Плиты по маркам"
                  placeholder="ПБ 60-12, 6 шт. по 2 454 кг"></textarea>
      </div>
      <div class="field" style="margin-top:10px">
        <label for="f-slab-arrival">Когда ждёте фуры</label>
        <input class="input" type="text" id="f-slab-arrival" maxlength="160" data-lift-detail="Прибытие фур"
               placeholder="К 9 и с 14 до 15">
      </div>
    </fieldset>
    """
    return (doc.replace(marker, fields.strip() + marker)
            .replace("Дата и удобное время въезда", "День и время въезда")
            .replace("Например, разгрузить фуру", "Что ещё учесть")
            .replace('<h2 id="istochniki-provereno-', '<span id="istochniki-provereno-12-12-2026"></span><h2 id="istochniki-provereno-', 1)
            .replace("</body>", '<script defer src="/assets/slab-order.js?v=2"></script></body>'))
