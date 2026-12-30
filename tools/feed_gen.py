# -*- coding: utf-8 -*-
"""
RSS-лента блога для Дзена (дзен.ru/help/ru/website/rss-modify.html).

ИСТОЧНИК ДАННЫХ — тот же, что у build_pages.py: BLOG_BASE + BLOG_RF.
Ничего не дублируется и не переписывается — правишь статью в data_blog_base.py
или data_rf.py, прогоняешь build_pages.py (сайт) и этот скрипт (лента),
оба берут один и тот же текст.

ДАТА И ОПИСАНИЕ — из разметки Article на сгенерированной странице.
Перенос статьи в другой файл данных не меняет её дату публикации.
Для новой статьи без HTML дата берётся из git-истории исходника,
а описание — из текстовых данных.

КАРТИНКИ. Требование Дзена — минимум 700 px по ширине. У части фото сайта
(crane-25/100/500, manip-7, excloader, lift-28, tral, samosval, obj-5/6) —
650 px, ниже порога. Для них скрипт делает увеличенную копию в
assets/img/dzen/ (тот же приём, что уже проверен на конвейере AG_LOFT_full:
tools/build.py::_dzen_cover). Фото не заменяются на общие — у каждой статьи
своя, тематически точная картинка из уже отснятых на сайте, просто с копией
нужного размера для Дзена.

ТАБЛИЦЫ. Дзен внутри content:encoded поддерживает только p/a/b/i/u/s/
h1-h4/blockquote/ul/li/ol/figure/img/video — тегов table в списке нет.
7 статей из 22 используют _table() (data_blog_base.py). Не убирать данные и
не выдумывать текст взамен: конвертируем таблицу построчно в маркированный
список («Вылет 5 м — Кран 25 т: 16 т, Кран 50 т: 35 т, ...»), это тот же
набор цифр в поддерживаемой Дзеном разметке.
"""
import html
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from site_hire import one_pick
from build_pages import autocrane_price_block, sign_link, VYSHKI, PRICE_UPDATED_HUMAN
import tree_platform
import platform_prices
import lift_terms
import steel_example
import slab_order
import cable_hire
from build_pages import AVTOKRAN
from data_blog_base import BLOG_BASE
from data_rf import BLOG_RF
from data_blog_new import BLOG_NEW
from data_blog_seo_batch1 import BLOG_SEO_BATCH1
from data_blog_daily_20260902 import BLOG_DAILY_20260902
from data_blog_daily_20260903 import BLOG_DAILY_20260903
from data_blog_daily_20260904 import BLOG_DAILY_20260904
from data_blog_daily_20260905 import BLOG_DAILY_20260905
from data_blog_daily_20260906 import BLOG_DAILY_20260906
from data_blog_daily_20260907 import BLOG_DAILY_20260907
from data_blog_daily_20260908 import BLOG_DAILY_20260908
from data_blog_daily_20260909 import BLOG_DAILY_20260909
from data_blog_daily_20260909b import BLOG_DAILY_20260909B
from data_blog_daily_20260910 import BLOG_DAILY_20260910
from data_blog_daily_20260911 import BLOG_DAILY_20260911
from data_blog_daily_20260914 import BLOG_DAILY_20260914
from data_blog_daily_20260915 import BLOG_DAILY_20260915
from data_blog_daily_20260916 import BLOG_DAILY_20260916
from data_blog_daily_20260917 import BLOG_DAILY_20260917
from data_blog_daily_20260918 import BLOG_DAILY_20260918
from data_blog_daily_20260919 import BLOG_DAILY_20260919
from data_blog_daily_20260920 import BLOG_DAILY_20260920
from data_blog_daily_20260924 import BLOG_DAILY_20260924
from data_blog_daily_20260924b import BLOG_DAILY_20260924B
from data_blog_daily_20260925 import BLOG_DAILY_20260925
from data_blog_daily_20260926 import BLOG_DAILY_20260926
from data_blog_daily_20260927 import BLOG_DAILY_20260927
from data_blog_daily_20260928 import BLOG_DAILY_20260928
from data_blog_daily_20260929 import BLOG_DAILY_20260929
from data_blog_daily_20260930 import BLOG_DAILY_20260930
from data_blog_daily_20261001 import BLOG_DAILY_20261001
from data_blog_daily_20261002 import BLOG_DAILY_20261002
from data_blog_daily_20261003 import BLOG_DAILY_20261003
from data_blog_daily_20261004 import BLOG_DAILY_20261004
from data_blog_daily_20261005 import BLOG_DAILY_20261005
from data_blog_daily_20261006 import BLOG_DAILY_20261006
from data_blog_daily_20261007 import BLOG_DAILY_20261007
from data_blog_daily_20261008 import BLOG_DAILY_20261008
from data_blog_daily_20261009 import BLOG_DAILY_20261009
from data_blog_daily_20261010 import BLOG_DAILY_20261010
from data_blog_daily_20261011 import BLOG_DAILY_20261011
from data_blog_daily_20261012 import BLOG_DAILY_20261012
from data_blog_daily_20261013 import BLOG_DAILY_20261013
from data_blog_daily_20261014 import BLOG_DAILY_20261014
from data_blog_daily_20261015 import BLOG_DAILY_20261015
from data_blog_daily_20261016 import BLOG_DAILY_20261016
from data_blog_daily_20261018 import BLOG_DAILY_20261018
from data_blog_daily_20261019 import BLOG_DAILY_20261019
from data_blog_daily_20261022 import BLOG_DAILY_20261022
from data_blog_daily_20261023 import BLOG_DAILY_20261023
from data_blog_daily_20261025 import BLOG_DAILY_20261025
from data_blog_daily_20261026 import BLOG_DAILY_20261026
from data_blog_daily_20261027 import BLOG_DAILY_20261027
from data_blog_daily_20261028 import BLOG_DAILY_20261028
from data_blog_daily_20261030 import BLOG_DAILY_20261030
from data_blog_daily_20261112 import BLOG_DAILY_20261112
from data_blog_daily_20261230 import BLOG_DAILY_20261230
from data_blog_daily_20261125 import BLOG_DAILY_20261125
from data_blog_daily_20261124 import BLOG_DAILY_20261124
from data_blog_daily_20261123 import BLOG_DAILY_20261123
from data_blog_daily_20261115 import BLOG_DAILY_20261115
from data_blog_daily_20261029 import BLOG_DAILY_20261029

SITE = "https://kran365.ru"
IMG_DIR = os.path.join(ROOT, "assets", "img")
DZEN_IMG_DIR = os.path.join(IMG_DIR, "dzen")
MIN_WIDTH = 700

BLOG = list(BLOG_BASE) + BLOG_RF + BLOG_NEW + BLOG_SEO_BATCH1 + BLOG_DAILY_20260902 + BLOG_DAILY_20260903 + BLOG_DAILY_20260904 + BLOG_DAILY_20260905 + BLOG_DAILY_20260906 + BLOG_DAILY_20260907 + BLOG_DAILY_20260908 + BLOG_DAILY_20260909 + BLOG_DAILY_20260909B + BLOG_DAILY_20260910 + BLOG_DAILY_20260911 + BLOG_DAILY_20260914 + BLOG_DAILY_20260915 + BLOG_DAILY_20260916 + BLOG_DAILY_20260917 + BLOG_DAILY_20260918 + BLOG_DAILY_20260919 + BLOG_DAILY_20260920 + BLOG_DAILY_20260924 + BLOG_DAILY_20260924B + BLOG_DAILY_20260925 + BLOG_DAILY_20260926 + BLOG_DAILY_20260927 + BLOG_DAILY_20260928 + BLOG_DAILY_20260929 + BLOG_DAILY_20260930 + BLOG_DAILY_20261001 + BLOG_DAILY_20261002 + BLOG_DAILY_20261003 + BLOG_DAILY_20261004 + BLOG_DAILY_20261005 + BLOG_DAILY_20261006 + BLOG_DAILY_20261007 + BLOG_DAILY_20261008 + BLOG_DAILY_20261009 + BLOG_DAILY_20261010 + BLOG_DAILY_20261011 + BLOG_DAILY_20261012 + BLOG_DAILY_20261013 + BLOG_DAILY_20261014 + BLOG_DAILY_20261015 + BLOG_DAILY_20261016 + BLOG_DAILY_20261018 + BLOG_DAILY_20261019 + BLOG_DAILY_20261022 + BLOG_DAILY_20261023 + BLOG_DAILY_20261025 + BLOG_DAILY_20261026 + BLOG_DAILY_20261027 + BLOG_DAILY_20261028 + BLOG_DAILY_20261029 + BLOG_DAILY_20261030 + BLOG_DAILY_20261112 + BLOG_DAILY_20261115 + BLOG_DAILY_20261123 + BLOG_DAILY_20261124 + BLOG_DAILY_20261125 + BLOG_DAILY_20261230

_DATE_FILES = ["tools/data_blog_base.py", "tools/data_rf.py", "tools/data_blog_new.py", "tools/data_blog_seo_batch1.py", "tools/data_blog_daily_20260902.py", "tools/data_blog_daily_20260903.py", "tools/data_blog_daily_20260904.py", "tools/data_blog_daily_20260905.py", "tools/data_blog_daily_20260906.py", "tools/data_blog_daily_20260907.py", "tools/data_blog_daily_20260908.py", "tools/data_blog_daily_20260909.py", "tools/data_blog_daily_20260909b.py", "tools/data_blog_daily_20260910.py", "tools/data_blog_daily_20260911.py", "tools/data_blog_daily_20260914.py", "tools/data_blog_daily_20260915.py", "tools/data_blog_daily_20260916.py", "tools/data_blog_daily_20260917.py", "tools/data_blog_daily_20260918.py", "tools/data_blog_daily_20260919.py", "tools/data_blog_daily_20260920.py", "tools/data_blog_daily_20260924.py", "tools/data_blog_daily_20260924b.py", "tools/data_blog_daily_20260925.py", "tools/data_blog_daily_20260926.py", "tools/data_blog_daily_20260927.py", "tools/data_blog_daily_20260928.py", "tools/data_blog_daily_20260929.py", "tools/data_blog_daily_20260930.py", "tools/data_blog_daily_20261001.py", "tools/data_blog_daily_20261002.py", "tools/data_blog_daily_20261003.py", "tools/data_blog_daily_20261004.py", "tools/data_blog_daily_20261005.py", "tools/data_blog_daily_20261006.py", "tools/data_blog_daily_20261007.py", "tools/data_blog_daily_20261008.py", "tools/data_blog_daily_20261009.py", "tools/data_blog_daily_20261010.py", "tools/data_blog_daily_20261011.py", "tools/data_blog_daily_20261012.py", "tools/data_blog_daily_20261013.py", "tools/data_blog_daily_20261014.py", "tools/data_blog_daily_20261015.py", "tools/data_blog_daily_20261016.py", "tools/data_blog_daily_20261018.py", "tools/data_blog_daily_20261019.py", "tools/data_blog_daily_20261022.py", "tools/data_blog_daily_20261023.py", "tools/data_blog_daily_20261025.py", "tools/data_blog_daily_20261026.py", "tools/data_blog_daily_20261027.py", "tools/data_blog_daily_20261028.py", "tools/data_blog_daily_20261029.py", "tools/data_blog_daily_20261030.py", "tools/data_blog_daily_20261112.py", "tools/data_blog_daily_20261115.py", "tools/data_blog_daily_20261123.py", "tools/data_blog_daily_20261124.py", "tools/data_blog_daily_20261125.py", "tools/data_blog_daily_20261230.py"]


def _first_commit_date(slug):
    """Дата коммита, которым слаг-статья впервые попала в один из data_*.py.
    Разные файлы оформляют строки в разной кавычке ('..' vs "..") — пробуем
    обе. Если git недоступен (например, скрипт запущен вне репозитория) —
    явная ошибка, а не тихая заглушка: дата не должна тихо стать сегодняшней."""
    for q in ("'", '"'):
        try:
            out = subprocess.run(
                ["git", "log", "--format=%aI", "--reverse", "-S%s%s%s" % (q, slug, q), "--"] + _DATE_FILES,
                cwd=ROOT, capture_output=True, text=True, check=True,
            ).stdout.strip()
        except subprocess.CalledProcessError:
            continue
        if out:
            return out.splitlines()[0][:10]
    raise RuntimeError(
        "feed_gen: не нашёл дату первого коммита для '%s' ни в одной кавычке — "
        "проверь, что статья реально сохранена в data_blog_base.py/data_rf.py "
        "и закоммичена." % slug
    )


def _article_metadata(slug):
    path = Path(ROOT, "blog", slug, "index.html")
    if not path.is_file():
        return {}
    page = path.read_text(encoding="utf-8")
    for block in re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', page, re.S):
        metadata = json.loads(block)
        if isinstance(metadata, dict) and metadata.get("@type") == "Article":
            return metadata
    return {}


ARTICLE_METADATA = {slug: _article_metadata(slug) for slug, *_ in BLOG}
PUB_DATE = {
    slug: (metadata.get("datePublished") or "")[:10] or _first_commit_date(slug)
    for slug, metadata in ARTICLE_METADATA.items()
}

# Тематическая картинка на статью — все файлы реально существуют в assets/img,
# ничего не сгенерировано и не взято со стороны.
IMG_MAP = {
    'razgruzka-dvuh-fur-za-smenu-avtokrana': 'avtokran-kamaz-galichanin.jpg',
    'avtovyshka-dlya-remonta-dymohoda': 'avtovyshka-s-pustoy-lyulkoy-moskva.jpg',
    'vylet-avtovyshki-18-metrov-nagruzka-v-lyulke': 'avtovyshka-s-pustoy-lyulkoy-moskva.jpg',
    'kran-vyshka-dlya-zameny-vyveski': 'avtovyshka-s-pustoy-lyulkoy-moskva.jpg',
    'avtovyshka-na-dva-chasa-dlya-vyveski': 'avtovyshka-s-pustoy-lyulkoy-moskva.jpg',
    'razgruzka-kabelnogo-barabana-avtokranom': "crane-tank-lift.jpg",
    'montazh-kryshnogo-ventilyatora-avtokranom': "avtokran-podacha-konstrukciy-na-krovlyu.jpg",
    'razgruzka-promyshlennogo-kotla-avtokranom': "crane-tank-lift.jpg",
    'razgruzka-yacheek-ru-kranom': "crane-tank-lift.jpg",
    'montazh-rasshiritelnogo-baka-kranom': "crane-tank-lift.jpg",

    'razgruzka-chillera-avtokranom': "avtokran-podacha-konstrukciy-na-krovlyu.jpg",
    'razgruzka-peredvizhnogo-kompressora-kranom': "crane-tank-lift.jpg",
    'podem-ventilyacionnoy-ustanovki-avtokranom': "avtokran-podacha-konstrukciy-na-krovlyu.jpg",
    'razgruzka-tokarnogo-stanka-avtokranom': "crane-tank-lift.jpg",
    'razgruzka-suhogo-transformatora-avtokranom': "crane-tank-lift.jpg",

    "razgruzka-teploobmennika-avtokranom": "crane-tank-lift.jpg",
    "avtokran-dlya-montazha-silosa": "crane-tank-lift.jpg",
    "razgruzka-plastikovoy-emkosti-avtokranom": "crane-tank-lift.jpg",
    "podem-pogruzhnogo-nasosa-avtokranom": "crane-tank-lift.jpg",
    "razgruzka-elektrodvigatelya-avtokranom": "crane-tank-lift.jpg",

    "kak-vybrat-avtokran": "crane-100.jpg",
    "skolko-stoit-arenda-krana": "crane-construction-1.jpg",
    "skolko-vesit-shveller-12-metrov-kakoy-kran-nuzhen": "obj-6.jpg",
    "paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora": "crane-site-08.jpg",
    "stropy-kak-chasto-osmatrivat-fnp-461-srok-10-dney": "crane-tank-lift.jpg",
    "skolko-vesit-armatura-12-metrov-kakoy-kran-nuzhen": "obj-6.jpg",
    "avtokran-32-ili-50-tonn-chto-vybrat": "crane-allterrain-50t.jpg",
    "tablichka-na-krane-fnp-461-chto-proverit-pri-priemke": "crane-site-23.jpg",
    "skolko-vesit-poddon-kirpicha-kakoy-manipulyator-nuzhen": "manip-flatbed.jpg",
    "frontalnyy-pogruzchik-3-ili-5-tonn-xcmg-lw300-lw500": "excloader.jpg",
    "kran-u-kotlovana-rasstoyanie-ot-otkosa-snip-12-03-2001": "crane-site-08.jpg",
    "skolko-vesit-ugolok-12-metrov-kakoy-kran-nuzhen": "obj-6.jpg",
    "avtokran-16-tonn-4x2-ili-6x6-chto-vybrat": "crane-site-08.jpg",
    "ogranichitel-gruzopodemnosti-vzveshivanie-gruza-fnp-461-p-134": "crane-site-23.jpg",
    "skolko-vesit-profilnaya-truba-12-metrov-kakoy-kran-nuzhen": "manipulyator-kamaz-truby-moskva.jpg",
    "mini-pogruzchik-bobcat-s450-ili-s650-chto-vybrat": "loader-snow-removal.jpg",
    "voditel-v-kabine-pri-razgruzke-kranom-fnp-461-p-125": "manip-selfloader.jpg",
    "skolko-vesit-stalnoy-list-1500-6000-kakoy-kran-nuzhen": "manip-flatbed.jpg",
    "mini-ekskavator-kubota-u27-4-ili-u55-4-chto-vybrat": "kolesnyy-ekskavator-tveks-ek-14.jpg",
    "peremeshchenie-gruza-nad-perekrytiem-lyudi-vnizu-fnp-461-p-128": "avtokran-podacha-konstrukciy-na-krovlyu.jpg",
    "skolko-vesit-lestnichnyy-marsh-lm-kakoy-kran-nuzhen": "manip-7.jpg",
    "mini-pogruzchik-bobcat-s590-ili-t590-kolesnyy-ili-gusenichnyy": "loader-snow-removal.jpg",
    "pri-kakoy-temperature-nelzya-rabotat-kranom-fnp-461-p-132": "crane-winter-snow.jpg",
    "skolko-vesit-peremychka-pb-kakoy-manipulyator-nuzhen": "manip-flatbed.jpg",
    "manipulyator-fassi-f135a-ili-f245a-chto-vybrat": "manip-7.jpg",
    "kran-s-greyferom-ili-magnitom-fnp-461-p-130": "crane-site-23.jpg",
    "kak-rasschitat-strop-ugol-vetvey-koefficient-zapasa-fnp-461-p-217": "crane-tank-lift.jpg",
    "manipulyator-fassi-f215a-ili-f245a-chto-vybrat": "manip-7.jpg",
    "remont-traversy-i-zahvata-fnp-461-pp-220-223": "crane-tank-lift.jpg",
    "mozhno-li-peremeshchat-kran-s-gruzom-na-kryuke-fnp-461-p-161": "crane-tank-lift.jpg",
    "manipulyator-fassi-f155a-ili-f195a-chto-vybrat": "manip-7.jpg",
    "montazh-vitrazhey-ferm-stenovyh-paneley-kranom-fnp-461-p-163": "crane-tank-lift.jpg",
    "kak-podat-gruz-v-proem-perekrytiya-kranom-fnp-461-p-162": "crane-tank-lift.jpg",
    "manipulyator-fassi-f110b-ili-f135a-chto-vybrat": "manip-7.jpg",
    "ustanovka-avtokrana-na-ploshchadke-grunt-uklon-opory-fnp-461-pp-108-110": "crane-tank-lift.jpg",
    "podem-gruza-dvumya-kranami-fnp-461-p-127": "crane-construction-1.jpg",
    "mini-pogruzchik-bobcat-t590-ili-t770-chto-vybrat": "loader-snow-removal.jpg",
    "zimnee-dizelnoe-toplivo-dlya-avtokrana-gost-305-i-32511": "crane-winter-snow.jpg",
    "kak-pravilno-podnyat-gruz-kranom-probnyy-podem-fnp-461-p-114": "crane-construction-1.jpg",
    "manipulyator-fassi-f195a-ili-f215a-chto-vybrat": "manip-7.jpg",
    "podacha-gruza-v-okno-na-balkon-kranom-fnp-461-p-115": "crane-tank-lift.jpg",
    "stropovka-paketa-trub-i-metalloprokata-kranom-fnp-461-p-126": "crane-construction-1.jpg",
    "manipulyator-fassi-f135a-ili-f155a-chto-vybrat": "manip-7.jpg",
    "pusk-avtokrana-na-novom-obekte-fnp-461-p-136": "crane-construction-1.jpg",
    "signalshchik-pri-rabote-krana-fnp-461-p-153": "crane-site-08.jpg",
    "manipulyator-fassi-f110b-ili-f155a-chto-vybrat": "manip-7.jpg",
    "podem-lyudey-v-lyulke-avtokrana-fnp-461-pp-235-241": "crane-tank-lift.jpg",
    "tehnicheskoe-osvidetelstvovanie-krana-periodichnost-fnp-461-pp-164-170": "crane-100.jpg",
    "manipulyator-fassi-f135a-ili-f195a-chto-vybrat": "manip-7.jpg",
    "ispytaniya-krana-manipulyatora-staticheskie-125-dinamicheskie-110-fnp-461": "manip-7.jpg",
    "rasstoyanie-ot-gruza-do-zdaniya-fnp-461-p-156": "crane-construction-1.jpg",
    "manipulyator-fassi-f155a-ili-f215a-chto-vybrat": "manip-7.jpg",
    "ppr-pod-podpis-do-nachala-rabot-krana-fnp-461-pp-157-158": "crane-site-08.jpg",
    "lyudi-mezhdu-gruzom-i-stenoy-kolonnoy-shtabelem-fnp-461-p-129": "crane-site-23.jpg",
    "estakada-dlya-stropalshchika-pri-razgruzke-mashin-kranom-fnp-461-p-124": "manip-selfloader.jpg",
    "manipulyator-fassi-f135a-ili-f215a-chto-vybrat": "manip-hiab.jpg",
    "rabota-krana-pod-kontaktnymi-provodami-tramvaya-i-trolleybusa-fnp-461-p-112": "crane-powerlines.jpg",
    "zhurnal-ucheta-sgp-i-tary-vvod-v-ekspluataciyu-fnp-461-p-137": "crane-site-08.jpg",
    "manipulyator-fassi-f155a-ili-f245a-chto-vybrat": "manip-hiab.jpg",
    "mostovye-krany-v-neskolko-yarusov-fnp-461-p-131": "gantry-crane.jpg",
    "mostovoy-kran-nariad-dopusk-na-malyarnye-raboty-fnp-461-pp-119-120": "gantry-crane.jpg",
    "manipulyator-fassi-f110b-ili-f195a-chto-vybrat": "manip-hiab.jpg",
    "dvustoronnyaya-svyaz-na-bashennom-krane-vyshe-36-m-fnp-461-p-123": "crane-site-23.jpg",
    "manipulyator-fassi-f195a-ili-f245a-chto-vybrat": "manip-hiab.jpg",
    "komissiya-po-pusku-inostrannogo-avtokrana-25-tonn-fnp-461-pp-138-141": "crane-allterrain-50t.jpg",
    "kran-ili-manipulyator": "manip-7.jpg",
    "podgotovka-ploshchadki": "obj-1.jpg",
    "vyvoz-grunta-kak-schitat": "samosval.jpg",
    "arenda-na-mesyac": "obj-2.jpg",
    "arenda-avtokrana-50-tonn": "crane-allterrain-50t.jpg",
    "razreshenie-na-rabotu-krana-moskva": "obj-3.jpg",
    "ppr-na-kran-kto-sostavlyaet": "obj-4.jpg",
    "gruzovaya-harakteristika-avtokrana": "crane-25.jpg",
    "arenda-krana-zimoy": "crane-winter-snow.jpg",
    "stropalshik-i-takelazh": "obj-5.jpg",
    "montazh-metallokonstrukciy-avtokranom": "avtokran-podacha-konstrukciy-na-krovlyu.jpg",
    "arenda-gusenichnogo-krana": "gusenichnyj.jpg",
    "bashennyy-kran-arenda-montazh-demontazh": "bashennyj.jpg",
    "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya": "lift-28.jpg",
    "yamobur-burilno-kranovaya-mashina-zadachi-raschet": "obj-6.jpg",
    "arenda-manipulyatora-gruzopodemnost-borta-i-strely": "manip-flatbed.jpg",
    "razgruzka-fury-manipulyatorom": "manip-selfloader.jpg",
    "perevozka-negabarita-tralom": "tral.jpg",
    "arenda-ekskavatora-pogruzchika": "excloader.jpg",
    "dogovor-arendy-spectehniki-s-ekipazhem": "crane-site-08.jpg",
    "kran-u-lep-ohrannaya-zona": "crane-powerlines.jpg",
    "zayavki-na-tehniku-teryayutsya-v-chatah": "construction-worker.jpg",
    "uchet-topliva-brigady-spectehniki": "excavator-fueltank.jpg",
    "kran-dlya-montazha-opor-osveshheniya": "tower-crane.jpg",
    "dostavka-bytovki-manipulyatorom-cena": "manip-hiab.jpg",
    "avtovyshka-spil-vysokih-derevev": "bucket-truck-trim.jpg",
    "podyom-vanny-kranom-na-etazh": "scaffold-korolyov.jpg",
    "kran-dlya-ustanovki-bilborda": "crane-giraffe-mobile.jpg",
    "evakuaciya-spectehniki-manipulyatorom": "manip-heavytransport.jpg",
    "uborka-snega-pogruzchikom-dvor": "loader-snow-removal.jpg",
    "avtokran-srochno-segodnya-moskva": "crane-truck-street.jpg",
    "razgruzka-plit-perekrytiya-kranom": "truck-mounted-crane.jpg",
    "montazh-lestnichnyh-marshey-kranom": "crane-site-23.jpg",
    "montazh-ktp-kranom": "truck-transformer.jpg",
    "kran-dlya-ustanovki-gazgoldera": "crane-tank-lift.jpg",
    "razreshenie-na-manipulyator-moskva": "crane-500.jpg",
    # Была реюз-заглушка crane-site-08.jpg (занята статьёй
    # dogovor-arendy-spectehniki-s-ekipazhem) — заменена на НОВОЕ фото:
    # грузовик Volvo FE с КМУ (кран-манипулятор) на Кремлёвской набережной
    # в Москве, что точнее темы «кран ИЛИ манипулятор без экипажа».
    # Wikimedia Commons, CC0 (Public Domain Dedication, атрибуция не
    # требуется), автор Retired electrician, «own work», реальный снимок
    # от 06.09.2025 с EXIF — не AI. 1400 px по широкой стороне, JPEG q85.
    "arenda-krana-bez-ekipazha": "manipulyator-volvo-fe-moskva.jpg",
    # Была реюз-заглушка crane-construction-1.jpg (уже занята статьёй
    # skolko-stoit-arenda-krana) — заменена на НОВОЕ, ранее не
    # использовавшееся на сайте фото: автокран КамАЗ-«Галичанин» стоит на
    # набережной в Москве, что прямо отвечает теме простоя техники.
    # Источник — Wikimedia Commons, лицензия CC0 (Public Domain Dedication,
    # атрибуция не требуется), автор Retired electrician, «own work»,
    # реальный снимок от 11.09.2025 с сохранённым EXIF — не AI-генерация.
    # Скачано и уменьшено до 1400 px по широкой стороне, JPEG q85.
    "prostoy-tehniki-na-obekte-kto-platit": "avtokran-kamaz-galichanin.jpg",
    # Была реюз-заглушка manip-7.jpg (занята статьёй kran-ili-manipulyator) —
    # заменена на НОВОЕ фото: КамАЗ с КМУ везёт на борту крупные трубные
    # обечайки, то есть ровно сценарий статьи — манипулятор привозит
    # кольцевые элементы своим ходом и сам их снимает. Wikimedia Commons,
    # лицензия CC0 (Public Domain Dedication, атрибуция не требуется),
    # автор Retired electrician, «own work», реальный уличный снимок
    # от 11.09.2025 с EXIF — не AI. 1400 px по широкой стороне, JPEG q85.
    "kran-ili-manipulyator-dlya-kolec-septika": "manipulyator-kamaz-truby-moskva.jpg",
    # Новое, ранее не использовавшееся фото: надземный газопровод,
    # пересекающий улицу на небольшой высоте (ул. Пушкина, Салават) — ровно
    # та картина, из-за которой кран упирается в чужую коммуникацию.
    # Wikimedia Commons, CC0 (атрибуция не требуется), «own work»,
    # реальный любительский снимок улицы — не AI-генерация. Уменьшено
    # до 1400 px по широкой стороне, JPEG q85.
    "kran-u-gazoprovoda-ohrannaya-zona": "nadzemnyy-gazoprovod-nad-ulicey.jpg",
    # hero-crane.jpg — единственное реально существующее в assets/img фото,
    # ещё не занятое ни одной статьёй (весь остальной набор уже разобран по
    # BLOG без дублей). Новое уникальное фото под тему не добавлено: в этой
    # облачной песочнице egress-прокси блокирует Wikimedia Commons и другие
    # источники изображений (проверено — connect_rejected), скачать нечем.
    "kran-dlya-zameny-lifta-kapremont": "hero-crane.jpg",
    # Уникальное фото, добавлено 11.09.2026 локальным прогоном (Wikimedia
    # Commons доступен с домашней машины, в отличие от облачной песочницы):
    # NMCB 11 Conducts Crane Operations, U.S. Navy, public domain —
    # автокран и контейнерные блок-модули на площадке.
    "kran-dlya-montazha-blochno-modulnoy-kotelnoy": "kran-montazh-blok-modulya.jpg",
    # Уникальное фото, добавлено 14.09.2026: Wikimedia Commons, файл
    # «Truck crane lifts materials onto the roof.jpg», лицензия CC0 (Public
    # Domain Dedication, атрибуция не требуется), автор Georg Pik, снимок
    # от 16.04.2025 с EXIF камеры samsung SM-A037F — реальное фото, не AI.
    # Автокран подаёт конструкции наверх при устройстве кровли — ровно
    # сценарий монтажа каркаса ангара. 1400 px по широкой стороне, JPEG q85.
    "kran-dlya-montazha-angara": "avtokran-podacha-konstrukciy-na-krovlyu.jpg",
    # Уникальное фото, заменило реюз crane-tank-lift.jpg 17.09.2026 локальным
    # прогоном (Wikimedia Commons доступен с домашней машины, в отличие от
    # облачной песочницы): «Installing fish screens at a pump plant on the
    # Yellowstone River in Montana», USDA NRCS Montana, public domain — кран
    # опускает 10-тонные конструкции на насосной станции. 1400px, q85.
    "kran-dlya-montazha-kns": "kran-montazh-nasosnoy-stancii.jpg",
    # Уникальное фото, заменило реюз kran-montazh-blok-modulya.jpg 17.09.2026
    # локальным прогоном: «Naval Station Newport's central steam plant gets
    # new boiler 141125-N-CQ687-002», U.S. Navy, public domain — автокран
    # подаёт котёл в тепловую станцию. 1400px, q85.
    "kran-dlya-montazha-itp": "kran-podem-kotla-teplovoy-punkt.jpg",
    # НЕ реюз — до этой статьи hero-crane-mobile.jpg не было ни в одном
    # значении IMG_MAP (проверено по всему словарю). Не съёмка конкретно
    # башни Рожновского (Wikimedia Commons в этой облачной песочнице
    # по-прежнему блокирует egress-прокси, EGRESS_BLOCKED — проверено
    # curl'ом и WebFetch 17.09), но ближайшее уникальное на сайте фото
    # автокрана с раскрытой стрелой — тематически про высоту подъёма,
    # а не про третье использование crane-tank-lift.jpg. Заменить на
    # уникальное фото самой башни, когда в песочнице будет доступ
    # к Wikimedia Commons.
    "kran-dlya-montazha-bashni-rozhnovskogo": "hero-crane-mobile.jpg",
    # Дубль расшит 19.09.2026 локальным прогоном: 18.09 в облачной песочнице
    # Wikimedia Commons был заблокирован egress-прокси, и статье досталось
    # уже занятое kran-montazh-blok-modulya.jpg. С домашней машины Commons
    # доступен, поэтому выдано уникальное фото: FEMA-42525 «New Generators
    # Arrive to Replace Flooded Power Plant in American Samoa», public domain,
    # фотограф Richard O'Reilly, снимок от 14.11.2009 — контейнерная
    # электростанция Aggreko висит на стропах крана, такелажники принимают
    # груз. 1400 px по широкой стороне, JPEG q85.
    "kran-dlya-montazha-dizel-generatora": "kontejnernaya-elektrostanciya-na-stropah.jpg",
    # Уникальное фото, добавлено 19.09.2026: Wikimedia Commons, файл
    # «Центральная (Орликовская) арка нового Каланчевского путепровода,
    # май 2023 01(DXO).jpg», лицензия CC0 (Public Domain Dedication,
    # атрибуция не требуется), автор Retired electrician, «own work»,
    # реальный снимок от 18.05.2023 с EXIF — не AI. Два автокрана со
    # стрелами работают у железнодорожного путепровода в Москве, на заднем
    # плане — жёсткие поперечины контактной сети: ровно сюжет статьи.
    # 1400 px по широкой стороне, JPEG q85.
    "kran-u-zheleznoy-dorogi-ohrannaya-zona": "avtokrany-u-zh-d-putey-kalanchevskiy-putieprovod.jpg",
    # ПОВТОР намеренный, не забытый дубль: в облачной песочнице Wikimedia
    # Commons заблокирован egress-прокси (curl — CONNECT tunnel failed,
    # 403), новых неиспользованных фото в assets/img не осталось (проверено
    # по всему словарю — свободен только служебный og-cover.jpg). Кадр
    # с самой БКМ/ямобуром на сайте отсутствует, поэтому взято уже занятое
    # nadzemnyy-gazoprovod-nad-ulicey.jpg (сейчас также на статье
    # kran-u-gazoprovoda-ohrannaya-zona) — тематически точнее, чем любой
    # кадр экскаватора/погрузчика. Заменить на уникальное фото ямобура,
    # когда в песочнице будет доступ к Wikimedia Commons.
    "yamobur-u-gazoprovoda-ohrannaya-zona": "nadzemnyy-gazoprovod-nad-ulicey.jpg",
    # Уникальное фото, добавлено 24.09.2026: Wikimedia Commons, файл
    # «Moscow, Volvo FL 240 cherry picker, Mar 2026 01.jpg», лицензия CC0
    # (атрибуция не требуется), автор Retired electrician, «own work»,
    # снимок от 18.03.2026 с EXIF. Автовышка с пустой люлькой на улице
    # Москвы — сюжет статьи про того, кто в этой люльке работает.
    # 1400 px по широкой стороне, JPEG q85.
    "rabochiy-lyulki-avtovyshki-udostoverenie": "avtovyshka-s-pustoy-lyulkoy-moskva.jpg",
    # Уникальные фото, добавлены 24.09.2026 (2-я и 3-я статьи дня):
    # Wikimedia Commons «Moscow, SANY SYG5261THB concrete pump, Feb 2026 02.jpg»,
    # CC0, автор Retired electrician, 18.02.2026 — автобетононасос со сложенной
    # стрелой на Большой Серпуховской. 1400 px, JPEG q85.
    "kak-vybrat-avtobetononasos-dlina-strely": "avtobetononasos-sany-na-ulice-moskvy.jpg",
    # Wikimedia Commons «TVEKS EK-14 old but working wheeled excavator,
    # Karelia, 2023.jpg», public domain, автор Андрей Крижановский —
    # колёсный экскаватор на отвале в котловане. 1400 px, JPEG q85.
    "kolesnyy-ili-gusenichnyy-ekskavator": "kolesnyy-ekskavator-tveks-ek-14.jpg",
    # 25.09.2026 — новых фото не скачивали, взяты уже лежащие в assets/img
    # снимки ближайшие по сюжету: подъём ёмкости на стропах, экскаватор-
    # погрузчик, автокран на городской улице.
    "kak-vybrat-strop-dlya-krana": "crane-tank-lift.jpg",
    "mini-ekskavator-ili-ekskavator-pogruzchik": "excloader.jpg",
    "rabota-krana-nochyu-moskva": "crane-truck-street.jpg",
    # 26.09.2026 — тоже уже лежащие снимки: автокран с поднятой стрелой,
    # погрузчик на стройке, автокран на городской улице.
    "pri-kakom-vetre-nelzya-rabotat-kranom": "crane-100.jpg",
    "teleskopicheskiy-ili-vilochnyy-pogruzchik": "construction-worker.jpg",
    "kran-na-gazone-moskva-shtraf": "truck-mounted-crane.jpg",
    # 27.09.2026 — уже лежащие снимки: кран на монтаже, автокран Галичанин,
    # автокран на городской улице.
    "skolko-vesit-blok-fbs-kakoy-kran-nuzhen": "crane-construction-1.jpg",
    "avtokran-25-ili-32-tonny": "avtokran-kamaz-galichanin.jpg",
    "propusk-avtokrana-v-moskvu-mkad-ttk": "crane-truck-street.jpg",
    # 28.09.2026 — уже лежащие снимки: кран на монтаже, погрузчик на стройке,
    # автокран Галичанин.
    "skolko-vesit-plita-pag-14-kakoy-kran-nuzhen": "crane-construction-1.jpg",
    "mini-pogruzchik-ili-frontalnyy-pogruzchik": "construction-worker.jpg",
    "dokumenty-na-avtokran-chto-proverit-pered-arendoy": "avtokran-kamaz-galichanin.jpg",
    # 29.09.2026 — уже лежащие снимки: кран на монтаже, автобетононасос на улице,
    # автокран на городской улице.
    "skolko-vesit-zhelezobetonnaya-svaya-kakoy-kran-nuzhen": "crane-construction-1.jpg",
    "betononasos-ili-kran-s-badey": "avtobetononasos-sany-na-ulice-moskvy.jpg",
    "kran-u-teplotrassy-ohrannaya-zona": "crane-truck-street.jpg",
    # 30.09.2026 — уже лежащие снимки: кран на монтаже, кран на стройке, автокран на улице.
    "skolko-vesit-dorozhnaya-plita-2p30-18-30-kakoy-kran-nuzhen": "crane-construction-1.jpg",
    "bashennyy-kran-ili-avtokran-na-stroyke": "crane-construction-1.jpg",
    "strahovanie-opo-arendodatelya-krana-chto-proverit": "avtokran-kamaz-galichanin.jpg",
    "skolko-vesit-morskoy-konteyner-20-40-futov-kakoy-kran-nuzhen": "crane-construction-1.jpg",
    "avtokran-16-ili-25-tonn": "avtokran-kamaz-galichanin.jpg",
    "yamobur-i-kran-u-metro-moskva-tehnicheskaya-zona": "crane-construction-1.jpg",
    "skolko-vesit-bortovoy-kamen-kakoy-kran-nuzhen": "crane-construction-1.jpg",
    "avtogreyder-ili-buldozer-dlya-ploshchadki": "kolesnyy-ekskavator-tveks-ek-14.jpg",
    "ekskavator-i-yamobur-u-vodoprovoda-i-kanalizacii": "nadzemnyy-gazoprovod-nad-ulicey.jpg",
    # 03.10.2026 — уже лежащие снимки: подъём ёмкости на стропах (кольцо
    # колодца — тоже цилиндрический груз), самосвал, автокран на улице.
    "skolko-vesit-kolco-kolodca-ks-kakoy-kran-nuzhen": "crane-tank-lift.jpg",
    "samosval-10-ili-20-kubov-dlya-vyvoza-grunta": "samosval.jpg",
    "opasnaya-zona-raboty-krana-raschet-ograzhdenie": "crane-truck-street.jpg",
    # 04.10.2026 — уже лежащие снимки: манипулятор с бортом, экскаватор, экскаватор
    "skolko-vesit-lentochnyy-fundament-fl-kakoy-kran-nuzhen": "manip-flatbed.jpg",
    "gruntovyy-katok-12-ili-18-tonn-chto-vybrat": "kolesnyy-ekskavator-tveks-ek-14.jpg",
    "order-oati-na-zemlyanye-raboty-moskva-ekskavator": "excavator-fueltank.jpg",
    "skolko-vesit-plita-perekrytiya-pk-kakoy-kran-nuzhen": "truck-mounted-crane.jpg",
    "jcb-3cx-ili-4cx-chto-vybrat": "excloader.jpg",
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": "crane-truck-street.jpg",
    "skolko-vesit-dvutavr-12-metrov-kakoy-kran-nuzhen": "gantry-crane.jpg",
    "ekskavator-20-ili-30-tonn-hyundai-r220-r300": "kolesnyy-ekskavator-tveks-ek-14.jpg",
    "kto-otvechaet-za-bezopasnost-raboty-krana-na-obekte": "avtokran-kamaz-galichanin.jpg",
    # 07.10.2026 — уже лежащие снимки: манипулятор с трубами, миксер/насос на улице, экскаватор
    "skolko-vesit-stalnaya-truba-12-metrov-kakoy-kran-nuzhen": "manipulyator-kamaz-truby-moskva.jpg",
    "avtobetonosmesitel-7-ili-9-kubov-chto-vybrat": "avtobetononasos-sany-na-ulice-moskvy.jpg",
    "podzemnyy-kabel-na-ploshchadke-ohrannaya-zona-ekskavator-kran": "excavator-fueltank.jpg",
}

DAYS_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def esc(s):
    return html.escape(str(s), quote=True)


def rfc822(iso_date):
    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    # 09:00 — рабочее время публикации, не полночь; секунд/часов реальных
    # не было (это не пост в соцсети с точным временем), поэтому фиксируем
    # один и тот же условный час для всех, а не выдумываем разные.
    return "%s, %02d %s %d 09:00:00 +0300" % (
        DAYS_EN[dt.weekday()], dt.day, MONTHS_EN[dt.month - 1], dt.year
    )


def dzen_cover(filename):
    """Абсолютный URL картинки ≥700px. Меньшие — увеличенная копия в img/dzen/."""
    src = os.path.join(IMG_DIR, filename)
    try:
        from PIL import Image
        im = Image.open(src)
        if im.width >= MIN_WIDTH:
            return SITE + "/assets/img/" + filename
        os.makedirs(DZEN_IMG_DIR, exist_ok=True)
        out = os.path.join(DZEN_IMG_DIR, filename)
        im = im.convert("RGB")
        new_h = int(im.height * MIN_WIDTH / im.width)
        im = im.resize((MIN_WIDTH, new_h))
        im.save(out, "JPEG", quality=88)
        return SITE + "/assets/img/dzen/" + filename
    except Exception as e:
        print("dzen_cover: не смог обработать", filename, "-", e, file=sys.stderr)
        return SITE + "/assets/img/" + filename


_TABLE_RE = re.compile(
    r'<div class="ptable-wrap"><table class="ptable"><thead><tr>(.*?)</tr></thead>'
    r'<tbody>(.*?)</tbody></table></div>',
    re.S,
)
_CELL_RE = re.compile(r"<t[hd]\b[^>]*>(.*?)</t[hd]>", re.S)
_ROW_RE = re.compile(r"<tr>(.*?)</tr>", re.S)


def table_to_dzen(block_html):
    """Заменить таблицы внутри блока, сохранив соседние абзацы и ссылки."""
    return _TABLE_RE.sub(_table_list, block_html)


def _table_list(m):
    headers = _CELL_RE.findall(m.group(1))
    items = []
    for row in _ROW_RE.findall(m.group(2)):
        cells = _CELL_RE.findall(row)
        if len(cells) != len(headers) or len(cells) < 2:
            raise ValueError("feed_gen: не удалось сопоставить ячейки с заголовками: " + row[:120])
        label = cells[0]
        pairs = ", ".join("%s: %s" % (headers[i], cells[i]) for i in range(1, len(cells)))
        items.append("<li><b>%s</b> — %s</li>" % (label, pairs))
    return "<ul>%s</ul>" % "".join(items)


def render_content(slug, blocks, article_url):
    import unload_lot
    if slug in unload_lot.DATA:
        blocks = [unload_lot.DATA[slug][:2], *blocks]
    cover = dzen_cover(IMG_MAP[slug])
    parts = ["<figure><img src=\"%s\"></figure>" % cover]
    if slug == cable_hire.SLUG:
        parts.append(cable_hire.prices(dict(AVTOKRAN), PRICE_UPDATED_HUMAN, article_url=article_url))
    if slug == "skolko-stoit-arenda-krana":
        blocks = [autocrane_price_block(), one_pick(), *blocks]
    for b in blocks:
        h_, txt = b[0], b[1]
        parts.append("<h2>%s</h2>" % esc(h_))
        if txt:
            parts.append("<p>%s</p>" % esc(txt))
        if len(b) > 2 and b[2]:
            markup = table_to_dzen(b[2])
            # Относительные ссылки и якоря относятся к оригиналу статьи.
            parts.append(re.sub(
                r"""(\s(?:href|src)\s*=\s*)(['"])(.+?)\2""",
                lambda match: (
                    match[1] + match[2] + urljoin(article_url, match[3]) + match[2]
                ),
                markup,
            ))
        if slug == slab_order.SLUG and len(b) > 3 and b[3] == slab_order.PRICE_ID:
            summary = table_to_dzen(slab_order.prices(dict(AVTOKRAN), PRICE_UPDATED_HUMAN, article_url=article_url))
            parts.append(summary.replace('href="/', f'href="{SITE}/'))
        if slug == tree_platform.SLUG and len(b) > 3 and b[3] == "sroki-i-stoimost":
            summary = table_to_dzen(tree_platform.prices(dict(VYSHKI), PRICE_UPDATED_HUMAN))
            parts.append(summary.replace('href="/', f'href="{SITE}/'))
    if slug == "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya":
        example = platform_prices.guide(dict(VYSHKI)) + sign_link()
        parts.append(example.replace('href="/', f'href="{SITE}/'))
    if slug == "avtokran-25-ili-32-tonny":
        parts.append('<h2>Сколько стоят два исполнения «Галичанина»</h2>'
                     '<p>Для КС-55713-5В-1 с приводом 6×6 нужен отдельный расчёт. Базовую ставку класса 25 т '
                     'к этой машине не применяем. Для сравнения с КС-55729-5В-3 запросите две сметы по одной схеме '
                     f'с подачей до рабочего въезда. <a href="{article_url}#sravnit-varianty">Перейти к выбору модели</a>.</p>')
    if slug == "montazh-metallokonstrukciy-avtokranom":
        example = steel_example.example(dict(AVTOKRAN))
        parts.append(example.replace('href="/', f'href="{SITE}/'))
    extra = lift_terms.article(slug, dict(AVTOKRAN), dict(VYSHKI))
    if extra:
        extra = re.sub(r'<h2 id="[^"]+">', '<h2>', extra)
        extra = extra.replace('href="#', f'href="{article_url}#')
        parts.append(extra.replace('href="/', f'href="{SITE}/'))
    return "".join(parts), cover


def rss():
    items = []
    for slug, title, lead, blocks in BLOG:
        url = "%s/blog/%s/" % (SITE, slug)
        content, cover = render_content(slug, blocks, url)
        cover_bytes = os.path.getsize(os.path.join(ROOT, cover.removeprefix(SITE + "/")))
        description = ARTICLE_METADATA[slug].get("description") or lead
        items.append(
            "  <item>\n"
            "    <title>%s</title>\n"
            "    <link>%s</link>\n"
            "    <guid>%s</guid>\n"
            "    <pubDate>%s</pubDate>\n"
            "    <category>native-yes</category>\n"
            "    <category>format-article</category>\n"
            "    <category>index</category>\n"
            '    <enclosure url="%s" length="%d" type="image/jpeg"/>\n'
            "    <description>%s</description>\n"
            "    <content:encoded><![CDATA[%s]]></content:encoded>\n"
            "  </item>\n"
            % (esc(title), url, url, rfc822(PUB_DATE[slug]), cover, cover_bytes, esc(description), content)
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"><channel>\n'
        "  <title>Блог КРАН365</title>\n"
        "  <link>%s/blog/</link>\n"
        "  <description>Практические статьи об аренде спецтехники: выбор автокрана, стоимость смены, "
        "подготовка площадки, расчёт вывоза грунта.</description>\n"
        "  <language>ru</language>\n" % SITE
        + "".join(items)
        + "</channel></rss>\n"
    )


if __name__ == "__main__":
    out = rss()
    out_path = os.path.join(ROOT, "feed.xml")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(out)
    tables_converted = sum(
        1 for _, _, _, blocks in BLOG for b in blocks if len(b) > 2 and b[2] and "ptable-wrap" in b[2]
    )
    print("feed.xml: %d материалов, диапазон дат %s..%s, таблиц сконвертировано в список: %d" % (
        len(BLOG), min(PUB_DATE.values()), max(PUB_DATE.values()), tables_converted
    ))
