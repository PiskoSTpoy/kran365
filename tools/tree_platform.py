"""Стоимость аренды машины для бригады заказчика по ставкам каталога."""
from html import escape

SLUG = "avtovyshka-spil-vysokih-derevev"


def prices(rates, price_date):
    def cost(height, rate, shifts):
        if rate is None:
            return "по запросу"
        prefix = "" if height == 28 else "от "
        return prefix + f"{rate * shifts:,} ₽".replace(",", " ")

    def order(height, rate, shifts):
        price = cost(height, rate, shifts)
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
        f'<p>В <a href="/kran365-avtovyshki.csv" download>прайсе КРАН365</a> смена вышки 28 м стоит {cost(28, rates[28], 1)} за 8 часов с оператором и топливом. '
        f'Для 18, 21 и 32 м приведены ориентиры от {escape(price_date)} года. '
        'Для двух смен используем одну и ту же ставку. Подача и доплаты отдельно. Нажмите на сумму, чтобы перенести высоту и число смен в заявку.</p>'
        '<div class="ptable-wrap"><table class="ptable"><thead><tr>'
        '<th scope="col">Вышка</th><th scope="col">Одна смена</th><th scope="col">Две смены</th>'
        '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
        '<p>Если бригаде нужна вышка на несколько часов, '
        '<a href="/avtovyshki/#order">запросите цену короткого выезда</a>. '
        'Минимальное время оплаты, доплаты и НДС уточняем в смете. Для вышек 18, 21 и 32 м также согласуем длительность смены.</p>'
    )
