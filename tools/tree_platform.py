"""Стоимость аренды машины для бригады заказчика по ставкам каталога."""
from html import escape

SLUG = "avtovyshka-spil-vysokih-derevev"


def prices(rates, price_date):
    def cost(rate, shifts):
        if rate is None:
            return "по запросу"
        return f"от {rate * shifts:,} ₽".replace(",", " ")

    def order(height, rate, shifts):
        price = cost(rate, shifts)
        duration = "на одну смену" if shifts == 1 else "на две смены"
        return (f'<a href="/avtovyshki/{height}-metrov/#order?shifts={shifts}" '
                f'aria-label="Вышка {height} м {duration} {price}">{price}</a>')

    rows = []
    for height in (18, 21, 28, 32):
        rate = rates[height]
        rows.append(
            f'<tr><td><a href="/avtovyshki/{height}-metrov/">{height} м</a></td>'
            f'<td>{order(height, rate, 1)}</td><td>{order(height, rate, 2)}</td></tr>'
        )
    return (
        f'<p>Ориентиры по <a href="/kran365-avtovyshki.csv" download>прайсу КРАН365 от {escape(price_date)} года</a>. '
        'Для двух смен используем одну и ту же ставку. Подача и доплаты отдельно. Нажмите на сумму, чтобы перенести высоту и число смен в заявку.</p>'
        '<div class="ptable-wrap"><table class="ptable"><thead><tr>'
        '<th scope="col">Вышка</th><th scope="col">Одна смена</th><th scope="col">Две смены</th>'
        '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
        '<p>Если бригаде нужна вышка на несколько часов, '
        '<a href="/avtovyshki/#order">запросите цену короткого выезда</a>. '
        'Минимальное время оплаты, продолжительность смены, доплаты и НДС уточняем в смете.</p>'
    )
