"""Запрос двух вариантов на один объект со страниц 21, 30 и 32 м."""
import re

PAGES = {f'avtovyshki/{n}-metrov/index.html': n for n in (21, 30, 32)}


def enhance(path, doc, rates):
    n = PAGES.get(path)
    if not n:
        return doc
    if n == 21:
        title = 'Аренда автовышки 21 м в Москве — стоимость смены | КРАН365'
        price = f'{rates[21]:,}'.replace(',', ' ')
        low = f'{rates[21] * 2:,}'.replace(',', ' ')
        high = f'{rates[28]:,}'.replace(',', ' ')
        assert title in doc
        doc = doc.replace(title, f'Аренда автовышки 21 метр в Москве от {price} ₽ за смену | КРАН365')
        key = '21-28'
        anchor = 'stoimost-arendy-avtovyshki-21-m'
        content = f"""<h3 id="smeta-21-28">Сколько стоит автовышка 21 метр для двух участков фасада?</h3>
<p>Если оба участка доступны за одну смену, ориентир за работу вышки 21 м — от {price} ₽.
Если для второго участка придётся вернуться на следующий день, две смены при той же ставке — от {low} ₽.
Для сравнения, одна смена <a href="/avtovyshki/28-metrov/">вышки 28 м</a> стоит {high} ₽ за 8 часов. Подача оплачивается отдельно.</p>
<p>Пришлите фото обоих участков, расстояние между ними и время доступа к каждому входу.
Попросите указать число перестановок и включить в расчёт повторную подачу, если она нужна.
Возможность закончить за один выезд зависит от площадки и рабочего вылета.</p>"""
    else:
        key = '30-32'
        if n == 30:
            anchor = 'tsena-smeny-i-podacha-po-moskve-i-podmoskovyu'
            content = """<h3 id="smeta-30-32">Когда сравнить вышки 30 и 32 м для одного объекта?</h3>
<p>Допустим, по плану до светильника 15 м по горизонтали, а двое рабочих с инструментом весят 280 кг.
У <a href="https://multitelgroup.com/en/Piattaforme/mz300/">Multitel MZ 300</a> при такой нагрузке вылет до 11,8 м.
С этой стоянки не хватает 3,2 м. Для <a href="https://multitelgroup.com/en/Piattaforme/mj-320/">MJ 320</a> производитель указывает до 23 м при 280 кг.
Доступ на нужной высоте ещё надо сверить по рабочей диаграмме.</p>
<p>Попросите сопоставить две схемы. В первой вышка 30 м переставляется ближе к воротам.
Во второй проверяем <a href="/avtovyshki/32-metrov/#opory-vo-dvore">проезд и место для опор вышки 32 м</a> на исходной стоянке.
Модели приведены для сравнения. Машину на дату согласует диспетчер.</p>"""
        else:
            anchor = 'opory-vo-dvore'
            content = """<h3 id="smeta-30-32">Как сравнить стоимость на складской площадке?</h3>
<p>Если у вторых ворот нельзя перекрывать проезд, укажите время, когда освободится площадка.
Для <a href="/avtovyshki/30-metrov/#zona-30">вышки 30 м</a> попросите проверить вторую стоянку и время на переезд.
Для 32 м уточните, можно ли работать из одной точки. Сравните смену, подачу, ожидание и доплату за выход за пределы смены.</p>"""
    a, b = key.split('-')
    label = f'{a} и {b} м'
    request = (f'Сравнить {label}, нужна одна вышка на выбор. '
               'Прошу дать две сметы по одному адресу с указанием модели, часов работы, подачи, '
               'перестановок, простоя, доплаты за дополнительный час и НДС.')
    opt = f'<option data-pair="{key}" value="{request}">Сравнить {label}</option>'
    start = doc.index('id="f-platform-class"')
    end = doc.index('</select>', start)
    assert f'data-pair="{key}"' not in doc[start:end]
    doc = doc[:end] + opt + doc[end:]
    mark = f'<h2 id="{anchor}"'
    assert doc.count(mark) == 1
    action = f'<p><a href="#order" data-pair-request="{key}">Запросить две сметы с подачей — {label}</a>. Нужна одна машина на выбор.</p>'
    doc = doc.replace(mark, content + '\n' + action + '\n' + mark)
    return re.sub(r'/assets/platform-quote\.js\?v=\d+', '/assets/platform-quote.js?v=21', doc)
