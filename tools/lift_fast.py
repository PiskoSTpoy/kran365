"""Цена и срок аренды на первом экране каталога и карточек автовышек."""
import re


def enhance(doc, height):
    start = doc.index('<section class="page-hero">')
    end = doc.index('</section>', start) + len('</section>')
    hero = doc[start:end]
    lead = hero.index('<p class="lead">')
    actions = hero.index('<div class="actions">')
    intro = hero[lead:actions]
    badge = re.search(r'<div class="price-badge">.*?</div>', intro, re.S)
    if badge:
        intro = intro.replace(badge[0], '')
    price = badge[0] if badge else '<p class="lift-inquiry">Смена 50 м по запросу</p>'
    table = f'#stoimost-arendy-avtovyshki-{height}-m' if height else '#raschet-smen'
    link = 'Цены за смену' if height else 'Все цены'
    action = hero[actions:hero.rindex('</div>')]
    action = re.sub(r'(<a class="btn btn--primary btn--lg" href="#order">)[^<]+', r'\1Запросить расчёт ', action)
    title = hero[:lead].replace('class="page-hero"', 'class="page-hero lift-head"')
    title = title.replace('<div class="wrap">', '<div class="wrap"><div class="lift-title">')
    if not height:
        intro = re.sub(r'<p class="lead">.*?</p>', '<p class="lead">Семь классов от 18 до 50 м. Для подбора укажите высоту работы, расстояние от машины до фасада и вес людей с инструментом.</p>', intro)
    replacement = f'''{title}</div>
<div class="lift-panel">
<div class="lift-panel-top"><strong>С оператором и топливом</strong>
<a href="{table}">{link}</a></div>
{price}
<div id="lift-fast" hidden>
<div class="lift-choices">
<label>Высота<select id="lift-fast-class" autocomplete="off"></select></label>
<label>Срок<select id="lift-fast-period" autocomplete="off"></select></label>
</div>
<output id="lift-fast-output" for="lift-fast-class lift-fast-period" aria-live="polite"></output>
</div>
<p class="lift-includes">Подача и доплаты отдельно</p>
{action}</div>
<div class="lift-description">{intro.strip()}</div>
</div></section>'''
    doc = doc[:start] + replacement + doc[end:]
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/lift-fast.css?v=1">\n</head>')
    return doc.replace('</body>', '<script src="/assets/lift-fast.js?v=2"></script>\n</body>')
