# -*- coding: utf-8 -*-
"""
Источники для статей блога, у которых в ТЕКСТЕ уже названа конкретная норма
(закон/ГОСТ/ФНП/постановление) с номером. Источник даёт факт и ссылку, не абзац
(правило №2/№8 скилла seo-2026-playbook). URL сверены WebSearch 28.09.2026 —
официальные КонсультантПлюс / docs.cntd.ru.

Формат совпадает с BLOG_EXTRA: {"checked": "YYYY-MM-DD", "sources": [(подпись, url), ...]}.
Подмешивается в BLOG_EXTRA поверх записей FAQ-бэкфилла (см. build_pages.py).
Только те статьи, где норма реально фигурирует в тексте; где проверяемой нормы
нет — источник НЕ добавляется.
"""

CHECKED = "2026-09-28"

# --- канонические ссылки (сверены поиском 28.09.2026) ---
U_GK_632   = "https://www.consultant.ru/document/cons_doc_LAW_9027/1ffe0cb622bfbe86c61d7d6df4c8c6011dfb45fe/"
U_GK_642   = "https://www.consultant.ru/document/cons_doc_LAW_9027/0980286733e45f8e2639d616606189838d3f3bcc/"
U_GK_PARA3 = "https://base.garant.ru/10164072/08b7d927fd863bb6a25ed3796d6629ee/"
U_PP_878   = "https://www.consultant.ru/document/cons_doc_LAW_29306/"
U_MAGISTR  = "https://www.consultant.ru/document/cons_doc_LAW_15847/cebcdba7ffea45125814d4120dcf2902c59567b6/"
U_PP_1507  = "https://www.consultant.ru/law/hotdocs/91005.html"
U_PP_160   = "https://www.consultant.ru/document/cons_doc_LAW_85368/"
U_FNP_461  = "https://www.consultant.ru/document/cons_doc_LAW_373321/"
U_MT_782N  = "https://www.consultant.ru/document/cons_doc_LAW_371453/"
U_PP_491   = "https://www.consultant.ru/document/cons_doc_LAW_62293/"
U_GOST_9818  = "https://docs.cntd.ru/document/1200122888"
U_GOST_52044 = "https://docs.cntd.ru/document/1200031478"
U_GOST_56195 = "https://docs.cntd.ru/document/1200114298"
U_SNIP_1203  = "https://docs.cntd.ru/document/901794520"
U_GOST_34017 = "https://docs.cntd.ru/document/1200144610"
U_GOST_7473  = "https://docs.cntd.ru/document/1200085075"

BLOG_SOURCES_BACKFILL = {
    "kran-dlya-montazha-angara": {
        "checked": "2026-12-12",
        "sources": [
            ("СП 70.13330.2012, раздел 4.1 — монтаж стальных конструкций",
             "https://www.kontur-extern.ru/info/normativ/document/9/500238-svod-pravil-aktualizirovannaya-redaktsiya-snip-3-03-01-87-nesushchie-i-ograzhdayushchie"),
            ("ФНП Ростехнадзора № 461, раздел об установке подъёмных сооружений",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
        ],
    },
    "montazh-metallokonstrukciy-avtokranom": {
        "checked": "2026-12-12",
        "sources": [
            ("СП 70.13330.2012, раздел 4.1 — монтаж стальных конструкций",
             "https://www.kontur-extern.ru/info/normativ/document/9/500238-svod-pravil-aktualizirovannaya-redaktsiya-snip-3-03-01-87-nesushchie-i-ograzhdayushchie"),
            ("ФНП Ростехнадзора № 461, раздел об установке подъёмных сооружений",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
        ],
    },
    "podgotovka-ploshchadki": {
        "checked": "2026-12-12",
        "sources": [
            ("Приказ Ростехнадзора № 461 в редакции от 16.04.2026, раздел об установке подъёмных сооружений",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
            ("ФНП по подъёмным сооружениям, пункты 108–110 — текст на портале Москвы",
             "https://www.mos.ru/upload/documents/files/8642/PrikazRostehnadzoraot26112020N461%28redot22012024.pdf#page=29"),
            ("Liebherr — нагрузки на опоры и оценка основания",
             "https://www.liebherr.com/en-nz/mobile-and-crawler-cranes/customer-magazine/background/underground-for-safe-crane-jobs-5869377"),
        ],
    },
    "arenda-avtokrana-50-tonn": {
        "checked": "2026-12-12",
        "sources": [
            ("Liebherr LTM 1050-3.1, заводские характеристики", "https://www.liebherr.com/en-gb/mobile-and-crawler-cranes/mobile-cranes/ltm-mobile-cranes/ltm-1050-3-1-4284057"),
            ("Grove GMK3050-1, заводские характеристики и документация", "https://www.manitowoc.com/grove/all-terrain-cranes/gmk3050-1"),
        ],
    },
    "bashennyy-kran-arenda-montazh-demontazh": {
        "checked": "2026-12-12",
        "sources": [
            ("КранАвто, ориентировочная смета и почасовая ставка машиниста для Liebherr 40 K", "https://www.kranauto.ru/price/"),
        ],
    },
    "dogovor-arendy-spectehniki-s-ekipazhem": {
        "checked": CHECKED,
        "sources": [
            ("ГК РФ, ст. 632 «Договор аренды транспортного средства с экипажем» — КонсультантПлюс", U_GK_632),
            ("ГК РФ, § 3 гл. 34 «Аренда транспортных средств», ст. 632–649 (в т.ч. ст. 640 об ответственности владельца) — Гарант", U_GK_PARA3),
        ],
    },
    "arenda-krana-bez-ekipazha": {
        "checked": CHECKED,
        "sources": [
            ("ГК РФ, ст. 642 «Договор аренды транспортного средства без экипажа» — КонсультантПлюс", U_GK_642),
            ("ГК РФ, § 3 гл. 34 «Аренда транспортных средств», ст. 632–649 — Гарант", U_GK_PARA3),
        ],
    },
    "ppr-na-kran-kto-sostavlyaet": {
        "checked": "2026-12-12",
        "sources": [
            ("ФНП № 461 в редакции от 16.04.2026, пункты 98–99 о разработке и утверждении ППР и ТК",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
            ("ФНП № 461, пункты 155–163 о содержании и применении документов",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/b02d4af13572b56144dfdaeb1a0c6abd29bfbe5e/"),
            ("ФНП № 461, пункты 98–99 в редакции от 22.01.2024, копия на официальном портале Москвы",
             "https://www.mos.ru/upload/documents/files/8642/PrikazRostehnadzoraot26112020N461%28redot22012024.pdf#page=26"),
            ("Приказ Ростехнадзора № 129 от 16.04.2026, пункт 2 приложения о продлении срока действия ФНП № 461",
             "https://www.consultant.ru/document/cons_doc_LAW_535179/a9bf87157f829b487343d4c03a28a560a5c00840/"),
        ],
    },
    "kran-u-gazoprovoda-ohrannaya-zona": {
        "checked": CHECKED,
        "sources": [
            ("Правила охраны газораспределительных сетей, п. 7 (охранная зона 2 м) — ПП РФ от 20.11.2000 № 878, КонсультантПлюс", U_PP_878),
            ("Правила охраны магистральных трубопроводов (охранная зона 25/100 м) — пост. Госгортехнадзора от 24.04.1992 № 9, КонсультантПлюс", U_MAGISTR),
        ],
    },
    "yamobur-u-gazoprovoda-ohrannaya-zona": {
        "checked": CHECKED,
        "sources": [
            ("Правила охраны газораспределительных сетей, п. 7 и пп. «з» п. 14 (глубина > 0,3 м) — ПП РФ от 20.11.2000 № 878, КонсультантПлюс", U_PP_878),
        ],
    },
    "kran-u-zheleznoy-dorogi-ohrannaya-zona": {
        "checked": CHECKED,
        "sources": [
            ("Положение об охранных зонах железных дорог — ПП РФ от 30.09.2025 № 1507 (в силе с 01.03.2026) — КонсультантПлюс", U_PP_1507),
        ],
    },
    "avtokran-srochno-segodnya-moskva": {
        "checked": "2026-12-12",
        "sources": [
            ("Единый транспортный портал Москвы — грузовой каркас",
             "https://transport.mos.ru/gruzoviki/cargoframe"),
            ("Единый транспортный портал Москвы — сведения о пропусках",
             "https://transport.mos.ru/gruzoviki/ovnesenii"),
            ("Единый транспортный портал Москвы — комиссия по перекрытиям дорог",
             "https://transport.mos.ru/mostrans/komissia_perekrytia"),
        ],
    },
    "kran-u-lep-ohrannaya-zona": {
        "checked": "2026-12-12",
        "sources": [
            ("Постановление Правительства РФ от 24.02.2009 № 160, редакция от 30.12.2025 — приложение о границах охранных зон",
             "https://www.consultant.ru/document/cons_doc_LAW_85368/227c03ace5a5adbb6139c580198e579b18821559/"),
            ("Приказ Ростехнадзора от 26.11.2020 № 461, редакция от 16.04.2026 — пункты 112 и 113",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
            ("ФНП № 461 — приложение № 1, таблица 3 о расстоянии от стрелы до провода",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/adab66078d364ab66287a34190dcd4fce8ed4913/"),
            ("ФНП № 461 — приложение № 2, таблица 2 о границах опасных зон",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/58bd5ba8b7705336038b7bcc4424fdac36f15ec3/"),
        ],
    },
    "rabochiy-lyulki-avtovyshki-udostoverenie": {
        "checked": CHECKED,
        "sources": [
            ("ФНП по подъёмным сооружениям, п. 151 (назначение персонала) — приказ Ростехнадзора от 26.11.2020 № 461, КонсультантПлюс", U_FNP_461),
            ("Правила по охране труда при работе на высоте — приказ Минтруда России от 16.11.2020 № 782н, КонсультантПлюс", U_MT_782N),
        ],
    },
    "razreshenie-na-manipulyator-moskva": {
        "checked": CHECKED,
        "sources": [
            ("ФНП по подъёмным сооружениям — приказ Ростехнадзора от 26.11.2020 № 461 (с изм. приказом от 22.01.2024 № 16) — КонсультантПлюс", U_FNP_461),
        ],
    },
    "razreshenie-na-rabotu-krana-moskva": {
        "checked": "2026-12-12",
        "sources": [
            ("ФНП № 461 в редакции от 16.04.2026, пункты 98–99 и 111–113",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
            ("ФНП № 461, пункты 155–158 о ППР и технологических картах",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/b02d4af13572b56144dfdaeb1a0c6abd29bfbe5e/"),
            ("Приказ Минтруда № 883н, пункты 22–25 о работах повышенной опасности",
             "https://www.consultant.ru/document/cons_doc_LAW_372506/40d099dcf6b5dc6b1187c21c99139e2bab7a99d7/"),
            ("Московский транспорт, грузовые пропуска для проезда",
             "https://transport.mos.ru/gruzoviki/ovnesenii"),
            ("Московский транспорт, спецразрешение на движение тяжеловесных и крупногабаритных транспортных средств",
             "https://transport.mos.ru/gruzoviki/specrazreshenie"),
            ("Московский транспорт, комиссия по временным ограничениям движения",
             "https://transport.mos.ru/mostrans/komissia_perekrytia"),
        ],
    },
    "montazh-lestnichnyh-marshey-kranom": {
        "checked": "2026-12-13",
        "sources": [
            ("ГОСТ 9818-2015, таблицы 1 и 4, пункт 8.3 — Меганорм",
             "https://meganorm.ru/mega_doc/norm/gost_gosudarstvennyj-standart/2/gost_9818-2015_mezhgosudarstvennyy_standart_marshi_i.html"),
        ],
    },
    "kran-dlya-ustanovki-bilborda": {
        "checked": CHECKED,
        "sources": [
            ("ГОСТ Р 52044-2003 «Наружная реклама на автомобильных дорогах и территориях городских и сельских поселений» — docs.cntd.ru", U_GOST_52044),
        ],
    },
    "uborka-snega-pogruzchikom-dvor": {
        "checked": CHECKED,
        "sources": [
            ("Правила содержания общего имущества в многоквартирном доме — ПП РФ от 13.08.2006 № 491, КонсультантПлюс", U_PP_491),
            ("ГОСТ Р 56195-2014 «Услуги содержания придомовой территории, сбора и вывоза бытовых отходов» — docs.cntd.ru", U_GOST_56195),
        ],
    },
    "kran-dlya-montazha-opor-osveshheniya": {
        "checked": CHECKED,
        "sources": [
            ("СНиП 12-03-2001 «Безопасность труда в строительстве. Часть 1» — расчёт и ограждение опасной зоны при подъёме, docs.cntd.ru", U_SNIP_1203),
        ],
    },
    "razgruzka-plit-perekrytiya-kranom": {
        "checked": "2026-12-12",
        "sources": [
            ("ЖБИ-1, каталог многопустотных плит и массы по маркам",
             "https://jbi-1.ru/produkciya/plity-perekrytij/"),
            ("Росстандарт, ГОСТ 9561-2025 на многопустотные плиты",
             "https://protect.gost.ru/gost/details/2cad8d31-5b41-45ad-9eb6-0e0125c69b15"),
            ("ФНП о безопасности ОПО с подъёмными сооружениями, приказ Ростехнадзора № 461", U_FNP_461),
        ],
    },
    "prostoy-tehniki-na-obekte-kto-platit": {
        "checked": "2026-12-12",
        "sources": [
            ("Пример договора на спецтехнику в материалах Департамента Москвы, п. 3.2",
             "https://www.mos.ru/upload/documents/files/7496/ProtokolDPR-P-2910-1_26.pdf#page=63"),
            ("Архивный образец договора московского исполнителя по автокрану, п. 4.4",
             "https://avtokranii.ru/dogovor"),
        ],
    },
}
