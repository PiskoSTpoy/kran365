"""Цены из каталога и заявка на разгрузку плит перекрытия."""
SLUG = "razgruzka-plit-perekrytiya-kranom"
PRICE_ID = "skolko-stoit-razgruzka-plit-kranom-ili-manipulyatorom"


def prices(rates, day):
    def rub(n):
        return f"{n:,}".replace(",", " ") + " ₽"

    rows = "".join(
        f'<tr><td><a href="/avtokrany/{t}-tonn/">{t} т</a></td>'
        f'<td>от {rub(rates[t])}</td><td>от {rub(2 * rates[t])}</td></tr>'
        for t in (25, 32)
    )
    return (
        f'<p>В Москве и Подмосковье смена автокрана 25 т для разгрузки плит стоит от {rub(rates[25])}, '
        f'32 т — от {rub(rates[32])}. Подачу считают отдельно до рабочего въезда. '
        f'В ставку входят машинист и топливо. <a href="/kran365-avtokrany.csv">Прайс КРАН365 от {day} года</a>.</p>'
        '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Автокран</th><th>Одна смена</th>'
        f'<th>Две смены</th></tr></thead><tbody>{rows}</tbody></table></div>'
        '<p>Например, первая фура придёт в 9 утра, вторая в 14 часов. Если обе разгрузки укладываются '
        'в одну согласованную смену, берите первую цену. Если вторую партию привезут завтра и потребуется '
        'ещё одна полная смена, берите вторую. Согласуйте длительность смены, повторную подачу, ожидание, '
        'оснастку и НДС. Количество фур само по себе число смен не определяет.</p>'
        '<p>Для выгрузки рядом с машиной можно также <a href="/manipulyatory/">сравнить цены на манипуляторы</a>.</p>'
        '<p>Это сравнение ставок. Подойдёт ли конкретная машина, зависит от массы подъёма и вылета в обеих точках. '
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
            .replace("</body>", '<script defer src="/assets/slab-order.js?v=1"></script></body>'))
