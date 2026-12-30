"""Переходы к запросу коммерческого предложения и расчёту по сменам."""

ROUTES = {
    "avtovyshki/index.html": (
        'учтён ли НДС и какая сумма пойдёт в счёт.</p>',
        '<p>При заказе автовышки заранее <a href="/dlya-organizaciy/#nds">уточните, можно ли '
        'выставить счёт с НДС</a>.</p>',
    ),
    "avtokrany/index.html": (
        'Требования площадки к допуску крана добавьте в описание задачи.</p>',
        '<p><a href="/dlya-organizaciy/">Запросить коммерческое предложение на аренду автокрана</a> '
        'с отдельным расчётом подачи.</p>',
    ),
    "blanki-zayavok/index.html": (
        'Если нужны обе машины, заполните два бланка и укажите порядок работ.</p>',
        '<p>По данным из обоих бланков можно <a href="/dlya-organizaciy/">запросить одно '
        'коммерческое предложение на кран и вышку</a>.</p>',
    ),
    "kontakty/index.html": (
        'Канал передачи и требования к ЭДО согласуйте при заявке.</p>',
        '<p><a href="/dlya-organizaciy/">Запросить коммерческое предложение для организации</a>.</p>',
    ),
    "blog/dogovor-arendy-spectehniki-s-ekipazhem/index.html": (
        'Прозрачный учёт часов снимает большинство будущих споров о сумме в акте.</p>',
        '<p>До подписания договора <a href="/dlya-organizaciy/#nds">уточните в коммерческом '
        'предложении, как учтён НДС</a> и какая сумма подлежит оплате.</p>',
    ),
    "uslugi/montazh-metallokonstrukciy/index.html": (
        'Если нужен другой график, укажите сроки обеих машин в <a href="#order">заявке</a>.</p>',
        '<p>Если по схеме подъёма подходит кран 25 т, <a href="/dlya-organizaciy/#smeta">рассчитайте '
        'стоимость аренды крана и вышки 28 м на разные сроки</a>. Добавьте подачу и доплаты из полученной сметы.</p>',
    ),
}


def apply(path, doc):
    if path not in ROUTES:
        return doc
    marker, link = ROUTES[path]
    if link in doc:
        return doc
    if doc.count(marker) != 1:
        raise ValueError(f"Проверьте место ссылки на коммерческое предложение в {path}")
    if path.startswith('blog/') and 'href="/blog/arenda-na-mesyac/"' not in doc:
        link = link.replace('</p>', ' Для длительного заказа сравните смены '
                            'с <a href="/blog/arenda-na-mesyac/">помесячной арендой</a>.</p>')
    return doc.replace(marker, marker + link, 1)
