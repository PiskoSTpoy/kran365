# -*- coding: utf-8 -*-
"""
Генератор внутренних SEO-страниц КРАН365.
Делает страницы: хабы типов техники, страницы автокранов по тоннажу, гео-страницы (районы/города).
Каждая страница: уникальные title/description, H1, хлебные крошки, таблица цен, FAQ,
микроразметка Schema.org (BreadcrumbList, Service+Offer, FAQPage, LocalBusiness), перелинковка.
Запуск:  python tools/build_pages.py
"""
import os, json, html, re
from pathlib import Path
from urllib.parse import quote, urlsplit

# Разметка чекбокса согласия, поля-ловушки и правовой строки подвала живёт
# в patch_forms_legal.py — там же, где ею правят уже существующие страницы.
# Импортируем оттуда, чтобы генератор и патчер не разошлись со временем:
# иначе после ближайшей пересборки сайт снова остался бы без согласия на ПД.
from patch_forms_legal import (
    APP_VERSION, CONSENT, HONEYPOT, ORDER_COPY, ORDER_FALLBACK, ORDER_HELP,
    FOOTER_LEGAL, POLICY_URL, CONSENT_URL, CONTACTS_URL,
)
import fix_schema
import fix_sitemap_lastmod
import video_sitemap
import crane_brands
import model_plan
import kato_rental
import crane_comparisons
import crane_quote
import crane_35
import crane_80
import crane80_routes
import crane_120
import crane120_routes
import crane_160
import crane_ballast
import manipulator_order
import moscow_quote
import moscow_districts
import city_estimate
import mo_locations
import order_privacy
import brand_routes
import roof_access
import rental_terms
import window_height
import mo_city_examples
import city_crane_pair
import west_rental
import northeast_rental
import tree_platform
import local_rental
import east_hire
import crane_clock
import district_lifts
import district_jobs
import city_lifts
import platform_order
import ruza
import dolgoprudny
import dolgoprudny_lifts
import lobnya
import lobnya_routes
import voskresensk
import voskresensk_routes
import naro
import naro_routes
import bronnitsy
import taldom
import egoryevsk
import mo_schedule_links
import mytishchi_drive
import local_dispatch
import shchelkovo_lift
import site_hire
import cabin_move
import podolsk_lifts
import podolsk_gates
import chassis_hire
import at_routes
import reutov_totals
import reutov_cranes
import company_hire
import company_routes
import zelenograd
import troitsk
import klin
import order_blanks
import city_jobs
import platform_prices
import lift_spec
import lift_16
import lift_20
import lift_22
import lift_24
import lift24_routes
import lift_25
import lift_30
import lift_35
import fbs_stage
import unload_lot
import city_facade
import two_machines
import brand_quotes
import hire_request
import lift_options
import lift_compare28
import lift_high
import lift_offroad
import offroad_quotes
import trees_access
import trees_routes
import access_routes
import ballast_70
import basket_40
import crane_offroad
import lift_telescope
import lift_basket
import mo_lift_delivery
import lift_footprint
import lift_hour
import lift_45
import container_unloading
import container_days
import regional_loads
import road_slabs
import facade_ac
import ac_entry
import yard_cranes
import yard_lift
import yard_pair
import lift_terms
import lift_fast
import boom_shift
import mo_access_examples
import steel_example
import roof_scope
import boom56_pair
import slab_order
import cable_hire
import sign_platform
import lighting
import winter_platform
import access_compare
import fix_geo2026
import brand_voice
from commercial_updates import COMMERCIAL_PATHS, FEED_NAME, FEED_TITLE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://kran365.ru"
PHONE_TEL = "+79055535869"
PHONE_DISP = "+7 (905) 553-58-69"
TG = "https://t.me/usdctrc2o"
WA = "https://wa.me/79055535869"

# Яндекс.Метрика (счётчик 111188532) — на всех страницах
# 08.09.2026 — отложенная загрузка до window.load (фоллбэк 4с), тот же
# паттерн, что и на kranneva.ru (сеть kran-network-v3, см. память
# kran-network-core-web-vitals): webvisor:true — тяжёлая опция, tag.js
# ощутимо грузит главный поток на throttled CPU, а к моменту load LCP/FCP
# уже случились. Флаг __ymBooted — от двойного срабатывания (load +
# таймаут). При раннем обращении assets/app.js может запустить ту же очередь до load.
METRIKA = '''<!-- Yandex.Metrika counter -->
<script type="text/javascript">
function __ymBoot(){
if (window.__ymBooted) return;
window.__ymBooted = true;
(function(m,e,t,r,i,k,a){
m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};
m[i].l=1*new Date();
for (var j = 0; j < document.scripts.length; j++) {if (document.scripts[j].src === r) { return; }}
k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)
})(window, document,'script','https://mc.yandex.ru/metrika/tag.js?id=111188532', 'ym');
ym(111188532, 'init', {ssr:true, webvisor:true, clickmap:true, ecommerce:"dataLayer", accurateTrackBounce:true, trackLinks:true});
}
if (document.readyState === 'complete') { __ymBoot(); } else { window.addEventListener('load', __ymBoot); setTimeout(__ymBoot, 4000); }
</script>
<!-- /Yandex.Metrika counter -->'''
# The image fallback belongs in body so parsers without JavaScript can read head.
METRIKA_NOSCRIPT = ('<noscript><div><img src="https://mc.yandex.ru/watch/111188532" '
                   'width="1" height="1" style="position:absolute; left:-9999px;" alt="" /></div></noscript>')

# ---------------------------------------------------------------- общие блоки
SPRITE = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
<symbol id="i-crane" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" d="M6 21V4m0 0 13 1L6 8V4M3 21h18M6 5 4 3m8 0-6 1m6 12v3m0-3-2-1h4l-2 1Z"/></symbol>
<symbol id="i-check" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="m4 12 5 5L20 6"/></symbol>
<symbol id="i-shield" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6l-8-3Zm-3 9 2 2 4-4"/></symbol>
<symbol id="i-clock" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M12 7v5l3 2"/></symbol>
<symbol id="i-doc" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M14 3H6v18h12V7l-4-4Zm0 0v4h4M9 12h6M9 16h6"/></symbol>
<symbol id="i-go" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M7 17 17 7M8 7h9v9"/></symbol>
<symbol id="i-mark" viewBox="0 0 32 32"><path d="M13 29V7" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><path d="M4.5 7h22" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><path d="M13 3.5 24 7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M13 3.5 6.5 7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M13 3.5V7" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><rect x="3.2" y="5.4" width="3.4" height="3.2" rx="0.7" fill="currentColor"/><path d="M21.5 7v5.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path d="M19.6 12.5h3.8" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M8.5 29h9" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></symbol>
</svg>'''

NAV = '''<header class="nav nav--solid" id="nav">
  <a class="brand" href="/" aria-label="КРАН365 — на главную">
    <span class="brand__mark"><svg><use href="#i-mark"/></svg></span><span class="brand__txt"><i>КРАН<b>365</b></i><small>Аренда спецтехники</small></span>
  </a>
  <nav class="nav__links" id="menu">
    <a href="/#catalog">Техника</a>
    <a href="%s">Уточнить наличие</a>
    <a href="/#how">Как работаем</a>
    <a href="/blog/">Блог</a>
    <a href="/#geo">Зона работы</a>
    <a href="/kontakty/">Контакты</a>
    <a class="nav__phone" href="tel:%s">%s</a>
  </nav>
  <a class="nav__cta" href="#order">Заказать технику</a>
  <button class="nav__burger" id="burger" aria-label="Меню"><span></span><span></span><span></span></button>
</header>'''

FAB = '''<div class="fab">
  <a class="fab__wa" href="%s" target="_blank" rel="noopener" aria-label="Написать в WhatsApp" title="WhatsApp">
    <svg viewBox="0 0 24 24" fill="currentColor"><path d="M12.04 2c-5.5 0-9.96 4.46-9.96 9.96 0 1.76.46 3.48 1.34 5L2 22l5.2-1.36a9.9 9.9 0 0 0 4.84 1.23h.01c5.5 0 9.96-4.46 9.96-9.96S17.54 2 12.04 2Zm0 18.2h-.01a8.2 8.2 0 0 1-4.19-1.15l-.3-.18-3.08.81.82-3-.2-.31a8.22 8.22 0 0 1-1.26-4.4c0-4.55 3.7-8.24 8.25-8.24a8.2 8.2 0 0 1 5.83 2.42 8.17 8.17 0 0 1 2.41 5.82c0 4.55-3.7 8.23-8.27 8.23Zm4.52-6.16c-.25-.12-1.47-.72-1.7-.81-.23-.08-.39-.12-.56.13-.17.25-.64.81-.78.97-.14.17-.29.19-.54.06-.25-.12-1.04-.38-1.98-1.22-.73-.65-1.23-1.46-1.37-1.7-.14-.25-.02-.38.11-.51.11-.11.25-.29.37-.43.12-.14.16-.25.25-.41.08-.17.04-.31-.02-.44-.06-.12-.56-1.35-.77-1.85-.2-.48-.41-.42-.56-.43h-.48c-.17 0-.44.06-.67.31-.23.25-.87.85-.87 2.08 0 1.23.89 2.41 1.02 2.58.12.17 1.75 2.67 4.24 3.74.59.26 1.05.41 1.41.52.59.19 1.13.16 1.55.1.47-.07 1.47-.6 1.68-1.18.21-.58.21-1.08.14-1.18-.06-.11-.23-.17-.48-.29Z"/></svg></a>
  <a class="fab__tg" href="%s" target="_blank" rel="noopener" aria-label="Написать в Telegram" title="Telegram">
    <svg viewBox="0 0 24 24" fill="currentColor"><path d="M21.9 4.35 18.62 20c-.24 1.1-.9 1.37-1.83.86l-5.05-3.72-2.44 2.35c-.27.27-.5.5-1.02.5l.36-5.13 9.34-8.44c.4-.36-.09-.56-.63-.2L5.8 13.02l-4.97-1.55c-1.08-.34-1.1-1.08.23-1.6l19.43-7.5c.9-.33 1.69.22 1.4 1.98z"/></svg></a>
  <a class="fab__call" href="tel:%s" aria-label="Позвонить" title="Позвонить">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M6.6 10.8a15.5 15.5 0 0 0 6.6 6.6l2.2-2.2c.3-.3.72-.4 1.1-.28 1.14.38 2.35.58 3.6.58.6 0 1.05.45 1.05 1.05V20c0 .6-.45 1.05-1.05 1.05A17.2 17.2 0 0 1 2.95 4c0-.6.45-1.05 1.05-1.05H7.5c.6 0 1.05.45 1.05 1.05 0 1.25.2 2.46.58 3.6.12.38.02.8-.28 1.1z"/></svg></a>
</div>''' % (WA, TG, PHONE_TEL)

FOOTER = '''<footer class="footer">
  <div class="wrap">
    <div class="footer__top">
      <div>
        <div class="footer__brand">КРАН<b>365</b></div>
        <p class="footer__desc">Аренда кранов и спецтехники в Москве, области и по России. Технику, срок подачи и стоимость согласуем по заявке.</p>
        <div class="footer__nap">Москва, проспект Андропова, 10<br>Приём заявок круглосуточно<br>
          <a href="tel:%s" style="display:inline;padding:0">%s</a> · <a href="https://t.me/usdctrc2o" style="display:inline;padding:0">Telegram</a></div>
      </div>
      <div><h3>Техника</h3>
        <a href="/avtokrany/">Автокраны</a><a href="/avtovyshki/">Автовышки</a><a href="/manipulyatory/">Манипуляторы</a>
        <a href="/ekskavatory/">Экскаваторы</a><a href="/samosvaly/">Самосвалы</a><a href="/traly/">Тралы</a></div>
      <div><h3>Компания</h3>
        <a href="/#how">Как работаем</a><a href="/#order">Наличие техники</a><a href="/uslugi/">Услуги</a>
        <a href="/blog/">Блог</a><a href="/o-redakcii/">О редакции</a><a href="/#geo">Зона работы</a>
        <a href="/rosilka/">Росилка — рассылка заявок по чатам</a></div>
      <div><h3>Заказать</h3><p style="font-size:.9rem">Приём заявок круглосуточно. Расчёт и консультация — бесплатно.</p>
        <a class="btn btn--primary" style="margin-top:14px" href="#order">Оставить заявку <span class="arr">→</span></a></div>
    </div>%s
    <div class="footer__bottom"><span>© 2026 КРАН365 · kran365.ru</span><span>Аренда спецтехники в Москве и Московской области</span></div>
  </div>
</footer>''' % (PHONE_TEL, PHONE_DISP, FOOTER_LEGAL)

def cta_section():
    return '''<section class="cta" id="order">
  <div class="wrap"><div class="cta__grid">
    <div class="reveal"><span class="eyebrow">Заявка на технику</span>
      <h2 style="margin-top:14px">Запросить стоимость аренды</h2>
      <p>Опишите задачу, адрес и дату. Уточним наличие, стоимость и срок подачи.</p>
      <a class="cta__phone" href="tel:%s"><b>%s</b><span>Ежедневно, приём заявок 24/7</span></a></div>
    <form class="form reveal" id="orderForm" method="post" hidden novalidate>
      <div class="form__row">
        <div class="field"><label for="f-name">Ваше имя</label><input class="input" id="f-name" name="name" type="text" placeholder="Как к вам обращаться" autocomplete="name"></div>
        <div class="field"><label for="f-phone">Телефон *</label><input class="input" id="f-phone" name="phone" type="tel" placeholder="+7 (___) ___-__-__" autocomplete="tel" required></div>
      </div>
      <div class="field"><label for="f-comment">Задача, объект, сроки</label><input class="input" id="f-comment" name="comment" type="text" placeholder="Напр.: монтаж на 30 июля, ЮАО, груз 8 тонн"></div>
      %s
      %s
      <button class="btn btn--primary btn--block btn--lg" type="submit" aria-describedby="order-help">Скопировать заявку <span class="arr">→</span></button>
      <small id="order-help" style="display:block;margin-top:10px">%s</small>
      %s
    </form>
    %s
  </div></div>
</section>''' % (PHONE_TEL, PHONE_DISP, HONEYPOT, CONSENT, ORDER_HELP, ORDER_COPY, ORDER_FALLBACK)

def cta_band():
    return '''<section class="cta"><div class="wrap"><div class="cta__grid">
    <div><span class="eyebrow">Нужна техника?</span><h2 style="margin-top:14px">Рассчитаем стоимость и согласуем подачу</h2>
      <p>Скопируйте заявку из формы и отправьте в Telegram или позвоните. Расчёт и консультация бесплатны.</p>
      <a class="cta__phone" href="tel:%s"><b>%s</b><span>Приём заявок круглосуточно</span></a></div>
    <div style="display:flex;flex-direction:column;gap:12px;align-self:center">
      <a class="btn btn--primary btn--lg" href="#order">Оставить заявку <span class="arr">→</span></a>
      <a class="btn btn--ghost btn--lg" href="%s" target="_blank" rel="noopener">Написать в Telegram</a></div>
  </div></div></section>''' % (PHONE_TEL, PHONE_DISP, TG)

TRUST = '''<div class="trust"><div class="wrap trust__row">
  <span class="trust__item"><svg><use href="#i-crane"/></svg> Подбираем технику под задачу</span>
  <span class="trust__item"><svg><use href="#i-check"/></svg> Оператор входит в стоимость</span>
  <span class="trust__item"><svg><use href="#i-doc"/></svg> Договор, счёт, ЭДО</span>
  <span class="trust__item"><svg><use href="#i-clock"/></svg> Подача по согласованию</span>
  <span class="trust__item"><svg><use href="#i-shield"/></svg> Комплектацию уточняем до заказа</span>
</div></div>'''

def esc(s): return html.escape(str(s), quote=True)

def jsonld(objs):
    return "\n".join('<script type="application/ld+json">%s</script>' %
                     json.dumps(o, ensure_ascii=False, separators=(",", ":")) for o in objs)

def breadcrumb_ld(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":SITE+u} for i,(n,u) in enumerate(items)]}

def local_business_ld(*, include_registration=False):
    organization = {"@context":"https://schema.org","@type":"LocalBusiness","@id":SITE+"/#business","name":"КРАН365",
        "image":SITE+"/assets/img/crane-100.jpg","telephone":PHONE_TEL,"url":SITE+"/",
        "priceRange":"₽₽","currenciesAccepted":"RUB","paymentAccepted":"Наличный и безналичный расчёт",
        "address":fix_schema.OFFICE_ADDRESS.copy(),
        "geo":fix_schema.OFFICE_GEO.copy(),
        "areaServed":"Москва и Московская область","sameAs":list(fix_schema.BUSINESS_PROFILE_URLS),
        "contactPoint":fix_schema.customer_contact_point(PHONE_TEL)}
    if include_registration:
        organization.update(fix_schema.business_registration())
    return organization

def editorial_organization_ld():
    url = SITE + fix_geo2026.EDITORIAL_URL
    return {
        "@type": "Organization",
        "@id": url + "#editorial",
        "name": fix_geo2026.EDITORIAL_NAME,
        "url": url,
        "parentOrganization": {"@id": fix_schema.ORG_ID},
    }


def service_ld(name, desc, price, area="Москва и Московская область", unit_code=None):
    service = {"@context":"https://schema.org","@type":"Service","serviceType":name,
               "provider":{"@type":"LocalBusiness","name":"КРАН365"},"areaServed":area,"description":desc}
    if price:
        unit = {"unitCode": unit_code} if unit_code else {"unitText": "смена"}
        service["offers"] = {
            "@type": "Offer",
            "priceCurrency": "RUB",
            "priceSpecification": {
                "@type": "UnitPriceSpecification",
                "minPrice": price,
                "priceCurrency": "RUB",
                **unit,
            },
        }
    return service

def faq_ld(faqs):
    # brand_answer — одна функция и для JSON-LD, и для видимого HTML (faq_html ниже),
    # чтобы в разметке и на странице стоял один и тот же текст ответа.
    return {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":brand_voice.brand_answer(q, a)}} for q,a in faqs]}

def faq_html(faqs):
    # Ответ (a) НЕ экранируется через esc(): часть FAQ-ответов по всему сайту намеренно
    # содержит доверенную разметку <a href="...">ссылка</a> на другие страницы сайта (весь
    # контент авторский, не пользовательский ввод) — раньше esc(a) ломал такие ссылки,
    # превращая их в видимый текст "<a href=...>...</a>" вместо кликабельной ссылки
    # (баг найден 03.09.2026 при добавлении FAQ по вывозу снега, задевал уже существовавший
    # ответ vyvoz-grunta на /geo/balashiha/ — исправлено для всех страниц разом).
    rows = "".join('<details><summary>%s</summary><div>%s</div></details>' % (esc(q), brand_voice.brand_answer(q, a)) for q,a in faqs)
    return '<div class="faq">%s</div>' % rows

RENTAL_PLAN_FIELD = '''<div id="rental-plan" hidden style="margin-top:12px"><div class="field">
      <label for="f-rental-plan">Техника и число смен</label>
      <input class="input" id="f-rental-plan" name="rental-plan" type="text">
    </div></div>'''


def aside_form(lift_details=False, *, accepts_rental_plan=False, quote_documents=False, gantry_details=False,
               crane_models=(), access_details=False, boom_dimension=False, tower_schedule=False, loading=False,
               equipment_route=False, roof_order=False, platform=False, two_points=False, steel_schedule=False, crane_class=None, bath_lift=False, freight=False):
    fields = RENTAL_PLAN_FIELD if accepts_rental_plan else ""
    if platform:
        heights = "".join(
            f'<option data-rate="{rate or ""}"{" selected" if platform == h else ""}>{h} м</option>'
            for h, rate in VYSHKI
        )
        fields += f"""
    <div class="platform-plan">
      <div class="field">
        <label for="f-platform-class">Класс автовышки</label>
        <select class="input" id="f-platform-class" data-lift-detail="Класс автовышки">
          <option value="Подобрать по задаче">Нужен подбор</option>{heights}
        </select>
      </div>
      <div class="field">
        <label for="f-platform-shifts">Сколько смен нужно</label>
        <input class="input" id="f-platform-shifts" data-lift-detail="Число смен" inputmode="numeric" placeholder="Например, 2" aria-describedby="platform-total">
      </div>
      <label class="platform-short"><input type="checkbox" id="f-platform-short" value="Несколько часов, уточните минимальную оплату">Нужно на несколько часов</label>
      <div id="platform-duration" hidden><div class="field">
        <label for="f-platform-duration">Сколько времени займёт работа</label>
        <select class="input" id="f-platform-duration">
          <option value="">Уточню по графику</option>
          <option>1 час</option><option>2 часа</option><option>3 часа</option><option>4 часа</option>
          <option>5 часов</option><option>6 часов</option><option>7 часов</option>
        </select>
      </div></div>
      <output id="platform-total" for="f-platform-class f-platform-shifts f-platform-short"></output>
    </div>
    <div class="field">
      <label for="f-platform-time">Дата и время работы</label>
      <input class="input" id="f-platform-time" maxlength="120" data-lift-detail="Дата и время" placeholder="Дни и часы доступа на объект">
    </div>
    <details>
      <summary>Высота, люлька и подъезд</summary>
      <div class="field">
        <label for="f-platform-height">Высота точки работы, м</label>
        <input class="input" id="f-platform-height" maxlength="60" inputmode="decimal" data-lift-detail="Высота точки работы (м)">
      </div>
      <div class="field">
        <label for="f-platform-floor">Нужная высота пола люльки, м</label>
        <input class="input" id="f-platform-floor" maxlength="60" inputmode="decimal" data-lift-detail="Высота пола люльки (м)">
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-platform-offset">Расстояние от стоянки до точки по горизонтали, м</label>
        <input class="input" id="f-platform-offset" maxlength="60" data-lift-detail="Расстояние по горизонтали (м)" inputmode="decimal">
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-platform-people">Человек в люльке</label>
        <input class="input" id="f-platform-people" maxlength="2" data-lift-detail="Человек в люльке" inputmode="numeric">
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-platform-load">Люди, инструмент и материалы, всего кг</label>
        <input class="input" id="f-platform-load" maxlength="60" data-lift-detail="Нагрузка в люльке (кг)" inputmode="decimal">
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-platform-access">Площадка и препятствия</label>
        <input class="input" id="f-platform-access" maxlength="180" data-lift-detail="Площадка и препятствия" placeholder="Размеры въезда, выступ козырька">
      </div>
    </details>"""
    if crane_class == 160:
        fields += crane_160.TASK
    if crane_class == 80:
        fields += crane_80.TASK
    if crane_class == 120:
        fields += crane_120.TASK
    if crane_models:
        options = "".join(
            f'<option value="{esc(model[0])}">{esc(model[1])}</option>'
            if isinstance(model, tuple) else f"<option>{esc(model)}</option>"
            for model in crane_models
        )
        if crane_class:
            present = {item.replace("«Галичанин»", "Галичанин") for item in crane_models}
            for slug, name, _ in MARKI:
                brand = crane_brands.brand_name(slug, name)
                data = MARKI_DATA[slug]
                for i, item in enumerate(crane_brands.model_names(slug, brand, data)):
                    label = brand + " " + item if slug in {"galichanin", "klincy"} else item
                    if label not in present and crane_brands.catalog_class(slug, item, i, data) == crane_class:
                        options += f'<option data-catalog-only>{esc(label)}</option>'
                        present.add(label)
            if crane_class == 25:
                for item in model_plan.OFFROAD_25:
                    label = next(m for m in present if m.endswith(item))
                    options = options.replace(f'>{esc(label)}</option>', f' data-chassis="6×6">{esc(label)}</option>')
        if crane_class == 32:
            options += ('<option data-compare value="Сравнить вездеходы 6×6 и 8×8 по стоимости смены с подачей">'
                        'Сравнить 6×6 и 8×8 с подачей</option>')
        fields += f'''
    <div class="field" style="margin-top:12px">
      <label for="f-crane-model">Модель крана (необязательно)</label>
      <select class="input" id="f-crane-model" name="crane-model" data-lift-detail="Модель крана">
        <option value="">Нужен подбор</option>{options}
      </select>
    </div>'''
    if crane_class in (25, 60):
        length = 31 if crane_class == 25 else 42
        fields += f"""
    <div class="field" style="margin-top:8px">
      <label for="f-required-boom">Требование к стреле по проекту (необязательно)</label>
      <input class="input" id="f-required-boom" maxlength="110" data-lift-detail="Требование к стреле"
             placeholder="Например, основная стрела от {length} м">
    </div>"""
    if crane_class == 60:
        fields += """
    <div class="field" style="margin-top:8px">
      <label for="f-jib">Нужен ли гусёк по проекту?</label>
      <select class="input" id="f-jib" data-lift-detail="Гусёк" style="scroll-margin-top:110px">
        <option value="">Не указано</option>
        <option>Только основная стрела</option>
        <option value="Запросить 9,1 м, уточнить перевозку и монтаж">Проверить 9,1 м</option>
        <option value="Запросить 15,1 м, уточнить перевозку и монтаж">Проверить 15,1 м</option>
        <option value="Сравнить стоимость с гуськом и без, включая перевозку и монтаж">Сравнить с гуськом и без</option>
      </select>
      <small>Проверим комплектацию выбранной модели и стоимость работ с удлинителем.</small>
    </div>"""
    if bath_lift:
        fields += """
    <fieldset style="border:0;padding:0;margin:14px 0 0;min-width:0">
      <legend>Данные о ванне и объекте, если известны</legend>
      <div class="field"><label for="f-bath-weight">Масса в упаковке, кг</label>
        <input class="input" id="f-bath-weight" inputmode="decimal" maxlength="20" data-lift-detail="Ванна в упаковке (кг)"></div>
      <div class="field" style="margin-top:8px"><label for="f-bath-size">Длина × ширина × высота упаковки, см</label>
        <input class="input" id="f-bath-size" maxlength="60" data-lift-detail="Габариты упаковки (см)"></div>
      <div class="field" style="margin-top:8px"><label for="f-bath-floor">Этаж и место приёма</label>
        <input class="input" id="f-bath-floor" maxlength="120" data-lift-detail="Этаж и место приёма"></div>
      <div class="field" style="margin-top:8px"><label for="f-bath-opening">Свободная ширина × высота проёма, см</label>
        <input class="input" id="f-bath-opening" maxlength="60" data-lift-detail="Проём (см)"></div>
      <small>Фото двора и места приёма добавьте в чате.</small>
    </fieldset>"""
    if lift_details:
        reach_label = "Вылет при установке" if two_points else "Рабочий вылет"
        if equipment_route and two_points:
            reach_label = "Вылет при приёмке"
        mass_unit = "кг" if equipment_route else "т"
        lift_caption = "Параметры подъёма, если известны"
        if steel_schedule:
            lift_caption = "Для одного подъёма без ведомости. Если заполнили ведомость, повторять данные не нужно."
        if equipment_route:
            lift_caption = "Параметры одного груза, если известны"
            if access_details:
                lift_caption += ". Данные из ведомости повторять не нужно."
                if roof_order:
                    fields += """
    <div class="field">
      <label for="f-roof-operation">Задача на кровле</label>
      <select id="f-roof-operation" class="input" data-lift-detail="Задача на кровле">
        <option value="">Выбрать задачу</option>
        <option>Подъём оборудования</option>
        <option>Спуск оборудования</option>
        <option value="Замена оборудования">Замена оборудования</option>
        <option>Подача кровельных материалов</option>
      </select>
      <a href="#vedomost">Указать несколько грузов в ведомости</a>
    </div>"""
        fields += f'''
    <fieldset style="border:0;padding:0;margin:14px 0 0;min-width:0">
      <legend style="font-size:.82rem;color:var(--muted-2);margin-bottom:6px">{lift_caption}</legend>
      <div class="field"><label for="f-lift-mass">Масса с оснасткой, {mass_unit}</label><input class="input" id="f-lift-mass" name="lift-mass" inputmode="decimal" maxlength="20" data-lift-detail="Масса с оснасткой ({mass_unit})"></div>
      <div class="field" style="margin-top:8px"><label for="f-lift-height">Высота подъёма, м</label><input class="input" id="f-lift-height" name="lift-height" inputmode="decimal" maxlength="20" data-lift-detail="Высота подъёма (м)"></div>
      <div class="field" style="margin-top:8px"><label for="f-lift-reach">{reach_label}, м</label><input class="input" id="f-lift-reach" name="lift-reach" inputmode="decimal" maxlength="20" aria-describedby="lift-reach-help" data-lift-detail="{reach_label} (м)">
        <small id="lift-reach-help">По горизонтали от оси вращения крана до груза.</small>
      </div>
    </fieldset>'''
        if two_points:
            fields += """
    <fieldset style="border:0;padding:0;margin:8px 0 0;min-width:0">
      <legend style="font-size:.82rem;color:var(--muted-2)">Рабочие точки и график, если известны</legend>
      <div class="field">
        <label for="f-lift-pickup">Вылет при заборе, м</label>
        <input class="input" id="f-lift-pickup" inputmode="decimal" maxlength="20" data-lift-detail="Вылет при заборе (м)">
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-lift-barrier">Препятствие и его высота</label>
        <input class="input" id="f-lift-barrier" maxlength="120" data-lift-detail="Препятствие и высота" placeholder="Например, пристройка 5 м">
      </div>
      <div class="field" style="margin-top:8px">
        <label for="f-lift-window">График работы</label>
        <input class="input" id="f-lift-window" maxlength="120" data-lift-detail="График работы" placeholder="Часы на объекте, число смен">
      </div>
    </fieldset>"""
    if loading:
        fields += """
    <fieldset style="border:0;padding:0;margin:14px 0 0;min-width:0">
      <legend style="font-size:.82rem;color:var(--muted-2)">Данные для сметы, если известны</legend>
      <div class="field"><label for="f-material">Материал и объём</label>
        <input class="input" id="f-material" name="material" maxlength="140" data-lift-detail="Материал и объём" placeholder="Например, снег, вал 8 × 3 × 1 м"></div>
      <div class="field" style="margin-top:8px"><label for="f-haul">Нужен ли вывоз</label>
        <input class="input" id="f-haul" name="haul" maxlength="180" data-lift-detail="Вывоз" placeholder="Свой самосвал или нужен вывоз"></div>
      <div class="field" style="margin-top:8px"><label for="f-loading-access">Ширина проезда и высота борта</label>
        <input class="input" id="f-loading-access" name="loading-access" maxlength="100" data-lift-detail="Проезд и борт" placeholder="Укажите размеры в метрах"></div>
    </fieldset>"""
    if boom_dimension:
        fields += f'''
    <div class="field" style="margin-top:12px">
      <label for="f-boom-dimension">Что в задаче означает {boom_dimension} м?</label>
      <select class="input" id="f-boom-dimension" name="boom-dimension" data-lift-detail="Требование к {boom_dimension} м">
        <option value="Уточнить при подборе">Уточнить при подборе</option>
        <option>Длина основной стрелы</option>
        <option>Высота крюка</option>
        <option>Горизонтальный рабочий вылет</option>
        <option>Отметка места установки</option>
        <option>Нужен подбор по схеме</option>
      </select>
    </div>'''
    if boom_dimension in (21, 46) or crane_class == 50:
        fields += '''
    <div class="field" style="margin-top:12px">
      <label for="f-jib">Какую комплектацию рассчитать?</label>
      <select class="input" id="f-jib" data-lift-detail="Комплектация для сметы">
        <option value="">Подобрать по схеме</option>
        <option>Только основная стрела</option>
        <option>Проверить наличие гуська и стоимость доставки и монтажа</option>
        <option>Сравнить сметы с гуськом и без него</option>
      </select>
    </div>'''
    if equipment_route:
        fields += """
    <div class="field" style="margin-top:12px">
      <label for="f-receive">Точка приёмки груза</label>
      <input class="input" id="f-receive" maxlength="140" data-lift-detail="Точка приёмки" placeholder="Где принимают груз с крана">
    </div>
    <div class="field" style="margin-top:8px">
      <label for="f-install">Конечная точка установки</label>
      <input class="input" id="f-install" maxlength="140" data-lift-detail="Точка установки" placeholder="Если отличается от приёмки">
    </div>"""
    if access_details:
        fields += '''
    <div class="field" style="margin-top:12px">
      <label for="f-crane-access">Габариты въезда и площадки (необязательно)</label>
      <input class="input" id="f-crane-access" name="crane-access" type="text" maxlength="160"
             data-lift-detail="Габариты въезда и площадки" placeholder="Например, проём 3,1 × 4 м, площадка 7 × 8 м">
    </div>'''
    if freight:
        fields += """
    <div class="field" style="margin-top:12px">
      <label for="f-freight-route">Откуда и куда везти (необязательно)</label>
      <input class="input" id="f-freight-route" maxlength="220" data-lift-detail="Маршрут" placeholder="Адреса погрузки и разгрузки">
    </div>
    <div class="field" style="margin-top:8px">
      <label for="f-freight-items">Груз, масса и размеры каждой части</label>
      <textarea class="input" id="f-freight-items" rows="3" maxlength="650" data-lift-detail="Состав груза" placeholder="Если известны, укажите модель, число мест, тонны и габариты в метрах"></textarea>
    </div>
    <div class="field" style="margin-top:8px">
      <label for="f-freight-handling">Погрузка, разгрузка и обратный рейс</label>
      <input class="input" id="f-freight-handling" maxlength="200" data-lift-detail="Условия перевозки" placeholder="Что включить в смету">
    </div>"""
    if crane_class:
        fields += crane_ballast.fields(crane_class)
    if tower_schedule:
        fields += '''
    <div class="field" style="margin-top:12px">
      <label for="f-tower-rental-period">Период аренды (необязательно)</label>
      <input class="input" id="f-tower-rental-period" name="tower-rental-period" type="text" maxlength="100"
             data-lift-detail="Период аренды" placeholder="Например, 3 месяца">
    </div>
    <div class="field" style="margin-top:8px">
      <label for="f-tower-stages">Высота под крюком по этапам (необязательно)</label>
      <input class="input" id="f-tower-stages" name="tower-stages" type="text" maxlength="160"
             data-lift-detail="Высота под крюком по этапам" placeholder="Например, 30 м на первом этапе, 45 м на втором">
    </div>'''
    if quote_documents or platform:
        fields += '''
    <div class="field ym-hide-content" style="margin-top:12px">
      <label for="f-quote-documents">Требования к счёту и документам (необязательно)</label>
      <input class="input" id="f-quote-documents" name="quote-documents" type="text" maxlength="160"
             data-lift-detail="Требования к счёту и документам" placeholder="Например, счёт с НДС и ЭДО">
    </div>'''
    if gantry_details:
        fields += "\n" + gantry_template("form")
    return '''<aside class="aside reveal" id="order">
  <h3>Расчёт стоимости</h3><p>Укажите технику, адрес и дату работ.</p>
  <form class="form" id="orderForm" method="post" hidden novalidate style="background:none;border:0;padding:0">
    <div class="field"><label for="f-phone">Ваш телефон</label><input class="input" id="f-phone" name="phone" type="tel" placeholder="+7 (___) ___-__-__" autocomplete="tel" required></div>
    <div class="field" style="margin-top:12px"><label for="f-comment">Что нужно и на какой объект</label><input class="input" id="f-comment" name="comment" type="text" placeholder="Техника или задача, адрес и дата"></div>%s
    %s
    <div class="field" style="margin-top:12px">%s</div>
    <button class="btn btn--primary btn--block" type="submit" aria-describedby="order-help" style="margin-top:12px">Скопировать заявку <span class="arr">→</span></button>
    <small id="order-help" style="color:var(--muted-2);font-size:.78rem;display:block;text-align:center;margin-top:10px">%s</small>
    %s
  </form>
  %s
</aside>''' % (fields, HONEYPOT, CONSENT, ORDER_HELP, ORDER_COPY, ORDER_FALLBACK)

def page(rel_path, title, desc, crumbs, hero_html, body_html, ld_objs, *, article_cover=None):
    page_path = "/" + rel_path.rsplit("index.html", 1)[0]
    if page_path == "/blog/kran-dlya-ustanovki-gazgoldera/":
        from data_blog_daily_20260905 import tank_order_form
        body_html = tank_order_form(body_html, HONEYPOT)
    canonical = SITE + page_path
    feed_discovery = ""
    if page_path in COMMERCIAL_PATHS:
        feed_discovery = (
            '<link rel="alternate" type="application/atom+xml" title="%s" href="/%s">\n'
            % (esc(FEED_TITLE), FEED_NAME)
        )
    image_path, image_width, image_height = "/assets/img/og-cover-moscow.jpg", 1200, 630
    image_alt = ""
    if article_cover:
        image_path, image_width, image_height, alt, _ = article_cover
        image_alt = '<meta property="og:image:alt" content="%s">' % esc(alt)
    image_url = SITE + image_path
    crane = re.fullmatch(r"avtokrany/([0-9]+)-tonn/index.html", rel_path)
    calculator_revision = "&amp;calc=2" if rel_path == "avtokrany/index.html" else ""
    if rel_path.startswith("avtokrany/marki/") or rel_path in {
                    "avtokrany/strela-28-metrov/index.html"} or crane:
        calculator_revision = "&amp;calc=3"
    page_type = "article" if article_cover else "website"

    # На коммерческих страницах ставим условия под первой таблицей или перед FAQ.
    # В статьях у сумм могут быть отдельные источники и даты.
    if not rel_path.startswith("blog/") and "₽" in (hero_html or "") + body_html and 'class="price-terms"' not in body_html:
        end = body_html.find("</table></div>") if 'class="ptable"' in body_html else -1
        if end != -1:
            end += len("</table></div>")
        else:
            faq = body_html.find('<div class="faq">')
            end = faq if faq != -1 else -1
        if end != -1:
            body_html = body_html[:end] + price_terms(monthly='<span>/ месяц</span>' in (hero_html or "")) + body_html[end:]

    # GEO: если FAQ на коммерческой странице чисто технический (ни в одном ответе нет
    # бренда) — добавляем один вопрос «сколько стоит и как заказать». HTML и JSON-LD
    # получают один и тот же текст.
    if not rel_path.startswith("blog/") and '<div class="faq">' in body_html:
        _faq_ld = next((o for o in ld_objs if isinstance(o, dict) and o.get("@type") == "FAQPage"), None)
        _h1 = re.search(r"<h1>(.*?)</h1>", hero_html or "", re.S)
        if _faq_ld and _h1 and not any("КРАН365" in x["acceptedAnswer"]["text"]
                                       for x in _faq_ld["mainEntity"]):
            _price = re.search(r'<div class="price-badge"><b>([^<]+)</b>', hero_html or "")
            _q, _a = brand_voice.service_faq(html.unescape(re.sub(r"<[^>]+>", "", _h1.group(1))),
                                             _price.group(1) if _price else None, rel_path)
            _end = body_html.find("</details></div>", body_html.find('<div class="faq">'))
            if _end != -1:
                _end += len("</details>")
                body_html = (body_html[:_end] + "<details><summary>%s</summary><div>%s</div></details>"
                             % (esc(_q), _a) + body_html[_end:])
                _faq_ld["mainEntity"].append(
                    {"@type": "Question", "name": _q, "acceptedAnswer": {"@type": "Answer", "text": _a}})

    # Цены. Часть текстов (FAQ, абзацы «Сколько стоит») записана руками и округлена —
    # «от 24 000 ₽», а недельный дрейф ±1% уводит цену плашки на «23 980». Число «от N ₽»
    # вне таблиц, отличающееся от цены плашки страницы меньше чем на 1,5%, считаем той
    # же ценой и приводим к ней — в тексте, в блоке FAQ и в JSON-LD. Таблицы моделей
    # не трогаем: там у каждой строки своя цена. Статьи блога — оценки на дату публикации.
    _pm = re.search(r'<div class="price-badge"><b>(?:от\s+)?([\d   ]+)\s*₽</b>', hero_html or "")
    if _pm and not rel_path.startswith("blog/"):
        _P = int(re.sub(r"\D", "", _pm.group(1)))
        _P_txt = format(_P, ",d").replace(",", " ")
        _near = re.compile(r"((?:от|От)\s+)([\d   ]{5,8})(\s*₽)")

        def _fix_price(m):
            n = int(re.sub(r"\D", "", m.group(2)))
            if n != _P and abs(n - _P) <= _P * 0.015:
                return m.group(1) + _P_txt + m.group(3)
            return m.group(0)

        body_html = "".join(seg if seg.startswith("<table") else _near.sub(_fix_price, seg)
                            for seg in re.split(r"(<table.*?</table>)", body_html, flags=re.S))
        for _o in ld_objs:
            if isinstance(_o, dict) and _o.get("@type") == "FAQPage":
                for _x in _o["mainEntity"]:
                    _x["acceptedAnswer"]["text"] = _near.sub(_fix_price, _x["acceptedAnswer"]["text"])

    crumbs_html = ""
    parts = []
    for i,(n,u) in enumerate(crumbs):
        if i < len(crumbs)-1:
            parts.append('<a href="%s">%s</a>' % (u, esc(n)))
        else:
            parts.append('<span style="color:var(--muted)">%s</span>' % esc(n))
    crumbs_html = '<span>/</span>'.join(parts)
    menu_order = "#order" if 'id="order"' in body_html else "/#order"
    doc = '''<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">
<link rel="alternate" type="application/rss+xml" title="Блог КРАН365" href="/feed.xml">
%s<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="%s">
<meta property="og:url" content="%s"><meta property="og:site_name" content="КРАН365"><meta property="og:locale" content="ru_RU">
<meta property="og:image" content="%s"><meta property="og:image:width" content="%d"><meta property="og:image:height" content="%d">%s
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="%s"><meta name="twitter:description" content="%s"><meta name="twitter:image" content="%s">
<link rel="preconnect" href="https://mc.yandex.ru" crossorigin>
<link rel="stylesheet" href="/assets/style.css?v=11">
<link rel="stylesheet" href="/assets/pages.css">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
%s
</head>
<body>
%s
%s
<main>
<div class="page-top"><div class="wrap"><nav class="crumbs">%s</nav></div></div>
%s
%s
%s
</main>
%s
%s
<script src="/assets/app.js?v=%d%s"></script>
</body>
</html>''' % (esc(title), esc(desc), canonical, feed_discovery, esc(title), esc(desc), page_type,
              canonical, esc(image_url), image_width, image_height, image_alt, esc(title), esc(desc), esc(image_url),
              METRIKA + "\n" + jsonld(ld_objs), METRIKA_NOSCRIPT + "\n" + SPRITE,
              NAV % (menu_order, PHONE_TEL, PHONE_DISP), crumbs_html, hero_html, body_html,
              cta_band(), FOOTER, FAB, max(APP_VERSION, 14) if crane else APP_VERSION, calculator_revision)
    # Разметку Offer и узел организации доводит fix_schema — тот же код, что
    # правит уже лежащие на диске страницы. Генератор не знает, аренда на этой
    # странице или услуга: это решение живёт одним списком в fix_schema, иначе
    # правило пришлось бы держать в двух местах и они бы разошлись.
    doc = fix_schema.patch_html(doc, rel_path.rsplit("/index.html", 1)[0])[0]
    if rel_path.startswith("avtovyshki/") or rel_path in (ruza.FILE, taldom.FILE, egoryevsk.FILE, dolgoprudny_lifts.FILE, podolsk_lifts.FILE, sign_platform.FILE, lighting.FILE, winter_platform.FILE):
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/platform-quote.css?v=1">\n</head>')
        doc = doc.replace('</body>', '<script src="/assets/platform-quote.js?v=6"></script>\n</body>')
        doc = doc.replace('Техника или задача, адрес и дата', 'Задача и адрес объекта')
    if rel_path == "avtokrany/index.html":
        doc = doc.replace('/assets/pages.css"', '/assets/pages.css?v=2"')
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/shift-sheet.css?v=2">\n</head>')
        doc = doc.replace('</body>', '<script src="/assets/shift-sheet.js?v=2"></script>\n</body>')
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/boom-plan.css?v=1">\n</head>')
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/brand-index.css?v=1">\n</head>')
        doc = doc.replace('</body>', '<script src="/assets/brand-index.js?v=4"></script>\n</body>')
    if rel_path == crane_offroad.FILE:
        doc = moscow_quote.add_location_fields(doc, area=False)
        doc = doc.replace("Техника и задача</label>", "Задача, стоянки и переезды</label>")
        doc = doc.replace("Например, разгрузить фуру", "Три опоры, переезды 800 м и 1,3 км")
    if rel_path.startswith("avtokrany/marki/"):
        doc = moscow_quote.add_location_fields(doc, area=False)
        slug = rel_path.split("/")[2]
        brand_anchor = {"ivanovec": "ivanovets", "klincy": "klintsy"}.get(slug, slug)
        price_anchor = {"kato": "smeta-kato",
                        "terex": "orientiry-po-gruzopodyomnosti"}.get(slug, "orientiry-po-sopostavimym-klassam")
        doc = doc.replace('<table class="ptable">', '<table class="ptable" style="min-width:0">')
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/crane-class.css?v=1">\n</head>')
        doc = doc.replace('<div class="actions">', '<nav class="crane-links" aria-label="Быстрые переходы">'
                          f'<a href="#primery-modeley-{brand_anchor}">Модели и цены</a>'
                          f'<a href="#{price_anchor}">Условия смены</a></nav>'
                          '<div class="actions">', 1)
        doc = doc.replace('Рассчитать аренду и подачу <span', 'Запросить смету <span', 1)
        name = next(n for s, n, _ in MARKI if s == slug)
        model_classes = model_plan.classes(slug, name, MARKI_DATA[slug], class_models())
        doc = model_plan.enhance(doc, model_classes, dict(AVTOKRAN), crane_brands.brand_name(slug, name))
        if slug == "kato":
            doc = doc.replace('</body>', '<script src="/assets/kato-compare.js?v=1"></script>\n</body>')
        if slug == "grove":
            doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/grove.css?v=1">\n</head>')
            doc = doc.replace('<a href="#orientiry-po-sopostavimym-klassam">Условия смены</a>',
                              '<a href="#grove-100-tonn">Сравнить две модели 100 т</a>'
                              '<a href="#orientiry-po-sopostavimym-klassam">Условия смены</a>')
    if (re.fullmatch(r'avtokrany/strela-\d+-metrov/index.html', rel_path)
            or (rel_path.startswith("blog/") and ('id="reach-plan"' in doc or 'id="f-crane-model"' in doc))):
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/boom-plan.css?v=1">\n</head>')
    doc = fix_geo2026.patch_html(doc, rel_path)[0]
    if rel_path == "blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/index.html":
        doc = moscow_quote.add_location_fields(doc, area=False)
        doc = doc.replace("/assets/app.js?v=9", "/assets/app.js?v=15")
        comment = '<label for="f-comment">'
        assert doc.count(comment) == 1
        doc = doc.replace(comment, """<label for="fbs-schedule">Как планируете разгружать ФБС?</label>
      <select id="fbs-schedule" class="input ym-disable-keys" data-lift-detail="Способ разгрузки ФБС" style="scroll-margin-top:120px">
        <option value="">Уточню позже</option>
        <option>Сразу с машины на фундамент</option>
        <option>Сначала на площадку, монтаж позже</option>
        <option>Сравнить две сметы с подачей — монтаж с колёс и монтаж с площадки</option>
        <option>Часть с машины на фундамент, остальные через площадку</option>
      </select>
      </div>
      <div class="field" style="margin-top:12px">
        <label for="fbs-arrival">Когда приедут машины и сколько времени даёт перевозчик на разгрузку?</label>
        <textarea class="input ym-disable-keys" id="fbs-arrival" rows="3" maxlength="320" data-lift-detail="Рейсы и условия ожидания" placeholder="Например, первая к 09:00, вторая к 13:30. На каждую 2 часа."></textarea>
      </div>
      <div class="field" style="margin-top:12px">""" + comment)
        doc = fbs_stage.apply(doc)
    if rel_path in {"pnevmokolesnye-krany/index.html", "krany-na-spetsshassi-all-terrain/index.html"}:
        doc = wheel_order(doc)
    if rel_path == "kozlovye-krany/index.html":
        doc = doc.replace('id="order">', 'id="order" style="position:static">', 1)
        doc = doc.replace('Укажите технику, адрес и дату работ.',
                          'Укажите адрес и задачу. Заполните только известные параметры. Приложить план и фото можно в чате после копирования заявки.', 1)
        doc = doc.replace('</body>', '<script src="/assets/gantry-order.js?v=1"></script>\n</body>')
    if rel_path == "blog/peremeshchenie-gruza-nad-perekrytiem-lyudi-vnizu-fnp-461-p-128/index.html":
        # Сохраняем переходы по закладкам после исправления заголовка и обновления источников.
        for old, new in [
            ("kak-oboyti-zapreschyonnuyu-zonu-bez-ostanovki-rabot", "kak-izmenenie-shemy-vliyaet-na-stoimost-arendy"),
            ("istochniki-provereno-13-10-2026", "istochniki-provereno-14-12-2026"),
        ]:
            heading = f'<h2 id="{new}"'
            doc = doc.replace(heading, f'<span id="{old}"></span>' + heading)
    # Вложенные услуги используют свою форму, городская смета нужна только на /geo/<город>/.
    city_root = rel_path.startswith('geo/') and rel_path.count('/') == 2
    if city_root and rel_path.split("/")[1] in LOCAL_AUTOCRANE_PAGES:
        city_slug = rel_path.split("/")[1]
        city_prep, city_name = next(g[1:3] for g in GEO if g[0] == city_slug)
        doc = moscow_quote.add_location_fields(doc, city_name)
        doc = re.sub(r'/assets/app\.js\?v=\d+(?:&(?:amp;)?calc=\d+)?', '/assets/app.js?v=15', doc)
        if city_slug in city_estimate.ENTRIES:
            doc = city_estimate.add_controls(doc, city_slug, city_prep, money(dict(AVTOKRAN)[25]),
                                             keep_lead=city_slug in local_rental.PLANS)
    if rel_path == "geo/moskovskaya-oblast/index.html":
        doc = moscow_quote.add_location_fields(doc)
        doc = crane_quote.enhance(doc)
        doc = doc.replace('/assets/pages.css"', '/assets/pages.css?v=2"')
        doc = re.sub(r'/assets/app\.js\?v=\d+', '/assets/app.js?v=15', doc)
    if rel_path == "geo/moskva/index.html":
        doc = moscow_quote.enhance(doc, dict(AVTOKRAN)[25], PRICE_UPDATED_HUMAN, dict(AVTOKRAN)[50])
    if rel_path == "avtokrany/index.html":
        doc = crane_quote.catalog_order(doc)
    if rel_path in {"avtokrany/index.html", "geo/moskva/index.html"}:
        doc = re.sub(r'/assets/app\.js\?v=\d+(?:&amp;calc=\d+)?', '/assets/app.js?v=15', doc)
        doc = doc.replace('id="order-copy-text" rows="5" readonly></textarea></div></div></div>',
                          'id="order-copy-text" rows="5" readonly></textarea></div></div>'
                          '<div data-order-next hidden style="margin-top:12px"><a class="btn btn--primary" href="https://t.me/usdctrc2o" target="_blank" rel="noopener">Открыть Telegram</a><p style="margin:10px 0">Или позвоните <a href="tel:+79055535869">+7 (905) 553-58-69</a>. Копирование не отправляет заявку.</p></div></div>')
    card = re.fullmatch(r"manipulyatory/(\d+)-tonn/index.html", rel_path)
    if rel_path in ("manipulyatory/index.html", "manipulyatory/3-tonn/index.html"):
        doc = manipulator_order.enhance_catalog_or_three(doc, bool(card), dict(MANIP))
    elif card and card[1] == "5":
        doc = manipulator_order.enhance_five(doc, dict(MANIP)[5])
    elif card and int(card[1]) in manipulator_order.EXAMPLES:
        n = int(card[1])
        doc = manipulator_order.enhance(doc, n, dict(MANIP)[n])
    if crane:
        doc = moscow_quote.add_location_fields(doc)
        doc = crane_quote.enhance(doc, int(crane[1]))
        if crane[1] == '60':
            doc = west_rental.equipment(doc)
    if rel_path in ("geo/moskva/index.html", "geo/moskovskaya-oblast/index.html", "geo/balashiha/index.html"):
        doc = doc.replace("/assets/app.js?v=15", "/assets/app.js?v=17")
    guide = re.fullmatch(r"blog/([^/]+)/index.html", rel_path)
    if guide and guide[1] in BLOG_SITE_ORDERS:
        doc = site_order_fields(doc, *BLOG_SITE_ORDERS[guide[1]][:2])
    if guide and guide[1] == cable_hire.SLUG:
        doc = cable_hire.enhance(moscow_quote.add_location_fields(doc, area=False))
    if guide and guide[1] == slab_order.SLUG:
        doc = slab_order.enhance(moscow_quote.add_location_fields(doc, area=False))
    platform = re.fullmatch(r"avtovyshki/(?:(\d+)-metrov/)?index.html", rel_path)
    if rel_path in (lift_16.FILE, lift_20.FILE, lift_25.FILE, lift_30.FILE, lift_35.FILE):
        platform = None  # Нет ставки в прайсе. Для страницы по ТЗ нужна обычная форма подбора.
    if platform or rel_path in (ruza.FILE, taldom.FILE, egoryevsk.FILE, dolgoprudny_lifts.FILE, podolsk_lifts.FILE, lift_16.FILE, lift_20.FILE, lift_22.FILE, lift_24.FILE, lift_25.FILE, lift_30.FILE, lift_35.FILE, lift_high.FILE, lift_telescope.FILE, lift_basket.FILE, lift_hour.FILE, lift_offroad.FILE, sign_platform.FILE, lighting.FILE, winter_platform.FILE):
        doc = platform_order.enhance(doc, int(platform[1]) if platform and platform[1] else None, dict(VYSHKI))
        if platform:
            doc = platform_prices.offer_options(doc, int(platform[1]) if platform[1] else None)
        doc = lift_spec.fields(doc, multiple_stops=rel_path in (lighting.FILE, winter_platform.FILE),
                               include_35=rel_path in lift_35.PAGES)
    if platform:
        doc = lift_terms.controls(doc, not platform[1])
        doc = lift_fast.enhance(doc, int(platform[1]) if platform[1] else None)
    if rel_path == lift_20.FILE:
        doc = lift_20.enhance(doc)
    if rel_path == lift_22.FILE:
        doc = lift_22.enhance(doc)
    if rel_path == lift_24.FILE:
        doc = lift_24.enhance(doc)
    if rel_path == lift_25.FILE:
        doc = lift_25.enhance(doc)
    if rel_path == lift_offroad.FILE:
        doc = lift_offroad.enhance(doc)
    if rel_path in (lift_offroad.FILE, 'avtovyshki/index.html', 'avtovyshki/45-metrov/index.html'):
        doc = doc.replace('/assets/platform-order.js?v=22', '/assets/platform-order.js?v=23')
    if rel_path == lift_16.FILE:
        doc = lift_16.enhance(doc)
    if rel_path in (lift_16.FILE, 'avtovyshki/18-metrov/index.html'):
        doc = lift_16.access_fields(doc)
    if rel_path in (lift_16.FILE, 'avtovyshki/18-metrov/index.html', 'avtovyshki/index.html'):
        doc = re.sub(r'/assets/platform-order\.js\?v=\d+', '/assets/platform-order.js?v=24', doc)
    if rel_path == lift_hour.FILE:
        doc = lift_terms.controls(doc, False).replace('</body>', '<script src="/assets/lift-hour.js?v=1"></script>\n</body>')
    if rel_path == lift_telescope.FILE:
        doc = lift_telescope.enhance(doc)
    if rel_path in (lift_telescope.FILE, lift_22.FILE, "avtovyshki/index.html", "avtovyshki/28-metrov/index.html"):
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=25", doc)
    if rel_path in (lift_hour.FILE, "avtovyshki/index.html", "avtovyshki/45-metrov/index.html", "avtovyshki/28-metrov/index.html"):
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=26", doc)
    if rel_path in (lift_offroad.FILE, "avtovyshki/45-metrov/index.html"):
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=27", doc)
    if rel_path in ("avtovyshki/18-metrov/index.html", "avtovyshki/50-metrov/index.html"):
        doc = lift_footprint.fields(doc)
        doc = re.sub(r"/assets/platform-quote\.js\?v=\d+", "/assets/platform-quote.js?v=18", doc)
    if rel_path == lift_basket.FILE:
        doc = lift_basket.fields(doc)
        doc = re.sub(r"/assets/platform-quote\.js\?v=\d+", "/assets/platform-quote.js?v=17", doc)
    if rel_path in (lift_basket.FILE, "avtovyshki/index.html", "avtovyshki/28-metrov/index.html",
                    "avtovyshki/32-metrov/index.html", "avtovyshki/50-metrov/index.html"):
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=28", doc)
    if rel_path == mo_lift_delivery.FILE:
        doc = platform_order.enhance(doc, 28, dict(VYSHKI))
        doc = lift_spec.fields(doc)
        doc = doc.replace('id="f-platform-shifts"', 'id="f-platform-shifts" value="1"')
        doc = doc.replace('</form>', '<input type="hidden" id="road-request" data-lift-detail="Расчёт по моим данным"></form>', 1)
        doc = doc.replace('</body>', '<script src="/assets/mo-lift-delivery.js?v=1"></script>\n</body>')
        doc = re.sub(r"/assets/platform-quote\.js\?v=\d+", "/assets/platform-quote.js?v=18", doc)
    if rel_path in (mo_lift_delivery.FILE, "avtovyshki/index.html", "avtovyshki/28-metrov/index.html",
                    "avtovyshki/32-metrov/index.html"):
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=29", doc)
    if rel_path == lift_30.FILE:
        doc = lift_30.enhance(doc)
    if rel_path == lift_35.FILE:
        doc = lift_35.enhance(doc)
    if rel_path == ruza.FILE:
        doc = ruza.enhance(doc)
    if rel_path == egoryevsk.FILE:
        doc = egoryevsk.enhance(doc)
    if rel_path == taldom.FILE:
        doc = taldom.enhance(doc)
    if rel_path == dolgoprudny_lifts.FILE:
        doc = dolgoprudny_lifts.enhance(doc)
    if rel_path == podolsk_lifts.FILE:
        doc = podolsk_gates.enhance(doc)
    if rel_path == sign_platform.FILE:
        doc = sign_platform.enhance(doc)
    if rel_path == lighting.FILE:
        doc = lighting.enhance(doc)
    if rel_path == winter_platform.FILE:
        doc = winter_platform.enhance(doc)
    if rel_path in (sign_platform.FILE, lighting.FILE, winter_platform.FILE, "uslugi/podem-na-kryshu/index.html"):
        doc = re.sub(r'/assets/app\.js\?v=\d+(?:&(?:amp;)?calc=\d+)?', '/assets/app.js?v=19', doc)
    if rel_path == "geo/moskovskaya-oblast/index.html":
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/mo-picker.css?v=3">\n</head>')
        doc = doc.replace('</body>', '<script src="/assets/mo-picker.js?v=16"></script>\n</body>')
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/oz-handoff.css?v=1">\n</head>')
        doc = doc.replace('</body>', '<script src="/assets/oz-handoff.js?v=1"></script>\n</body>')
    if (platform or crane or rel_path in ("avtokrany/index.html", mo_lift_delivery.FILE, lift_16.FILE, lift_20.FILE, lift_22.FILE, lift_24.FILE, lift_25.FILE, lift_30.FILE, lift_35.FILE, lift_high.FILE, lift_telescope.FILE, lift_basket.FILE, lift_hour.FILE, lift_offroad.FILE) or
            (city_root and rel_path.split("/")[1] in LOCAL_AUTOCRANE_PAGES | {"moskva", "moskovskaya-oblast"})):
        doc = re.sub(r'/assets/app\.js\?v=\d+(?:&(?:amp;)?calc=\d+)?', '/assets/app.js?v=18', doc)
    if rel_path == "geo/moskva/index.html":
        doc = local_rental.enhance(doc, "moskva", dict(AVTOKRAN), dict(VYSHKI), "Москва")
    if city_root and rel_path.split("/")[1] in local_rental.PLANS:
        doc = local_rental.enhance(doc, rel_path.split("/")[1], dict(AVTOKRAN), dict(VYSHKI),
                                  next(g[2] for g in GEO if g[0] == rel_path.split("/")[1]))
    if rel_path in {f"geo/{slug}/index.html" for slug in mo_lift_delivery.CITIES}:
        doc = re.sub(r"/assets/local-rental\.js\?v=\d+", "/assets/local-rental.js?v=26", doc)
    long_boom = re.fullmatch(r"avtokrany/strela-(60|70)-metrov/index.html", rel_path)
    if long_boom or rel_path in ("blog/montazh-metallokonstrukciy-avtokranom/index.html",
                                "uslugi/montazh-metallokonstrukciy/index.html"):
        doc = moscow_quote.add_location_fields(doc, area=False)
        doc = re.sub(r'/assets/app\.js\?v=\d+(?:&(?:amp;)?calc=\d+)?', '/assets/app.js?v=20', doc)
    if rel_path in ("blog/montazh-metallokonstrukciy-avtokranom/index.html",
                    "uslugi/montazh-metallokonstrukciy/index.html"):
        doc = steel_example.order(doc)
    if long_boom:
        metres = int(long_boom[1])
        models = [tonnage_model_name(r[0]) for r in STRELA_DATA[metres]["model_examples"]]
        doc = boom_shift.extend_order(doc, models, BOOM_MODEL_CLASSES[metres], dict(AVTOKRAN), metres)
    if rel_path in ("avtokrany/marki/sany/index.html", "avtokrany/strela-70-metrov/index.html"):
        doc = boom_shift.assembly_terms(doc)
    if rel_path == roof_access.FILE:
        doc = roof_access.enhance(doc, dict(VYSHKI))
    if rel_path in ("uslugi/montazh-metallokonstrukciy/index.html", "uslugi/montazh-angara/index.html"):
        doc = doc.replace('/assets/steel-list.js?v=3', '/assets/steel-list.js?v=5')
    if crane or rel_path == "geo/moskovskaya-oblast/index.html":
        if not crane:
            doc = mo_locations.pair_form(doc, dict(VYSHKI))
        doc = mo_locations.route_fields(doc).replace('/assets/app.js?v=18', '/assets/app.js?v=22')
    if (rel_path.startswith(("avtokrany/", "avtovyshki/", "uslugi/")) or
            rel_path in ("kontakty/index.html", "blog/montazh-metallokonstrukciy-avtokranom/index.html",
                         "geo/moskovskaya-oblast/index.html") or
            (city_root and rel_path.split("/")[1] in {r[0] for r in GEO})):
        doc = re.sub(r'/assets/app\.js\?v=\d+(?:&(?:amp;)?calc=\d+)?', '/assets/app.js?v=23', doc)
    if rel_path in {"geo/shchelkovo/index.html", "geo/reutov/index.html"}:
        doc = re.sub(r"/assets/local-rental\.js\?v=\d+", "/assets/local-rental.js?v=28", doc)
    if rel_path == "avtovyshki/28-metrov/index.html":
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=30", doc)
    if rel_path == "avtovyshki/32-metrov/index.html":
        doc = doc.replace('id="platform-clearance"', 'id="platform-clearance" data-show-clearance')
        doc = doc.replace('Свободное место под опоры, м', 'Место для опор слева и справа от оси машины, м')
        doc = doc.replace('placeholder="Размер площадки, препятствия"', 'placeholder="Слева 1,5 до забора, справа 3,5 до бордюра"')
        doc = re.sub(r"/assets/platform-quote\.js\?v=\d+", "/assets/platform-quote.js?v=20", doc)
    if rel_path == "avtokrany/60-tonn/index.html":
        doc = local_dispatch.insert(doc, '<h2 id="strela-42-m">', site_hire.BOOM)
    if rel_path == cabin_move.FILE:
        doc = cabin_move.order(doc)
    if rel_path == "avtokrany/25-tonn/index.html":
        doc = local_dispatch.insert(doc, '<h2 id="chto-soobschit-dlya-raschyota">',
                                    '<p>Переносите бытовку на участке? <a href="/uslugi/ustanovka-bytovki/#dva-vyleta">'
                                    'Как указать расстояния до бытовки и нового основания</a>.</p>')
    if rel_path == "geo/korolev/index.html":
        doc = re.sub(r"/assets/local-rental\.js\?v=\d+", "/assets/local-rental.js?v=27", doc)
        doc = city_lifts.korolev_hours(doc)
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/korolev-lift.css?v=2">\n</head>')
        doc = doc.replace('</body>', '<script src="/assets/korolev-lift.js?v=2"></script>\n</body>')
    access_widget = {
        "geo/shchelkovo/index.html": "schelkovo-times",
        "geo/reutov/index.html": "reutov-compare",
        "geo/solnechnogorsk/index.html": "esipovo",
        "geo/stupino/index.html": "stupino-park",
        "geo/kolomna/index.html": "kolomna-yards",
        "geo/moskovskaya-oblast/index.html": "klin-order",
    }.get(rel_path)
    if access_widget:
        style_version = 2 if access_widget == "reutov-compare" else 1
        doc = doc.replace('</head>', f'<link rel="stylesheet" href="/assets/{access_widget}.css?v={style_version}">\n</head>')
        widget_version = {"reutov-compare": 4, "kolomna-yards": 2}.get(access_widget, 1)
        doc = doc.replace('</body>', f'<script src="/assets/{access_widget}.js?v={widget_version}"></script>\n</body>')
    if rel_path == "geo/chekhov/index.html":
        doc = doc.replace('</body>', '<script src="/assets/chekhov.js?v=1"></script>\n</body>')
    if rel_path in ("uslugi/razgruzka-fur/index.html", container_unloading.FILE):
        marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
        if doc.count(marker) != 1:
            raise ValueError("Проверьте форму разгрузки фур")
        towns = mo_locations.route_places()
        options = "".join(f'<option value="{esc(t)}"></option>' for t in sorted(towns))
        doc = doc.replace(marker, roof_access.field("f-order-area", "Город или посёлок", "Например, Видное",
                                                   ' list="unloading-towns"').lstrip()
                          + f'<datalist id="unloading-towns">{options}</datalist>'
                          + roof_access.field("f-lift-window", "Продолжительность работы крана", "Например, две смены")
                          + marker)
    if rel_path == road_slabs.FILE:
        marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
        towns = sorted(mo_locations.route_places())
        options = "".join(f'<option value="{esc(t)}"></option>' for t in towns)
        doc = doc.replace(marker, roof_access.field("f-order-area", "Город или посёлок", "Например, Подольск",
                                                   ' list="road-towns"').lstrip()
                          + f'<datalist id="road-towns">{options}</datalist>' + marker)
        doc = road_slabs.enhance(doc)
    if rel_path == container_unloading.FILE:
        doc = doc.replace("Что нужно и на какой объект", "Тип контейнера, задача, адрес и дата")
        doc = doc.replace("Техника или задача, адрес и дата", "Например, снять контейнер 40 футов с фуры")
    if rel_path in (roof_access.FILE, "uslugi/razgruzka-fur/index.html", container_unloading.FILE):
        doc = doc.replace('</body>', '<script src="/assets/service-route.js?v=1"></script>\n</body>')
    doc = brand_routes.enhance(doc, rel_path)
    if rel_path == "avtovyshki/18-metrov/index.html":
        marker = '<h2 id="gabarity-18">'
        assert marker in doc
        doc = doc.replace(marker, '<p><a href="/blog/vylet-avtovyshki-18-metrov-nagruzka-v-lyulke/">Как проверить вылет автовышки 18 м при нагрузке 120 кг</a> на примере двух моделей Multitel.</p>' + marker, 1)
    if rel_path == "geo/ramenskoe/index.html":
        marker = '<h2 id="podacha-tehniki-v-ramenskom">'
        assert doc.count(marker) == 1
        doc = doc.replace(marker, '<h3>Как согласовать погрузку контейнера в Раменском</h3><p>Если склад пропускает машины по одной, узнайте у диспетчера КПП, смогут ли кран и контейнеровоз находиться на площадке одновременно. Отметьте на фото, где остановится прицеп и какой стороной к воротам стоят двери контейнера. Для вывоза со склада укажите два времени — когда откроют въезд и когда перевозчик подаст машину.</p><p><a href="/uslugi/razgruzka-konteynerov/#pogruzka-na-konteynerovoz">Как сравнить стоимость погрузки автокраном при подаче контейнеровоза вовремя и с задержкой</a>.</p>'
                          '<p>Если в первый день нужно забрать один контейнер, а остальные грузить на следующий, '
                          '<a href="/uslugi/razgruzka-konteynerov/#pogruzka-na-dva-dnya">рассчитайте аренду крана в Раменском на два дня</a>. '
                          'Укажите отдельно подачу в каждый день и уточните, нужны ли стропальщики на оба выезда.</p>' + marker, 1)
    if rel_path == "geo/dmitrov/index.html":
        marker = '<h2 id="podacha-tehniki-v-dmitrove">'
        assert doc.count(marker) == 1
        doc = doc.replace(marker, '<h3>Автовышка для доступа к дымоходу под Дмитровом</h3><p>Для выезда в СНТ пришлите точку въезда в посёлок и отдельно отметьте калитку или ворота нужного участка. Если дом на склоне, покажите, насколько двор выше проезда. При заказе с улицы этот перепад меняет высоту подъёма. Со стороны двора помехой может оказаться навес сразу за воротами.</p><p><a href="/blog/avtovyshka-dlya-remonta-dymohoda/">Сравните два подъезда к трубе на крыше и подготовьте фото для подбора мини-автовышки</a>.</p>' + marker, 1)
    doc = shifts.yandex_order(doc, rel_path)
    doc = shifts.rental_contacts(doc, rel_path)
    doc = moscow_districts.route_quote(doc, rel_path)

    doc = yard_cranes.enhance(doc, rel_path)
    doc = yard_pair.enhance(doc, rel_path)
    doc = yard_lift.enhance(doc, rel_path)
    if rel_path == facade_ac.FILE:
        doc = facade_ac.enhance(doc)
    doc = ac_entry.enhance(doc, rel_path)
    doc = roof_scope.enhance(doc, rel_path)
    doc = boom56_pair.enhance(doc, rel_path)
    if rel_path == lobnya.FILE:
        doc = lobnya.enhance(doc)
    doc = lobnya_routes.enhance(doc, rel_path)
    doc = at_routes.apply(rel_path, doc)
    doc = reutov_totals.apply(rel_path, doc)
    if rel_path == reutov_cranes.FILE:
        doc = moscow_quote.add_location_fields(doc, "Реутов")
        doc = reutov_cranes.enhance(doc)
    if rel_path == "geo/reutov/index.html":
        doc = doc.replace("Люди и инструмент вместе, кг", "Люди, инструмент и материалы вместе, кг")
        model = "нагрузка в люльке до 300 кг.</p>"
        assert doc.count(model) == 1
        doc = doc.replace(model, model + (
            '<p>Для вывески в Реутове может понадобиться вышка 28 м с люлькой на 350 кг. Например, '
            'двое монтажников в экипировке весят вместе 180 кг, инструмент — 40 кг, материалы — 100 кг. '
            'Получается 320 кг. Это на 20 кг больше предела P 280 CK. '
            'Для другой модели укажите фактическую нагрузку, высоту и расстояние от стоянки до вывески. '
            'Возможность работы, наличие и цену проверим отдельно. '
            '<a href="#order" data-local-mode="lift" data-class="28">Указать нагрузку для подбора вышки</a>.</p>'))
        marker = '<h2 id="korotkaya-podacha">'
        assert doc.count(marker) == 1
        pos = doc.index('</h2>', doc.index(marker)) + 5
        doc = (doc[:pos] + '<p><a href="/geo/reutov/avtokrany/">Сравнить цены автокранов 25, 32 и 50 т в Реутове</a> '
               'и запросить расчёт на одну или две смены с подачей к воротам.</p>' + doc[pos:])
    if rel_path == "avtokrany/25-tonn/index.html":
        marker = '<h2 id="chto-vhodit-v-smetu-po-adresu">'
        assert doc.count(marker) == 1
        pos = doc.index('</h2>', doc.index(marker)) + 5
        doc = (doc[:pos] + '<p>Для разгрузки на востоке от Москвы <a href="/geo/reutov/avtokrany/#smeta">'
               'сравните аренду автокрана в Реутове на 8 часов с тарифом 7+1</a> и уточните условия въезда на склад.</p>' + doc[pos:])
    doc = company_routes.apply(rel_path, doc)
    doc = crane80_routes.apply(rel_path, doc)
    doc = crane120_routes.apply(rel_path, doc)
    doc = lift24_routes.apply(rel_path, doc)
    if rel_path in (lift_24.FILE, "avtovyshki/index.html") or rel_path in lift24_routes.ROUTES:
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=31", doc)
    if rel_path == voskresensk.FILE:
        doc = voskresensk.enhance(doc)
    doc = voskresensk_routes.apply(rel_path, doc)
    if rel_path == naro.FILE:
        doc = naro.enhance(doc)
        doc = re.sub(r'/assets/app\.js\?v=\d+', '/assets/app.js?v=31', doc)
    doc = naro_routes.apply(rel_path, doc)
    if rel_path == bronnitsy.FILE:
        doc = bronnitsy.enhance(doc)
        doc = re.sub(r'/assets/app\.js\?v=\d+', '/assets/app.js?v=32', doc)
    doc = mo_schedule_links.apply(rel_path, doc)
    if guide and guide[1] == "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita":
        marker = '<div class="field" style="margin-top:12px"><label for="f-site-detail">'
        if doc.count(marker) != 1:
            raise ValueError("Проверьте поле ограничений во дворе")
        doc = doc.replace(marker, lift_terms.yard_plan() + marker)
        doc = re.sub(r'/assets/app\.js\?v=\d+', '/assets/app.js?v=30', doc)
    doc = offroad_quotes.apply(rel_path, doc)
    doc = trees_access.apply(rel_path, doc)
    doc = trees_routes.apply(rel_path, doc)
    if rel_path == "geo/solnechnogorsk/index.html":
        doc = re.sub(r"/assets/local-rental\.js\?v=\d+", "/assets/local-rental.js?v=29", doc)
    if rel_path == lift_offroad.FILE:
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=32", doc)
    if rel_path in lift_35.PAGES:
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=33", doc)
    if rel_path in ("avtovyshki/index.html", lift_22.FILE):
        doc = re.sub(r"/assets/platform-quote\.js\?v=\d+", "/assets/platform-quote.js?v=19", doc)
    if rel_path in ("avtovyshki/index.html", lift_22.FILE, lift_telescope.FILE, "avtovyshki/21-metrov/index.html"):
        doc = re.sub(r"/assets/platform-order\.js\?v=\d+", "/assets/platform-order.js?v=34", doc)
    if rel_path == container_unloading.FILE:
        doc = container_days.enhance(doc, dict(AVTOKRAN)[25])
    doc = access_routes.apply(rel_path, doc)
    doc = ballast_70.apply(rel_path, doc)
    doc = basket_40.apply(rel_path, doc)
    doc = order_privacy.protect(doc)
    if rel_path == voskresensk.FILE:
        doc = doc.replace('/assets/app.js?v=24', '/assets/app.js?v=29')
    if rel_path == company_hire.FILE:
        doc = doc.replace('/assets/app.js?v=24', '/assets/app.js?v=28')
        doc = doc.replace('</body>', '<script src="/assets/company-calc.js?v=1"></script>\n</body>')
    if rel_path in (lobnya.FILE, chassis_hire.SLUG + '/index.html'):
        doc = doc.replace('/assets/app.js?v=24', '/assets/app.js?v=27')
    if rel_path in {f"geo/{slug}/index.html" for slug in shifts.WITH_LOCAL}:
        doc = doc.replace('/assets/app.js?v=24', '/assets/app.js?v=26')
    if rel_path in (roof_access.FILE, "uslugi/montazh-angara/index.html", "uslugi/montazh-metallokonstrukciy/index.html",
                    "blog/montazh-ktp-kranom/index.html"):
        steel_version = 9 if rel_path == "blog/montazh-ktp-kranom/index.html" else 12
        if rel_path in ("uslugi/montazh-metallokonstrukciy/index.html", "uslugi/montazh-angara/index.html"):
            steel_version = 13
        doc = re.sub(r'/assets/steel-list\.js\?v=\d+', f'/assets/steel-list.js?v={steel_version}', doc)
        doc = doc.replace('/assets/app.js?v=24', '/assets/app.js?v=25')
    if rel_path == mytishchi_drive.FILE:
        doc = mytishchi_drive.enhance(doc)
    doc = podolsk_lifts.apply(rel_path, doc)
    if rel_path in east_hire.PAGES or rel_path == "geo/ramenskoe/index.html":
        pos = doc.index("</table>", doc.index('id="ceny-avtovyshek"')) + len("</table>")
        doc = doc[:pos] + local_rental.extra_lift_choices(rel_path.split("/")[1]) + doc[pos:]
    if rel_path in east_hire.PAGES:
        doc = east_hire.enhance(doc, rel_path.split("/")[1], dict(AVTOKRAN)[25])
        doc = re.sub(r"/assets/local-rental\.js\?v=\d+", "/assets/local-rental.js?v=29", doc)
    doc = local_dispatch.apply(rel_path, doc)
    doc = shchelkovo_lift.apply(rel_path, doc)
    lift_price = dict(VYSHKI)[28]
    doc = city_facade.apply(rel_path, doc, money(lift_price, estimate=True), money(2 * lift_price, estimate=True))
    if rel_path == city_facade.REU:
        doc = doc.replace('/assets/local-rental.js?v=29', '/assets/local-rental.js?v=30')
    if rel_path == "avtovyshki/28-metrov/index.html":
        doc = doc.replace("</body>", '<script defer src="/assets/window-height.js?v=1"></script></body>')
    if rel_path in ("geo/reutov/index.html", "geo/ramenskoe/index.html", "geo/lyubercy/index.html",
                    "geo/moskva/index.html", lift_16.FILE, lift_22.FILE, lift_35.FILE,
                    "avtokrany/60-tonn/index.html", "blog/kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita/index.html",
                    roof_access.FILE, "uslugi/montazh-metallokonstrukciy/index.html",
                    "blog/skolko-stoit-arenda-krana/index.html", "blog/montazh-metallokonstrukciy-avtokranom/index.html",
                    cabin_move.FILE, "geo/pushkino/index.html",
                    "manipulyatory/index.html", "geo/korolev/index.html", klin.FILE,
                    "avtovyshki/index.html", "avtovyshki/32-metrov/index.html",
                    "avtovyshki/21-metrov/index.html", "avtovyshki/30-metrov/index.html",
                    hire_request.FILE, "blanki-zayavok/index.html", "blog/dogovor-arendy-spectehniki-s-ekipazhem/index.html",
                    "avtovyshki/moskovskaya-oblast/index.html", brand_quotes.FILE, "avtokrany/index.html", "avtokrany/50-tonn/index.html", "avtovyshki/50-metrov/index.html",
                    "avtokrany/marki/sany/index.html", "avtokrany/marki/xcmg/index.html", "avtokrany/marki/zoomlion/index.html",
                    two_machines.FILE, "uslugi/index.html", "blog/kran-dlya-ustanovki-bilborda/index.html",
                    "blog/kran-dlya-montazha-opor-osveshheniya/index.html",
                    city_facade.SIGN, *unload_lot.FILES, container_unloading.FILE, f"blog/{slab_order.SLUG}/index.html", f"blog/{cable_hire.SLUG}/index.html"):
        doc = local_dispatch.insert(doc, '  <form class="form" id="orderForm"', '  ' + local_dispatch.FORM + "\n")
    doc = lift_compare28.enhance(rel_path, doc)
    doc = hire_request.enhance(rel_path, doc)
    doc = lift_options.enhance(rel_path, doc, dict(VYSHKI))
    doc = basket_40.enable_selector(rel_path, doc)
    doc = brand_quotes.enhance(rel_path, doc)
    doc = two_machines.enhance(rel_path, doc)
    if rel_path == reutov_cranes.FILE:
        doc = doc.replace("/assets/app.js?v=24", "/assets/app.js?v=193")
    if rel_path in unload_lot.FILES:
        doc = local_dispatch.insert(doc, '<div class="field"><label for="f-lift-mass">', unload_lot.DETAIL)
        doc = local_dispatch.insert(doc, '</body>', '<script src="/assets/unload-lot.js?v=1"></script>')
    out = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(doc)
    return canonical

def money(p, *, estimate=False):
    if not p:
        return "под запрос"
    amount = format(p, ",d").replace(",", " ")
    return "%s ₽" % amount if estimate else "от %s ₽" % amount

# Поисковые ассистенты, которым нужен именной блок Allow.
#
# Формально «User-agent: *» их и так пускает, и сегодня эти блоки ничего не
# меняют. Смысл в другом: когда в шаблон однажды добавят общий Disallow —
# скрытый раздел, стенд, что угодно, — именные блоки продолжат действовать,
# и канал ответов ассистентов не отключится молча вместе с ним. Обычную
# органику такая ошибка не задевает, поэтому замечают её очень нескоро.
#
# Это боты ПОИСКА (показывают ссылку на источник в ответе), а не краулеры
# обучающих выборок: GPTBot, ClaudeBot, CCBot сюда намеренно не входят —
# пускать их или нет, решает владелец, и по умолчанию за него это не решается.
AI_SEARCH_BOTS = [
    "OAI-SearchBot",        # ответы ChatGPT со ссылками
    "PerplexityBot",        # Perplexity
    "Claude-SearchBot",     # поиск Claude
    "YandexAdditionalBot",  # быстрые ответы и Алиса
    "YandexAdditional",
]

import fleet_estimate
import confirmed_shifts as shifts
import east_requests


def pricing_md():
    """/pricing.md — машиночитаемый прайс для AI-агентов (ChatGPT/Claude/
    Perplexity и т.п., см. скилл ai-seo). Генерируется из тех же таблиц, что
    и сам сайт (AVTOKRAN/VYSHKI/MANIP/EKSK/SAMOSVAL/TASKS, все уже прошли
    price_adj() — см. _apply_price_drift выше), поэтому никогда не расходится
    с ценами на живых страницах. Раньше это был статический файл — если
    редактируешь структуру/тон текста, редактируй эту функцию, а не
    pricing.md напрямую: он перезаписывается каждым build_pages.py."""
    def rub(p):
        return "%s ₽" % format(p, ",d").replace(",", " ") if p else "цена под запрос"

    TASK_BY_SLUG = {t[0]: t for t in TASKS}

    def task_row(slug, name, machine, note=""):
        t = TASK_BY_SLUG[slug]
        if not name.startswith("["):
            name = f"[{name}](/uslugi/{slug}/)"
        price_cell = rub(t[5]) + (" за смену машины" if t[5] else "") + (" " + note if note else "")
        return "| %s | %s | %s |" % (name, machine, price_cell)

    lines = []
    lines.append("# КРАН365 — стоимость аренды спецтехники в Москве и Московской области\n")
    lines.append(
        f"КРАН365 подтвердил две ставки {shifts.DATE_RU} года. Смена 8 часов с оператором и топливом "
        f"стоит {rub(shifts.PRICES[shifts.CRANE])} для дорожного автокрана 25 т и "
        f"{rub(shifts.PRICES[shifts.LIFT])} для автовышки 28 м. Подачу рассчитываем отдельно по адресу. "
        "Наличие на нужную дату, доплаты и НДС уточняйте при заказе.\n"
    )
    lines.append(f"[Прайс для печати (PDF)]({shifts.SHEET}) — стоимость одной, двух и трёх смен автокрана 25 т и автовышки 28 м без подачи.\n")
    lines.append(f"Остальные суммы — расчётные ориентиры КРАН365 от {PRICE_UPDATED_HUMAN} года. "
                 "Продолжительность смены для других классов уточняйте до заказа.\n")
    lines.append("Прайсы для Excel — [все группы техники](/kran365-prices.csv), "
                 "[автокраны](/kran365-avtokrany.csv) и [автовышки](/kran365-avtovyshki.csv). "
                 "В CSV пустое поле ставки означает расчёт по запросу.\n")
    lines.append("## Автокраны\n")
    lines.append(
        "В [каталоге автокранов с оператором](/avtokrany/) можно выбрать класс по грузоподъёмности. "
        "В ориентир за смену входят работа крановщика и топливо. Подачу рассчитываем отдельно.\n"
    )
    lines.append("Для [автокрана 14 т](/avtokrany/#avtokran-14-tonn) ставка и подача по запросу. "
                 "Если 14 т весит сам груз, для подбора нужны масса с оснасткой и рабочие вылеты.\n")
    for tonnes, price in AVTOKRAN:
        estimate = f"от {rub(price)} за смену" if price else "стоимость смены по заявке"
        if tonnes == 25:
            estimate = f"{rub(price)} за 8 часов для дорожного крана"
        lines.append(f"- [Автокран {tonnes} т](/avtokrany/{tonnes}-tonn/) — {estimate}.")
        if tonnes == 25:
            lines[-1] += " Для [вездехода 25 т с приводом 6×6](/avtokrany/25-tonn/#avtokran-vezdehod-25-t-6x6) ставка и подача по запросу."
    lines.append("- [Автокраны-вездеходы 6×6 и 8×8](/avtokrany/vezdehod/) — смена, подача и переезды между точками по запросу.")
    lines.append(crane_160.SUMMARY)
    lines.append("- [Автокран 80 т](/avtokrany/80-tonn/) — по запросу. SANY STC800T5 и STC800, Grove GMK4080-3 и GMK4080L. Основные стрелы 48,5–60 м. [Сравнить доставку противовеса](/avtokrany/80-tonn/#ballast-80).")
    lines.append("- [Автокран 120 т](/avtokrany/120-tonn/) — по запросу. SANY STC1200T5 со стрелой 70 м и Liebherr LTM 1120-4.1 до 66 м. [Сравнить смену 7+1 и 8 рабочих часов](/avtokrany/120-tonn/#smeta-120).")
    lines.append("- [Автокран 35 т](/avtokrany/35-tonn/) — стоимость смены и подачи по заявке. Сравнение стрел 33,2 и 41 м.")
    lines.append(
        "\nДля расчёта ориентиров использовано [коммерческое предложение «Арконы» от 19 марта 2026 года]"
        "(/arkona-price-list-2026-03-19.md). В архиве ставки указаны по конкретным комплектациям. "
        "В каталоге КРАН365 опубликованы расчётные суммы по классам. "
        "При заказе уточните модель, длину стрелы, условия оплаты и учёт НДС.\n"
    )
    lines.append("- [Рассчитать одну или несколько смен](/avtokrany/#raschyot-odnoy-ili-neskolkih-smen).")
    lines.append("- [Подача к рабочему въезду в Москве](/geo/moskva/#podacha-tehniki-v-moskve).")
    lines.append("- [Как рассчитывается подача автокрана за МКАД](/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta).")
    lines.append("- [Из чего складывается смета и как сверять цены](/blog/skolko-stoit-arenda-krana/).")
    lines.append("- [Выбор автокрана по длине стрелы](/avtokrany/#arenda-avtokrana-po-dline-strely).\n")

    lines.append("## Автовышки\n")
    lines.append(
        "В [каталоге автовышек](/avtovyshki/) можно подобрать высоту и запросить подачу по адресу. "
        "В ориентир за смену входят работа оператора и топливо. Подачу и доплаты считаем отдельно. "
        "Суммы за две смены приведены для случая, когда ставка не меняется.\n"
    )
    lines.append("| Класс автовышки | 1 смена | 2 смены |")
    lines.append("| --- | --- | --- |")
    for height, rate in VYSHKI:
        one = f"от {rub(rate)}" if rate else "По запросу"
        two = f"от {rub(2 * rate)}" if rate else "По запросу"
        if height == 28:
            one, two = f"{rub(rate)} за 8 часов", rub(2 * rate)
        lines.append(f"| [Автовышка {height} м](/avtovyshki/{height}-metrov/) | {one} | {two} |")
    lines.append(
        "\nЦена и наличие [автовышек 15 и 16 м](/avtovyshki/16-metrov/), [20 м](/avtovyshki/20-metrov/), [22 м](/avtovyshki/22-metra/), [24 м с подбором по вылету](/avtovyshki/24-metra/), [25 м со сравнением смет](/avtovyshki/25-metrov/), [30 м](/avtovyshki/30-metrov/), [35 м с проверкой нагрузки и вылета](/avtovyshki/35-metrov/), [60 и 70 м](/avtovyshki/#avtovyshka-vyshe-50-m) уточняются по заявке. Укажите требуемый класс, высоту точки работы и высоту пола люльки.\n"
        "\n[Автовышка-вездеход 4×4 и 6×6](/avtovyshki/vezdehod/). Цена, наличие и подача по запросу. Сравнение ГАЗ и КАМАЗ, расчёт расстояния в плане. [Сравнение двух смет с подачей и доплатой за часы](/avtovyshki/vezdehod/#smeta-vezdehod).\n"
        "\n[Автовышка 45 м на КАМАЗ-43118 6×6](/avtovyshki/45-metrov/#kamaz-45). Габариты АГП-45Т и ML-45. Для шасси 6×6 цена и наличие по запросу.\n"
        "\n[Автовышка на час](/avtovyshki/na-chas/). Минимальная оплата и подача по запросу. Ставка за смену не определяет цену короткого выезда.\n"
        "\n[Сравнить 18 и 21 м для двух точек](/avtovyshki/18-metrov/#smena-18-21). Для [автовышки 50 м](/avtovyshki/50-metrov/#opory-50) укажите габариты въезда и площадки. Ставка и подача 50 м по запросу.\n"
        "\n" + lift_high.SUMMARY + "\n" +
        "\n" + mo_lift_delivery.SUMMARY + "\n" +
        "\n[Автовышка с большой или поворотной люлькой](/avtovyshki/s-lyulkoy/). Смену и подачу рассчитываем по заданию. Укажите размер, поворот, нагрузку и вылет.\n"
        "\n[Телескопическая автовышка](/avtovyshki/teleskopicheskaya/). Тип стрелы обязателен — цена и наличие по запросу. Подача отдельно.\n"
        "\n[Сравнение смены 28 м с тарифом 7+1](/avtovyshki/28-metrov/#smena-28). Калькулятор учитывает подачу за весь заказ и доплату за восьмой час работы в каждую смену 7+1.\n"
        "\nЕсли вышка нужна на несколько часов, [укажите время работы](/avtovyshki/#order) "
        "и запросите минимальную оплату. Для нескольких выездов уточните стоимость каждого. "
        "До заказа согласуйте длительность смены, переработку и [условия по НДС и документам]"
        "(/avtovyshki/#avtovyshka-dlya-organizacii).\n"
    )

    lines.append(f"В [Клину](/geo/klin/) вышка 28 м стоит {local_rental.rub(shifts.PRICES[shifts.LIFT])} за 8 часов с оператором и топливом. Подача отдельно. [Сравнение графиков на 7 и 8 часов](/geo/klin/#grafik).")
    lines.append("В [Троицке, Новая Москва](/geo/troitsk/#grafik) можно рассчитать график крана и вышки у общих ворот. Одна смена дорожного автокрана 25 т и одна смена вышки 28 м вместе стоят 45 180 ₽ без подачи. В каждую смену входят 8 часов работы с оператором и топливо.\n")
    lines.append("В [Зеленограде](/geo/zelenograd/#ceny) одна смена дорожного автокрана 25 т и две смены автовышки 28 м стоят 66 480 ₽ без подачи. Каждая смена длится 8 часов, оператор и топливо включены.\n")
    lines.append(company_hire.PRICE_LINE + "\n")
    lines.append(f"В [Наро-Фоминске]({naro.URL}#ceny) по одной смене автокрана 25 т и автовышки 28 м стоит {naro.rub(naro.CRANE + naro.LIFT)}. Каждая машина работает 8 часов с оператором и топливом. Подача и доплаты отдельно. [Сравнить время приезда]({naro.URL}#grafik).")
    lines.append(f"В [Воскресенске]({voskresensk.URL}#ceny) автовышка 28 м стоит {voskresensk.rub(voskresensk.LIFT)}, дорожный автокран 25 т — {voskresensk.rub(voskresensk.CRANE)} за 8 часов с оператором и топливом без подачи. [Сравнить 7+1 и 8 часов для двух адресов]({voskresensk.URL}#grafik).")
    lines.append(f"В [Лобне]({lobnya.URL}#ceny) дорожный автокран 25 т стоит {lobnya.rub(lobnya.CRANE)}, вышка 28 м — {lobnya.rub(lobnya.LIFT)} за 8 часов с оператором и топливом без подачи. [План работы на двух фасадах]({lobnya.URL}#dva-fasada).\n")
    lines.append(f"[Аренда вышки в Долгопрудном]({dolgoprudny_lifts.URL}). Вышка 28 м — {mo_locations.rub(dolgoprudny_lifts.RATE)} за 8 часов с оператором и топливом без подачи. [Расчёт времени на светильники]({dolgoprudny_lifts.URL}#dva-chasa). Короткий выезд по запросу.\n")
    lines.append("В [Долгопрудном](/geo/dolgoprudny/#ceny) можно рассчитать две подачи для разгрузки и монтажа в разные дни. Ставку полноприводной автовышки 32 м уточняйте отдельно.\n")
    lines.append("Для [выезда в Рузский округ](/geo/ruza/#ceny) сравните стоимость одной и двух смен "
                 "вышек 18, 21 и 28 м. Стоимость подачи зависит от населённого пункта и конкретного въезда.\n")
    lines.append(f"В [Бронницах]({bronnitsy.URL}#ceny) по одной смене дорожного автокрана 25 т и автовышки 28 м стоят вместе {bronnitsy.rub(bronnitsy.CRANE + bronnitsy.LIFT)}. В каждую смену входят 8 часов с оператором и топливом. Подача каждой машины отдельно.\n")
    lines.append(f"В [Реутове]({reutov_cranes.URL}) дорожный автокран 25 т стоит {mo_locations.rub(shifts.PRICES[shifts.CRANE])} за 8 часов работы с машинистом и топливом без подачи. [Как сравнить сметы на 8 часов и 7+1]({reutov_cranes.URL}#smeta).")
    lines.append(f"В [Егорьевске]({egoryevsk.URL}) автовышка 28 м за 8 часов с оператором и топливом стоит {mo_locations.rub(dict(VYSHKI)[28])}. Подача отдельно. [График работы у склада]({egoryevsk.URL}#okna).")
    lines.append(f"В [Талдомском округе]({taldom.URL}#marshrut) одна смена автовышки 28 м стоит {mo_locations.rub(dict(VYSHKI)[28])}, две — {mo_locations.rub(2 * dict(VYSHKI)[28])}. В смене 8 часов с оператором и топливом. Подачу и условия переезда между адресами согласуют отдельно.\n")
    lines.append(f"[Автовышка в Подольске]({podolsk_lifts.URL}#ceny). Класс 28 м — {mo_locations.rub(podolsk_lifts.RATE)} за 8 часов с оператором и топливом без подачи. [Рассчитать ожидание у вторых ворот]({podolsk_lifts.URL}#okna-ramp).\n")
    lines.append(f"[Две смены автокрана 25 т в Мытищах](/geo/mytishchi/#podacha-mytishchi) — {mo_locations.rub(2 * shifts.PRICES[shifts.CRANE])} за две смены по 8 часов с машинистом и топливом. Подача, проезд и стоянка по смете.\n")
    lines.append('В [Химках](/geo/himki/#razgruzka-vashutinskoe) и [Балашихе](/geo/balashiha/#kirpich-balashiha) дорожный автокран 25 т стоит 23 880 ₽, автовышка 28 м — 21 300 ₽. В каждую ставку входят 8 часов с оператором и топливо. Подачу рассчитываем отдельно по адресу и времени въезда.\n')
    lines.append("## Манипуляторы (кран-борт)\n")
    lines.append("- Классы 3–15 т относятся к номиналу стрелы. Борт, платформу и допустимую нагрузку на вылете уточняют по конкретной машине.")
    lines.append("- Опубликованные ориентиры за смену: " + ", ".join("%d т — %s" % (t, rub(p)) for t, p in MANIP))
    lines.append("- Для класса 7 т основой расчёта стала ставка %s из архивного прайса «Арконы» от %s." %
                 (rub(MANIP_REFERENCE_PRICE), MANIP_REFERENCE_DATE))
    lines.append("- Суммы для 3, 5, 8 и 10 т — расчётные ориентиры сайта. Действующую ставку, подачу, доплаты и продолжительность смены уточняйте по заявке.")
    lines.append(f"- [Доставка и монтаж с автовышкой]({SITE}/manipulyatory/#s-lyulkoy). Для удержания груза и работы монтажников одновременно нужны разные машины. Расчёт на объекте в [Королёве]({SITE}/geo/korolev/#montazh-u-ceha).")
    lines.append("- Подробнее: %s/manipulyatory/ · класс 5 т и состав сметы: %s/manipulyatory/5-tonn/#stoimost-smeny-i-perevozki · класс 7 т: %s/manipulyatory/7-tonn/\n" % (SITE, SITE, SITE))

    lines.append("## Экскаваторы и погрузчики\n")
    lines.append("- Мини, колёсные, гусеничные, экскаваторы-погрузчики — от %s/смена" % rub(EKSK[0][3]))
    lines.append("- " + ", ".join("%s — %s" % (n, rub(p)) for _, n, _, p in EKSK))
    lines.append("- Опубликованные ориентиры за смену с оператором и топливом основаны на классах из архивного прайса Арконы. Подачу, навесное оборудование и продолжительность смены согласуем отдельно.")
    lines.append("- Подробнее: %s/ekskavatory/\n" % SITE)

    lines.append("## Самосвалы\n")
    lines.append("- Кузов 10–20 м³, вывоз грунта и мусора — от %s/смена" % rub(SAMOSVAL[0][3]))
    lines.append("- По объёму: " + ", ".join("%s — %s" % (n, rub(p)) for _, n, _, p in SAMOSVAL))
    lines.append("- Подробнее: %s/samosvaly/\n" % SITE)

    lines.append("## Тралы и негабарит\n")
    lines.append("- Низкорамный трал 20 т — ориентир от %s за смену. Перевозку крана рассчитываем по транспортной ведомости и маршруту." % rub(TYPE_BY_SLUG["traly"]["price"]))
    lines.append("- Подробнее: %s/traly/\n" % SITE)

    lines.append("## Гусеничные краны\n")
    model, source = TYPE_BY_SLUG["gusenichnye-krany"]["reference"]
    lines.append("- Рыночный пример: от %s за смену %s по открытому прайсу %s. Перебазировка, сборка и разборка рассчитываются по объекту."
                 % (rub(TYPE_BY_SLUG["gusenichnye-krany"]["price"]), model, source))
    lines.append("- Подробнее: %s/gusenichnye-krany/\n" % SITE)

    lines.append("## Башенные краны\n")
    model, source = TYPE_BY_SLUG["bashennye-krany"]["reference"]
    lines.append("- Рыночный пример: от %s в месяц для %s по открытому прайсу %s. Доставка, монтаж, демонтаж и работа машиниста уточняются отдельно."
                 % (rub(TYPE_BY_SLUG["bashennye-krany"]["price"]), model, source))
    lines.append("- Подробнее: %s/bashennye-krany/\n" % SITE)

    lines.append("## МТЗ и коммунальная техника\n")
    lines.append("- МТЗ с дорожной щёткой — %s/смена" % rub(TASK_BY_SLUG["uborka-snega-mtz"][5]))
    lines.append("- Подробнее: %s/uslugi/uborka-snega-mtz/\n" % SITE)

    lines.append("## Другая спецтехника (партнёрская сеть)\n")
    lines.append(
        "Ориентир за смену, если он опубликован, относится к конкретной категории или модели. "
        "Доступность, подачу, комплектацию и период аренды уточняем по заявке. "
        "[Каталог техники](/).\n"
    )
    lines.append(
        "[Мостовые](/mostovye-krany/), [портальные](/portalnye-krany/), [кран-балки](/kran-balki-konsolnye-krany/) "
        "и [железнодорожные краны](/zheleznodorozhnye-krany/) рассчитываем по задаче и условиям объекта.\n"
    )

    lines.append("[Вездеходные краны Rough Terrain](/vezdehodnye-krany/): аренду, перебазировку и комплектацию рассчитываем по объекту.\n")
    lines.append("[Пневмоколёсные краны](/pnevmokolesnye-krany/) и [краны All Terrain на спецшасси](/krany-na-spetsshassi-all-terrain/): смену, подачу и комплектацию рассчитываем по модели, маршруту и задаче.\n")
    lines.append("[Козловые краны](/kozlovye-krany/): смета аренды, доставки и монтажа по сроку, грузу и площадке. "
                 "Для рельсового крана нужны данные пути. Для [мобильной рамы](/kozlovye-krany/#mobilnye-kozlovye-krany-bez-relsov) "
                 "укажите свободную ширину, высоту и состояние пола.\n")
    lines.append("[Аренда KATO 25 и 35 т](/avtokrany/marki/kato/#smeta-kato). Ставка и минимум смен по запросу. Для сравнения предложений укажите число смен по графику, минимум по договору, доставку, вывоз и доплаты.\n")
    lines.append("[Короткобазные городские краны](/korotkobaznye-gorodskie-krany/): аренду и подачу рассчитываем по выбранной модели, маршруту и месту установки.\n")
    lines.append("[Паукообразные мини-краны](/mini-krany-paukoobraznye/): цену подтверждаем после проверки проезда, площадки, рабочего вылета и способа доставки.\n")
    lines.append("## Услуги под задачу\n")
    lines.append("[Расчёт по сменам сразу для нескольких машин](/uslugi/#smeta-na-tehniku). "
                 "Подача, доплаты и итог за работы по объекту рассчитываются отдельно.\n")
    lines.append("| Услуга | Техника | Условия расчёта |")
    lines.append("|---|---|---|")
    lines.append(task_row("montazh-angara", "[Монтаж ангара](/uslugi/montazh-angara/)", "автокран с оператором",
                          "(смены, подача и согласованный состав работ)"))
    lines.append(task_row("ustanovka-bytovki", "[Установка бытовки](/uslugi/ustanovka-bytovki/)",
                          "манипулятор или автокран", f"(перевозка по маршруту или [перестановка на участке]({cabin_move.URL}#perestanovka). Дорожный 25 т — {cabin_move.RATE} за 8 ч с машинистом и топливом без подачи и перевозки)"))
    lines.append(task_row("podem-na-kryshu", "[Подъём оборудования на кровлю](/uslugi/podem-na-kryshu/)",
                          "автокран по рабочему вылету", "(смена, подача и согласованный состав работ)"))
    lines.append(f"| [Заявка к договору аренды]({hire_request.URL}) | автовышка 28 м или дорожный автокран 25 т | 21 300 ₽ или 23 880 ₽ за 8 часов соответственно, подача отдельно |")
    lines.append(f"| [Сравнение SANY, XCMG и Zoomlion]({brand_quotes.URL}) | автокраны 25 и 50 т | цена каждой модели и подача по запросу |")
    lines.append(f"| [Автокран и автовышка на один объект]({two_machines.URL}) | дорожный кран 25 т и вышка 28 м с операторами и топливом | {two_machines.BOTH} за 8 часов каждой машины без подачи |")
    lines.append(f"| [Вышка для монтажа кондиционеров]({facade_ac.URL}) | 28 м для вашей бригады, с оператором и топливом | {facade_ac.LIFT} за 8 часов без подачи и монтажа |")
    lines.append(f"| [Автокран для укладки дорожных плит]({road_slabs.URL}) | дорожный 25 т с машинистом и топливом при подтверждении подбора | {road_slabs.rub(shifts.PRICES[shifts.CRANE])} за 8 часов без подачи и доплат |")
    lines.append("| [Разгрузка контейнеров 20 и 40 футов](/uslugi/razgruzka-konteynerov/) | автокран с оператором | По смете с учётом массы, вылета и подачи |")
    lines.append(task_row("razgruzka-fur", "[Разгрузка фур](/uslugi/razgruzka-fur/)", "манипулятор или автокран",
                          "(смена, подача, ожидание и согласованный состав работ)"))
    lines.append(task_row("montazh-metallokonstrukciy", "[Монтаж металлоконструкций](/uslugi/montazh-metallokonstrukciy/)",
                          "автокран с оператором", "(смены, подача и согласованный состав работ)"))
    lines.append(task_row("ustanovka-septika", "[Подача и установка септика](/uslugi/ustanovka-septika/)",
                          "манипулятор или автокран", "(перевозка и подъём по согласованной задаче)"))
    lines.append(task_row("ustanovka-stolbov", "Установка столбов и опор", "вездеход с КМУ, шнек 150–250 мм"))
    lines.append(task_row("takelazhnye-raboty", "[Такелажные работы](/uslugi/takelazhnye-raboty/)",
                          "кран и такелажная оснастка по маршруту", "(по этапам и согласованному составу работ)"))
    lines.append(task_row("demontazh-zdaniy", "Демонтаж зданий", "экскаватор + самосвалы"))
    lines.append(task_row("vyvoz-grunta", "[Вывоз грунта](/uslugi/vyvoz-grunta/)", "экскаватор и самосвалы по объёму грунта"))
    lines.append(task_row("vyvoz-snega", "[Вывоз снега с погрузкой](/uslugi/vyvoz-snega/)", "погрузчик, самосвалы и приём снега"))
    lines.append(task_row("uborka-snega-mtz", "Уборка снега трактором МТЗ", "МТЗ-82 с дорожной щёткой"))
    lines.append("")
    lines.append("Все услуги: %s/uslugi/\n" % SITE)

    lines.append("## География и модель работы\n")
    lines.append(
        "Москва и Московская область — основная зона работы. Подачу подтверждаем по адресу, дате и виду техники. "
        "В других регионах аренду организуем через партнёров, цену и срок перебазировки согласуем отдельно.\n"
    )

    lines.append("## Контакты\n")
    lines.append("- Телефон: +7 (905) 553-58-69")
    lines.append("- Telegram: https://t.me/usdctrc2o")
    lines.append("- WhatsApp: https://wa.me/79055535869")
    lines.append(f"- Адрес офиса: {fix_schema.OFFICE_ADDRESS['postalCode']}, Москва, проспект Андропова, 10")
    lines.append("- Приём заявок: круглосуточно")

    return "\n".join(lines) + "\n"


def robots_txt():
    lines = ["User-agent: *", "Allow: /", ""]
    for bot in AI_SEARCH_BOTS:
        lines += ["User-agent: %s" % bot, "Allow: /", ""]
    lines.append("Sitemap: %s/sitemap.xml" % SITE)
    # llms.txt — не официальная директива robots.txt, но многие AI-краулеры
    # (и генераторы вроде llmstxt.org) уже проверяют этот путь по конвенции —
    # см. скилл ai-seo. Не вредит, если краулер её не понимает.
    lines.append("# llms.txt: %s/llms.txt" % SITE)
    return "\n".join(lines) + "\n"


# Заголовки статей, которые сами по себе длиннее лимита выдачи. Автоматическая
# обрезка ставит многоточие и съедает конец фразы — в выдаче это выглядит как
# оборванная мысль. Для таких статей <title> задан вручную и собран из тех же
# слов, что и заголовок, без новых утверждений. <h1> остаётся полным.
BLOG_TITLE_SHORT = {
    "yamobur-burilno-kranovaya-mashina-zadachi-raschet": "Для каких задач берут ямобур и сколько стоит смена",
    "razgruzka-fury-manipulyatorom": "Как заказать разгрузку фуры манипулятором и узнать цену",
    "arenda-ekskavatora-pogruzchika": "Когда нужен экскаватор-погрузчик и от чего зависит цена",
    "dogovor-arendy-spectehniki-s-ekipazhem": "Что проверить в договоре аренды спецтехники с экипажем",
    "kran-u-lep-ohrannaya-zona": "Работа крана у ЛЭП и расстояние до проводов",
    "zayavki-na-tehniku-teryayutsya-v-chatah": "Как согласовать заявку на кран или манипулятор в чате",
    "avtovyshka-spil-vysokih-derevev": "Автовышка для обрезки деревьев в Москве — цены аренды",
    "evakuaciya-spectehniki-manipulyatorom": "Эвакуация спецтехники манипулятором с объекта",
    "uborka-snega-pogruzchikom-dvor": "Как выбрать погрузчик для уборки снега во дворе дома",
    "razreshenie-na-manipulyator-moskva": "Когда нужен ордер ОАТИ для работы манипулятора в Москве",
    "arenda-krana-bez-ekipazha": "Можно ли арендовать автокран без экипажа? Цена с машинистом",
    "kran-ili-manipulyator-dlya-kolec-septika": "Кран или манипулятор для установки колец септика",
    "kran-dlya-zameny-lifta-kapremont": "Как подобрать кран для замены лифта при капремонте",
    "kran-dlya-montazha-blochno-modulnoy-kotelnoy": "Как выбрать кран для монтажа блочно-модульной котельной",
    "kran-dlya-montazha-itp": "Манипулятор или автокран для монтажа теплового пункта",
    "kran-dlya-montazha-bashni-rozhnovskogo": "Как выбрать кран для монтажа башни Рожновского",
    "mini-ekskavator-ili-ekskavator-pogruzchik": "Что арендовать — мини-экскаватор или экскаватор-погрузчик?",
    "kran-u-teplotrassy-ohrannaya-zona": "Кран у теплотрассы — охранная зона и согласование работ",
    "strahovanie-opo-arendodatelya-krana-chto-proverit": "Страхование ОПО при аренде крана — что проверить в полисе",
    "yamobur-i-kran-u-metro-moskva-tehnicheskaya-zona": "Кран и ямобур рядом с метро в Москве — согласование работ",
    "avtogreyder-ili-buldozer-dlya-ploshchadki": "Автогрейдер или бульдозер для планировки участка?",
    "ekskavator-i-yamobur-u-vodoprovoda-i-kanalizacii": "Экскаватор и ямобур у водопровода и канализации",
    "gruntovyy-katok-12-ili-18-tonn-chto-vybrat": "Грунтовый каток 12 или 18 тонн для уплотнения основания?",
    "order-oati-na-zemlyanye-raboty-moskva-ekskavator": "Нужен ли ордер ОАТИ на земляные работы в Москве?",
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": "Кран в стеснённых условиях — ППР и координатная защита",
    "kto-otvechaet-za-bezopasnost-raboty-krana-na-obekte": "Кто отвечает за безопасность работ при аренде крана?",
    "podzemnyy-kabel-na-ploshchadke-ohrannaya-zona-ekskavator-kran": "Работа крана, экскаватора и ямобура у подземного кабеля",
    "paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora": "Мини-кран или автокран для узкого двора?",
    "tablichka-na-krane-fnp-461-chto-proverit-pri-priemke": "Что проверить на табличке крана при приёмке на площадке",
    "ogranichitel-gruzopodemnosti-vzveshivanie-gruza-fnp-461-p-134": "Можно ли взвесить груз ограничителем грузоподъёмности?",
    "voditel-v-kabine-pri-razgruzke-kranom-fnp-461-p-125": "Может ли водитель быть в кабине при разгрузке фуры краном?",
    "mini-pogruzchik-bobcat-s590-ili-t590-kolesnyy-ili-gusenichnyy": "Bobcat S590 и T590 — колёса или гусеницы?",
    "kak-rasschitat-strop-ugol-vetvey-koefficient-zapasa-fnp-461-p-217": "Как угол между ветвями стропа влияет на нагрузку?",
    "mozhno-li-peremeshchat-kran-s-gruzom-na-kryuke-fnp-461-p-161": "Может ли стреловой кран ехать с грузом на крюке?",
    "montazh-vitrazhey-ferm-stenovyh-paneley-kranom-fnp-461-p-163": "Монтаж витражей, ферм и стеновых панелей краном",
    "kak-podat-gruz-v-proem-perekrytiya-kranom-fnp-461-p-162": "Что учесть при подаче груза краном в проём перекрытия?",
    "ustanovka-avtokrana-na-ploshchadke-grunt-uklon-opory-fnp-461-pp-108-110": "Какая площадка нужна для установки автокрана?",
    "zimnee-dizelnoe-toplivo-dlya-avtokrana-gost-305-i-32511": "Когда автокран переводят на зимнее дизтопливо?",
    "kak-pravilno-podnyat-gruz-kranom-probnyy-podem-fnp-461-p-114": "Зачем нужен пробный подъём груза краном?",
    "podacha-gruza-v-okno-na-balkon-kranom-fnp-461-p-115": "Можно ли подать груз краном в окно или на балкон?",
    "stropovka-paketa-trub-i-metalloprokata-kranom-fnp-461-p-126": "Строповка труб и металлопроката при погрузке краном",
    "pusk-avtokrana-na-novom-obekte-fnp-461-p-136": "Кто разрешает пуск автокрана на новом объекте?",
    "signalshchik-pri-rabote-krana-fnp-461-p-153": "Когда при работе автокрана нужен сигнальщик?",
    "podem-lyudey-v-lyulke-avtokrana-fnp-461-pp-235-241": "Когда возможен подъём людей в люльке автокрана",
    "tehnicheskoe-osvidetelstvovanie-krana-periodichnost-fnp-461-pp-164-170": "Сроки технического освидетельствования крана",
    "ispytaniya-krana-manipulyatora-staticheskie-125-dinamicheskie-110-fnp-461": "Статические и динамические испытания крана-манипулятора",
    "rasstoyanie-ot-gruza-do-zdaniya-fnp-461-p-156": "Расстояние от груза до здания по п. 156 ФНП № 461",
    "ppr-pod-podpis-do-nachala-rabot-krana-fnp-461-pp-157-158": "Кто и когда подписывает ППР на работу крана",
    "lyudi-mezhdu-gruzom-i-stenoy-kolonnoy-shtabelem-fnp-461-p-129": "Можно ли стоять между грузом и стеной при работе крана",
    "komissiya-po-pusku-inostrannogo-avtokrana-25-tonn-fnp-461-pp-138-141": "Когда для пуска импортного автокрана нужна комиссия",
    "estakada-dlya-stropalshchika-pri-razgruzke-mashin-kranom-fnp-461-p-124": "Когда нужна эстакада для стропальщика при разгрузке",
    "rabota-krana-pod-kontaktnymi-provodami-tramvaya-i-trolleybusa-fnp-461-p-112": "Работа крана под проводами трамвая и троллейбуса",
    "zhurnal-ucheta-sgp-i-tary-vvod-v-ekspluataciyu-fnp-461-p-137": "Где фиксируют ввод в эксплуатацию стропов и тары",
    "dvustoronnyaya-svyaz-na-bashennom-krane-vyshe-36-m-fnp-461-p-123": "Связь на башенном кране при высоте здания более 36 м",
    "mostovye-krany-v-neskolko-yarusov-fnp-461-p-131": "Работа мостовых кранов в несколько ярусов",
    "mostovoy-kran-nariad-dopusk-na-malyarnye-raboty-fnp-461-pp-119-120": "Ремонт и покраска с площадок мостового крана",
    "stropalshik-i-takelazh": "Кто предоставляет стропальщика и стропы при аренде крана",
    "peremeshchenie-gruza-nad-perekrytiem-lyudi-vnizu-fnp-461-p-128": "Груз над перекрытием и люди внизу — п. 128 ФНП № 461",
    "jcb-3cx-ili-4cx-chto-vybrat": "JCB 3CX или 4CX — сравнение и цены за смену",
    "skolko-vesit-plita-perekrytiya-pk-kakoy-kran-nuzhen": "Вес плиты перекрытия ПК и выбор крана",
    "skolko-vesit-armatura-12-metrov-kakoy-kran-nuzhen": "Вес арматуры 12 метров и расчёт пачки",
    "skolko-vesit-blok-fbs-kakoy-kran-nuzhen": "Кран для ФБС — цена аренды за 8 часов и вес блоков",
    "skolko-vesit-bortovoy-kamen-kakoy-kran-nuzhen": "Вес бортового камня БР100.30.15 и поддона из 18 штук",
    "skolko-vesit-dorozhnaya-plita-2p30-18-30-kakoy-kran-nuzhen": "Вес дорожной плиты 2П30.18-30 и выбор крана",
    "skolko-vesit-dvutavr-12-metrov-kakoy-kran-nuzhen": "Сколько весит двутавр длиной 12 метров",
    "skolko-vesit-kolco-kolodca-ks-kakoy-kran-nuzhen": "Сколько весит колодезное кольцо КС 10-9, 15-9 и 20-9",
    "skolko-vesit-lentochnyy-fundament-fl-kakoy-kran-nuzhen": "Сколько весит плита ФЛ и как выбрать кран",
    "skolko-vesit-lestnichnyy-marsh-lm-kakoy-kran-nuzhen": "Вес лестничного марша ЛМ, ЛМФ и ЛМП",
    "skolko-vesit-morskoy-konteyner-20-40-futov-kakoy-kran-nuzhen": "Вес морского контейнера 20 и 40 футов",
    "skolko-vesit-peremychka-pb-kakoy-manipulyator-nuzhen": "Вес перемычек ПБ и расчёт партии",
    "skolko-vesit-plita-pag-14-kakoy-kran-nuzhen": "ПАГ-14 — вес плиты, выбор автокрана и расчёт смены",
    "skolko-vesit-poddon-kirpicha-kakoy-manipulyator-nuzhen": "Вес поддона кирпича с тарой и без неё",
    "skolko-vesit-profilnaya-truba-12-metrov-kakoy-kran-nuzhen": "Вес профильной трубы длиной 12 метров",
    "skolko-vesit-shveller-12-metrov-kakoy-kran-nuzhen": "Сколько весит швеллер длиной 12 метров",
    "skolko-vesit-stalnaya-truba-12-metrov-kakoy-kran-nuzhen": "Сколько весит стальная труба длиной 12 м",
    "skolko-vesit-stalnoy-list-1500-6000-kakoy-kran-nuzhen": "Вес листа 1500×6000 мм и калькулятор пачки",
    "skolko-vesit-ugolok-12-metrov-kakoy-kran-nuzhen": "Вес стального уголка длиной 12 метров",
    "skolko-vesit-zhelezobetonnaya-svaya-kakoy-kran-nuzhen": "Вес железобетонной сваи и подбор крана",
    "montazh-lestnichnyh-marshey-kranom": "Монтаж лестничных маршей и площадок краном",
    "gruzovaya-harakteristika-avtokrana": "Грузовая характеристика автокрана на примерах",
    "montazh-metallokonstrukciy-avtokranom": "Монтаж металлоконструкций автокраном — расчёт на колонну",
    "arenda-manipulyatora-gruzopodemnost-borta-i-strely": "Грузоподъёмность манипулятора: борт, стрела и вылет",
    "skolko-stoit-arenda-krana": "Сколько стоит аренда автокрана в Москве на час и на смену",
    "prostoy-tehniki-na-obekte-kto-platit": "Простой автокрана: кто платит и как считают",
    "razreshenie-na-rabotu-krana-moskva": "Работа крана в Москве: ППР и наряд-допуск",
    "arenda-gusenichnogo-krana": "Аренда гусеничного крана: цена и перебазировка",
    "bashennyy-kran-arenda-montazh-demontazh": "Башенный кран: смета на аренду и монтаж",
    "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya":
        "Автовышка в аренду: высота, телескоп или коленчатая",
    "perevozka-negabarita-tralom":
        "Перевозка негабарита тралом: разрешения и сроки",
}

BLOG_META_DESCRIPTION = {
    "avtovyshka-dlya-remonta-dymohoda": "Как заказать мини-автовышку для доступа к трубе на крыше. Расчёт расстояния с улицы и со двора, пример нагрузки 105 кг и список фото для сметы.",
    "vylet-avtovyshki-18-metrov-nagruzka-v-lyulke": "Вылет двух автовышек 18 м по данным Multitel. Как проверить по диаграмме точку в 9,5 м при нагрузке 120 кг и запросить смету на замену шести фонарей.",
    "kran-vyshka-dlya-zameny-vyveski": "Что заказать для ремонта подсветки и замены короба. Пример для двух монтажников и вывески длиной 4 м, расчёт аренды вышки и автокрана на смену.",
    "avtovyshka-na-dva-chasa-dlya-vyveski": "Два часа на монтаж и 50 минут на въезд и выезд. Как сравнить минимальную оплату, округление времени и цену смены автовышки с подачей в Москве.",
    "razgruzka-dvuh-fur-za-smenu-avtokrana": "Когда вызвать вторую фуру на склад, чтобы уложиться в 8 часов аренды крана. Пример графика, расчёт задержки на 40 минут и цена второй смены.",
    "kran-ili-manipulyator": "Когда выгоднее доставить груз манипулятором, а когда заказать автокран для подъёма на месте. Как сравнить расходы на перевозку, подачу и разгрузку.",
    "podgotovka-ploshchadki": "Что обсудить с подрядчиком до приезда автокрана. Схема въезда, место для разворота и опор, препятствия над площадкой и документы на объекте.",
    "vyvoz-grunta-kak-schitat": "На примере котлована 160 м³ разбираем, как меняется объём грунта после выемки и сколько рейсов самосвалов потребуется для его вывоза.",
    "ppr-na-kran-kto-sostavlyaet": "Что входит в проект производства работ кранами на опасном объекте. Кто разрабатывает и утверждает ППР и чем он отличается от технологической карты.",
    "arenda-krana-zimoy": "Как мороз, подъезд и короткий световой день влияют на подачу автокрана в Москве. Из чего складывается смета и как учесть простой из-за погоды.",
    "arenda-gusenichnogo-krana": "Когда стоит сравнить гусеничный кран и автокран для работ в Москве и области. Как доставка тралами, сборка и вывоз техники меняют общую стоимость.",
    "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya": "Чем телескопическая автовышка отличается от коленчатой. Как высота подъёма, боковой вылет и препятствия у здания влияют на выбор машины.",
    "yamobur-burilno-kranovaya-mashina-zadachi-raschet": "Для каких работ заказывают бурильно-крановую машину. Как диаметр скважины, глубина бурения и грунт влияют на выбор ямобура и цену работ.",
    "arenda-manipulyatora-gruzopodemnost-borta-i-strely": "Сколько манипулятор может перевезти на борту и сколько поднять стрелой. Почему важны расстояние до места установки груза и размеры площадки.",
    "razgruzka-fury-manipulyatorom": "Когда для разгрузки фуры нужен манипулятор, что влияет на цену и какие сведения о грузе и площадке помогут диспетчеру рассчитать заказ.",
    "perevozka-negabarita-tralom": "Как габариты и масса груза влияют на перевозку тралом. Что входит в согласование маршрута, от чего зависят сроки и когда обсуждают сопровождение.",
    "arenda-ekskavatora-pogruzchika": "Как выбрать машину для рытья траншеи и погрузки грунта. От чего зависят способ доставки экскаватора-погрузчика на объект и стоимость аренды.",
    "dogovor-arendy-spectehniki-s-ekipazhem": "Какие условия договора определяют оплату минимальной смены, простоя и перебазировки. Перечень вопросов о технике и ответственности сторон.",
    "kran-u-lep-ohrannaya-zona": "Чем границы охранной зоны ЛЭП отличаются от расстояния до стрелы крана. В каких случаях рассматривают наряд-допуск и кто его выдаёт.",
    "zayavki-na-tehniku-teryayutsya-v-chatah": "Почему согласование подачи затягивается, если адрес, дата и параметры груза остаются в разных чатах. Как собрать сведения об объекте в одной заявке.",
    "uchet-topliva-brigady-spectehniki": "Почему фактический расход дизельного топлива на объекте расходится с нормой. Какие потери трудно заметить в бумажном журнале заправок.",
    "dostavka-bytovki-manipulyatorom-cena": "Сколько стоит доставить и установить бытовку в Москве и области. Как сравнить манипулятор, автокран и эвакуатор и что уточнить до заказа.",
    "avtovyshka-spil-vysokih-derevev": f"Аренда автовышки 28 м для обрезки деревьев в Москве и области — {money(shifts.PRICES[shifts.LIFT], estimate=True)} за 8 часов без подачи. Рассчитайте время на двух стоянках для своей бригады.",
    "evakuaciya-spectehniki-manipulyatorom": "Три способа вывезти сломанную или увязшую машину с площадки. Как масса техники и условия на объекте влияют на сроки и цену эвакуации.",
    "uborka-snega-pogruzchikom-dvor": "Кто отвечает за уборку снега во дворе многоквартирного дома и почему сроки различаются по регионам. Сравнение погрузчиков для тесных дворов.",
    "avtokran-srochno-segodnya-moskva": "От чего зависит возможность подать автокран в Москве сегодня. Как диспетчер проверяет наличие машины и учитывает в расчёте адрес и условия въезда.",
    "razreshenie-na-manipulyator-moskva": "Чем ордер на работы отличается от учёта манипулятора в Ростехнадзоре. Какие вопросы о разрешениях возникают у заказчика и владельца техники.",
    "arenda-krana-bez-ekipazha": "КРАН365 сдаёт автокраны только с машинистом. Сколько стоят одна и две смены крана 25 т в Москве и области, что входит в цену и как учесть подачу.",
    "prostoy-tehniki-na-obekte-kto-platit": "Когда начинается смена и как учитывают ожидание на КПП или площадке. От чего зависит оплата простоя крана или манипулятора в Москве и области.",
    "kran-ili-manipulyator-dlya-kolec-septika": "Сколько весят бетонные кольца для септика и колодца. От чего зависит цена вызова автокрана или манипулятора и что спросит диспетчер.",
    "kran-u-gazoprovoda-ohrannaya-zona": "Как различаются охранные зоны газораспределительной сети и магистрального трубопровода. Что влияет на сроки согласования работ крана у газопровода.",
    "kran-dlya-zameny-lifta-kapremont": "Как подъём кабины и лебёдки влияет на выбор крана для жилого дома. Почему время подачи зависит от графика капремонта и что согласуют до выезда.",
    "kran-dlya-montazha-blochno-modulnoy-kotelnoy": "Как масса и число модулей влияют на выбор крана. Что входит в подготовку площадки к доставке котельной тралом и установке блоков на фундамент.",
    "kran-dlya-montazha-kns": "Почему масса канализационной насосной станции зависит от комплектации. Как меняется выбор крана для разгрузки КНС и её установки в котлован.",
    "kran-dlya-montazha-itp": "От чего зависит выбор машины для установки блочного ИТП. Как связаны масса конкретной модели, условия на площадке и место установки теплового пункта.",
    "kran-dlya-montazha-bashni-rozhnovskogo": "Чем различаются модели водонапорных башен по массе и высоте. Как рабочий вылет и место установки влияют на выбор крана для монтажа.",
    "kran-dlya-montazha-dizel-generatora": "Чем разгрузка небольшого дизель-генератора отличается от установки контейнерной электростанции. Выбор автокрана или манипулятора для тесного двора.",
    "kran-u-zheleznoy-dorogi-ohrannaya-zona": "Чем полоса отвода отличается от охранной зоны железной дороги, как контактная сеть влияет на работу крана и какие документы нужны до выезда.",
    "yamobur-u-gazoprovoda-ohrannaya-zona": "Где проходит граница охранной зоны газопровода, кто согласует бурение ямобуром и какие сведения об участке нужны для разрешения.",
    "rabochiy-lyulki-avtovyshki-udostoverenie": "Чем отличаются обязанности машиниста и рабочего в люльке автовышки, какие документы касаются допуска к работе и кто за них отвечает.",
    "kak-vybrat-avtobetononasos-dlina-strely": "Почему длина стрелы автобетононасоса отличается от дальности подачи бетона по горизонтали и как на выбор машины влияет место установки.",
    "kolesnyy-ili-gusenichnyy-ekskavator": "Сравнение колёсного и гусеничного экскаваторов по проходимости на разных грунтах и стоимости доставки на объект своим ходом или на трале.",
    "kak-vybrat-strop-dlya-krana": "Чем различаются текстильные, цепные и канатные стропы, что означает цвет ленты и как угол между ветвями влияет на нагрузку.",
    "mini-ekskavator-ili-ekskavator-pogruzchik": "Сравнение Kubota U27-4 и JCB 3CX по ширине проезда, глубине копания и производительности. Чем отличается доставка машин на участок.",
    "rabota-krana-nochyu-moskva": "Как московский закон о тишине касается ночной работы крана, где действуют ограничения по шуму и какие исключения есть для аварийных работ.",
    "pri-kakom-vetre-nelzya-rabotat-kranom": "От чего зависит предел скорости ветра для конкретного крана и почему при подъёме панелей, щитов и опалубки важна парусность груза.",
    "teleskopicheskiy-ili-vilochnyy-pogruzchik": "Сравнение погрузчиков по высоте подъёма, вылету и грузоподъёмности. Чем отличается работа на грунте, асфальте и в узком складском проходе.",
    "kran-na-gazone-moskva-shtraf": "Как в Москве фиксируют размещение автокрана на газоне, от чего зависит размер штрафа и какие варианты установки есть во дворе.",
    "mini-pogruzchik-ili-frontalnyy-pogruzchik": "Сравнение погрузчиков Амкодор 211 и 342В по объёму ковша, грузоподъёмности и манёвренности. Как ширина проезда влияет на выбор машины.",
    "dokumenty-na-avtokran-chto-proverit-pered-arendoy": "Какие сведения о машине есть в паспорте автокрана, где указана дата освидетельствования и какие документы подтверждают допуск машиниста.",
    "betononasos-ili-kran-s-badey": "Сравнение двух способов подачи бетона по объёму заливки, вылету и месту на площадке. Пример расчёта массы бадьи БН-1,0 с бетоном.",
    "kran-u-teplotrassy-ohrannaya-zona": "Как определяют границы охранной зоны теплосети и с кем согласуют погрузку и разгрузку краном рядом с теплотрассой.",
    "bashennyy-kran-ili-avtokran-na-stroyke": "Как сопоставить сметы на башенный кран и автокран при одном графике работ. Что меняют частота подъёмов, рабочий вылет и высота под крюком.",
    "strahovanie-opo-arendodatelya-krana-chto-proverit": "Кто страхует ответственность владельца опасного объекта, от чего зависит страховая сумма и какие сведения о кране связаны с полисом ОПО.",
    "yamobur-i-kran-u-metro-moskva-tehnicheskaya-zona": "Какие зоны установлены вокруг московского метро и чем отличается согласование бурения ямобуром от согласования работы автокрана.",
    "avtogreyder-ili-buldozer-dlya-ploshchadki": "Сравнение автогрейдера ДЗ-98В и бульдозера ЧЕТРА Т11. Чем отличаются задачи техники при засыпке котлована и выравнивании поверхности.",
    "ekskavator-i-yamobur-u-vodoprovoda-i-kanalizacii": "Как расположение водопровода и канализации влияет на согласование земляных работ. Что такое санитарно-защитная полоса водопровода.",
    "samosval-10-ili-20-kubov-dlya-vyvoza-grunta": "Сравнение самосвалов КамАЗ-65115 и КамАЗ-6520 для вывоза грунта. Как связаны объём кузова, масса груза и ширина подъезда к участку.",
    "opasnaya-zona-raboty-krana-raschet-ograzhdenie": "Как определяют границу опасной зоны крана и какие ограждения применяют на стройке. Таблица расстояний и пример для высоты падения 18 м.",
    "gruntovyy-katok-12-ili-18-tonn-chto-vybrat": "Чем отличается уплотнение грунта во дворе и на большой насыпи, как сравнить два класса катков и что влияет на время доставки.",
    "order-oati-na-zemlyanye-raboty-moskva-ekskavator": "Кто оформляет ордер при аренде экскаватора, как проходит подача заявки через mos.ru и от чего зависят сроки рассмотрения.",
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": "Что относят к стеснённым условиям работы крана, кто утверждает проект производства работ и какую роль играет координатная защита.",
    "ekskavator-20-ili-30-tonn-hyundai-r220-r300": "Сравнение Hyundai R220LC-9S и R300LC-9S по характеристикам и цене аренды. Для каких задач важна разница между машинами двух классов.",
    "kto-otvechaet-za-bezopasnost-raboty-krana-na-obekte": "Как распределяются обязанности между организацией, которая выделила кран, и специалистами на площадке. Разбор пунктов 22 и 122 ФНП № 461.",
    "avtobetonosmesitel-7-ili-9-kubov-chto-vybrat": "Сколько рейсов потребуется для заливки 40 м³ бетона машинами на 7 и 9 м³. Как на расчёт влияют масса смеси и стоимость доставки.",
    "podzemnyy-kabel-na-ploshchadke-ohrannaya-zona-ekskavator-kran": "Где проходят границы охранной зоны подземного кабеля и чем отличаются условия согласования для земляных работ, бурения и работы крана.",
    "paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora": "Сравнение трёх моделей по ширине проезда, месту для установки опор и грузоподъёмности на рабочем вылете. Пример для мини-крана Maeda.",
    "stropy-kak-chasto-osmatrivat-fnp-461-srok-10-dney": "Как различаются сроки осмотра стропов и других грузозахватных приспособлений, кто проводит проверку и где фиксируют её результат.",
    "tablichka-na-krane-fnp-461-chto-proverit-pri-priemke": "Заводской номер, грузоподъёмность и даты освидетельствования на табличке крана. Какие сведения сверяют при приёмке по пунктам 121 и 122 ФНП № 461.",
    "frontalnyy-pogruzchik-3-ili-5-tonn-xcmg-lw300-lw500": "У XCMG LW300FN ковш на 1,8 м³, у LW500FN — на 3 м³. Сравниваем габариты и цену смены для уборки двора, погрузки щебня и работы на складе.",
    "kran-u-kotlovana-rasstoyanie-ot-otkosa-snip-12-03-2001": "Как глубина котлована и тип грунта влияют на расстояние от основания откоса до опоры крана. Таблица расстояний и сведения об откосе для заявки.",
    "ogranichitel-gruzopodemnosti-vzveshivanie-gruza-fnp-461-p-134": "Чем показания ограничителя грузоподъёмности отличаются от результатов взвешивания. Назначение прибора и способы узнать массу груза на площадке.",
    "mini-pogruzchik-bobcat-s450-ili-s650-chto-vybrat": "Номинальная нагрузка Bobcat S450 составляет 608 кг, у S650 — 1 282 кг. Сравниваем массу машин, ширину по ковшу и задачи для каждой модели.",
    "voditel-v-kabine-pri-razgruzke-kranom-fnp-461-p-125": "Кого касаются ограничения для кабины и кузова при работе крана. Разбор пункта 125 ФНП № 461 на примере разгрузки фуры.",
    "mini-ekskavator-kubota-u27-4-ili-u55-4-chto-vybrat": "Глубина копания Kubota U27-4 и U55-4 отличается на 81 см. Сравниваем ширину машин, требования к проезду и стоимость выемки кубометра грунта.",
    "mini-pogruzchik-bobcat-s590-ili-t590-kolesnyy-ili-gusenichnyy": "Колёсный S590 и гусеничный T590 в одной таблице. Чем различаются масса машин, опрокидывающая нагрузка и условия работы на площадке.",
    "pri-kakoy-temperature-nelzya-rabotat-kranom-fnp-461-p-132": "Как связаны температурный предел в паспорте крана и пункт 132 ФНП № 461. Какие погодные условия влияют на работу зимой и что обсудить до аренды.",
    "manipulyator-fassi-f135a-ili-f245a-chto-vybrat": "У Fassi F135A и F245A с четырьмя секциями близкий вылет стрелы. Сравниваем грузовой момент и возможности обеих моделей на расстоянии 10 м.",
    "kran-s-greyferom-ili-magnitom-fnp-461-p-130": "Какие ограничения действуют в зоне работы крана с грейфером или электромагнитом. Разбор пункта 130 ФНП № 461 и перечень данных для заявки.",
    "kak-rasschitat-strop-ugol-vetvey-koefficient-zapasa-fnp-461-p-217": "От чего зависит нагрузка на каждую ветвь канатного стропа и что означает коэффициент запаса. Разбор пункта 217 ФНП № 461 для заказчика.",
    "manipulyator-fassi-f215a-ili-f245a-chto-vybrat": "Как различаются Fassi F215A.2.24 и F245A.2.24 по вылету, гидравлике и углу поворота. Сравнение на вылете 10 м и ориентиры по стоимости аренды.",
    "remont-traversy-i-zahvata-fnp-461-pp-220-223": "Какие записи появляются в паспорте траверсы после замены детали. В статье разобраны ревизия, проект ремонта, испытания и приёмка оснастки в аренду.",
    "mozhno-li-peremeshchat-kran-s-gruzom-na-kryuke-fnp-461-p-161": "От чего зависит переезд крана с грузом по площадке. Что об этом сказано в пункте 161 ФНП № 461 и какую роль играет проект производства работ.",
    "manipulyator-fassi-f155a-ili-f195a-chto-vybrat": "У Fassi F155A.2.24 и F195A.0.24 одинаковый вылет 12,55 м. Чем отличаются грузовой момент, гидравлика и возможности этих моделей на вылете 10 м.",
    "kak-podat-gruz-v-proem-perekrytiya-kranom-fnp-461-p-162": "Какие размеры проёма и груза нужны для заявки на автокран. В статье разобраны проект работ, зазоры и сигнализация по пункту 162 ФНП № 461.",
    "manipulyator-fassi-f110b-ili-f135a-chto-vybrat": "Fassi F110B и F135A на вылете 10 м. Как масса установки связана с выбором шасси и борта, чем отличаются гидравлика и удлинители стрелы.",
    "ustanovka-avtokrana-na-ploshchadke-grunt-uklon-opory-fnp-461-pp-108-110": "Разбор пунктов 108–110 ФНП № 461 об уклоне и грунте площадки, расстоянии до зданий и выносных опорах. Какие сведения нужны до приезда машины.",
    "podem-gruza-dvumya-kranami-fnp-461-p-127": "Как распределяется масса одного груза между двумя кранами и почему важен вылет каждой стрелы. Кто руководит подъёмом и какие данные нужны для заявки.",
    "mini-pogruzchik-bobcat-t590-ili-t770-chto-vybrat": "У Bobcat T590 номинальная нагрузка 992 кг, у T770 — 1 618 кг. Сравниваем ширину гусениц, давление на грунт и работу с навесным оборудованием.",
    "zimnee-dizelnoe-toplivo-dlya-avtokrana-gost-305-i-32511": "Чем отличаются марки и классы дизтоплива по ГОСТ 305 и ГОСТ 32511. Что означает температура фильтруемости и как обозначают топливо в документах АЗС.",
    "kak-pravilno-podnyat-gruz-kranom-probnyy-podem-fnp-461-p-114": "Что проверяют при пробном подъёме и какие ещё этапы работы крана охватывает пункт 114 ФНП № 461. В статье также разобраны опускание и кантовка груза.",
    "manipulyator-fassi-f195a-ili-f215a-chto-vybrat": "Сравнение Fassi F195A и F215A на вылете 10 м. Как отличаются грузовой момент и давление в гидросистеме, что дают дополнительные удлинители стрелы.",
    "podacha-gruza-v-okno-na-balkon-kranom-fnp-461-p-115": "Что в пункте 115 ФНП № 461 сказано о приёмных площадках и приспособлениях. Какие сведения нужны для расчёта подачи груза на этаж.",
    "stropovka-paketa-trub-i-metalloprokata-kranom-fnp-461-p-126": "Чем упаковочные стяжки отличаются от пакетирующих стропов. В статье есть пример расчёта нагрузки для пакета массой 6 т и перечень данных для заявки.",
    "manipulyator-fassi-f135a-ili-f155a-chto-vybrat": "У Fassi F135A.2.24 и F155A.2.24 совпадают масса и вылет. Сравниваем грузовой момент, варианты удлинения стрелы и возможности на вылете 10 м.",
    "pusk-avtokrana-na-novom-obekte-fnp-461-p-136": "Что считают новым объектом после перестановки крана, кто принимает решение о пуске и как его оформляют в вахтенном журнале по п. 136 ФНП № 461.",
    "signalshchik-pri-rabote-krana-fnp-461-p-153": "На примере двора за углом дома разбираем, как обзор из кабины и наличие радиосвязи влияют на назначение сигнальщика по пункту 153 ФНП № 461.",
    "manipulyator-fassi-f110b-ili-f155a-chto-vybrat": "Как масса манипулятора влияет на выбор шасси. Сравниваем максимальный вылет, грузовой момент и возможности Fassi F110B и F155A на вылете 10 м.",
    "podem-lyudey-v-lyulke-avtokrana-fnp-461-pp-235-241": "Какие случаи перечислены в пунктах 235–241 ФНП № 461, какие согласования рассматриваются и какие требования относятся к люльке.",
    "tehnicheskoe-osvidetelstvovanie-krana-periodichnost-fnp-461-pp-164-170": "Чем частичное освидетельствование отличается от полного, когда проводят внеочередное и как читать пункты 164–170 ФНП № 461.",
    "manipulyator-fassi-f135a-ili-f195a-chto-vybrat": "Сравниваем Fassi F135A.2.24 и F195A.0.24 по массе установки и грузовому моменту. Как различается нагрузка на вылете 10 метров.",
    "ispytaniya-krana-manipulyatora-staticheskie-125-dinamicheskie-110-fnp-461": "В чём разница между двумя видами испытаний манипулятора и как рассчитывают испытательную нагрузку в процентах от паспортной.",
    "rasstoyanie-ot-gruza-do-zdaniya-fnp-461-p-156": "Какие два расстояния указывают в проекте производства работ и как длина стропов и размеры траверсы влияют на высоту подвеса.",
    "manipulyator-fassi-f155a-ili-f215a-chto-vybrat": "Сравнение Fassi F155A.2.24 и F215A.2.24 на вылете 10 м. Чем различаются грузовые моменты, масса и предельный вылет двух установок.",
    "ppr-pod-podpis-do-nachala-rabot-krana-fnp-461-pp-157-158": "Кто знакомится с проектом производства работ и технологической картой под подпись. Разбор пунктов 157 и 158 ФНП № 461.",
    "lyudi-mezhdu-gruzom-i-stenoy-kolonnoy-shtabelem-fnp-461-p-129": "Какие ситуации при подъёме груза рассматривает пункт 129 ФНП № 461 и как он касается стропальщика, когда груз подают к стене.",
    "manipulyator-fassi-f195a-ili-f245a-chto-vybrat": "Чем отличаются Fassi F195A.0.24 и F245A.2.24 при близком вылете стрелы. Сравниваем массу установок, грузовой момент и нагрузку на 10 м.",
    "komissiya-po-pusku-inostrannogo-avtokrana-25-tonn-fnp-461-pp-138-141": "Как в пунктах 138–141 ФНП № 461 учтена грузоподъёмность иностранного крана. Состав комиссии, сроки и документы для пуска.",
    "estakada-dlya-stropalshchika-pri-razgruzke-mashin-kranom-fnp-461-p-124": "Как в пункте 124 ФНП № 461 описаны места погрузки и разгрузки машин. В чём разница между постоянной площадкой и разовой разгрузкой.",
    "manipulyator-fassi-f135a-ili-f215a-chto-vybrat": "Fassi F135A.2.24 и F215A.2.24 с близким вылетом стрелы. Что меняется при выборе модели с большим грузовым моментом на примере вылета 10 м.",
    "rabota-krana-pod-kontaktnymi-provodami-tramvaya-i-trolleybusa-fnp-461-p-112": "Разбор пункта 112 ФНП № 461 для стреловых кранов и манипуляторов. Какие условия относятся к контактной сети городского транспорта.",
    "zhurnal-ucheta-sgp-i-tary-vvod-v-ekspluataciyu-fnp-461-p-137": "Какую запись в журнале описывает пункт 137 ФНП № 461 и чем ввод грузозахватных приспособлений отличается от ввода люльки.",
    "manipulyator-fassi-f155a-ili-f245a-chto-vybrat": "У Fassi F155A.2.24 и F245A.2.24 близкий вылет стрелы. Сравнение грузоподъёмности на 10 м, массы установок и грузового момента.",
    "dvustoronnyaya-svyaz-na-bashennom-krane-vyshe-36-m-fnp-461-p-123": "Как высота строящегося здания связана с требованиями к связи на башенном кране. Разбор пункта 123 ФНП № 461.",
    "mostovye-krany-v-neskolko-yarusov-fnp-461-p-131": "Что сказано в пункте 131 ФНП № 461 о проезде крана верхнего яруса над нижним и какие вопросы рассматривает проект производства работ.",
    "mostovoy-kran-nariad-dopusk-na-malyarnye-raboty-fnp-461-pp-119-120": "В каких случаях для работы с площадок мостового крана нужен наряд-допуск и что говорят пункты 119–120 ФНП № 461 о перемещении грузов.",
    "manipulyator-fassi-f110b-ili-f195a-chto-vybrat": "Какой груз поднимут Fassi F110B.2.24 и F195A.0.24 на вылете 10 м. Различия по грузовому моменту и массе самих установок.",
    "razgruzka-teploobmennika-avtokranom": "Какие данные о теплообменнике взять из паспорта для заказа автокрана, когда обсудить кантовку и как описать место приёмки аппарата.",
    "avtokran-dlya-montazha-silosa": "Как состав поставки силоса влияет на выбор автокрана. Что уточнить о массе секций, кантовке корпуса и приёмке на фундамент.",
    "razgruzka-plastikovoy-emkosti-avtokranom": "Чем разгрузка пластиковой ёмкости отличается от установки на основание. Какие размеры и сведения о баке нужны для подбора автокрана.",
    "podem-pogruzhnogo-nasosa-avtokranom": "Что сообщить о погружном насосе и месте его извлечения при заказе автокрана. Чем замена агрегата отличается от монтажа станции.",
    "razgruzka-elektrodvigatelya-avtokranom": "Как описать электродвигатель в сборе для заказа автокрана и согласовать передачу груза от машины до места установки на фундамент.",
    "razgruzka-peredvizhnogo-kompressora-kranom": "Что указать о шасси, массе и исполнении передвижного компрессора при заказе крана. Чем разгрузка с машины отличается от буксировки.",
    "razgruzka-tokarnogo-stanka-avtokranom": "Что входит в грузовое место токарного станка, где найти заводскую схему перемещения и что уточнить о проезде в цех до заказа автокрана.",
    "razgruzka-suhogo-transformatora-avtokranom": "Какие данные о сухом трансформаторе взять из поставочной ведомости. Как согласовать разгрузку краном и дальнейшее перемещение к месту монтажа.",
    "razgruzka-kabelnogo-barabana-avtokranom": "Разгрузка кабельных барабанов с фуры в Москве и области. Рассчитайте массу партии и запросите цену. Автокран 25 т — 23 880 ₽ за 8 часов без подачи.",
    "razgruzka-promyshlennogo-kotla-avtokranom": "Как описать поставку промышленного котла, согласовать разгрузку у ворот и учесть вынос старого оборудования при замене.",
    "razgruzka-yacheek-ru-kranom": "Как связать разгрузку ячеек распределительного устройства с очередностью монтажа. Какие сведения о секциях и данные из инструкции SM6 пригодятся.",
    "montazh-rasshiritelnogo-baka-kranom": "Какие данные о расширительном баке нужны для заказа крана. Разбираем комплект поставки, путь к основанию и вопросы при замене сосуда.",
    "stropalshik-i-takelazh": "Как согласовать работу стропальщика, доставку оснастки и документы при аренде автокрана. Разбираем смету и пример заявки на разгрузку в Химках.",
    "peremeshchenie-gruza-nad-perekrytiem-lyudi-vnizu-fnp-461-p-128": "Пункт 128 ФНП № 461 о перемещении грузов над перекрытиями. Что проверить до заказа крана и какие сведения нужны для сметы.",
    "jcb-3cx-ili-4cx-chto-vybrat": "Сравнение JCB 3CX и 4CX по высоте выгрузки, габаритам и ориентиру за смену. Какие данные уточнить для аренды в Москве и области.",
    "avtokran-16-ili-25-tonn": "Автокран 16 или 25 тонн для объекта в Москве и области. Сравните стрелы, габариты и опоры двух «Ивановцев». Запросите обе сметы по одной схеме.",
    "avtokran-16-tonn-4x2-ili-6x6-chto-vybrat": "Сравните автокраны Ивановец 16 т на шасси 4×2 и 6×6 по высоте проезда, массе и условиям подъезда. Как запросить расчёт на один адрес.",
    "avtokran-25-ili-32-tonny": "Автокран 25 или 32 т в Москве и области. Сравните два «Галичанина» серии «Графит» по стреле, размерам, стоимости одной и двух смен.",
    "avtokran-32-ili-50-tonn-chto-vybrat": "Автокран 32 или 50 т для монтажа в Москве и области. Сравнение двух моделей по вылету, месту для опор и ставкам за одну и две смены.",
    "skolko-vesit-armatura-12-metrov-kakoy-kran-nuzhen": "Как узнать массу одного стержня по диаметру и длине, посчитать вес пачки и передать параметры груза для заказа крана в Москве и области.",
    "skolko-vesit-dorozhnaya-plita-2p30-18-30-kakoy-kran-nuzhen": "Размеры и масса одной плиты 2П30.18-30. Что уточнить для перевозки партии и подачи плиты с машины на место укладки.",
    "skolko-vesit-dvutavr-12-metrov-kakoy-kran-nuzhen": "Как по номеру балки и массе метра рассчитать вес двутавра длиной 12 м. Примеры для 40Б1 и 50Б1 и данные для разгрузки.",
    "skolko-vesit-kolco-kolodca-ks-kakoy-kran-nuzhen": "Вес колец КС 10-9, 15-9 и 20-9 по данным заводов. Рассчитайте массу партии с днищем и крышкой, запросите кран для разгрузки или подачи в котлован.",
    "skolko-vesit-lentochnyy-fundament-fl-kakoy-kran-nuzhen": "Масса плит ленточного фундамента по марке. Как посчитать партию, учесть расстояние до траншеи и запросить кран для укладки.",
    "skolko-vesit-lestnichnyy-marsh-lm-kakoy-kran-nuzhen": "Таблица размеров и массы 11 марок по ГОСТ 9818-2015. Калькулятор массы одного лестничного марша и партии. Что уточнить для монтажа краном.",
    "skolko-vesit-morskoy-konteyner-20-40-futov-kakoy-kran-nuzhen": "Как отличить тару от массы контейнера с грузом. Что проверить на табличке и какие данные нужны для расчёта разгрузки автокраном.",
    "skolko-vesit-peremychka-pb-kakoy-manipulyator-nuzhen": "Справочные массы железобетонных перемычек по ГОСТ 948-2016. Пример заказа с разными марками и выбор манипулятора для доставки.",
    "skolko-vesit-plita-pag-14-kakoy-kran-nuzhen": "Плита ПАГ-14 весит 4,2 т. Пример для 12 плит за 8 часов с машины и через склад. Как оценить число подъёмов, выбрать автокран и рассчитать аренду.",
    "skolko-vesit-poddon-kirpicha-kakoy-manipulyator-nuzhen": "Как посчитать массу кирпича по количеству и весу одной штуки. Пример семи поддонов и параметры для расчёта доставки манипулятором.",
    "skolko-vesit-profilnaya-truba-12-metrov-kakoy-kran-nuzhen": "Как по сечению и толщине стенки найти массу одной трубы и рассчитать вес пачки для перевозки и разгрузки.",
    "skolko-vesit-shveller-12-metrov-kakoy-kran-nuzhen": "Как связаны номер швеллера, масса погонного метра и вес 12-метрового профиля. Расчёт партии и данные для заказа крана.",
    "skolko-vesit-stalnaya-truba-12-metrov-kakoy-kran-nuzhen": "Как найти массу трубы по наружному диаметру и толщине стенки. Пример для трубы 530×8 мм, расчёт партии и выбор техники для разгрузки.",
    "skolko-vesit-stalnoy-list-1500-6000-kakoy-kran-nuzhen": "Сколько весит стальной лист 4–20 мм. Таблица для двух форматов, расчёт массы пачки и пример проверки автокрана 25 т на вылете 10 м.",
    "skolko-vesit-ugolok-12-metrov-kakoy-kran-nuzhen": "Расчёт веса одного уголка по размеру полок и толщине. Как посчитать партию и уточнить массу самой тяжёлой пачки для разгрузки.",
    "skolko-vesit-zhelezobetonnaya-svaya-kakoy-kran-nuzhen": "Как по марке и длине определить массу забивной железобетонной сваи. Расчёт партии и данные для разгрузки длинномерных изделий.",
    "montazh-lestnichnyh-marshey-kranom": "Как проверить массу марша и площадки, указать точки подачи и запросить смету на монтаж ЖБИ в Москве и области. Пример партии для одного рейса.",
    "gruzovaya-harakteristika-avtokrana": "Как читать грузовую таблицу автокрана. Сравнение «Галичанина» на вылете 10 м и двух вариантов противовеса Liebherr LTM 1070-4.2 на вылете 20 м.",
    "bashennyy-kran-arenda-montazh-demontazh": "Как проверить смету на аренду башенного крана в Москве. Пример на три месяца для Liebherr 40 K с монтажом, демонтажом и 480 часами работы машиниста.",
    "kak-vybrat-avtokran": "Как выбрать автокран по массе груза, высоте и вылету. Пример расчёта по плану, проверка нагрузки по таблице и параметры для заявки в Москве и области.",
    "arenda-na-mesyac": "Когда выгоднее арендовать спецтехнику на месяц в Москве и области. Как сравнить ставки за смену и за месяц с учётом простоев и подачи.",
    "montazh-kryshnogo-ventilyatora-avtokranom": "Масса двух исполнений ВКР-8, схема кровли и место приёмки. Что указать при заказе автокрана для замены крышного вентилятора.",
    "podem-ventilyacionnoy-ustanovki-avtokranom": "Как подготовить секции вентиляционной установки к подаче на кровлю. Ведомость грузовых мест, очерёдность подъёма и расчёт смены автокрана.",
    "razgruzka-chillera-avtokranom": "Что запросить у поставщика чиллера для разгрузки автокраном. Как разделить в смете снятие с машины, подачу на кровлю и перемещение до рамы.",
    "montazh-metallokonstrukciy-avtokranom": "Монтаж колонн автокраном в Москве и области. Пример для четырёх колонн по 1,8 т. Как сравнить аренду крана со сметой монтажников.",
    "kran-dlya-montazha-angara": "Как подобрать автокран для ангара по ведомости колонн, ферм и прогонов. Что включить в заявку и от чего зависит число смен.",
    "skolko-vesit-plita-perekrytiya-pk-kakoy-kran-nuzhen":
        "Масса плит ПК по заводским таблицам. Как проверить автокран на вылетах 10 и 18 м "
        "и какие данные нужны для расчёта монтажа.",
    "skolko-vesit-blok-fbs-kakoy-kran-nuzhen": (
        f"Автокран для монтажа ФБС в Москве и области. 25 т — {local_rental.rub(shifts.PRICES[shifts.CRANE])} за 8 часов без подачи. "
        "Вес 14 марок, расчёт по накладной и сравнение затрат на ожидание фур."
    ),
    "skolko-vesit-bortovoy-kamen-kakoy-kran-nuzhen": (
        "БР100.30.15 весит 100 кг по данным МЖБИ-17. Поддон из 18 штук у двух заводов весит 1 790 или 1 800 кг. "
        "Расчёт партии и заказ крана для разгрузки."
    ),
    "arenda-avtokrana-50-tonn": (
        "Когда нужен автокран 50 тонн. Сравнение Liebherr и Grove по стреле, рабочему вылету "
        "и условиям на площадке."
    ),
    "skolko-stoit-arenda-krana": (
        "Сколько стоит один подъём и когда выгоднее смена. Дорожный автокран 25 т — 23 880 ₽ за 8 часов с машинистом и топливом. Подача отдельно."
    ),
    "propusk-avtokrana-v-moskvu-mkad-ttk": (
        "Когда автокрану нужен пропуск на МКАД и ТТК. "
        "Как проверить маршрут, зону действия пропуска и необходимость спецразрешения."
    ),
    "razreshenie-na-rabotu-krana-moskva": (
        "Какие документы проверяют перед работой крана в Москве. "
        "Когда нужны ППР, технологическая карта, наряд-допуск и согласование ограничения движения."
    ),
    "montazh-vitrazhey-ferm-stenovyh-paneley-kranom-fnp-461-p-163": (
        "Монтаж витражей и стеновых панелей краном. Требования пункта 163 ФНП № 461, "
        "пример вакуумного захвата для стеклопакета и данные для расчёта крана в Москве."
    ),
}

def title_price(p, *, estimate=False):
    """Варианты ценового уточнения для title, от длинного к короткому.

    Для расчётной суммы «ориентир» сохраняется, если число помещается в title.
    Если не влезает даже «от 16 300 ₽» — уточнения не будет вовсе. Для техники
    без цены вариант один: «цена под запрос» либо влезает, либо выкидывается.
    Придумывать вместо неё сумму нельзя, а тянуть слово «цена» ради слова «цена»
    незачем.
    """
    if p and estimate:
        return ["ориентир " + money(p), "стоимость смены"]
    return ["цена " + money(p).lower(), money(p).lower()] if p else ["цена под запрос"]

def shift_title_options(price):
    if not price:
        return title_price(price)
    return [*title_price(price, estimate=True), "цена смены", "цены"]

def hour_price(p):
    """Оценочная цена за час — из расчёта 8-часовой смены (мин. заказ всё равно смена)."""
    if not p: return None
    return int(round(p / 8 / 10.0)) * 10

def price_hour_html(p):
    hp = hour_price(p)
    return ' <span class="price-hour">≈ %s ₽/час</span>' % format(hp, ",d").replace(",", " ") if hp else ""

# ---------------------------------------------------------------- данные
# Цены — реальный прайс-лист Аркона (собственный парк) от 19.03.2026,
# см. arkona-price-list-2026-03-19.md. До 03.09.2026 здесь были угаданные
# ориентировочные цены без источника; правка — по прямому запросу
# пользователя («цена по запросу» у конкурентов раздражает, нужна
# реальная цена сразу, даже высокая — лишь бы не выдуманная»).
# Для каждого тоннажа взят самый дешёвый вариант из прайса (минимальная
# длина стрелы/база, не вездеход, если он дороже) — так же, как раньше
# работало "от". 90/100/150/250 т раньше были «под запрос» — теперь есть
# реальные цифры.
AVTOKRAN = [(16, None), (25, 24000), (32, 28000), (40, 45400), (50, 52200), (60, 68200),
            (70, 81600), (90, 108800), (100, 134000), (150, 174200), (200, None), (250, 263600)]

TYPES = [
  dict(slug="avtokrany", name="Автокраны", one="автокрана", price=24000,
       meta="16–250 т в каталоге",
       lead="КРАН365 сдаёт автокраны с оператором в Москве и Московской области. В каталоге 15 классов от 16 до 250 т, "
            "для 10 опубликованы ориентиры за смену. Подачу и наличие машины подтверждаем по адресу и дате."),
  dict(slug="avtovyshki", name="Автовышки", one="автовышки", price=19200,
       meta="рабочие высоты 18–50 м",
       lead="КРАН365 организует аренду автовышек с оператором в Москве и Московской области. В каталоге семь классов рабочей высоты от 18 до 50 м. Модель подбираем по высоте, боковому вылету и нагрузке в люльке. Подачу и доступность подтверждаем по адресу и дате."),
  dict(slug="manipulyatory", name="Манипуляторы", one="манипулятора", price=20300,
       meta="классы 3–15 т по стреле",
       lead="КРАН365 организует аренду манипуляторов с оператором в Москве и Московской области. Подбираем машину для погрузки, перевозки и установки груза по его массе, габаритам, маршруту и рабочему вылету."),
  dict(slug="ekskavatory", name="Экскаваторы", one="экскаватора", price=19600,
       meta="мини, колёсные, гусеничные, погрузчики",
       lead="КРАН365 сдаёт экскаваторы с оператором в Москве и Московской области. В таблице есть мини-экскаваторы от 1,5 т, колёсные и гусеничные машины и экскаваторы-погрузчики. Оператор и топливо входят в опубликованный ориентир за смену. Подачу и навесное оборудование рассчитываем по объекту."),
  dict(slug="samosvaly", name="Самосвалы", one="самосвала", price=20000,
       meta="10 – 20 м³, вывоз грунта и мусора",
       lead="КРАН365 подбирает самосвалы с водителем для вывоза грунта, строительного мусора и снега в Москве и Московской области. Для расчёта рейсов укажите объём и тип груза, адрес погрузки и место приёма."),
  dict(slug="traly", name="Тралы и негабарит", one="трала", price=48000,
       meta="ориентир для трала 20 т",
       lead="Для перевозки крана или экскаватора в Москве и Московской области КРАН365 подбирает трал по массе и габаритам техники в транспортном положении. Стоимость зависит от маршрута, числа рейсов и условий погрузки."),
]
# Гусеничные и башенные краны: собственного прайса (Аркона, Спецкар) на них нет. Цена «от» —
# нижняя граница открытых прайсов арендодателей Москвы на 14.10.2026, по решению владельца
# («ищи цены в интернете» / «от 240 000 ₽ / месяц»):
#   гусеничные 50+ т — XCMG XGC55 (55 т) 36 000 ₽/смена, РМЗ СКГ-63/100 38 000, XCMG XGC75 40 000
#   (mtarenda.ru/catalog/gusenichnye-krany/); МКГС-100 35–45 тыс. (dcs-rent.ru, spec-technix.ru);
#   башенные — от 240 000 ₽/мес (kranauto.ru/price/), у других «от» 290–320 тыс. (rentakran.ru).
# market=True: недельный дрейф ±1% к этим ценам НЕ применяется — они рыночные, а не из своего прайса.
# unit="месяц": цена за месяц аренды, монтаж/демонтаж/перебазировка считаются отдельно.
TYPES += [
  dict(slug="gusenichnye-krany", name="Гусеничные краны", one="гусеничного крана", price=36000, market=True,
       meta="тяжёлый монтаж и перебазировка",
       reference=("XCMG XGC55", "https://mtarenda.ru/catalog/gusenichnye-krany/gusenichnyy-kran-xcmg-xgc55/"),
       lead="КРАН365 организует аренду гусеничных кранов для тяжёлого монтажа в Москве и Московской области. "
            "Подбираем кран по грузу, высоте и рабочему вылету. Перебазировку, сборку и разборку согласуем в смете."),
  dict(slug="bashennye-krany", name="Башенные краны", one="башенного крана", price=240000, unit="месяц", market=True,
       meta="аренда на объект и монтаж",
       reference=("Liebherr 40 K", "https://www.kranauto.ru/price/"),
       lead="КРАН365 организует аренду башенных кранов на строительные объекты в Москве и Московской области. "
            "По плану площадки подбираем высоту и вылет. Стоимость аренды, доставки, монтажа и демонтажа согласуем отдельными строками."),
]
TYPE_BY_SLUG = {t["slug"]: t for t in TYPES}

# Автовышки по высоте и манипуляторы по тоннажу стрелы.
# VYSHKI, EKSK, SAMOSVAL — реальные цены Аркона (arkona-price-list-2026-03-19.md).
# Автовышка 50 м намеренно осталась None: в прайсе есть 45 м (37 600) и сразу
# 60 м (64 200), а 50 м как отдельного класса машины у Аркона нет — ставить сюда
# число значило бы придумать его. Честнее «под запрос», как для редких тоннажей.
VYSHKI = [(18,19200),(21,20000),(28,21400),(32,24000),(40,32960),(45,37600),(50,None)]
# MANIP обновлён 05.09.2026: пользователь подтвердил пересчитать пропорционально
# от единственной цифры Аркона (7т = 25 600 ₽/смена, реальная), раз полного
# прайса по остальным тоннажам манипуляторов нет. Коэффициент = 25600/12500
# (старая угаданная цена 7т) = 2.048, применён ко всей лестнице и округлён до
# сотен. Это ОЦЕНКА, а не подтверждённая Аркона цифра (кроме самого 7т) —
# честно, но раз лестница иначе выглядела бы сломанной (7т дороже 8т), это
# лучше, чем оставить только один класс поднятым, а остальные заниженными.
MANIP_REFERENCE_DATE = "19 марта 2026 года"
MANIP_REFERENCE_PRICE = 25600
MANIP = [(3, 20300), (5, 22300), (7, MANIP_REFERENCE_PRICE), (8, 30500), (10, 36700), (12, None), (15, None)]

MANIP_CHARTS = {
    5: (
        "PALFINGER PK 18.001L SLD 3 (STD SL4)",
        "3 100 кг на вылете 5,7 м и 2 100 кг на 8,2 м",
        "https://static-prod.paldesk.palfinger.com/catalog-explorer/svg/26154_94209.svg",
        "производитель",
    ),
    8: (
        "АНТ 21-5ТЛ",
        "8 000 кг на 2,5 м и 450 кг на 20 м",
        "https://uzst.ru/tech/krano-manipulyatornye-ustanovki/krano-manipulyatornye-ustanovki-ant/kmu-ant-21-5tl",
        "завод УЗСТ",
    ),
}

# Длина стрелы и класс для сравнения. Для 21 и 28 м ставка зависит от исполнения 25 т.
BOOM_CLASSES = ((21, 25), (28, 25), (30, 32), (34, 40), (40, 50),
                (46, 60), (50, 70), (56, 90), (60, 100), (70, None))

# Экскаваторы: (slug, название, ковш/класс, цена)
EKSK = [
  ("mini-1-3","Мини-экскаватор 1,5–3 т","ковш 0,08–0,12 м³, для узких мест",19600),
  ("mini-5","Мини-экскаватор 5 т","траншеи, планировка, навесное по задаче",21400),
  ("mini-7","Мини-экскаватор 7 т","ковш 0,3 м³, гидромолот",24400),
  ("kolesnyj-160","Экскаватор колёсный 160 серии","ковш 1 м³, город",26600),
  ("kolesnyj-200","Экскаватор колёсный 200 серии","ковш 1 м³, гидромолот",30400),
  ("gusenichnyj-130-190","Экскаватор гусеничный 130–190","ковш 0,6–1 м³",25600),
  ("gusenichnyj-200-220","Экскаватор гусеничный 200–220","класс 20–22 т, котлованы и погрузка грунта",30000),
  ("gusenichnyj-320-330","Экскаватор гусеничный 320–330","ковш 1,5–2 м³, тяжёлый",40200),
  ("pogruzchik-3cx","Экскаватор-погрузчик JCB 3CX","копание и фронтальная погрузка",26200),
  ("pogruzchik-4cx","Экскаватор-погрузчик JCB 4CX","ковш и режимы поворота по комплектации",27000),
]

# Самосвалы: (slug, название, объём/особенность, цена)
SAMOSVAL = [
  ("10-14-m3","Самосвал 10–14 м³","городской, узкие дворы",20000),
  ("15-m3","Самосвал 15 м³","вывоз грунта и снега",21400),
  ("20-m3","Самосвал 20 м³","максимальный объём за рейс",23200),
  ("vezdehod","Самосвал-вездеход","полный привод, бездорожье",24000),
]

# Исторический коэффициент фиксирует уже опубликованные ориентиры.
# Обновление тарифа требует сверки с новым прайсом и даты этой сверки.
def _read_price_drift_pct():
    import json as _json, os as _os
    path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "price_drift.json")
    if _os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return _json.load(f).get("pct", 0.0)
    return 0.0

_PRICE_DRIFT_PCT = _read_price_drift_pct()
_PRICE_DRIFT_FACTOR = 1 + _PRICE_DRIFT_PCT / 100.0


def price_adj(p):
    """Применяет текущий недельный дрейф к базовой (Аркона) цене, округляя
    до десятков рублей. При pct=0 возвращает p как есть."""
    return int(round(p * _PRICE_DRIFT_FACTOR / 10.0)) * 10 if p else p


def _apply_price_drift():
    global AVTOKRAN, VYSHKI, MANIP, STRELA, EKSK, SAMOSVAL
    AVTOKRAN = [(t, shifts.PRICES[shifts.CRANE] if t == 25 else price_adj(p)) for t, p in AVTOKRAN]
    VYSHKI = [(h, shifts.PRICES[shifts.LIFT] if h == 28 else price_adj(p)) for h, p in VYSHKI]
    MANIP = [(t, price_adj(p)) for t, p in MANIP]
    class_rates = dict(AVTOKRAN)
    STRELA = [(m, class_rates[t] if t and m not in (21, 28) else None, t)
              for m, t in BOOM_CLASSES]
    EKSK = [(s, n, d, price_adj(p)) for s, n, d, p in EKSK]
    SAMOSVAL = [(s, n, d, price_adj(p)) for s, n, d, p in SAMOSVAL]
    # TYPES определён раньше по файлу — те же dict-объекты уже висят в
    # TYPE_BY_SLUG, мутируем на месте, чтобы обе ссылки видели новую цену.
    for t in TYPES:
        if t.get("market"):
            continue
        t["price"] = price_adj(t["price"])

_apply_price_drift()

# Блог: (slug, заголовок, лид, содержимое-блоки)
from data_rf import GEO_RF, BLOG_RF   # автоген: 30 городов РФ + 16 статей блога
from data_cat import CATS             # автоген: 12 новых категорий спецтехники
from data_tonnage import TONNAGE      # уникальный контент страниц автокранов по тоннажу
from data_strela import STRELA_DATA   # уникальный контент страниц по длине стрелы (ось: геометрия)
from data_marki import MARKI_DATA     # уникальный контент страниц марок (ось: эксплуатация)
from data_vysh_manip import VYSHKI_DATA, MANIP_DATA  # автовышки (ось: работа на высоте) и манипуляторы (ось: экономика рейса)
from data_zemlya import EKSK_DATA, SAMOSVAL_DATA     # экскаваторы (ось: грунт и производительность) и самосвалы (ось: экономика вывоза)
from data_geo_mo import GEO_MO_DATA   # гео Москвы и области (ось: логистика подачи и местные условия)
from data_tasks import TASKS_DATA     # страницы услуг (ось: ход работы, а не список техники)
from data_hubs import HUBS_DATA, HUB_EXTRA       # хабы без своей ветки: тралы, гусеничные и башенные краны
from data_geo_rf import GEO_RF_DATA   # гео городов России (ось: региональная специфика, честно про партнёрскую сеть)
from data_blog_base import BLOG_BASE   # 6 базовых статей, переписанных из коротких заготовок
from data_blog_new import BLOG_NEW     # автономный контент-конвейер, см. память kran365-media-strategy
from data_blog_seo_batch1 import BLOG_SEO_BATCH1   # партия 2: под проверенные SEO-возможности
from data_blog_daily_20260902 import BLOG_DAILY_20260902   # дневная статья автономного конвейера
from data_blog_daily_20260903 import BLOG_DAILY_20260903   # дневная статья автономного конвейера
from data_blog_daily_20260904 import BLOG_DAILY_20260904   # дневная статья автономного конвейера
from data_blog_daily_20260905 import BLOG_DAILY_20260905   # дневная статья автономного конвейера
from data_blog_daily_20260906 import BLOG_DAILY_20260906   # дневная статья автономного конвейера
from data_blog_daily_20260907 import BLOG_DAILY_20260907   # дневная статья автономного конвейера
from data_blog_daily_20260908 import BLOG_DAILY_20260908   # дневная статья автономного конвейера
from data_blog_daily_20260909 import BLOG_DAILY_20260909   # дневная статья автономного конвейера
from data_blog_daily_20260909b import BLOG_DAILY_20260909B   # дневная статья автономного конвейера
from data_blog_daily_20260910 import BLOG_DAILY_20260910   # дневная статья автономного конвейера
from data_blog_daily_20260911 import BLOG_DAILY_20260911   # дневная статья автономного конвейера
from data_blog_daily_20260914 import BLOG_DAILY_20260914   # дневная статья автономного конвейера
from data_blog_daily_20260915 import BLOG_DAILY_20260915   # дневная статья автономного конвейера
from data_blog_daily_20260916 import BLOG_DAILY_20260916   # дневная статья автономного конвейера
from data_blog_daily_20260917 import BLOG_DAILY_20260917   # дневная статья автономного конвейера
from data_blog_daily_20260918 import BLOG_DAILY_20260918   # дневная статья автономного конвейера
from data_blog_daily_20260919 import BLOG_DAILY_20260919   # дневная статья автономного конвейера
from data_blog_daily_20260920 import BLOG_DAILY_20260920   # дневная статья автономного конвейера
from data_blog_daily_20260924 import BLOG_DAILY_20260924   # дневная статья автономного конвейера
from data_blog_daily_20260924b import BLOG_DAILY_20260924B   # 2-я и 3-я статьи дня (норма 3/день)
from data_blog_daily_20260925 import BLOG_DAILY_20260925, BLOG_EXTRA_20260925   # 3 статьи дня по seo-2026-playbook (FAQ + источники)
from data_blog_daily_20260926 import BLOG_DAILY_20260926, BLOG_EXTRA_20260926   # 3 статьи дня: ветер, погрузчики, кран на газоне
from data_blog_daily_20260927 import BLOG_DAILY_20260927, BLOG_EXTRA_20260927   # 3 статьи дня: блоки ФБС, автокран 25 или 32 т, пропуск в Москву
from data_blog_daily_20260928 import BLOG_DAILY_20260928, BLOG_EXTRA_20260928   # 3 статьи дня: плиты ПАГ, мини- или фронтальный погрузчик, документы автокрана
from data_blog_daily_20260929 import BLOG_DAILY_20260929, BLOG_EXTRA_20260929   # 3 статьи дня: сваи, бетононасос или бадья, кран у теплотрассы
from data_blog_daily_20260930 import BLOG_DAILY_20260930, BLOG_EXTRA_20260930   # 3 статьи дня: плита 2П30.18-30, башенный кран или автокран, страховка ОПО
from data_blog_daily_20261001 import BLOG_DAILY_20261001, BLOG_EXTRA_20261001   # 3 статьи дня: масса контейнера 20/40 футов, автокран 16 или 25 т, ямобур и кран у метро
from data_blog_daily_20261002 import BLOG_DAILY_20261002, BLOG_EXTRA_20261002   # 3 статьи дня: масса бортового камня, автогрейдер или бульдозер, экскаватор и ямобур у водопровода/канализации
from data_blog_daily_20261004 import BLOG_DAILY_20261004, BLOG_EXTRA_20261004   # 3 статьи дня: плита ФЛ, грунтовый каток 12/18 т, ордер ОАТИ
from data_blog_daily_20261005 import BLOG_DAILY_20261005, BLOG_EXTRA_20261005
from data_blog_daily_20261007 import BLOG_DAILY_20261007, BLOG_EXTRA_20261007   # 3 статьи дня: труба 12 м, миксер 7/9 м³, подземный кабель
from data_blog_daily_20261009 import BLOG_DAILY_20261009, BLOG_EXTRA_20261009   # 3 статьи дня: арматура 12 м, автокран 32 или 50 т, таблички на кране ФНП п. 121
from data_blog_daily_20261013 import BLOG_DAILY_20261013, BLOG_EXTRA_20261013
from data_blog_daily_20261014 import BLOG_DAILY_20261014, BLOG_EXTRA_20261014
from data_blog_daily_20261016 import BLOG_DAILY_20261016, BLOG_EXTRA_20261016
from data_blog_daily_20261018 import BLOG_DAILY_20261018, BLOG_EXTRA_20261018
from data_blog_daily_20261019 import BLOG_DAILY_20261019, BLOG_EXTRA_20261019
from data_blog_daily_20261022 import BLOG_DAILY_20261022, BLOG_EXTRA_20261022
from data_blog_daily_20261025 import BLOG_DAILY_20261025, BLOG_EXTRA_20261025
from data_blog_daily_20261030 import BLOG_DAILY_20261030, BLOG_EXTRA_20261030   # 3 статьи дня: п. 124 ФНП, Fassi F135A/F215A, п. 112 ФНП (контактные провода)
from data_blog_daily_20261112 import BLOG_DAILY_20261112, BLOG_EXTRA_20261112
from data_blog_daily_20261230 import BLOG_DAILY_20261230, BLOG_EXTRA_20261230
from data_blog_daily_20261125 import BLOG_DAILY_20261125, BLOG_EXTRA_20261125
from data_blog_daily_20261124 import BLOG_DAILY_20261124, BLOG_EXTRA_20261124
from data_blog_daily_20261123 import BLOG_DAILY_20261123, BLOG_EXTRA_20261123
from data_blog_daily_20261115 import BLOG_DAILY_20261115, BLOG_EXTRA_20261115   # 3 статьи дня 15.11: п. 131 ФНП, пп. 119-120 ФНП, Fassi F110B/F195A   # 3 статьи дня: п. 137 ФНП (журнал СГП и тары), Fassi F155A/F245A, п. 123 ФНП (связь выше 36 м)
from data_blog_daily_20261029 import BLOG_DAILY_20261029, BLOG_EXTRA_20261029   # 3 статьи дня: п. 129 ФНП, Fassi F195A/F245A, пп. 138-141 ФНП
from data_blog_daily_20261028 import BLOG_DAILY_20261028, BLOG_EXTRA_20261028   # 3 статьи дня: п. 156 ФНП, Fassi F155A/F215A, пп. 157-158 ФНП
from data_blog_daily_20261027 import BLOG_DAILY_20261027, BLOG_EXTRA_20261027   # 3 статьи дня: пп. 164-170 ФНП, Fassi F135A/F195A, испытания манипулятора
from data_blog_daily_20261026 import BLOG_DAILY_20261026, BLOG_EXTRA_20261026   # 3 статьи дня: п. 153 ФНП, Fassi F110B/F155A, пп. 235–241 ФНП   # 3 статьи дня: п. 126 ФНП, Fassi F135A/F155A, п. 136 ФНП
from data_blog_daily_20261023 import BLOG_DAILY_20261023, BLOG_EXTRA_20261023   # 3 статьи дня: п. 114 ФНП, Fassi F195A/F215A, подача груза в окно (п. 115)
from data_blog_daily_20261015 import BLOG_DAILY_20261015, BLOG_EXTRA_20261015   # 3 статьи дня: перемычки ПБ, Fassi F135A/F245A, грейфер ФНП п. 130   # 3 статьи дня: марши ЛМ, Bobcat S590/T590, температура ФНП п. 132   # 3 статьи дня: стальной лист 1500x6000, Kubota U27-4/U55-4, ФНП п. 128
from data_blog_daily_20261012 import BLOG_DAILY_20261012, BLOG_EXTRA_20261012   # 3 статьи дня: профильная труба 12 м, Bobcat S450/S650, водитель в кабине (ФНП п. 125)
from data_blog_daily_20261011 import BLOG_DAILY_20261011, BLOG_EXTRA_20261011   # 3 статьи дня: уголок 12 м, автокран 16 т 4×2/6×6, ограничитель и вес груза (ФНП п. 134)
from data_blog_daily_20261010 import BLOG_DAILY_20261010, BLOG_EXTRA_20261010   # 3 статьи дня: поддон кирпича, погрузчик 3 или 5 т, кран у котлована (СНиП 12-03-2001 табл. 1)
from data_blog_daily_20261008 import BLOG_DAILY_20261008, BLOG_EXTRA_20261008   # 3 статьи дня: швеллер 12 м, паукообразный мини-кран или автокран, сроки осмотра стропов
from data_blog_daily_20261006 import BLOG_DAILY_20261006, BLOG_EXTRA_20261006   # 3 статьи дня: двутавр 12 м, экскаватор 20/30 т, ответственность за кран   # 3 статьи дня: плита ПК, JCB 3CX/4CX, стеснённые условия
from data_blog_daily_20261003 import BLOG_DAILY_20261003, BLOG_EXTRA_20261003   # 3 статьи дня: кольцо колодца КС, самосвал 10 или 20 кубов, опасная зона работы крана
from data_blog_topics import BLOG_TOPICS
from data_cat_deepdive import CAT_DEEPDIVE   # доп. контент 24 категорий — Яндекс пометил малоценными 01.09.2026
from data_task_deepdive import TASK_DEEPDIVE # доп. контент 10 услуг — тот же заход
BLOG = list(BLOG_BASE) + BLOG_RF + BLOG_NEW + BLOG_SEO_BATCH1 + BLOG_DAILY_20260902 + BLOG_DAILY_20260903 + BLOG_DAILY_20260904 + BLOG_DAILY_20260905 + BLOG_DAILY_20260906 + BLOG_DAILY_20260907 + BLOG_DAILY_20260908 + BLOG_DAILY_20260909 + BLOG_DAILY_20260909B + BLOG_DAILY_20260910 + BLOG_DAILY_20260911 + BLOG_DAILY_20260914 + BLOG_DAILY_20260915 + BLOG_DAILY_20260916 + BLOG_DAILY_20260917 + BLOG_DAILY_20260918 + BLOG_DAILY_20260919 + BLOG_DAILY_20260920 + BLOG_DAILY_20260924 + BLOG_DAILY_20260924B + BLOG_DAILY_20260925 + BLOG_DAILY_20260926 + BLOG_DAILY_20260927 + BLOG_DAILY_20260928 + BLOG_DAILY_20260929 + BLOG_DAILY_20260930 + BLOG_DAILY_20261001 + BLOG_DAILY_20261002 + BLOG_DAILY_20261003 + BLOG_DAILY_20261004 + BLOG_DAILY_20261005 + BLOG_DAILY_20261006 + BLOG_DAILY_20261007 + BLOG_DAILY_20261008 + BLOG_DAILY_20261009 + BLOG_DAILY_20261010 + BLOG_DAILY_20261011 + BLOG_DAILY_20261012 + BLOG_DAILY_20261013 + BLOG_DAILY_20261014 + BLOG_DAILY_20261015 + BLOG_DAILY_20261016 + BLOG_DAILY_20261018 + BLOG_DAILY_20261019 + BLOG_DAILY_20261022 + BLOG_DAILY_20261023 + BLOG_DAILY_20261025 + BLOG_DAILY_20261026 + BLOG_DAILY_20261027 + BLOG_DAILY_20261028 + BLOG_DAILY_20261029 + BLOG_DAILY_20261030 + BLOG_DAILY_20261112 + BLOG_DAILY_20261115 + BLOG_DAILY_20261123 + BLOG_DAILY_20261124 + BLOG_DAILY_20261125 + BLOG_DAILY_20261230
# Поля статьи сверх кортежа BLOG (FAQ, источники, дата проверки фактов) — по
# скелету статьи seo-2026-playbook. Кортеж не расширяем: его по четыре поля
# распаковывают feed_gen, rebuild_blog_hub_cards и хаб блога.
from data_blog_faq_backfill import BLOG_FAQ_BACKFILL   # FAQ-бэкфилл старых статей (только faqs, без sources)
# Порядок мержа: сначала бэкфилл, потом дневные — если у статьи появится полноценная
# запись с источниками, она перекроет бэкфилл-заглушку с одним FAQ.
BLOG_EXTRA = dict(BLOG_FAQ_BACKFILL, **BLOG_EXTRA_20260925, **BLOG_EXTRA_20260926, **BLOG_EXTRA_20260927, **BLOG_EXTRA_20260928, **BLOG_EXTRA_20260929, **BLOG_EXTRA_20260930, **BLOG_EXTRA_20261001, **BLOG_EXTRA_20261002, **BLOG_EXTRA_20261003, **BLOG_EXTRA_20261004, **BLOG_EXTRA_20261005, **BLOG_EXTRA_20261006, **BLOG_EXTRA_20261007, **BLOG_EXTRA_20261008, **BLOG_EXTRA_20261009, **BLOG_EXTRA_20261010, **BLOG_EXTRA_20261011, **BLOG_EXTRA_20261012, **BLOG_EXTRA_20261013, **BLOG_EXTRA_20261014, **BLOG_EXTRA_20261015, **BLOG_EXTRA_20261016, **BLOG_EXTRA_20261018, **BLOG_EXTRA_20261019, **BLOG_EXTRA_20261022, **BLOG_EXTRA_20261023, **BLOG_EXTRA_20261025, **BLOG_EXTRA_20261026, **BLOG_EXTRA_20261027, **BLOG_EXTRA_20261028, **BLOG_EXTRA_20261029, **BLOG_EXTRA_20261030, **BLOG_EXTRA_20261112, **BLOG_EXTRA_20261115, **BLOG_EXTRA_20261123, **BLOG_EXTRA_20261124, **BLOG_EXTRA_20261125, **BLOG_EXTRA_20261230)

# Источники под статьи, где в тексте уже названа конкретная норма (ГК/ФНП/ГОСТ/ПП).
# Подмешиваем checked+sources в существующую запись FAQ, не затирая faqs.
from data_blog_sources_backfill import BLOG_SOURCES_BACKFILL
for _slug, _src in BLOG_SOURCES_BACKFILL.items():
    if _slug in BLOG_EXTRA:
        BLOG_EXTRA[_slug] = dict(BLOG_EXTRA[_slug], **_src)
    else:
        BLOG_EXTRA[_slug] = dict(_src)

# Марки автокранов
MARKI = [
  ("liebherr","Liebherr","Мобильные краны Liebherr LTM. Подачу и комплектацию сверяем по модели, площадке и маршруту."),
  ("ivanovec","Ивановец","Российские автокраны 25–50 тонн на шасси КамАЗ и Урал. Рабочая лошадка стройки: неприхотливы, проходимы, оптимальны по цене смены."),
  ("galichanin","Галичанин","Отечественные автокраны 25–100 тонн с длинной стрелой. Хорошее соотношение грузоподъёмности и цены, доступны вездеходные версии."),
  ("klincy","Клинцы","Автокраны 25–40 тонн Клинцовского завода на шасси КамАЗ, МАЗ, Урал. Надёжны в городских и полевых условиях, просты в обслуживании."),
  ("zoomlion","Zoomlion","Дорожные автокраны Zoomlion ZTC. Модель и рабочий вылет проверяем по заводской таблице."),
  ("xcmg","XCMG","Дорожные автокраны XCMG XCT и All Terrain серии XCA. Сверяем модель и вылет по заводской документации."),
  ("kato","Kato","Японские автокраны 25–160 тонн. Компактные, точные в управлении, ценятся на монтаже в городе и на ограниченных площадках."),
  ("grove","Grove","Краны Grove GMK. Сверяем полный индекс, длину стрелы и рабочую нагрузку по заводской таблице."),
  ("terex","Terex","Terex Demag AC 100-4L и AC 250-5. Обозначения Tadano и габариты для расчёта подачи."),
  ("sany","SANY","Дорожные автокраны SANY STC. Сравниваем стрелу, опоры и условия подачи по версии."),
]

# H1 страниц марок: точечный override под реальные формулировки запросов из Search Console.
# Liebherr (10.10.2026): 246 показов за 28 дней при 0 кликов и позиции ~25; больше трети
# показов — кириллическое «либхер» («аренда крана либхер», «кран либхер аренда»), а
# на странице это написание не встречалось. Добавляем в H1/title, факты не меняем.
MARKA_H1_OVERRIDE = {
  "terex": "Аренда автокрана Terex Demag",
  "liebherr": "Аренда автокрана Liebherr (Либхер)",
  "xcmg": "Аренда автокрана XCMG в Москве",
  "kato": "Аренда автокрана KATO в Москве",
  "ivanovec": "Аренда автокрана «Ивановец»",
  "galichanin": "Аренда автокрана «Галичанин»",
  "klincy": "Аренда автокрана «Клинцы»",
}

PROJECT_LIFT_TASKS = {
    "montazh-angara": "Автокран для монтажа ангара",
    "montazh-metallokonstrukciy": "Автокран для монтажа металлоконструкций",
    "takelazhnye-raboty": "Такелажные работы и перемещение станков",
    "ustanovka-septika": "Подача и установка септика краном",
}

TASK_H1_OVERRIDE = {
  "demontazh-zdaniy": "Демонтаж зданий в Москве и области",
  "ustanovka-stolbov": "Установка столбов и опор бурильно-крановой машиной в Москве и области",
  "vyvoz-grunta": "Вывоз грунта с погрузкой в Москве и области",
  "vyvoz-snega": "Вывоз снега с погрузкой в Москве и области",
  "uborka-snega-mtz": "Уборка снега трактором МТЗ в Москве и области",
  "podem-na-kryshu": "Подъём оборудования на кровлю автокраном в Москве и области",
}

# Основа title по умолчанию — название услуги. Для вывоза снега в выдаче почти все
# страницы первой десятки держат в title «с погрузкой» (разбор конкурентов 27.09.2026):
# без этого уточнения запрос «вывоз снега с погрузкой» страница закрывает хуже.
TASK_TITLE_CORE = {
  "vyvoz-snega": "Вывоз снега с погрузкой",
  "vyvoz-grunta": "Вывоз грунта с погрузкой",
  "podem-na-kryshu": "Подъём оборудования на кровлю краном",
}

# В блоке «Какая техника нужна» общий текст говорит про массу груза и высоту подъёма —
# это верно для крановых задач и бессмысленно там, где крана нет. Для таких услуг —
# своя формулировка того, от чего зависит состав техники.
TASK_TECH_NOTE = {
  "podem-na-kryshu": "Для подбора сверим паспорт поставки, план кровли и положение крана. Фотографии дополнят схему.",
  "montazh-angara": "Для расчёта нужны длина и масса ферм, рабочие вылеты и возможные стоянки у каждой рамы.",
  "montazh-metallokonstrukciy": "Модель проверяем по каждому подъёму, включая дальние точки монтажа и ограничения проезда.",
  "takelazhnye-raboty": "Потребность в кране, наземной оснастке и бригаде проверяем отдельно для каждого участка маршрута.",
  "vyvoz-snega": "Точный состав техники зависит от объёма снега, расстояния до снегоприёмного пункта "
                 "и ширины проездов на объекте — подберём бесплатно по фото или плану территории.",
  "uborka-snega-mtz": "Сколько проходов и какая ширина захвата нужны, зависит от площади покрытия, "
                      "толщины снега и того, можно ли оставлять вал у края, — уточним по фото или плану территории.",
  "vyvoz-grunta": "Точный состав техники зависит от объёма и категории грунта, расстояния до полигона "
                  "и подъезда к котловану — подберём бесплатно по фото или плану участка.",
}

# Страницы под задачи клиента
TASKS = [
  ("montazh-angara","Монтаж ангара","монтажа ангара",
   "Подача автокрана с оператором для монтажа каркаса ангара в Москве и Московской области. "
   "Смету согласуем по ведомости элементов, этапам работ и адресу.",
   "автокран с оператором", None,
   [("Как выбрать автокран для монтажа ангара?",
     "Передайте ведомость колонн, ферм и других подъёмов. Для каждого важны масса с оснасткой, высота установки "
     "и рабочий вылет от возможных стоянок. Технику подбираем по грузовым характеристикам и схеме площадки."),
    ("Сколько смен крана закладывать на ангар?",
     "Число смен рассчитываем по ведомости подъёмов, очередности работ, подготовке конструкций и времени перестановок. "
     "Укажите, в какие даты и интервалы кран нужен монтажной бригаде."),
    ("Что входит в смету?",
     "Смены автокрана с оператором и подачу по адресу считаем отдельно. Разгрузку, оснастку, строповку, ожидание "
     "и участие монтажной бригады согласуем по составу работ."),
    ("Какие документы и размеры нужны до заказа?",
     "Пришлите чертежи или ведомость элементов и схему площадки с воротами, зоной разгрузки, стоянками крана "
     "и точками установки. Укажите, кто отвечает за монтаж и какие документы уже подготовлены.")]),
  ("ustanovka-bytovki","Установка бытовки","установки бытовки",
   "Организуем перевозку, разгрузку и установку бытовок по Москве и Московской области. Для подбора техники уточним адреса, массу бытовки, размеры и расстояние до места установки.",
   "манипулятор или автокран", None,
   [("Чем ставить бытовку?", 'Если бытовку нужно также перевезти, сначала проверим возможность доставки на борту '
     '<a href="/manipulyatory/">манипулятора</a> и установки его стрелой. Если бытовка уже на объекте или стреле не хватает '
     'грузовой характеристики, рассмотрим <a href="/avtokrany/">автокран</a>.'),
    ("Сколько стоит перевозка или перестановка бытовки?",
     "КРАН365 рассчитывает перевозку с погрузкой и установкой по двум адресам. "
     "Для перестановки на одном участке уточняем подачу техники и объём подъёмных работ по этому адресу."),
    ("Что нужно для расчёта перевозки бытовки?","Пришлите места погрузки и выгрузки, дату, массу с оборудованием внутри, размеры, снимки подъездов и точки установки. Для переноса на том же участке достаточно одного адреса и схемы."),
    ("Что подготовить на площадке?","Сообщите, где должна стоять бытовка, какое основание подготовлено, где может встать техника и что может мешать въезду или установке. Нужны также точки захвата из документов на бытовку.")]),
  ("podem-na-kryshu","Подъём оборудования на кровлю","подъёма оборудования на кровлю",
   "Подбор автокрана для подачи чиллера, вентустановки или другого оборудования к согласованной точке на кровле в Москве и области. Смета по адресу и параметрам подъёма.",
   "автокран, подобранный под вылет и высоту", None,
   [("Сколько стоит подъём оборудования на кровлю?",
     "КРАН365 рассчитывает подъём оборудования на кровлю по объекту. В смете указываем подачу, смены автокрана "
     "с крановщиком и согласованную оснастку. Перемещение груза по кровле, монтаж и подключение согласуются отдельно."),
    ("Можно ли спустить старый чиллер и поднять новый за одну смену?",
     "Это зависит от обоих маршрутов и графика. Укажите массу, габариты, точки забора и приёмки каждого блока, "
     "время готовности старого агрегата к спуску и доставки нового. Уточните, кто отключает, демонтирует и вывозит старый блок. "
     "После проверки скажем, хватит ли одного крана и одной смены."),
    ("Какие параметры нужны для подбора крана?",
     "Сообщите транспортную массу и габариты оборудования, массу оснастки, высоту точки приёмки и рабочий вылет. "
     "Приложите фото въезда, документы на груз и схему площадки с парапетом, точками забора и установки."),
    ("Как измерить рабочий вылет?",
     "Вылет измеряют по горизонтали от оси вращения крана до вертикали грузового каната. "
     "При подборе проверяют расстояния и препятствия по всей траектории."),
    ("Что указать в заявке, если рабочий вылет ещё неизвестен?",
     "Отметьте на схеме возможную стоянку автокрана, точку забора груза и точку приёмки на кровле. "
     "Приложите размеры между этими точками, если они есть, и укажите высоту парапета. "
     "По схеме КРАН365 уточнит, какие размеры нужны для подбора крана."),
    ("Как поднять чиллер, если до проектной рамы кран не достаёт?",
     "Отметьте на плане проектную раму и возможную точку приёмки груза. Если подъём сразу на раму невозможен, "
     "специалисты по зданию проверяют нагрузку в точке приёмки и на маршруте по кровле. "
     "В смете отдельно согласуйте перемещение до рамы, защиту покрытия и ответственного за эти работы."),
    ("Можно ли запланировать подъём ночью или в выходные?",
     "Укажите желаемое окно. Возможность подачи и работ подтверждаем с учётом адреса, "
     "маршрута, графика допуска и доступности выбранной машины.")]),
  ("razgruzka-fur","Разгрузка фур","разгрузки фур",
   "Разгрузка фур автокраном или манипулятором в Москве и Московской области. КРАН365 подбирает машину по массе груза, высоте и рабочему вылету, а время подачи согласует с графиком склада.",
   "манипулятор / автокран", None,
   [("Как согласовать время разгрузки фуры?","Сообщите КРАН365 адрес, дату, окно прибытия фуры и время допуска на площадку. Время подачи подтвердим с учётом маршрута и доступности техники."),
    ("Чем лучше разгружать фуру?","КРАН365 сравнивает <a href=\"/manipulyatory/\">манипулятор</a> и <a href=\"/avtokrany/\">автокран</a> по массе самого тяжёлого места, рабочему вылету, высоте и месту для установки машины. Понадобятся фото кузова и места приёмки."),
    ("Можно ли заказать ночную разгрузку?","КРАН365 принимает заявки круглосуточно. Работы ночью или в выходные согласуем по адресу, графику доступа и наличию машины."),
    ("Что учитывается в смете на разгрузку?","КРАН365 рассчитывает работу машины по смене, подачу по адресу, возможное ожидание и согласованные дополнительные услуги, включая стропальщиков.")]),
  ("montazh-metallokonstrukciy","Монтаж металлоконструкций","монтажа металлоконструкций",
   "Подача автокрана с оператором для монтажа колонн, балок и металлических секций в Москве и области. "
   "Согласуем машину, маршрут и состав работ по ведомости подъёмов.",
   "автокран с оператором", None,
   [("Какие параметры нужны для выбора крана?",
     "Для каждого подъёма нужны масса элемента с оснасткой, его габариты, рабочий вылет и высота в точках "
     "забора и установки. Проверьте, где может стоять кран и что мешает перемещению груза."),
    ("Что уточнить по проекту производства работ до заказа?",
     'До расчёта уточните, кто ведёт монтаж, какая документация нужна на объекте и какие чертежи уже готовы. '
     'Перечень документов по выбранному крану согласуем при заказе. '
     '<a href="/blog/ppr-na-kran-kto-sostavlyaet/">Подробнее о ППР на кран</a>.'),
    ("Входят ли строповка и монтажники в аренду?",
     "В заявке укажите, кто выполняет строповку, принимает и крепит элементы. Аренду крана с оператором, "
     "оснастку и работу других специалистов согласуем по смете."),
    ("Как рассчитать подачу на несколько этапов?",
     "Сообщите даты, адрес, рабочие въезды и предполагаемые стоянки на каждом этапе. Раздельно уточним "
     "количество смен, подачу, перестановки и согласованные дополнительные работы.")]),
  ("ustanovka-septika","Установка септика и ёмкостей","установки септика и ёмкостей",
   "Подбор манипулятора или автокрана для перевозки и установки септика в Москве и области. "
   "Уточняем массу ёмкости, расстояние до точки установки, въезд и готовность площадки.",
   "манипулятор или автокран", None,
   [("Чем опустить септик или ёмкость?",
     "Подбираем машину по паспортной массе, габаритам и точкам подъёма, требуемой высоте и вылету "
     "от согласованного места установки крана. Данные о котловане и площадке нужны до выезда."),
    ("Можно ли совместить перевозку и установку?",
     "Если ёмкость ещё нужно доставить, укажите два адреса. Проверим, подходит ли "
     '<a href="/manipulyatory/">манипулятор</a> для перевозки и установки в одном заказе. '
     "Если ёмкость уже на участке, рассчитаем подачу машины для подъёма по месту."),
    ("Что передать для сметы?",
     "Укажите адреса, дату, модель и документы на ёмкость, массу и габариты, схему въезда и места установки. "
     "Пришлите сведения об основании рядом с котлованом и размеры проездов."),
    ("Что нужно согласовать с монтажниками?",
     "До выезда уточните, кто готовит основание, принимает ёмкость и выполняет крепление, обсыпку и подключение. "
     "Подбор техники и дополнительные работы считаем по согласованному составу заказа.")]),
  ("ustanovka-stolbov","Установка столбов и опор","установки столбов",
   "Бурение и установка опор освещения, ЛЭП, столбов ограждения и рекламных конструкций. Ямобур на базе крана-манипулятора бурит и сразу ставит опору.",
   "вездеход с КМУ, шнек 150–250 мм", 45400,
   [("Что входит в смену ямобура?","Согласуйте диаметр шнека и глубину скважин, включённый метраж, доплату за дополнительные метры и установку опор. Подачу рассчитываем по адресу."),
    ("Какие диаметры бурите?","Ориентир на странице относится к шнеку 150–250 мм. Для другого диаметра укажите размеры скважин по проекту и тип грунта, чтобы проверить оборудование и ставку."),
    ("Ставите опоры сразу после бурения?","Возможность установки за один выезд уточняем по массе и длине опоры, требуемому вылету, условиям подъезда и объёму бурения.")]),
  ("takelazhnye-raboty","Такелажные работы","такелажных работ",
   "Такелажные работы и перемещение станков в Москве и Московской области. "
   "Согласуем кран, оснастку и состав работ от разгрузки до согласованной точки передачи.",
   "кран и такелажная оснастка по маршруту", None,
   [("Сколько стоят такелажные работы в Москве?",
     "Смету считаем по маршруту и этапам, массе и габаритам груза, доступу на объект и составу техники. "
     "Подачу и работу крана, внутреннее перемещение и участие бригады согласуем отдельно."),
    ("Можно ли выполнить такелаж внутри цеха без автокрана?",
     "Это зависит от места забора, готовности груза к перемещению и маршрута. "
     "На участке внутри здания проверяем пол, проёмы и потребность в наземной оснастке. "
     "Автокран может потребоваться на этапе разгрузки или подачи."),
    ("Что передать для расчёта перемещения станка?",
     "Пришлите адрес, даты, паспортную массу и габариты в транспортной комплектации, места подхвата "
     "и схему маршрута от точки разгрузки до точки установки. Добавьте размеры проёмов и сведения о перекрытиях."),
    ("Входят ли строповка, монтаж и подключение в смету?",
     "Состав зависит от согласованных этапов. До заказа укажите, кто разгружает, стропует, принимает станок, "
     "крепит его на месте и выполняет подключение. Эти работы учитываются при согласовании сметы.")]),
  ("demontazh-zdaniy","Демонтаж зданий","демонтажа зданий",
   "Снос и демонтаж зданий, ангаров и промышленных сооружений. Экскаваторы с гидромолотом и крашером, вывоз строительного мусора самосвалами.",
   "экскаватор + самосвалы", None,
   [("Какая техника нужна для сноса?","Экскаватор с гидромолотом или крашером для разрушения, погрузчик для сбора и самосвалы для вывоза. Комплект подбираем по объёму объекта: для небольших зданий — колёсный экскаватор <a href=\"/ekskavatory/kolesnyj-160/\">160 серии</a>, для крупных — <a href=\"/ekskavatory/kolesnyj-200/\">200 серии</a> с гидромолотом."),
    ("Вывозите мусор?","Да, вывозим строительный мусор самосвалами на лицензированные полигоны, с документами о размещении отходов."),
    ("Считаете объём заранее?","Да, по площади и материалу здания рассчитаем количество рейсов и итоговую стоимость до начала работ.")]),
  ("vyvoz-grunta","Вывоз грунта","вывоза грунта",
   "Вывоз грунта самосвалами в Москве и области с погрузкой или под экскаватор заказчика. Расчёт по адресу и объёму.",
   "экскаватор и самосвалы по объёму грунта", None,
   [("Сколько грунта вывозит самосвал за один рейс?", "Для расчёта КРАН365 уточняет плотность грунта, допустимую массу груза и вместимость кузова. Влажный грунт может ограничить загрузку по массе ещё до заполнения кузова."),
    ("Какие документы нужны?", "Укажите требования объекта и принимающей площадки. Перечень документов и способ подтверждения объёма согласуем перед выездом."),
    ("Можно заказать только самосвалы?", 'Да, сообщите время работы вашего экскаватора, адрес и точку приёма. Если подъезд грунтовый, уточним возможность подачи <a href="/samosvaly/vezdehod/">самосвала-вездехода</a>.')]),
  ("vyvoz-snega","Вывоз снега","вывоза снега",
   "Вывоз снега с погрузкой в Москве и области. Стоимость зависит от числа смен техники, маршрута и условий приёма.",
   "погрузчик и самосвалы по объёму снега", None,
   [("Можно заказать разовый вывоз снега?", "Да. Для разового заказа укажите адрес, объём и удобное время работ. Для сезонного договора согласуем график и порядок вызова."),
    ("Куда вывозите снег?", "На согласованный снегоприёмный пункт. Уточним маршрут, время приёма и условия въезда."),
    ("Как посчитать объём снега?", "Умножьте площадь участка в квадратных метрах на среднюю толщину слоя в метрах. Если снег уже собран в валы, сообщите их размеры и пришлите фото."),
    ("Как заказать вывоз снега в Балашихе?", "Сообщите адрес, точку въезда, дату и наличие места для разворота. КРАН365 проверит маршрут, состав техники и время подачи.")]),
  ("uborka-snega-mtz","Уборка снега трактором МТЗ","уборки снега трактором МТЗ",
   "Трактор МТЗ с дорожной щёткой сметает свежий снег с дороги или парковки за один-два прохода — быстрее, чем ждать погрузчик с самосвалами. Первый этап перед вывозом снега, не замена ему.",
   "МТЗ-82 с дорожной щёткой", 18400,
   [("Чем щётка лучше вывоза снега самосвалами?","Не лучше — это разные задачи. Щётка быстро освобождает дорогу или площадку, сдвигая снег к обочине. Если валы нужно убрать полностью, дальше подключаем <a href=\"/uslugi/vyvoz-snega/\">вывоз снега</a> погрузчиком и самосвалами."),
    ("На любом снегу работает?","Лучше всего — на свежем и тонком. Уплотнённый за несколько дней снег с реагентами щётка не сметает чисто, для него нужен повторный проход или другая техника."),
    ("Можно заказать регулярный объезд на сезон?","Да, это основной формат для дорог и больших парковок — объезд после каждого снегопада, а не разовые вызовы. Условия по графику обсуждаем на этапе заявки."),
    ("Работаете в Балашихе и области?","Да, вся ближняя и часть дальней зоны Подмосковья — то же направление, что и вывоз снега. Уточняйте конкретный город при заявке.")]),
]
# TASKS определён только что — те же цены (24000, 19200, 20300 и т.д.)
# зеркалят TYPES/AVTOKRAN по классу техники (см. комментарий у _apply_price_drift
# выше), поэтому дрейф применяем и здесь тем же price_adj() — иначе цена
# автокрана на /avtokrany/ разойдётся с ценой того же класса на /uslugi/.
TASKS = [(slug, name, gf, desc, machine, price_adj(price), faqs)
         for slug, name, gf, desc, machine, price, faqs in TASKS]


def _snow_price_faq():
    """Вопрос о стоимости для страницы вывоза снега. Собирается из тех же списков,
    что и таблица цен (SAMOSVAL уже с недельным дрейфом), чтобы цифра в FAQ и в
    FAQPage JSON-LD не расходилась с таблицей на той же странице."""
    rates = {slug: rate for slug, _, _, rate in SAMOSVAL}
    cheapest, biggest = rates["10-14-m3"], rates["20-m3"]
    return ("Сколько стоит вывоз снега в Москве?",
            "Ориентиры за смену одной машины с водителем и топливом — %s для самосвала 10–14 м³ и %s для 20 м³. "
            "Добавьте работу погрузчика, подачу и приём снега. Итог зависит от объёма, маршрута и числа рейсов." % (money(cheapest), money(biggest)))


TASKS = [(slug, name, gf, desc, machine, price,
          ([_snow_price_faq()] + list(faqs)) if slug == "vyvoz-snega" else faqs)
         for slug, name, gf, desc, machine, price, faqs in TASKS]

# (slug, предложный падеж, именительный, шоссе/направление, соседние населённые пункты, характер застройки)
GEO = [
  ("moskva","Москве","Москва","в пределах МКАД и в Новой Москве","ЦАО, ЮАО, САО, ВАО и все округа",
   "Работаем в плотной городской застройке: узкие дворы, ограниченный подъезд, ночные окна для работ. Подбираем компактные краны и согласуем время подачи так, чтобы не перекрывать движение."),
  ("odincovo","Одинцово","Одинцово","Можайское и Минское шоссе, запад области","Голицыно, Власиха, Немчиновка, Барвиха",
   "Западное направление — частный сектор, коттеджные посёлки и логистические комплексы. Часто нужны вездеходные краны и манипуляторы для участков без твёрдого подъезда."),
  ("himki","Химках","Химки","Ленинградское шоссе, север области","Куркино, Долгопрудный, Лобня",
   "Химки — склады, логистика и активная жилая застройка. Чаще всего заказывают разгрузку фур манипуляторами и монтаж металлоконструкций автокранами 25–50 тонн."),
  ("balashiha","Балашихе","Балашиха","шоссе Энтузиастов, восток области","Реутов, Железнодорожный, Ногинск, Салтыковка",
   "Восточное направление — промзоны и новые жилые кварталы. Востребованы автокраны на монтаж и самосвалы под вывоз грунта с котлованов."),
  ("podolsk","Подольске","Подольск","Симферопольское и Варшавское шоссе, юг области","Домодедово, Щербинка, Троицк",
   "Юг области — производственные площадки и индивидуальное строительство. Часто требуются ямобуры под опоры и манипуляторы для доставки бытовок и материалов."),
  ("mytishchi","Мытищах","Мытищи","Ярославское шоссе, северо-восток","Королёв, Пушкино, Челобитьево",
   "Мытищи — жилые комплексы и торговые центры. Типовые задачи: подъём оборудования и вентиляции на кровлю, монтаж рекламных конструкций автовышками."),
  ("krasnogorsk","Красногорске","Красногорск","Волоколамское и Новорижское шоссе, северо-запад","Нахабино, Павшино, Опалиха, Дедовск",
   "Новорижское направление — активная стройка бизнес-центров и жилья. Берут автокраны 40–100 тонн на монтаж и тралы для перевозки техники между объектами."),
  ("lyubercy","Люберцах","Люберцы","Новорязанское шоссе, юго-восток","Котельники, Дзержинский, Жулебино, Малаховка",
   "Юго-восток — склады, автосервисы и жилые новостройки. Чаще всего заказывают разгрузку фур, установку модульных зданий и вывоз строительного мусора."),
  ("domodedovo","Домодедово","Домодедово","Каширское шоссе, аэропортовая зона","Видное, Подольск, Ям, Барыбино",
   "Зона аэропорта — логистические комплексы и ангары. Востребован монтаж ангаров и складов автокранами, работа по пропускному режиму согласуется заранее."),
  ("korolev","Королёве","Королёв","Ярославское шоссе, наукоград","Мытищи, Ивантеевка, Щёлково, Юбилейный",
   "Королёв — промышленные предприятия и научные площадки. Частые задачи: такелаж и перемещение оборудования, монтаж металлоконструкций в цехах."),
  ("reutov","Реутове","Реутов","шоссе Энтузиастов, ближнее Подмосковье","Балашиха, Новокосино, Железнодорожный, Никольское",
   "Реутов вплотную примыкает к МКАД — подача техники быстрая, обычно в течение часа-двух. Плотная застройка, много работ по подъёму материалов на высоту."),
  ("shchelkovo","Щёлково","Щёлково","Щёлковское шоссе, северо-восток","Фрязино, Монино, Лосино-Петровский, Чкаловский",
   "Щёлковское направление — производственные базы и частный сектор. Заказывают ямобуры под столбы и опоры, манипуляторы для доставки стройматериалов."),
  ("ramenskoe","Раменском","Раменское","Егорьевское и Новорязанское шоссе, юго-восток","Жуковский, Быково, Ильинский, Удельная",
   "Раменский район — коттеджная застройка и аэродромная зона Жуковского. Часто нужны манипуляторы для септиков и бытовок, автокраны на монтаж каркасов."),
  ("pushkino","Пушкино","Пушкино","Ярославское шоссе, север области","Ивантеевка, Правдинский, Софрино, Красноармейск",
   "Север области — дачные посёлки и небольшие производства. Востребованы вездеходные манипуляторы и краны для участков с грунтовым подъездом."),
  ("sergiev-posad", "Сергиевом Посаде", "Сергиев Посад", "Ярославское шоссе", "Хотьково, Пересвет, Краснозаводск, Скоропусковский",
   "Выезд для приёмки модулей и работы на высоте в отдельную дату."),
  ("volokolamsk", "Волоколамске", "Волоколамск", "Новорижское шоссе", "Чисмена, Ярополец, Осташево",
   "Отметьте стоянки для вышки у вывески или вдоль линии освещения."),
  ("mozhaysk", "Можайске", "Можайск", "Минское шоссе", "Уваровка, Ямская",
   "Укажите порядок разгрузки модулей и день выхода монтажников на фасад."),
  ("serpuhov", "Серпухове", "Серпухов", "Симферопольское шоссе", "Пущино, Протвино, Оболенск",
   "Уточните доступ к первой и последней опоре для расчёта работы автовышки."),
  ("kashira", "Кашире", "Кашира", "Каширское шоссе", "Ожерелье, Зендиково, Большое Руново",
   "Для поставки плит укажите очередность рейсов и место складирования."),
  ("elektrostal", "Электростали", "Электросталь", "Горьковское шоссе", "Фрязево, Всеволодово, Есино",
   "Передайте размеры и время доступа для каждой стороны корпуса."),
  ("pavlovskiy-posad", "Павловском Посаде", "Павловский Посад", "Горьковское шоссе", "Электрогорск, Большие Дворы",
   "Перед разгрузкой станка отметьте на схеме место передачи принимающей бригаде."),
  ("kolomna", "Коломне", "Коломна", "Новорязанское шоссе", "Озёры, Колычёво, Биорки",
   "Выберите место разгрузки автокраном или соберите адреса для выезда автовышки по дворам."),
  ("zhukovskiy", "Жуковском", "Жуковский", "Новорязанское шоссе", "Быково, Раменское",
   "Сравните аренду кранов 25 и 32 т для разгрузки у дока и уточните вылет вышки над пандусом."),
  ("solnechnogorsk", "Солнечногорске", "Солнечногорск", "Ленинградское шоссе", "Есипово, Алабушево, Поварово",
   "Раздельная подача к корпусам и подбор полного привода."),
  ("chekhov", "Чехове", "Чехов", "Симферопольское шоссе", "Новосёлки, Сергеево",
   "Разгрузка по времени приёмки и работа над воротами."),
  ("stupino", "Ступине", "Ступино", "Каширское шоссе", "Шматово, Михнево",
   "Подача к производственному корпусу и работа с фасадом."),
  ("noginsk", "Ногинске", "Ногинск", "М-7, восток области", "Обухово, Электроугли, Старая Купавна, Большое Буньково",
   "Подача к складским докам и производственным корпусам."),
  ("dmitrov", "Дмитрове", "Дмитров", "Дмитровское шоссе", "Яхрома, Икша, Белый Раст, Деденево, Некрасовский",
   "Работа на частном участке и разгрузка у терминала. Полный привод по запросу."),
  ("kotelniki", "Котельниках", "Котельники", "Новорязанское шоссе", "Люберцы, Дзержинский, Капотня",
   "Погрузка и разгрузка на двух объектах, выезды к нескольким фасадам."),
  ("vidnoe", "Видном", "Видное", "Каширское шоссе, М-4 и ЮЛА", "Апаринки, Дрожжино, Молоково, Горки Ленинские, Домодедово",
   "Разгрузка контейнеров, монтаж панелей и работа с раскладной люлькой."),
  ("istra", "Истре", "Истра", "Новорижское и Волоколамское шоссе", "Дедовск, Снегири, Павловская Слобода, Аносино, Глебовский, Бужарово, Красногорск",
   "Разгрузка оборудования у пандуса, работа с люльки над пристройкой и освещение складских ворот."),
]

# nom (именительный) -> slug, для перелинковки соседних гео-страниц друг с другом
# прямо в тексте "куда ещё выезжаем" (см. linkify_geo_neighbors) — соседи
# перечислены как обычный текст городов, часть из них сами являются страницами
# сайта, и раньше не были ссылками.
GEO_NOM_TO_SLUG = {g[2]: g[0] for g in GEO}
GEO_NOM_TO_SLUG.update({"Куркино": "moskva", "Щербинка": "moskva", "Троицк": "moskva"})

def linkify_geo_neighbors(neigh, active_slug):
    """В списке соседних населённых пунктов (через запятую) превращает те имена,
    которые совпадают с именительным падежом другой гео-страницы сайта, в ссылку
    на неё. Остальные имена (посёлки/города без своей страницы) остаются текстом."""
    parts = [p.strip() for p in neigh.split(",")]
    out = []
    for p in parts:
        slug = GEO_NOM_TO_SLUG.get(p)
        if slug and slug != active_slug:
            out.append('<a href="/geo/%s/">%s</a>' % (slug, esc(p)))
        else:
            out.append(esc(p))
    return ", ".join(out)

# Условия, на которых указаны цены. Ничего нового здесь не утверждается:
#   · состав смены — из ответа «Что входит в стоимость смены?», который уже
#     стоит в FAQ на страницах техники;
#   · дата актуальности — из pricing.md, строка «Последнее обновление»;
#   · оговорка про оферту — прайс «от» с ценой, зависящей от адреса и срока,
#     публичной офертой по ст. 437 ГК РФ не является, и сказать это нужно
#     прямо, иначе цифра в таблице читается как твёрдое обязательство.
# Если владелец меняет прайс — здесь меняется дата, иначе оговорка врёт.
PRICE_UPDATED = "2026-10-26"
PRICE_UPDATED_HUMAN = "26 октября 2026"

def price_terms(monthly=False, *, estimate=False, confirmed=False, package=None):
    if estimate:
        note = (f'КРАН365 подтвердил ставку за 8 часов {shifts.STAMP}. '
                'Наличие на дату работ и условия по НДС уточняйте при заказе.' if confirmed else
                f'Ориентиры опубликованы <time datetime="{PRICE_UPDATED}">{PRICE_UPDATED_HUMAN}</time>. '
                'Действующую ставку, продолжительность смены и стоимость подачи подтверждаем по адресу, дате и задаче.')
        if package:
            note = (f'{package} — ставка за 8 часов от {shifts.STAMP}. '
                    f'Для остальных классов приведены ориентиры от {PRICE_UPDATED_HUMAN} года. '
                    'Для них длительность смены уточняйте при заказе. Подача и доплаты по смете.')
        return (
          '<div class="price-terms"><div class="price-terms__cols">'
            '<div><p class="price-terms__label">Входит в стандартную смену</p>'
              '<ul><li>работа оператора</li><li>топливо</li></ul></div>'
            '<div><p class="price-terms__label">Считается отдельно</p>'
              '<ul><li>подача до объекта</li><li>переработка и дополнительные расходы по смете</li></ul></div>'
          f'</div><p class="price-terms__note">{note}</p></div>')

    if monthly:
        # Страница с ценой за месяц аренды (башенные краны) — смена и оператор тут не при чём.
        return (
          '<div class="price-terms">'
            '<p class="price-terms__note">Цена указана «от», за месяц аренды крана, на <time datetime="%s">%s</time>. '
            'Монтаж, демонтаж, перебазировка и подготовка основания считаются отдельно, а итог зависит от '
            'модели, высоты, срока и адреса, поэтому прайс на сайте не является публичной офертой — '
            'точную цену КРАН365 называет по телефону или в ответ на заявку.</p>'
          '</div>' % (PRICE_UPDATED, PRICE_UPDATED_HUMAN))
    return (
      # Подписи колонок — <p>, а не заголовки. Это ярлыки к двум коротким
      # спискам, а не разделы страницы: на /uslugi/ блок стоит выше первого h2,
      # и заголовок здесь дал бы в оглавлении скачок h1 → h3. Тот, кто идёт по
      # странице скринридером, проваливался бы через несуществующий уровень.
      '<div class="price-terms">'
        '<div class="price-terms__cols">'
          '<div><p class="price-terms__label">Что входит в стоимость смены</p>'
            '<ul><li>работа оператора</li><li>топливо</li></ul></div>'
          '<div><p class="price-terms__label">Оплачивается отдельно</p>'
            '<ul><li>подача техники до объекта</li>'
                '<li>переработка сверх смены</li></ul></div>'
        '</div>'
        '<p class="price-terms__note">Цены КРАН365 в прайсе актуальны на <time datetime="%s">%s</time> и указаны «от», за смену. '
        'Итоговая стоимость зависит от адреса подачи, срока аренды и задачи, поэтому прайс на сайте '
        'не является публичной офертой — точную цену КРАН365 называет по телефону или в ответ '
        'на заявку.</p>'
      '</div>' % (PRICE_UPDATED, PRICE_UPDATED_HUMAN))


def price_table_types(active=None, *, show_hour=True, fixed_crane=False):
    rows = ""
    for t in TYPES:
        cls = ' style="background:rgba(255,106,0,.06)"' if active==t["slug"] else ""
        month = t.get("unit") == "месяц"
        if t.get("market"):
            amount = "<b>По смете</b>"
        elif t["slug"] == "traly":
            amount = "<b>%s</b> за смену" % money(t["price"])
        elif fixed_crane and t["slug"] == "avtokrany":
            amount = "<b>%s</b> за 8 часов, дорожный 25 т" % money(shifts.PRICES[shifts.CRANE], estimate=True)
        elif not show_hour and t["slug"] == "avtokrany":
            crane_rate = dict(AVTOKRAN)[25]
            amount = "<b>%s</b>" % money(crane_rate)
            if crane_rate:
                amount += ' <span style="color:var(--muted-2);font-size:.82rem">ориентир за смену для 25 т</span>'
        else:
            amount = '<b>%s</b> <span style="color:var(--muted-2);font-size:.82rem">/ %s</span>%s' % (
                money(t["price"]), "месяц" if month else "смена",
                price_hour_html(t["price"]) if show_hour and not month else "")
        rows += '<tr%s><td><a href="/%s/" style="color:var(--ink)">%s</a></td><td>%s</td><td>%s</td></tr>' % (
            cls, t["slug"], esc(t["name"]), esc(t["meta"]), amount)
    return '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Техника</th><th>Параметры</th><th>Цена</th></tr></thead><tbody>%s</tbody></table></div>' % rows

def tonnage_table(active=None, *, classes=None, request_links=False):
    rows = ""
    for t, p in AVTOKRAN:
        if classes is not None and t not in classes:
            continue
        cls = ' style="background:rgba(255,106,0,.06)"' if active == t else ""
        rate = ('<b>%s</b> <span style="color:var(--muted-2);font-size:.82rem">/ смена</span>' % money(p)) if p else '<b>под запрос</b>'
        if t == 25 and (request_links or active == 25):
            rate = f'<b>{money(p, estimate=True)}</b> / 8 часов, дорожный'
        if request_links:
            rate += (f'<br><a href="#order" data-order-crane="Автокран {t} т" '
                     f'aria-label="Запросить расчёт аренды автокрана {t} т">Запросить расчёт</a>')
        if request_links and t == 200:
            rows += ('<tr><td><a href="/avtokrany/160-tonn/" style="color:var(--ink)">Автокран 160 т</a></td>'
                     '<td><b>под запрос</b><br><a href="/avtokrany/160-tonn/#order">Запросить расчёт 160 т</a></td></tr>')
        if request_links and t == 90:
            rows += ('<tr><td><a href="/avtokrany/80-tonn/" style="color:var(--ink)">Автокран 80 т</a></td>'
                     '<td><b>под запрос</b><br><a href="/avtokrany/80-tonn/#order">Запросить расчёт 80 т</a></td></tr>')
        if request_links and t == 150:
            rows += ('<tr><td><a href="/avtokrany/120-tonn/" style="color:var(--ink)">Автокран 120 т</a></td>'
                     '<td><b>под запрос</b><br><a href="/avtokrany/120-tonn/#order">Запросить расчёт 120 т</a></td></tr>')
        if request_links and t == 40:
            rows += ('<tr><td><a href="/avtokrany/35-tonn/" style="color:var(--ink)">Автокран 35 т</a></td>'
                     '<td><b>под запрос</b><br><a href="/avtokrany/35-tonn/#order">Запросить расчёт 35 т</a></td></tr>')
        rows += (f'<tr{cls}><td><a href="/avtokrany/{t}-tonn/" style="color:var(--ink)">Автокран {t} т</a></td>'
                 f'<td>{rate}</td></tr>')
    heading = "Цена за смену" if request_links else "Цена"
    return ('<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Грузоподъёмность</th>'
            f'<th>{heading}</th></tr></thead><tbody>{rows}</tbody></table></div>')


def autocrane_shift_calculator(fixed=None, *, regional=False):
    options = [] if fixed else ['<option value="">Выберите автокран</option>']
    options.extend(
        f'<option value="/avtokrany/{tonnage}-tonn/" data-rate="{rate or ""}">Автокран {tonnage} т</option>'
        for tonnage, rate in AVTOKRAN if fixed is None or fixed == tonnage
    )
    if fixed == 160:
        options.append(f'<option value="{crane_160.URL}" data-rate="">Автокран 160 т</option>')
    if fixed == 80:
        options.append(f'<option value="{crane_80.URL}" data-rate="">Автокран 80 т</option>')
    if fixed == 120:
        options.append(f'<option value="{crane_120.URL}" data-rate="">Автокран 120 т</option>')
    if fixed == 35:
        options.append(f'<option value="{crane_35.URL}" data-rate="">Автокран 35 т</option>')
    compare = '' if fixed else ' · <a id="kk-details" href="#arenda-avtokrana-po-gruzopodyomnosti">Условия аренды</a>'
    if regional:
        compare = compare.replace('href="#', 'href="/avtokrany/#')
    if fixed in (None, 25):
        options = [o.replace(' data-rate=', ' data-shift-hours="8" data-rate=') if shifts.CRANE in o else o for o in options]
    label = f'Количество смен автокрана {fixed} т' if fixed else 'Количество смен'
    type_field = 'hidden' if fixed else 'class="field"'
    note = '<small>Подачу, ожидание и дополнительные работы согласуем отдельно.</small>' if fixed else ''
    priced = fixed is not None and dict(AVTOKRAN).get(fixed)
    actions = crane_quote.delivery_fields() if priced else (
        f'<p><a href="#order" id="kk-request">Перенести в заявку</a>{compare}</p>{note}')
    if fixed is None:
        if not regional:
            for requested in (14, 160, 500):
                for condition in ("ровно", "не менее"):
                    kind = "min" if condition == "не менее" else "exact"
                    options.append(f'<option value="/avtokrany/#tz-{requested}-{kind}" data-spec="1" data-rate="">'
                                   f'Автокран {condition} {requested} т по ТЗ · цена по запросу</option>')
            options.append('<option value="/avtokrany/#tz-14-cargo" data-spec="1" data-rate="">'
                           'Груз без оснастки 14 т · подобрать кран · цена по запросу</option>')
        options.append('<option value="/avtokrany/" data-rate="">Другой класс по запросу</option>')
        actions = ('<p id="kk-model" hidden></p>' +
                   crane_quote.delivery_fields().replace('Перенести в заявку</a>', 'Перенести в заявку</a>' + compare))
        if not regional:
            actions += ('<h3 id="klass-po-tz">Можно ли заказать автокран 160 или 500 тонн?</h3>'
                        '<p><a href="/avtokrany/160-tonn/#dva-vyezda">Для крана 160 т сравните стоимость двух выездов и стоянки между сменами.</a></p>'
                        '<p>Для этих классов нет открытой ставки. Выберите «ровно», если класс указан в проекте '
                        'и менять его нельзя, или «не менее», если допускается более крупная машина. '
                        'Укажите массу груза с оснасткой, вылеты при заборе и установке, высоту и место для опор. '
                        'Проверим возможность подачи и стоимость перевозки противовесов по адресу. '
                        'Наличие крана и условия работы нужно подтвердить до заказа.</p>')
    elif not priced:
        actions += '<div><button type="button" id="kk-print" class="btn btn--ghost" hidden>Распечатать расчёт или сохранить в PDF</button></div>'
    return f'''<div class="price-terms" id="autocrane-estimate" hidden>
  <div class="price-terms__cols">
    <div {type_field}><label for="kk-type">Грузоподъёмность</label>
      <select class="input" id="kk-type">{"".join(options)}</select>
    </div>
    <div class="field"><label for="kk-shifts">{label}</label>
      <input class="input" id="kk-shifts" type="number" min="1" max="60" step="1" value="1" inputmode="numeric">
    </div>
  </div>
  <div id="kk-overnight-field" hidden>
    <div class="field"><label for="kk-overnight">Кран между сменами</label>
      <select class="input" id="kk-overnight">
        <option value="">Выберите при необходимости</option>
        <option value="stay">Остаётся на объекте</option>
        <option value="return">Уезжает после смены и возвращается</option>
      </select>
    </div>
  </div>
  <p role="status" aria-atomic="true">Ориентир за смены: <strong id="kk-price">—</strong>. <span id="kk-note">Выберите технику</span></p>
  {actions}
</div>'''

def related_tonnages(active):
    links = "".join('<a href="/avtokrany/%d-tonn/"><b>%d</b> т</a>' % (t,t) for t,_ in AVTOKRAN if t!=active)
    return '<div class="related"><h3>Другие грузоподъёмности</h3><div class="related-grid">%s</div></div>' % links

def related_geo(active_slug=None, *, all_cities=False):
    # Для новых городов используем тематические ссылки из каталогов, области и соседних городов.
    cities = [(g[0], g[2]) for g in GEO if g[0] != active_slug and (all_cities or g[0] not in {"istra", "vidnoe", "dmitrov", "kotelniki", "sergiev-posad", "noginsk", "volokolamsk", "mozhaysk", "serpuhov", "kashira", "elektrostal", "pavlovskiy-posad", "kolomna", "zhukovskiy", "solnechnogorsk", "chekhov", "stupino"})]
    if active_slug is None:
        cities.insert(1, ("moskovskaya-oblast", "Московская область"))
    links = "".join(f'<a href="/geo/{slug}/">{esc(name)}</a>' for slug, name in cities)
    if active_slug is None:
        return ('<nav class="related" aria-label="География подачи"><h3>Подача техники в Москве и области</h3>'
                f'<div class="related-grid">{links}</div></nav>')
    return '<div class="related"><h3>Аренда в других районах и городах</h3><div class="related-grid">%s</div></div>' % links

def parameter_unit(value, unit):
    if unit == "метров" and value % 10 in (1, 2, 3, 4) and value % 100 not in (11, 12, 13, 14):
        return "м"
    return unit


def param_table(items, base, unit, active=None, *, show_hour=True, show_rate_class=False, estimate=False):
    """Таблица по параметру: [(значение, цена)] → строки со ссылками."""
    rows = ""
    for it in items:
        v, p = it[0], it[1]
        cls = ' style="background:rgba(255,106,0,.06)"' if active == v else ""
        price = ('<b>%s</b> <span style="color:var(--muted-2);font-size:.82rem">/ смена</span>%s' % (money(p, estimate=estimate), price_hour_html(p) if show_hour else "")) if p else '<b>под запрос</b>'
        if p and show_rate_class:
            price += ' <span style="color:var(--muted-2);font-size:.82rem">· класс %d т</span>' % it[2]
        if base == "/avtovyshki/" and v == 28:
            price = f'<b>{money(p, estimate=True)}</b> / 8 часов'
        rows += '<tr%s><td><a href="%s%d-%s/" style="color:var(--ink)">%d %s</a></td><td>%s</td></tr>' % (
            cls, base, v, unit[1], v, parameter_unit(v, unit[0]), price)
    price_heading = "Ориентир за смену" if show_rate_class or estimate else "Цена"
    if base == "/avtovyshki/":
        price_heading = "Цена за смену"
    return '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Параметр</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>' % (price_heading, rows)

def related_param(items, base, unit, active, title):
    links = "".join('<a href="%s%d-%s/"><b>%d</b> %s</a>' % (base, it[0], unit[1], it[0], parameter_unit(it[0], unit[0].split()[0])) for it in items if it[0] != active)
    return '<div class="related"><h3>%s</h3><div class="related-grid">%s</div></div>' % (title, links)

def related_marki(active=None):
    links = "".join('<a href="/avtokrany/marki/%s/">%s</a>' % (s, esc(n)) for s, n, _ in MARKI if s != active)
    return '<div class="related"><h3>Автокраны по маркам</h3><div class="related-grid">%s</div></div>' % links

def related_tasks(active=None):
    links = "".join('<a href="/uslugi/%s/">%s</a>' % (s, esc(n)) for s, n, _, _, _, _, _ in TASKS if s != active)
    return '<div class="related"><h3>Услуги под задачу</h3><div class="related-grid">%s</div></div>' % links

def related_types(active_slug=None):
    links = "".join('<a href="/%s/">%s</a>' % (t["slug"], esc(t["name"])) for t in TYPES if t["slug"]!=active_slug)
    return '<div class="related"><h3>Другая техника</h3><div class="related-grid">%s</div></div>' % links


def related_cats(active_slug=None, limit=None):
    """Перелинковка категорий спецтехники между собой.
    До этого на них вела единственная ссылка — с главной, из-за чего робот
    считал их второстепенными."""
    items = [c for c in CATS if c["slug"] != active_slug]
    if limit:
        items = items[:limit]
    links = "".join('<a href="/%s/">%s</a>' % (c["slug"], esc(c["name_nom"])) for c in items)
    return '<div class="related"><h3>Другая спецтехника</h3><div class="related-grid">%s</div></div>' % links


def related_blog(*keys, **kw):
    """Ссылки на статьи блога по теме страницы.

    Нужны не только читателю: до этого статьи лежали на глубине 3 клика
    от главной (главная -> /blog/ -> статья), теперь профильные разделы
    ведут на них напрямую.
    """
    limit = kw.get("limit", 3)
    picked, seen = [], set()
    for k in keys:
        for slug, title, lead, blocks in BLOG:
            if k in slug and slug not in seen:
                seen.add(slug)
                picked.append((slug, title))
            if len(picked) >= limit:
                break
        if len(picked) >= limit:
            break
    if not picked:
        return ""
    links = "".join('<a href="/blog/%s/">%s</a>' % (sl, esc(t)) for sl, t in picked)
    return '<div class="related"><h3>Статьи по теме</h3><div class="related-grid">%s</div></div>' % links


def blog_sections(titles):
    sections = []
    assigned = set()
    for topic, title, members in BLOG_TOPICS:
        articles = tuple(slug for slug in members if slug in titles and slug not in assigned)
        if articles:
            sections.append((topic, title, articles))
            assigned.update(articles)
    remaining = tuple(slug for slug in titles if slug not in assigned)
    if remaining:
        sections.append(("drugie-materialy", "Другие материалы", remaining))
    return sections


def article_navigation(slug, prose, titles, section):
    topic, _, siblings = section
    position = siblings.index(slug)
    nearby = sorted(enumerate(siblings), key=lambda item: abs(item[0] - position))
    candidates = (*ARTICLE_RELATED.get(slug, ()), *(key for _, key in nearby))
    existing = set(re.findall(r'href="(?:https://kran365\.ru)?/blog/([^/#"]+)/', prose))
    existing.add(slug)
    selected = []
    for key in candidates:
        if key in titles and key not in existing:
            existing.add(key)
            selected.append(key)
            if len(selected) == 6:
                break
    links = "".join('<a href="/blog/%s/">%s</a>' % (key, esc(titles[key])) for key in selected)
    links += '<a href="/blog/#%s">Все статьи по теме</a>' % esc(topic)
    return ('<nav class="related" aria-label="Статьи по теме"><h3>Статьи по теме</h3>'
            '<div class="related-grid">%s</div></nav>' % links)


def related_geo_rf(active_slug=None, limit=10):
    """Перелинковка городов России между собой.

    related_geo() охватывает только Москву и область, поэтому на страницы
    30 регионов вела единственная ссылка — с главной.
    """
    # скользящее окно: каждая страница ведёт на СВОИХ соседей по списку,
    # иначе первые десять городов собирают все ссылки, а остальные — ни одной
    idx = next((i for i, g in enumerate(GEO_RF) if g[0] == active_slug), 0)
    rest = GEO_RF[idx + 1:] + GEO_RF[:idx]
    items = rest[:limit]
    links = "".join('<a href="/geo/%s/">%s</a>' % (g[0], esc(g[2])) for g in items)
    return '<div class="related"><h3>Другие города России</h3><div class="related-grid">%s</div></div>' % links

def hero(kicker, h1, lead, price, price_unit="/ смена", *, show_hour=True, cta_label="Заказать", comparison_link=None, from_price=False, cta_href="#order"):
    badge = ""
    if price:
        badge = '  <div class="price-badge"><b>%s</b><span>%s</span>%s</div>' % (
            money(price, estimate=not from_price and price_unit.startswith(("ориентир за смену", "за 8 часов"))), price_unit,
            price_hour_html(price) if show_hour and price_unit == "/ смена" else "")
    comparison = ""
    if comparison_link:
        href, label = comparison_link
        comparison = '\n  <a class="btn btn--ghost btn--lg" href="%s">%s</a>' % (esc(href), esc(label))
    return '''<section class="page-hero"><div class="wrap">
  <span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p>
%s
  <div class="actions"><a class="btn btn--primary btn--lg" href="%s">%s <span class="arr">→</span></a>%s
  <a class="btn btn--ghost btn--lg" href="tel:%s">%s</a></div>
</div></section>''' % (esc(kicker), esc(h1), esc(lead), badge, esc(cta_href), esc(cta_label), comparison, PHONE_TEL, PHONE_DISP)

def body(prose_html, related_html, lift_details=False, *, accepts_rental_plan=False, quote_documents=False,
         gantry_details=False, crane_models=(), access_details=False, boom_dimension=False,
         tower_schedule=False, loading=False, equipment_route=False, roof_order=False, platform=False, two_points=False, steel_schedule=False, crane_class=None, bath_lift=False, freight=False):
    return '''<section style="padding-top:8px"><div class="wrap"><div class="page-cols">
  <div class="prose reveal">%s %s</div>
  %s
</div></div></section>''' % (prose_html, related_html,
                           aside_form(lift_details, accepts_rental_plan=accepts_rental_plan,
                                      quote_documents=quote_documents, gantry_details=gantry_details,
                                      crane_models=crane_models, access_details=access_details,
                                      boom_dimension=boom_dimension, tower_schedule=tower_schedule, loading=loading,
                                      equipment_route=equipment_route, roof_order=roof_order, platform=platform, two_points=two_points, steel_schedule=steel_schedule, crane_class=crane_class, bath_lift=bath_lift, freight=freight))


def model_request(model, tonnes, url):
    request = f"Автокран {tonnes} т, {model}"
    return (
        f'<a href="{esc(url)}">{esc(model)}</a><br>'
        f'<a href="#order" data-order-crane="{esc(request)}" '
        f'aria-label="Уточнить наличие {esc(model)}">Уточнить наличие</a>'
    )


def spec_table(rows, headers, *, widths=None):
    """Простая таблица характеристик из списка кортежей."""
    th = "".join("<th>%s</th>" % esc(h) for h in headers)
    tr = ""
    for row in rows:
        tr += "<tr>" + "".join("<td>%s</td>" % (c if c.startswith("<") else "<br>".join(esc(line) for line in c.split("\n"))) for c in row) + "</tr>"
    cols = ''
    if widths:
        assert len(widths) == len(headers) and sum(widths) == 100
        cols = '<colgroup>' + ''.join(f'<col style="width:{w}%">' for w in widths) + '</colgroup>'
    return '<div class="ptable-wrap"><table class="ptable">%s<thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cols, th, tr)


def reach_plan_html(example_end=21):
    """Расстояния по плану для предварительной заявки, без подбора грузоподъёмности."""
    def point(key, label):
        return f"""
        <fieldset style="padding:0;border:0;min-width:0;margin:12px 0">
          <legend style="font-weight:800">{label}</legend>
          <div class="field">
            <label for="rp-{key}-x">Вдоль оси X, м</label>
            <input id="rp-{key}-x" class="input" inputmode="decimal" maxlength="7">
          </div>
          <div class="field" style="margin-top:8px">
            <label for="rp-{key}-y">Вдоль оси Y, м</label>
            <input id="rp-{key}-y" class="input" inputmode="decimal" maxlength="7">
          </div>
          <p data-radius="{key}" style="margin-top:8px;font-weight:700"></p>
        </fieldset>"""

    return f"""
    <h3 id="raschet-vyleta">Как рассчитать вылет крана по плану</h3>
    <p>Отметьте на виде сверху ось вращения крана и центр груза. Измерьте от оси два
    перпендикулярных расстояния до точки груза. Вылет равен √(X² + Y²).
    Например, при смещениях 6 и 8 м вылет составляет 10 м. Высоту измеряют отдельно.</p>
    <figure style="max-width:550px;margin:22px auto">
      <a href="/assets/vylet-krana-6-8-10.svg" target="_blank" rel="noopener">
        <img loading="lazy" decoding="async" src="/assets/vylet-krana-6-8-10.svg" width="580" height="490"
             style="display:block;width:100%;height:auto" alt="План сверху. От оси вращения до центра груза 6 м по X и 8 м по Y. Вылет 10 м. Открыть схему крупнее">
      </a>
      <figcaption style="margin-top:9px">Каждая клетка на плане соответствует одному метру. Диагональ показывает вылет.
      Допустимую массу груза на этом вылете проверяют по грузовой характеристике конкретного крана.</figcaption>
    </figure>
    <section hidden id="reach-plan" aria-label="Расчёт вылета в двух точках" class="price-terms">
      <p>Укажите расстояния без знака. Для точки на одной оси введите 0 по второй.
      Для обеих точек используйте одно положение крана.</p>
      <div style="display:flex;flex-wrap:wrap;gap:8px">
        <button class="btn btn--ghost" type="button" data-plan-example aria-controls="rp-example" aria-expanded="false">Показать пример</button>
        <button class="btn btn--ghost" type="button" data-plan-clear>Очистить</button>
      </div>
      <div id="rp-example" data-plan-hint hidden>
        <strong>Пример для одной стоянки</strong>
        <p>Забор с машины при X = 6 м и Y = 8 м даёт вылет 10 м.
        Для установки при X = {example_end} м и Y = 0 м вылет составит {example_end} м.</p>
        <p>Пример не попадёт в заявку. Введите свои размеры ниже.</p>
      </div>
      <div class="price-terms__cols">{point("start", "Забор груза")}{point("end", "Установка груза")}</div>
      <div class="price-terms__note" role="status" aria-atomic="true" id="rp-summary"></div>
      <p><a href="#order" id="rp-transfer" hidden>Перенести вылеты в заявку</a></p>
    </section>
    <script defer src="/assets/reach-plan.js?v=2"></script>
    <p>Два расстояния описывают только начало и конец перемещения. На пути груза вылет может быть больше.
    Для подбора машины нужны схема всей траектории, препятствия, высота и масса с оснасткой.
    Допустимую нагрузку проверяют по документам конкретного крана.</p>"""


MASS_CALCULATORS = {
    "skolko-vesit-blok-fbs-kakoy-kran-nuzhen": "fbs",
    "skolko-vesit-stalnoy-list-1500-6000-kakoy-kran-nuzhen": "sheet",
    "skolko-vesit-lestnichnyy-marsh-lm-kakoy-kran-nuzhen": "stairs",
}


def lot_mass_html(kind):
    def quantity(key, label, initial, mode="decimal"):
        return (f'<div class="field"><label for="mass-{key}">{label}</label>'
                f'<input class="input" id="mass-{key}" inputmode="{mode}" maxlength="10" value="{initial}"></div>')

    if kind == "fbs":
        from data_blog_daily_20260927 import FBS_HEAVY
        items = "".join(
            f'<div data-fbs-row style="display:grid;grid-template-columns:1fr 1fr;gap:6px;min-width:0">'
            f'<strong style="grid-column:1/-1">ФБС {mark}-Т</strong>'
            f'<label class="field">Штук<input class="input ym-disable-keys" inputmode="numeric" aria-label="Число ФБС {mark}-Т" '
            f'data-block="{mark}-Т" data-kg="{kg}" placeholder="0" style="scroll-margin-block:110px 155px"></label>'
            f'<label class="field">Кг за шт.<input class="input ym-disable-keys" inputmode="decimal" '
            f'aria-label="Масса одного ФБС {mark}-Т по документу, кг" data-document-kg="{mark}-Т" placeholder="{kg}"></label>'
            f'<label class="field" data-reach-label hidden style="grid-column:1/-1">Вылет при укладке, м'
            f'<input class="input ym-disable-keys" inputmode="decimal" maxlength="8" data-block-reach="{mark}-Т" '
            f'aria-label="Вылет при укладке ФБС {mark}-Т, м" placeholder="Если известен"></label></div>'
            for mark, _, _, _, _, kg in FBS_HEAVY)
        return f"""
        <section id="raschet-massy" class="price-terms" style="scroll-margin-top:95px" aria-label="Расчёт массы партии ФБС">
          <h3 style="margin-top:0">Расчёт массы ФБС, числа подъёмов и аренды крана</h3>
          <p>Три ФБС 24.4.6-Т по 1 300 кг и два ФБС 12.5.6-Т по 790 кг весят вместе 5 480 кг.
          При поштучной разгрузке самый тяжёлый блок весит 1 300 кг без оснастки.</p>
          <div id="mass-panel" class="ym-hide-content" hidden>
            <p>Заполните только нужные марки. В правом поле можно указать массу <strong>одного блока в килограммах</strong> по документу поставщика. Если оставить поле пустым, в расчёт войдёт справочное значение, показанное серым. Для выбранных марок можно указать вылет при укладке. Если для одной марки нужны разные вылеты, перечислите точки в комментарии к заявке.</p>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,195px),1fr));gap:14px 18px">{items}</div>
            <div class="field" style="margin-top:16px">
              <label for="mass-staged">Сколько блоков сначала выгрузят на площадку?</label>
              <input id="mass-staged" class="input" style="scroll-margin-top:165px" inputmode="numeric" maxlength="6" placeholder="Укажите число или оставьте пустым">
              <small>Введите 0, если все блоки монтируют прямо с машины. На каждый блок с промежуточной разгрузкой добавляем один подъём.</small>
            </div>
            <div class="field" style="margin-top:12px">
              <label for="mass-shifts">Аренда дорожного автокрана 25 т для сравнения</label>
              <select class="input" id="mass-shifts" data-rate="{shifts.PRICES[shifts.CRANE]}">
                <option value="">Подобрать кран и срок по заявке</option>
                <option value="1">1 смена на 8 часов</option>
                <option value="2">2 смены по 8 часов</option>
              </select>
              <small>Срок берите из графика работ. Класс машины проверим по вылету и грузу с оснасткой.</small>
            </div>
            <p id="mass-result" style="font-weight:700;white-space:pre-line" role="status" aria-atomic="true"></p>
            <a id="mass-apply" href="#order" hidden>Перенести список блоков в заявку</a>
            <button class="btn btn--ghost" type="button" id="mass-clear">Очистить</button>
          </div>
          <p>Без данных поставщика расчёт опирается на справочные массы. Сверьте итог с отгрузочными документами.
          Для подбора крана укажите массу отдельного груза с оснасткой и вылет к каждой точке укладки.
          Самый дальний блок может оказаться легче самого тяжёлого.</p>
          <p><a href="/avtokrany/#autocrane-estimate">Рассчитать стоимость смен и подачи автокрана в Москве и области</a></p>
        </section>
        <script defer src="/assets/lot-mass.js?v=6"></script>"""
    if kind == "sheet":
        heading = "Масса листа, пачки и всей партии"
        inputs = (quantity("width", "Ширина, мм", 1500)
                  + quantity("length", "Длина, мм", 6000)
                  + quantity("thickness", "Толщина, мм", 6)
                  + quantity("count", "Всего листов, шт.", 10, "numeric"))
        inputs += quantity("pack", "Листов в самой большой пачке, шт.", 5, "numeric")
        note = "Расчёт для гладкой стали одного размера при плотности 7 850 кг/м³."
    else:
        from data_blog_daily_20261014 import STAIR_MASSES
        heading = "Масса марша и всей партии"
        options = "".join(f'<option value="{kg}">{esc(mark)}</option>' for mark, _, _, kg in STAIR_MASSES)
        inputs = (f'<div class="field"><label for="mass-grade">Марка по ГОСТ 9818-2015</label>'
                  f'<select class="input" id="mass-grade">{options}</select></div>'
                  + quantity("count", "Маршей одной марки, шт.", 3, "numeric"))
        note = "Справочные значения для одинаковых маршей. Площадки учитывают отдельно."
    return f"""
    <section class="price-terms" id="raschet-massy" style="scroll-margin-top:88px" aria-label="{heading}">
      <h3 style="margin-top:0">{heading}</h3>
      <div id="mass-panel" class="ym-hide-content" hidden>
        <div class="price-terms__cols">{inputs}</div>
        <p class="price-terms__note" style="white-space:pre-line;font-size:1rem;font-weight:700;color:inherit"
           role="status" aria-atomic="true" id="mass-result"></p>
        <a href="#order" id="mass-apply">Перенести расчёт в заявку</a>
      </div>
      <p class="small">{note} Масса без упаковки и оснастки. Сверьте её с документами на груз.
      При изменении параметров перенесите расчёт в заявку заново.</p>
      <noscript>Возьмите массу одной позиции из таблицы ниже и умножьте на количество.</noscript>
    </section>
    <script defer src="/assets/lot-mass.js?v=1"></script>"""


def compare_quotes_html():
    """Сравнение предложений на одинаковую продолжительность работы по данным заказчика."""
    def column(key, name):
        return f"""
          <fieldset data-quote="{key}" style="margin:0;min-width:0;padding:0;border:0">
            <legend style="font-weight:800;font-size:1.12rem;padding:16px 0 0">Смета {name}</legend>
            <div class="field">
              <label for="{key}-mode">Условия оплаты</label>
              <select id="{key}-mode" class="input">
                <option value="shift">Смена</option>
                <option value="hour">Почасовая ставка</option>
              </select>
            </div>
            <div class="field">
              <label for="{key}-base">Цена смены, ₽</label>
              <input id="{key}-base" class="input" inputmode="decimal" maxlength="16">
            </div>
            <div class="field">
              <label for="{key}-hours">Часов работы в смене</label>
              <input id="{key}-hours" class="input" maxlength="5">
            </div>
            <div data-overtime>
              <div class="field">
                <label for="{key}-extra">Час переработки, ₽</label>
                <input id="{key}-extra" class="input" inputmode="decimal" maxlength="16">
              </div>
            </div>
            <div data-hourly hidden>
              <div class="field">
                <label for="{key}-road">Из минимума на подачу, ч</label>
                <input id="{key}-road" class="input" value="0" maxlength="5" aria-describedby="{key}-road-note">
                <small id="{key}-road-note">Оставьте 0, если минимум целиком отведён работе. Часы сверх минимума оплачиваются по той же ставке.</small>
              </div>
              <div class="field" data-road-days hidden>
                <label for="{key}-road-days">Дней с такой подачей</label>
                <input id="{key}-road-days" class="input" inputmode="numeric" maxlength="3" placeholder="Все дни" aria-describedby="{key}-days-note">
                <small id="{key}-days-note">Если кран приехал один раз и остался на объекте, введите 1. Пустое поле означает все дни.</small>
              </div>
            </div>
            <div class="field">
              <label for="{key}-step">Округление сверх минимума</label>
              <select id="{key}-step" class="input">
                <option value="">Уточнить в смете</option>
                <option value="1">По минутам</option>
                <option value="15">Вверх до 15 минут</option>
                <option value="30">Вверх до 30 минут</option>
                <option value="60">Вверх до часа</option>
              </select>
            </div>
            <div class="field">
              <label for="{key}-travel">Подача сверх тарифа за все дни, ₽</label>
              <input id="{key}-travel" class="input" inputmode="decimal" maxlength="16">
            </div>
            <div class="field">
              <label for="{key}-fees">Все остальные доплаты, ₽</label>
              <input id="{key}-fees" class="input" inputmode="decimal" maxlength="16">
            </div>
            <p data-breakdown style="font-size:.92rem;overflow-wrap:anywhere"></p>
          </fieldset>"""

    return f"""
    <section class="price-terms" id="compare-quotes" aria-label="Сравнение двух смет на автокран" hidden>
      <p>Укажите один и тот же график для обеих смет. Один день здесь равен одному выезду или смене.
      Учитывайте только часы работы на объекте. Например, 8 ч 30 мин можно записать как 8,5 или 8:30.</p>
      <p>Если за смену оплачивают 7 часов работы и час подачи, в поле «Часов работы в смене» укажите 7.
      Для почасового минимума 8 часов с одним часом на дорогу укажите минимум 8 и подачу 1.</p>
      <p>Отдельно внесите только доплаты за подачу сверх тарифа, включая оплачиваемый пробег за МКАД и возврат.
      Если доплат нет, укажите 0. Сравнивайте суммы на одинаковых условиях по НДС.</p>
      <div style="display:flex;gap:10px;flex-wrap:wrap">
        <button class="btn btn--ghost" type="button" data-example>Заполнить пример</button>
        <button class="btn btn--ghost" type="button" data-road-example>Пример с часом подачи</button>
        <button class="btn btn--ghost" type="button" data-clear>Очистить</button>
      </div>
      <p data-origin class="small" hidden>Учебные числа из примера выше. Ставки по вашему адресу нужно уточнить.</p>
      <div class="price-terms__cols">
        <div class="field">
          <label for="qc-time">Работа в день, ч</label>
          <input class="input" id="qc-time" maxlength="5">
        </div>
        <div class="field">
          <label for="qc-days">Дней с таким графиком</label>
          <input class="input" id="qc-days" inputmode="numeric" maxlength="3" value="1">
        </div>
      </div>
      <div class="price-terms__cols">{column("qa", "А")}{column("qb", "Б")}</div>
      <div class="price-terms__note" style="font-size:1rem;font-weight:700;color:inherit" role="status" aria-atomic="true" id="qc-result"></div>
      <p><a href="#order" id="qc-plan" hidden>Перенести в заявку только график</a></p>
    </section>
    <script defer src="/assets/compare-quotes.js?v=2"></script>"""




def autocrane_price_block():
    """Одна таблица цен для статьи и её публикации в RSS."""
    rates = dict(AVTOKRAN)
    assert rates[25] == shifts.PRICES[shifts.CRANE]
    rows = [
        ('<a href="/avtokrany/25-tonn/">Дорожный автокран 25 т</a>', money(rates[25], estimate=True) + ' за 8 часов'),
        *[('<a href="/avtokrany/%d-tonn/">Автокран %d т</a>' % (w, w), money(rates[w])) for w in (32, 40, 50)],
    ]
    return (
        "Сколько стоит смена автокрана 25–50 т в Москве",
        (f"Дорожный автокран 25 т стоит {money(rates[25], estimate=True)} за 8 часов с машинистом и топливом. "
         f"КРАН365 подтвердил ставку {shifts.DATE_RU} года. Подача оплачивается отдельно. "
         f"Для 32, 40 и 50 т указаны ориентиры от {PRICE_UPDATED_HUMAN} года, продолжительность смены уточните. "
         "Для вездехода 6×6 или конкретной комплектации запросите отдельный расчёт."),
        spec_table(rows, ["Класс автокрана", "Цена смены без подачи"]),
    )


GALICHANIN_25T_GRAFIT = (
    ("КС‑55713‑1В‑4", "КАМАЗ‑65115", "6×4", "3,75 м", "20,9 т",
     "https://www.gakz.ru/rus/catalog/25tonn/ks-55713-1v-4_gr"),
    ("КС‑55713‑5В‑4", "КАМАЗ‑43118", "6×6", "3,90 м", "21,5 т",
     "https://www.gakz.ru/rus/catalog/25tonn/ks-55713-5v-4_copy"),
)


def offroad_25t_html():
    models = spec_table([
        (f'<a href="{source}">{model}</a><br>{chassis}, {drive}', height, weight)
        for model, chassis, drive, height, weight, source in GALICHANIN_25T_GRAFIT
    ], ["Исполнение и шасси", "Транспортная высота", "Масса в минимальной комплектации"])
    return (
        '<h2 id="avtokran-vezdehod-25-t-6x6">Автокран-вездеход 25 т на шасси 6×6</h2>'
        '<p><strong>Сколько стоит аренда автокрана-вездехода 25 т в Москве и Подмосковье?</strong> '
        'Для 6×6 ставку и подачу рассчитываем по адресу. Цена обычной смены 25 т не применяется. '
        'Укажите число выездов и возможность оставить кран на ночь. Например, для двух смен в одном посёлке '
        'можно запросить две сметы — с одной подачей и стоянкой или с возвращением на базу после каждой смены.</p>'
        '<p>Если объект находится за грунтовым участком, укажите в заявке, что нужен полный привод 6×6. '
        'Проверяем полный индекс модели, шасси и фактические габариты на маршруте. '
        'Для обоих исполнений «Галичанин ГРАФИТ» завод указывает основную стрелу 10–31,2 м, '
        'длину 11,6 м, ширину 2,55 м и опорный контур 5,85 × 6,30 м.</p>'
        + models +
        '<p>В этой паре исполнение 6×6 на <strong>15 см выше</strong>. Его масса в минимальной комплектации больше на <strong>0,6 т</strong>. '
        'Для проезда под аркой или по мосту сверяем высоту, массу и нагрузки на оси в фактической дорожной комплектации. '
        'Если для работы нужны дополнительные противовесы или гусёк, согласуем способ их доставки в смете.</p>'
        '<p>Для расчёта пришлите адрес, дату, фото последнего участка дороги и размеры свободного места под опоры. '
        'Пригодность площадки и допустимую нагрузку на рабочем вылете проверяем отдельно для выбранной машины. '
        'Ставку за смену и стоимость подачи подтверждаем по заявке. По ссылке в заявку подставится шасси 6×6. Укажите ширину и высоту въезда, если проезд ограничен. '
        '<a href="#order" data-offroad-quote>Рассчитать подачу автокрана 25 т 6×6</a>.</p>'
    )


def grafit_25t_request_html():
    rows = []
    for model, chassis, drive, height, _, source in GALICHANIN_25T_GRAFIT:
        request = f'Автокран 25 т, Галичанин ГРАФИТ {model}, {chassis} {drive}'
        rows.append((
            f'<a href="{source}">{model}</a><br>{chassis} {drive}',
            height,
            f'<a href="#order" data-chassis="{drive}" data-order-crane="{esc(request)}" '
            f'aria-label="Уточнить аренду автокрана {esc(model)} на шасси {esc(chassis)} {drive}">Запросить {drive}</a>',
        ))
    return (
        '<h2 id="komplektacii-avtokranov-25-t">Автокраны 25 т на шасси 6×4 и 6×6</h2>'
        '<p>У двух заводских исполнений «Галичанин ГРАФИТ» основная стрела 10–31,2 м. '
        'Для проезда через арку полезно сравнить транспортную высоту. Если подъезд грунтовый, '
        'укажите, нужен ли полный привод, и пришлите фото въезда.</p>'
        + spec_table(rows, ["Модель и шасси", "Высота", "Расчёт аренды"]) +
        '<p>При выборе исполнения в заявку подставятся модель и шасси. Добавьте адрес, дату и параметры подъёма. '
        'КРАН365 проверит наличие, подходящую комплектацию и цену по объекту. '
        '<a href="/avtokrany/25-tonn/#avtokran-vezdehod-25-t-6x6">Подробнее о габаритах, массе и опорах</a>.</p>'
    )


CRANE_PRICING_REGISTRATION_CLASSES = (25, 50, 100)
CRANE_RENTAL_OPERATOR = '<a href="/kontakty/#proverka-ispolnitelya">ИП Камнев Алексей Дмитриевич</a>'


def autocrane_business_quote_html():
    estimate = spec_table([
        ("Смены автокрана", "Сколько часов оплачивается, когда начинается смена и как считают переработку."),
        ("Подача на объект", "Стоимость первого и повторных выездов. Для пробега за МКАД уточните, какие участки пути входят в расчёт."),
        ("Ожидание и дополнительные работы", "Условия ожидания на КПП или площадке. Оснастка и стропальщики, если их нужно включить в заказ."),
        ("Итог и документы", "Общая сумма к оплате, учёт НДС, если он применим, и комплект закрывающих документов."),
    ], ["Позиция", "Что согласовать в смете"])
    return (
        '<h2 id="arenda-avtokrana-dlya-organizacii">Аренда автокрана по договору для организаций</h2>'
        '<p>КРАН365 принимает заявки на аренду круглосуточно. Договор, счёт и закрывающие документы '
        'оформляем в рабочее время по будням. Чтобы сравнить предложения, проверьте четыре позиции в смете.</p>'
        + estimate +
        '<p>В поле «Требования к счёту и документам» укажите, если нужен счёт с НДС, '
        'какой ЭДО использует ваша организация и к какому сроку нужны документы. '
        'Возможность выставления счёта с НДС и состав документов подтвердим для заказа. '
        'Требования площадки к допуску крана добавьте в описание задачи.</p>'
        '<h3 id="oplata-avtokrana">Нужна ли предоплата за автокран?</h3>'
        '<p>Порядок оплаты согласуем при заказе. Укажите, кто платит за аренду и как удобнее рассчитаться. '
        'До выезда уточните, нужен ли аванс, когда оплачивать остаток и как в счёте отразят дополнительные часы.</p>'
        '<p><a href="#order">Запросить смету для организации</a>.</p>'
        '<p>Перед заказом можно <a href="/kontakty/#proverka-ispolnitelya">проверить реквизиты исполнителя</a> '
        'и сверить <a href="/blog/dokumenty-na-avtokran-chto-proverit-pered-arendoy/">документы на кран</a> с требованиями площадки. '
        '<a href="/kontakty/#zayavki-i-dokumenty">Каналы связи и график оформления документов</a>.</p>'
    )


def tonnage_model_name(cell):
    # Первая ссылка ведёт на модель, следующие могут вести на чертежи и таблицы.
    return html.unescape(re.sub(r"<[^>]+>", "", cell.split("</a>", 1)[0])).strip()


def tonnage_model_rows(rows, brand_classes=None):
    for cell, *spec in rows:
        model = esc(tonnage_model_name(cell))
        link = (f'<span hidden><br><a href="#order" style="display:inline-block;padding:6px 0" data-request-model="{model}" '
                f'aria-label="Указать в заявке {model}">Указать в заявке</a></span>')
        if brand_classes is not None:
            tonnes = brand_classes[html.unescape(model)]
            link = model_plan.row(model, tonnes, dict(AVTOKRAN).get(tonnes), money)
        yield ((cell if cell.startswith("<") else f"<span>{esc(cell)}</span>") + link, *spec)


def tonnage_prose(tn, pr, faqs):
    """Условия аренды и параметры выбора автокрана по грузоподъёмности."""
    d = TONNAGE[tn]
    h = "<h2>Стоимость аренды за смену</h2>"
    if pr:
        if tn == 25:
            h += (f'<p>Аренда дорожного автокрана 25 т в Москве и Московской области стоит '
                  f'<strong>{money(pr, estimate=True)} за 8 часов</strong>. В цену входят работа крановщика и топливо.</p>'
                  '<p>Подачу внутри и за МКАД рассчитываем отдельно по адресу и маршруту. В смете '
                  'уточняем, какие участки пути и обратный проезд входят в расчёт. '
                  '<a href="/geo/moskva/#podacha-tehniki-v-moskve">Условия подачи в Москве</a> и '
                  '<a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta">расчёт подачи в Московской области</a>. '
                  '<a href="/blog/skolko-stoit-arenda-krana/#kak-komplektatsiya-vliyaet-na-stavku-avtokrana-25-t">'
                  'Архивный пример расчёта подачи за МКАД</a>.</p>'
                  '<p id="byudzhet-25-t"><strong>Что добавить к стоимости смены?</strong> '
                  'Уточните стоимость подачи и обратного выезда, кто предоставляет стропальщика и привозит стропы. '
                  'Если сравниваете со сметой по <a href="#smena-7-plus-1">схеме 7+1</a>, '
                  'проверьте, сколько будет стоить восьмой час на объекте.</p>'
                  '<p><a href="#avtokran-vezdehod-25-t-6x6">Сравнить дорожный и полноприводный автокраны 25 т</a>.</p>')
            h += order_blanks.pointer("avtokran")
        elif tn in (60, 70, 90, 150, 250):
            h += (f'<p>Опубликованный ориентир для класса {tn} т — {money(pr)} за смену. '
                  'Подачу, доставку оснастки и подготовку машины рассчитываем по объекту. '
                  'Основа ориентира — <a href="/arkona-price-list-2026-03-19.md">архивное КП «Арконы»</a>.</p>')
        else:
            h += "<p>Опубликованный ориентир для автокрана %d т — %s за смену.</p>" % (tn, money(pr))
        h += price_terms(estimate=True, confirmed=tn == 25)
        if tn == 25:
            h += f'<p>{shifts.sheet_link()}. Для вездехода 6×6 запросите отдельную смету.</p>'

        if tn == 50:
            h += ('<p>Въезд на склад ограничен по ширине? <a href="/avtokrany/marki/sany/#stc550t5">Сравните габариты '
                  'SANY STC500T5 и STC550T5 на 55 т</a>. Ставку для 55 т уточняем отдельно.</p>')
            h += ('<p>Для <a href="/avtokrany/#arenda-avtokrana-dlya-organizacii">аренды по договору</a> '
                  'укажите <a href="#f-quote-documents">требования к счёту и документам</a>. '
                  'Если в проекте нужен удлинитель стрелы, сравните '
                  '<a href="#gusek-i-protivoves-50-t">условия перевозки гуська и противовесов</a>.</p>')
        if tn in CRANE_PRICING_REGISTRATION_CLASSES:
            h += f'<p>Заказы КРАН365 оформляет {CRANE_RENTAL_OPERATOR}.</p>'
    else:
        h += "<p>Ставку за смену и стоимость подачи рассчитываем по модели, адресу и задаче.</p>"
    if tn == 25:
        h += '<p><a href="#avtokran-na-2-ili-4-chasa">Как сравнить заказ на несколько часов и целую смену</a></p>'
        h += video_sitemap.WATCH_LINK
    if tn == 32:
        h += ('<p>В проекте указан <a href="/avtokrany/marki/sany/#stc300t5">SANY STC300T5 на 30 т</a>? '
              'Запросите его стоимость отдельно. Для замены на 32 т потребуется согласование и проверка грузовой таблицы.</p>')
        h += ('<p>Нужен полный привод? <a href="#pasportnye-harakteristiki-modeley">Сравните автокраны 32 т на шасси 6×6 и 8×8</a>. '
              'Ставку на вездеход согласуем отдельно для выбранной модели.</p>'
              '<p>Планируете подачу колонн и ферм? <a href="/uslugi/montazh-metallokonstrukciy/#vedomost">Заполните ведомость подъёмов</a> '
              'с отдельной строкой для каждого маршрута. Для <a href="/uslugi/montazh-angara/#ot-chego-zavisit-stoimost-montazha-angara">монтажа ангара</a> '
              'можно посчитать смены на разгрузку комплекта и сборку рам раздельно.</p>')
    if pr:
        if tn == 50:
            h += ('<p>Проверьте условия для <a href="/geo/moskva/#avtokran-na-proezzhey-chasti">работы с проезжей части в Москве</a> '
                  'и <a href="/geo/moskovskaya-oblast/#kak-proveryaem-marshrut-i-platnye-uchastki">платных участков маршрута по области</a>.</p>')
        h += ('<h3 id="podacha-i-smeny">Как рассчитать аренду с подачей</h3>'
              '<p>К стоимости смен прибавьте согласованную подачу за весь заказ. При оплате по километрам '
              'сложите оплачиваемый путь туда и обратно, умножьте на ставку и число одинаковых выездов. '
              'Если подача уже включена в смету, второй раз её добавлять не нужно.</p>')
        h += (f'<p>Пример для {tn} т. Две смены по {money(pr, estimate=True)} обходятся в '
              f'{money(pr * 2, estimate=True)} без подачи. '
              'При 18 оплачиваемых километрах до объекта и 22 обратно один выезд добавит 40 км, '
              'два выезда — 80 км. Введите свою ставку за километр для сравнения.</p>')
        h += ('<p>Если кран нельзя оставить на объекте на ночь, согласуйте повторную подачу. '
              'Для разной стоимости рейсов укажите сумму за весь заказ.</p>')
    if tn == 60:
        h += west_rental.detail(dict(AVTOKRAN))
    h += crane_quote.site_examples(tn, dict(AVTOKRAN))
    if tn == 25:
        h += ('<h3 id="rent">Как посчитать аренду автокрана 25 т для склада</h3>'
              '<p>Если у дока есть два места для стоянки, <a href="/geo/zhukovskiy/#dve-stoyanki">сравните вылеты и ставки кранов 25 и 32 т на примере Жуковского</a>.</p>'
              '<p>Если фура уже в пути, уточните номер ворот и согласованное время разгрузки. '
              'На складе могут различаться часы приёмки и выдачи. Посмотрите '
              '<a href="/geo/moskovskaya-oblast/#podacha-avtokrana-v-dolgoprudnom">пример для Долгопрудного</a>. '
              'Если после разгрузки понадобится доступ к фасаду, '
              '<a href="/geo/moskovskaya-oblast/#kran-i-avtovyshka-v-klinu">сравните расходы на кран и вышку в Клину</a>.</p>')
        lift21 = dict(VYSHKI)[21]
        h += (f'<p>Смена дорожного автокрана 25 т с крановщиком — {money(pr, estimate=True)} за 8 часов. '
              f'Если монтажники работают с вышки 21 м, её смена с оператором обойдётся от {money(lift21, estimate=True)}. '
              f'Аренда обеих машин на одну смену — <strong>от {money(pr + lift21, estimate=True)}</strong>. '
              'Подачу каждой машины рассчитаем отдельно. '
              '<a href="/geo/moskovskaya-oblast/#klin-vorota">Указать корпус и ворота склада в Клину</a>.</p>')
    h += autocrane_shift_calculator(tn)
    if tn == 25:
        h += crane_quote.short_order(money(pr, estimate=True))
        h += ('<p>Для короткой разгрузки у дока <a href="/geo/zhukovskiy/#korotkaya-podacha">укажите время доступа в Жуковском</a>. '
              'При приёмке станка <a href="/geo/pavlovskiy-posad/#peredacha-stanka">уточните место передачи у цеха в Павловском Посаде</a>. '
              'Если поставку делят на рейсы, <a href="/geo/kashira/#dve-partii">сравните один и два дня аренды в Кашире</a>.</p>')
        h += (f'<p>Если кран нужен на строительство подъездной дороги, <a href="{road_slabs.URL}#raschet">'
              'рассчитайте аренду на одну дорожную плиту</a>. Укажите, сколько плит сначала нужно снять в штабель. '
              'Для плит перекрытия <a href="/blog/razgruzka-plit-perekrytiya-kranom/#dolya-arendy">'
              'сравните расходы на одну плиту при одной и двух сменах</a>.</p>')
        h += ('<p>Для разгрузки ФБС укажите массу самого тяжёлого блока в каждой партии. '
              '<a href="/geo/klin/#fbs">Сравните две поставки почти по 6 т на примере разгрузки автокраном в Клину</a>.</p>')
    if tn == 50:
        h += crane_quote.comparison(dict(AVTOKRAN), PRICE_UPDATED_HUMAN)
    if tn in {25, 32, 50, 100}:
        h += (f'<p>Получили два предложения на автокран {tn} т? <a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">'
              'Сравните полную стоимость с подачей и переработкой</a>.</p>')
    h += '<p><a href="/avtokrany/#arenda-avtokrana-po-gruzopodyomnosti">Сравнить цены по грузоподъёмности</a></p>'

    if d.get("estimate_breakdown"):
        h += "<h2>Что входит в смету по адресу</h2>"
        h += spec_table(d["estimate_breakdown"], ["Позиция", "Что согласуем"])
        if tn == 25:
            h += ('<p>Перед подачей проверяем маршрут и условия въезда для выбранной машины. '
                  '<a href="https://transport.mos.ru/gruzoviki/ovnesenii">Порядок оформления пропусков '
                  'для грузового транспорта в Москве</a>.</p>')

            h += ('<h3 id="ttk">Подача автокрана 25 т внутрь ТТК и Садового кольца</h3>'
                  '<p>Если разгрузка идёт со двора, укажите улицу, с которой открывают ворота, и время прибытия фуры. '
                  'Для <a href="/geo/moskva/#podacha-v-centr">подачи в центр Москвы</a> попросите указать в смете стоимость маршрута '
                  'туда и обратно и время начала восьмичасовой смены. Условия по пропускам зависят от машины и маршрута. '
                  '<a href="/blog/propusk-avtokrana-v-moskvu-mkad-ttk/">Как проверить пропуск</a>.</p>'
                  '<p>Если фура задерживается, до отправления крана согласуйте новое время. Если кран уже выехал, '
                  'уточните, оплачиваются ли ожидание, возврат и повторная подача. '
                  '<a href="#f-route-quote">Добавить вопрос о переносе в заявку</a>.</p>')

    if tn == 70:
        h += ('<p>Для въезда через КПП сравните <a href="#gabarity-70-t">габариты четырёх моделей 70 т</a>. '
              'Если в задании указана длина стрелы, смотрите <a href="/avtokrany/strela-70-metrov/">краны со стрелой 70 м</a>.</p>')
    h += crane_160.RELATED.get(tn, "")
    h += crane_ballast.content(tn, "delivery")
    if d.get("quote_note"):
        h += '<h2>Что сообщить для расчёта</h2><p>%s</p>' % esc(d["quote_note"])
        h += ('<p><a href="#order">Запросить стоимость и наличие на дату</a> · '
              '<a href="%s" target="_blank" rel="noopener">Отправить фото и план в Telegram</a></p>') % TG
    if tn == 25:
        h += offroad_25t_html()
        h += ('<p>Для въезда под арку сравните <a href="/avtokrany/strela-28-metrov/#zavodskie-primery-avtokranov">'
              'четыре модели 25 т со стрелой 28 м</a>. При одинаковой ширине 2,55 м их транспортная высота '
              'составляет от 3,76 до 3,915 м. Чтобы уточнить параметры для заявки, '
              '<a href="/avtokrany/#raschet-vyleta">посчитайте вылет в двух точках по плану</a>.</p>')
        h += ('<p>Сравните также <a href="/avtokrany/marki/sany/#sany-25-t-6x4-i-6x6">автокраны SANY 25 т на шасси 6×4 и 6×6</a> '
              'по транспортной высоте и длине основной стрелы.</p>')
    for p in d["intro"][1:]:
        h += "<p>%s</p>" % (p if "<a " in p else esc(p))

    if "reach" in d:
        h += "<h2>Примеры моделей этого класса</h2>"
        h += "<p>Конкретную машину назовём при подтверждении заказа.</p>"
        h += spec_table(d["models"], ["Модель", "Шасси", "Стрела", "Особенности"])
        h += "<h2>Грузоподъёмность на вылете</h2><p>%s</p>" % esc(d["boom_note"])
        h += spec_table(d["reach"], ["Вылет стрелы", "Грузоподъёмность"])
        h += ("<p><small>Значения ориентировочные. Для работ используют грузовую характеристику "
              "конкретного крана и фактическую конфигурацию.</small></p>")
    else:
        h += crane_quote.models(tonnage_model_rows(d["models"]), tn)
        h += IVANOVEC_LINKS.get(tn, "") + LIEBHERR_LINKS.get(tn, "")
        if tn == 25:
            h += (
                '<h2 id="strela-31-m">Автокран 25 т со стрелой 31 метр</h2>'
                '<p>Если в задании стоит «основная стрела не короче 31 м», разница в полметра меняет выбор. '
                'У Ивановца КС-45717К-1Р стрела до 30,7 м. До требуемой длины не хватает 30 см. '
                'У <a href="https://www.gakz.ru/rus/catalog/25tonn/ks-55713-1v-4_gr">Галичанина КС-55713-1В-4 «Графит»</a> '
                'стрела до 31,2 м, на 20 см длиннее заданного минимума.</p>'
                '<p>Для «Графита» завод отдельно указывает высоту крюка до 32 м и вылет до 29,6 м на основной стреле. '
                'Эти максимумы достигаются в разных положениях. Если груз нужно поставить в 31 м от оси крана, '
                'основной стрелы этой модели по вылету недостаточно.</p>'
                '<p>При выборе Ивановца КС-45717К-1Р проверьте обе точки. Завод указывает для основной стрелы '
                'вылет 1,9–26 м. Например, если при заборе груза нужен вылет 9 м, а при установке 27 м, '
                'вторая точка выходит за этот диапазон. Для сравнения передайте схему другой стоянки.</p>'
                '<p><a href="#f-required-boom" data-move-link data-boom-minimum="31">Указать в заявке основную стрелу от 31 м</a> · '
                '<a href="/avtokrany/strela-30-metrov/#zavodskie-primery-avtokranov">Сравнить версии на 31 и 31,2 м</a></p>'
                '<p>Если длина по проекту больше 31,2 м, у '
                '<a href="/avtokrany/marki/xcmg/#primery-modeley-xcmg">XCMG XCT25L5_S1 класса 25 т</a> '
                'телескопическая стрела до 43 м. Наличие этой модели, условия подачи и ставку уточним отдельно.</p>'
            )
        if tn == 60:
            h += (
                '<h2 id="gabarity-60-t">Габариты автокрана 60 тонн для проезда в ворота</h2>'
                '<p>На шинах 16.00 R25 ширина Liebherr LTM 1060-3.1 составляет <strong>2,55 м</strong>, '
                'а Grove GMK3060L-1 — <strong>2,75 м</strong>. Разница в 20 см важна, если к складу ведут узкие ворота. '
                'У обоих кранов три оси и основная стрела до 48 м.</p>'
                '<p>Ширина × высота в метрах по заводским чертежам, размеры B и A без понижения шасси.</p>'
                '<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">Шины</th>'
                '<th scope="col">Liebherr<br>LTM 1060-3.1</th><th scope="col">Grove<br>GMK3060L-1</th></tr></thead>'
                '<tbody><tr><td>14.00 R25</td><td>2,55 × 3,75 м</td><td>2,55 × 3,77 м</td></tr>'
                '<tr><td>16.00 R25</td><td>2,55 × 3,80 м</td><td>2,75 × 3,82 м</td></tr>'
                '<tr><td>20.5 R25</td><td>2,69 × 3,80 м</td><td>2,86 × 3,82 м</td></tr></tbody></table></div>'
                '<p>Длина по чертежу <a href="https://assets-cdn.liebherr.com/versions/01a1f355-8f87-72e7-b02d-2231d955276b/original/#page=3">'
                'Liebherr, стр. 3</a> — 11,976 м, по чертежу <a href="https://www.manitowoc.com/media/15720/download#page=7">'
                'Grove, стр. 7</a> — 11,604 м.</p>'
                '<p>Например, если между стойками ворот 2,70 м, Grove на шинах 16.00 R25 шире проёма на 5 см. '
                'Меньшая ширина Liebherr сама по себе не подтверждает проезд. Укажите просвет до верхней балки, '
                'расстояние от ворот до поворота и пришлите фото подъезда. Площадку под выносные опоры проверяют отдельно.</p>'
                '<h2 id="strela-50-m">Какой автокран 60 т выбрать для основной стрелы 50 м</h2>'
                '<p>Если в проекте нужна основная стрела длиной не менее 50 м без гуська, '
                'из двух моделей SANY по длине подходит SAC600T. У <a href="https://www.palfsany.com/upload/iblock/b88/240115_N_N_N_N_-SAC600T-RUS-N_N_7139490_7161642.pdf#page=19">SAC600T в брошюре V1.0</a> '
                'диапазон 10,7–50 м. У <a href="https://sanyglobal-img.sany.com.cn/sanyglobal-com-prd/prod/20260128/Sany-brochure-STC600T5-LHD-20260109-EN-CN_225305.pdf#page=10">STC600T5 в каталоге 2026 года</a> '
                'он составляет 11,9–46 м. До заданного минимума не хватает 4 м.</p>'
                '<p>Если 50 м — это расстояние от оси вращения крана до места установки груза, '
                'укажите его как рабочий вылет. Для оценки понадобятся также вылет при заборе груза, '
                'масса с оснасткой и высота крюка. Допустимую нагрузку проверяют по таблице конкретной машины.</p>'
                '<p><a href="#f-required-boom" data-move-link data-boom-minimum="50">Указать в заявке основную стрелу от 50 м</a> · '
                '<a href="/avtokrany/strela-50-metrov/#vylet-50-m">Сравнить длину стрелы и вылет</a></p>'
                '<h2 id="strela-42-m">Автокран 60 т со стрелой 42 метра</h2>'
                '<p>У <a href="https://www.gakz.ru/upload/catalog/prospects/ks_65721_gakz.pdf#page=1">Галичанина КС-65721 на Volvo FM 400</a> '
                'основная стрела выдвигается с 11,7 до 42 м. Максимальная высота крюка на ней составляет 43,1 м, '
                'а максимальный вылет — 34 м. Это отдельные предельные значения из проспекта завода.</p>'
                '<p>Если 42 м — расстояние по горизонтали от оси крана до груза, вылет этой модели меньше требуемого на 8 м. '
                'Если 42 м — отметка монтажа, для проверки высоты крюка нужны уровень стоянки, габариты груза и высота оснастки. '
                'Допустимую нагрузку проверяют по диаграмме на рабочем вылете.</p>'
                '<h3 id="gusek-60">Аренда автокрана 60 т с гуськом. Что означает «42 + 9 м»?</h3>'
                '<p>В заявке «42 + 9 м» обычно указывают длину основной стрелы и удлинителя. '
                'Для КС-65721 завод приводит два варианта гуська — 9,1 и 15,1 м. '
                'Максимальная высота крюка с гуськом по проспекту — 58,1 м. '
                'Для конкретного груза нужны <a href="https://www.gakz.ru/upload/catalog/prospects/ks_65721_gakz.pdf#page=2">'
                'характеристики выбранной комплектации</a> и проверка по паспорту машины.</p>'
                '<p>Например, при требуемой высоте крюка 46 м основной стреле этой модели не хватает 2,9 м. '
                'Укажите массу с оснасткой и рабочий вылет. Уточним, возможен ли подъём с удлинителем, '
                'есть ли он на нужную дату и сколько стоят его перевозка, монтаж и снятие. '
                'В смете попросите отдельно указать, с какого момента оплачивается смена и '
                '<a href="#dostavka-protivovesa">как доставят противовес</a>.</p>'
                '<p><a href="#f-jib" data-move-link>Выбрать гусёк или запросить сравнение смет</a></p>'
                '<p><a href="#f-required-boom" data-move-link>Указать требование к стреле</a> · '
                '<a href="/avtokrany/strela-60-metrov/#zavodskie-primery-avtokranov">Если нужна стрела 60 м, сравнить другие модели</a></p>'
            )
        if tn == 40:
            h += ('<p>Для «Клинцов» КС-65719-1К <a href="/avtokrany/strela-34-metrov/#zavodskie-primery-avtokranov">'
                  'сравните высоту машины и размеры опорного контура</a> с двумя «Галичанинами» со стрелой около 34 м.</p>')
        if tn == 25:
            h += (
                '<h2 id="massa-i-vysota-avtokrana-25-t">Сколько весит автокран 25 т и какова его высота</h2>'
                '<p>Указанные в названии класса 25 т обозначают максимальную грузоподъёмность. '
                'Собственная масса и высота машины зависят от модели и комплектации. '
                'Ниже заводские данные для трёх шоссейных моделей на КамАЗ‑65115 (6×4) '
                'и полноприводных «Клинцов» на КамАЗ‑43118 (6×6).</p>'
            )
            h += spec_table([
                ('<a href="https://www.avtokran.ru/catalog/avtomobilnye-krany/avtokran-ivanovets-ks-45717k-1r/">'
                 'Ивановец КС-45717К-1Р</a>', "3,936 м", "Уточняем по документам на машину"),
                ('<a href="https://www.gakz.ru/rus/catalog/archive/kc-55713-1v">'
                 'Галичанин КС-55713-1В Евро-5, стрела 28 м</a>', "3,76 м", "20,8 т в минимальной комплектации"),
                ('<a href="https://www.gakz.ru/rus/catalog/25tonn/ks-55713-1">'
                 'Галичанин КС-55713-1, стрела 22 м</a> · '
                 '<a href="https://www.gakz.ru/upload/files/16-03-25_loads_gakz.pdf#page=3">заводская схема</a>',
                 "3,60 м", "20,5 т без гуська, 21,0 т с гуськом по схеме"),
                ('<a href="https://oaokaz.ru/avtokrany/tproduct/903404738522-avtomobilnii-kran-ks-55713-5k-1">'
                 'Клинцы КС-55713-5К-1</a> · <a href="https://static.tildacdn.com/stor3466-6261-4235-b339-363565313465/'
                 '3258a8c68c58b4c96a0609869e86e83c.jpg">таблица завода</a>', "3,84 м", "21,4 т в транспортном положении"),
            ], ["Модель и заводской источник", "Транспортная высота", "Заводские данные о массе"])
            h += (
                '<p>У Ивановца в заводской карточке полная масса расходится с суммой указанных нагрузок. '
                'Для расчёта подачи берём данные назначенной машины.</p>'
                '<p>Если по пути стоит знак ограничения высоты <strong>3,8 м</strong>, '
                'указанные в таблице Ивановец и Клинцы выше предела. Для выбранного крана сверяем '
                'фактическую высоту в комплектации для выезда и остальные ограничения маршрута.</p>'
                '<p>У <a href="https://www.consultant.ru/document/cons_doc_LAW_2709/bf1f4781b8aa1172e9993c89c36db0dcdc88c495/">'
                'знака 3.11</a> проверяют фактическую массу всей машины, у знака 3.12 — нагрузку на каждую ось. '
                'Если ограничение установлено по разрешённой максимальной массе, сверяем её по документам машины, '
                'как в <a href="/geo/moskovskaya-oblast/#podacha-avtokrana-v-obukhovo">примере участка в Обухове</a>. '
                'В заявке отметьте рабочий въезд, мост или арку на карте и приложите фото знака. '
                '<a href="#order">Рассчитать подачу с учётом ограничений</a>.</p>'
            )
        h += "<h2>Как проверить грузоподъёмность на вылете</h2><p>%s</p>" % esc(d["boom_note"])
        if tn == 16:
            h += ('<h3 id="ivanovets-10-m">Сможет ли Ивановец 16 т разгрузить две тонны на вылете 10 м?</h3>'
                  '<p>У КС-35714К-3 при одинаковом вылете 10 м завод указывает разные значения для двух длин основной стрелы. '
                  'Для сравнения возьмём груз 2 000 кг до учёта стропов и других приспособлений.</p>')
            h += spec_table([
                ("14 м", "2 200 кг", "Разница 200 кг. Нужна проверка суммарной массы и высоты крюка."),
                ("18 м", "1 950 кг", "Груз превышает значение на 50 кг уже без оснастки."),
            ], ["Длина стрелы", "Значение на вылете 10 м", "Что это значит для заявки"])
            h += ('<p>Источник — <a href="https://en.avtokran.ru/upload/iblock/e19/Ivanovets_ks_35714k_3_eng.pdf#page=2">'
                  'заводская диаграмма КС-35714К-3, стр. 2, сектор 240°</a>. Данные относятся к исполнению из этого листа. '
                  'Они не подтверждают возможность подъёма на конкретной площадке. '
                  'Исполнитель сверяет паспорт назначенной машины, состав нагрузки, высоту и весь путь груза.</p>'
                  '<p>Если нужно перенести груз через ограждение, укажите его высоту и расстояния до груза в кузове и после разгрузки. '
                  '<a href="#order">Запросить подбор по двум вылетам</a>.</p>')
        if tn == 25:
            h += ('<h3>Пример на вылете 10 м для КС-55713-1В</h3>'
                  '<p>Для «Галичанина» КС-55713-1В <a href="https://www.gakz.ru/upload/catalog/wh_files/Tablica_KC-55713-1B.pdf#page=11">'
                  'заводская таблица на с. 11</a> при рабочем вылете 10 м даёт '
                  '<strong>4,65 т для основной стрелы 20 м</strong> и <strong>4,00 т для основной стрелы 28 м</strong>. '
                  'В этом примере опорный контур 4,9 × 6,1 м, противовес 1,67 т на платформе, рабочий сектор 240°. '
                  'В табличную массу входят крюковая подвеска и оснастка. Для заявки уточните рабочие точки и '
                  'параметры груза. Перед работами исполнитель проверяет документацию и конфигурацию назначенного крана.</p>')
            h += ('<p>Например, в пачке из десяти листов 1500×6000×6 мм расчётно 4 239 кг стали. '
                  'Это на 239 кг больше указанного предела для стрелы 28 м ещё до учёта упаковки и оснастки. '
                  '<a href="/blog/skolko-vesit-stalnoy-list-1500-6000-kakoy-kran-nuzhen/#raschet-massy">Рассчитать массу пачки по размерам листа</a>.</p>')
        if tn == 50:
            h += '<p><a href="%s">Заводская таблица грузоподъёмности Liebherr LTM 1050-3.1, стр. 12</a></p>' % esc(d["load_chart"])
        h += d.get("load_example_html", "")
        if tn != 50 and d.get("load_chart"):
            h += '<p><a href="%s">Заводская таблица грузоподъёмности</a></p>' % esc(d["load_chart"])

    h += crane_ballast.content(tn, "dimensions")
    h += "<h2>Что нужно на площадке</h2>"
    h += spec_table(d["site"], ["Параметр", "Что уточнить"])
    h += d.get("site_example_html", "")
    h += "<h2>Типовые задачи</h2><ul>%s</ul>" % (d.get("tasks_html") or "".join("<li>%s</li>" % esc(t) for t in d["tasks"]))
    if tn == 25:
        h += ('<h3>Разгрузка кабельных барабанов автокраном 25 т</h3>'
              '<p>Чтобы проверить, подойдёт ли кран, укажите массу самого тяжёлого барабана вместе с кабелем и упаковкой. '
              'Если в фуре несколько типоразмеров, <a href="/blog/razgruzka-kabelnogo-barabana-avtokranom/#vedomost-barabanov">посчитайте массу по ведомости</a> '
              'и добавьте в заявку вылеты при снятии и установке.</p>')
        h += ('<h3 id="montazh-fbs">Аренда автокрана 25 т для монтажа ФБС</h3>'
              '<p>Если в накладной указана масса всего рейса, попросите поставщика выделить массу одного блока каждой марки. '
              'Для проверки по грузовой таблице нужны масса с оснасткой и вылет при каждом подъёме. '
              'На плане отметьте, где будет стоять машина с блоками и куда укладывают самый дальний блок.</p>'
              '<p><a href="/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/#raschet-massy">Рассчитать массу партии ФБС по накладной и долю аренды на блок</a>. '
              'Если выгрузка и укладка пройдут в разные дни, сообщите обе даты для расчёта повторной подачи.</p>')
    h += "<h2>Когда нужен другой тоннаж</h2><p>%s</p>" % d["compare"]
    if tn == 16:
        h += ('<p>В заявке указаны 14 тонн? <a href="/avtokrany/#avtokran-14-tonn">'
              'Уточните, речь о классе автокрана или о массе груза</a>. Согласуйте замену до заказа.</p>')
    if tn == 60:
        h += ('<p>Если в ведомости указана грузоподъёмность 16 т, '
              '<a href="/avtokrany/16-tonn/#ivanovets-10-m">сравните две длины стрелы у крана 16 т на вылете 10 м</a>. '
              'При массе самого груза 16 т нужен отдельный подбор по вылету и высоте.</p>')
    h += "<h2>Частые вопросы</h2>%s" % faq_html(faqs)
    return h


def editorial_sources_html(checked, sources):
    rows = []
    for name, url in sources:
        source = urlsplit(url)
        internal = source.hostname in ("kran365.ru", "www.kran365.ru")
        if not source.netloc and url.startswith("/") and not url.startswith("//"):
            internal = True
        if internal:
            rows.append(f'<li><a href="{esc(url)}">{esc(name)}</a></li>')
        else:
            rows.append(f'<li>{esc(name)} — <a href="{esc(url)}" rel="nofollow noopener" target="_blank">'
                        f'{esc(source.netloc)}</a></li>')
    return '<h2>Источники · проверено %s</h2><ul>%s</ul>' % (checked, "".join(rows))


def crane_sources_html(sources, heading="Заводские источники"):
    links = "".join(
        '<li><a href="%s">%s</a></li>' % (esc(url), esc(name))
        for name, url in sources
    )
    return '<h2>%s</h2><ul>%s</ul>' % (esc(heading), links)


def boom_class_prices(length):
    """Сравнение одинакового графика по классам без стоимости подачи."""
    classes = {46: (60, 70), 56: (90, 100)}[length]
    rates = dict(AVTOKRAN)
    rows = [(f'<a href="/avtokrany/{t}-tonn/">Автокран {t} т</a>',
             money(rates[t]), money(2 * rates[t])) for t in classes]
    difference = f"{2 * (rates[classes[1]] - rates[classes[0]]):,}".replace(",", " ")
    intro = (
        'Для SANY STC600T5 смотрите ориентиры класса 60 т, для STC700T — 70 т. '
        'Если проезд ограничен, <a href="/avtokrany/marki/sany/#stc700t">сравните габариты двух машин</a>.'
        if length == 46 else
        'Для Liebherr LTM 1090-4.2 смотрите класс 90 т, для SANY STC1000S — 100 т. '
        'Уточните в проекте, требуется ли конкретное положение стрелы или достаточно подобрать машину по схеме подъёма.'
    )
    return (
        f'<p>{intro}</p>'
        f'<p>Пример по <a href="/pricing.md">прайсу КРАН365 от {PRICE_UPDATED_HUMAN} года</a>. '
        'Для двух смен используем одну и ту же ставку без скидок.</p>'
        + spec_table(rows, ["Класс машины", "Одна смена", "Две смены"])
        + f'<p>Разница в стоимости двух смен по этим ставкам составит {difference} ₽. '
        'В расчёт входят крановщик и топливо. Подачу и отдельную доставку противовеса, если она нужна, '
        'рассчитываем по адресу. Модель и ставку подтверждаем после проверки задачи.</p>'
        '<p><a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">Сравнить сметы с подачей и доплатами</a></p>'
        + price_terms(estimate=True)
    )


# Classes in the same order as the factory examples on each boom page.
BOOM_MODEL_CLASSES = {
    30: (32, 25, 25),
    50: (70, 80, 80),
    60: (100, 100, 90, 80, 150, 250),
    70: (120, 250, 230, 200),
}


def boom_quote_option(length):
    limits = {30: '25 и 32 т', 50: '70 и 80 т', 60: '90 и 100 т', 70: '120, 200, 230 и 250 т'}
    pair = limits[length]
    return (
        f'Сравнить подходящие варианты {pair} по одной схеме. Указать оплачиваемые часы, подачу, '
        'возврат, доставку противовеса и итог с указанием НДС.',
        f'Сравнить {pair} с подачей',
    )


def boom_model_prices(length):
    rates = dict(AVTOKRAN)
    examples = STRELA_DATA[length]['model_examples']
    by_class = {}
    for row, tonnes in zip(examples, BOOM_MODEL_CLASSES[length], strict=True):
        by_class.setdefault(tonnes, []).append(esc(tonnage_model_name(row[0])))
    def shift_cell(amount):
        if amount is None:
            return 'По запросу'
        return f'<span>от <span style="white-space:nowrap">{money(amount, estimate=True)}</span></span>'

    rows = []
    for tonnes, models in sorted(by_class.items()):
        rate = rates.get(tonnes)
        label = (f'<a href="/avtokrany/{tonnes}-tonn/">{tonnes} т</a>' if rate
                 else f'<strong>{tonnes} т</strong>')
        rows.append((label + '<br>' + '<br>'.join(models),
                     shift_cell(rate), shift_cell(rate * 2 if rate else None)))
    notes = {
        30: 'В смете на монтаж секций уточните, входит ли перестановка крана между точками в рабочее время.',
        50: 'Ставка класса 70 т относится к примеру с Liebherr. Для Grove GMK4080-3 класса 80 т стоимость рассчитываем отдельно.',
        60: 'Для сравнения возьмите одну схему подъёма. Уточните массу противовеса для каждого предложения и сколько стоит его перевозка.',
        70: 'Из четырёх классов ориентир в прайсе есть только для 250 т. В смете на 120, 200 или 230 т нужна ставка за выбранную машину.',
    }
    if length in (30, 60):
        a, b = (25, 32) if length == 30 else (90, 100)
        delta = money(2 * (rates[b] - rates[a]), estimate=True)
        extra = f'Разница за две смены между классами {a} и {b} т по этим ставкам составляет {delta}. '
    else:
        extra = ''
    request, label = boom_quote_option(length)
    return (
        f'<p>Ориентиры по классу из <a href="/pricing.md">прайса КРАН365 от {PRICE_UPDATED_HUMAN} года</a>. '
        'Две смены посчитаны по одной ставке. Цену и наличие конкретной модели подтверждаем по заявке.</p>'
        + spec_table(rows, ['Класс и примеры моделей', 'Одна смена', 'Две смены'])
        + f'<p>{extra}{notes[length]}</p>'
        '<p>В сравнении учтены крановщик и топливо. Подачу, возврат и перевозку оснастки и противовеса считаем по адресу и маршруту. '
        'Уточните число рабочих часов в смене, минимальную оплату, цену переработки и условия по НДС.</p>'
        f'<p hidden><a href="#order" data-request-model="{esc(request)}">{esc(label)}</a></p>'
        '<p><a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">Сравнить две сметы с подачей</a> · '
        '<a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta">Посчитать выезды за МКАД</a></p>'
    )


def boom_directory():
    """Сводка по заводским примерам из data_strela и ставкам по классам."""
    classes = {
        21: (25,), 28: (25,), 34: (32, 40, 50),
        40: (50,), 46: (60, 70), 56: (90, 100),
        **{length: sorted(set(values)) for length, values in BOOM_MODEL_CLASSES.items()},
    }
    rates = dict(AVTOKRAN)
    rows = []
    # Для 31 и 42 м точные характеристики уже разобраны в карточках классов.
    detail = {31: 25, 42: 60}
    for length, tonnes in detail.items():
        classes[length] = (tonnes,)
    for length in sorted({m for m, _, _ in STRELA} | detail.keys()):
        options = []
        for tonnes in classes[length]:
            amount = rates.get(tonnes)
            if amount:
                options.append(f'<a href="/avtokrany/{tonnes}-tonn/">{tonnes} т</a> — {money(amount, estimate=True)}')
            else:
                options.append(f'<span>{tonnes} т — без ставки в прайсе</span>')
        target = (f"/avtokrany/{detail[length]}-tonn/#strela-{length}-m" if length in detail
                  else f"/avtokrany/strela-{length}-metrov/")
        rows.append((f'<a href="{target}">{length} м</a>',
                     '<div>' + '<br>'.join(options) + '</div>'))
    return spec_table(rows, ["Длина по заявке", "Примеры классов и ориентиры за смену"])


def boom_access(length):
    if length == 34:
        return (
            '<h3 id="povorot-vo-dvor">Какой кран короче для поворота во двор?</h3>'
            '<p>У обеих моделей «Галичанин» одинаковая ширина 2,55 м. Длина КС-55729-1В-4 составляет 12 м, '
            'а КС-65713-5 — 13,7 м. Разница в 1,7 м важна при повороте с узкой улицы в ворота. '
            'К плану въезда приложите расстояние от ворот до противоположной стены и фото со стороны подъезда. '
            'Для проверки поворота нужны также колёсная база и траектория конкретной машины.</p>'
            '<p>У «Клинцов» КС-65719-1К завод указывает варианты отдельно перевозимых дополнительных '
            'противовесов массой 1,5, 4 или 8 т. Уточните, какой комплект учтён в смете и сколько рейсов нужно до объекта.</p>'
        )
    if length == 46:
        return (
            '<h3 id="gabarity-sany">Габариты двух SANY для въезда и установки</h3>'
            + spec_table([
                ('Длина', '14,64 м', '14,36 м'),
                ('Ширина', '2,80 м', '2,80 м'),
                ('Высота', '3,76 м', '3,82 м'),
                ('Между опорами вдоль', '6,42 м', '6,13 м'),
                ('Между опорами поперёк', '8,00 м', '7,40 м'),
            ], ['Размер', 'STC600T5', 'STC700T'], widths=(42, 29, 29))
            + '<p>При одинаковой ширине STC700T на 28 см короче и на 6 см выше. Расстояние между опорами '
            'поперёк машины у него на 60 см меньше. Размеры из заводских каталогов относятся к указанным '
            'исполнениям. Для расчёта места на объекте нужны также размеры опорных плит и зона поворота.</p>'
            '<p>Для обеих машин производитель указывает максимальную высоту подъёма 46,5 м с основной '
            'стрелой и 62,5 м с гуськом. Высота зависит от вылета и комплектации. '
            '<a href="#order">Запросить сравнение комплектаций</a>.</p>'
        )
    if length == 56:
        return (
            '<h3 id="shirina-na-kpp">Ширина автокрана на КПП</h3>'
            + spec_table([
                ('LTM 1090-4.2, шины 445/95 R 25', '2,55 × 4,00 м'),
                ('LTM 1090-4.2, шины 525/80 R 25', '2,69 × 4,00 м'),
                ('SANY STC1000S', '2,80 × 4,00 м'),
            ], ['Исполнение', 'Ширина × высота'], widths=(56, 44))
            + '<p>Две комплектации Liebherr отличаются по ширине на 14 см. SANY шире на 25 или 11 см '
            'соответственно. Для заявки укажите фактическую ширину между стойками КПП, высоту до '
            'перекладины и поворот за шлагбаумом. Заводские габариты машины не задают минимальный размер проёма.</p>'
            '<p>Если в заявке 56 м обозначают высоту кровли, приложите план с отступом агрегата от края. '
            'Уточните <a href="/uslugi/podem-na-kryshu/#vedomost">параметры подъёма на кровлю</a> '
            'и согласуйте колёса и габариты назначенной машины до подачи.</p>'
        )
    return ''


def strela_prose(m_, pr, tn, faqs):
    """Уникальный текст страницы по длине стрелы. Ось раскрытия — геометрия работы,
    чтобы не дублировать страницы по грузоподъёмности (это та же машина)."""
    d = STRELA_DATA[m_]
    h = ""
    # intro[0] вынесен в hero-lead (intro-ответ) — в теле со второго абзаца, без дубля.
    for p in d["intro"][1:]:
        h += "<p>%s</p>" % esc(p)

    if m_ == 60:
        h += ('<p>Если 60 т — требуемая грузоподъёмность, '
              '<a href="/avtokrany/60-tonn/#pasportnye-harakteristiki-modeley">сравните четыре автокрана 60 т со стрелами до 42, 46 и 48 м</a>. '
              'На этой странице 60 м обозначают длину основной стрелы.</p>')
    if d.get("question_html"):
        h += d["question_html"]
        h += ('<p><a href="#raschet-vyleta">Рассчитать вылет в двух точках</a> · '
              '<a href="#zavodskie-primery-avtokranov">Выбрать модель для заявки</a></p>')
    if d.get("model_examples"):
        h += "<h2>Заводские примеры автокранов</h2>"
        if m_ == 28:
            h += ('<p><a href="#raschet-vyleta">Рассчитать вылет по плану</a> · '
                  '<a href="/uslugi/podem-na-kryshu/#vedomost">Составить ведомость для подъёма на кровлю</a></p>'
                  '<p>У четырёх моделей 25 т основная стрела выдвигается от 9,5 до 28 м. '
                  'В каталогах у всех четырёх транспортная длина 11,8 м и ширина 2,55 м. '
                  'Высота различается на 15,5 см между самой низкой и самой высокой машиной. '
                  'Это архивные примеры для сравнения. Доступность конкретной машины проверим по заявке.</p>')
            h += spec_table(tonnage_model_rows(d["model_examples"]), ["Модель и источник", "Шасси", "Высота при перевозке"])
            h += ('<p>У <a href="/avtokrany/marki/galichanin/#galichanin-28-i-28-5">Галичанина</a> '
                  'версии 5В и 5В-1 различаются стрелой и габаритами. У '
                  '<a href="/avtokrany/marki/klincy/#klincy-25t-21-28">Клинцов</a> проверьте последнюю цифру '
                  'в обозначении 5К-1 или 5К-3. Укажите ширину и высоту ворот, размеры поворота и тип покрытия. '
                  'Габариты проезда и место под опоры сверяют для назначенной машины.</p>')
        else:
            h += '<p>Модели приведены для сравнения. Доступность, комплектацию и цену проверим на дату работ.</p>'
            rows = tonnage_model_rows(d["model_examples"])
            h += spec_table(rows, ["Модель", "Длина основной стрелы", "Что учитывать"])
    if m_ == 30:
        h += ('<p>Если нужна основная стрела от 31 м, укажите полный индекс машины. '
              '<a href="/avtokrany/25-tonn/#strela-31-m">Сравнить длину стрелы 30,7 и 31,2 м у двух автокранов 25 т</a>.</p>')
    if m_ == 40:
        h += ('<p>Для задания «основная стрела от 42 м» у XCT50G5-1S не хватает одного метра. '
              'У STC500T5 максимальная длина 44,5 м. Ещё один вариант для проверки по грузовой таблице — '
              '<a href="/avtokrany/60-tonn/#strela-42-m">Галичанин КС-65721 со стрелой 42 м</a> класса 60 т.</p>')
    if m_ == 60:
        h += ('<h3 id="indeks-krana-60-m">Почему важен полный индекс крана</h3>'
              '<p>В <a href="https://www.liebherr.com/CMS/downloads/Gesamtprogramm_DEFISR04.2010.pdf#page=2">каталоге Liebherr</a> '
              'обе версии LTM 1100 относятся к классу 100 т. У 1100-4.2 основная стрела до 60 м, у 1100-5.2 до 52 м. '
              'Если в предложении написано только «Либхер 1100», попросите указать модификацию. '
              '<a href="/avtokrany/marki/liebherr/#liebherr-100-tonn">Сравнить три версии LTM 1100</a>.</p>')
    if m_ == 50:
        h += ('<p>У <a href="/avtokrany/strela-60-metrov/#zavodskie-primery-avtokranov">Grove GMK4080L со стрелой до 60 м</a> '
              'тот же класс 80 т, что у GMK4080-3 со стрелой до 51 м. Укажите в заявке полный индекс или нужную длину.</p>')
    if m_ == 70:
        h += ('<h3 id="strela-200-tonn">У всех ли кранов 200 т стрела достигает 70 м?</h3>'
              '<p>Нет. У <a href="https://www.liebherr.com/shared/media/corporate/news/news-2019/05/08/liebherr-press-information-1000-ltm1200-5-1-all-crane.pdf#page=1">Liebherr LTM 1200-5.1</a> '
              'основная стрела выдвигается до 72 м. У <a href="https://www.manitowoc.com/grove/all-terrain-cranes/gmk5200-1">Grove GMK5200-1</a> '
              'того же класса максимум 64 м. Если по проекту требуется основная стрела от 70 м, '
              'из этих двух моделей по длине подходит только Liebherr. Допустимую нагрузку на нужном вылете '
              'проверяют отдельно по грузовой таблице конкретной комплектации.</p>')
    h += boom_access(m_)
    h += d.get("load_example_html", "")
    h += "<h2>Параметры стрелы %d м</h2>" % m_
    if m_ == 21:
        h += IVANOVEC_LINKS["boom21"]
        h += ('<p>Если в заявке нужен вылет 21 м, уточните это сразу. По '
              f'<a href="{esc(d["sources"][0][1])}">данным завода</a>, у КС-45717К-1В '
              'с основной стрелой до 21 м предельный вылет составляет 19,7 м. '
              'С гуськом длиной 9 м завод указывает диапазон вылетов 9–28 м. Это отдельная комплектация. '
              'Возможность подъёма на вылете 21 м зависит от массы груза, высоты и грузовой характеристики. '
              '<a href="#order">Запросить расчёт с гуськом и без него</a>.</p>'
              '<p hidden><a href="#order" data-request-model="Ивановец КС-45717К-1В">'
              'Указать Ивановец КС-45717К-1В в заявке</a></p>')
    if m_ == 70:
        h += LIEBHERR_LINKS["boom70"]
    h += spec_table(d["geometry"], ["Параметр", "Значение"])
    h += ("<p><small>Высоту крюка и рабочий вылет проверяют вместе по заводской диаграмме "
          "для выбранной конфигурации крана.</small></p>")

    h += "<h2>Как посчитать вылет</h2>"
    h += ("<p>Рабочий вылет измеряют по горизонтали от оси вращения крана до вертикали грузового каната. "
          "Для подбора сверяют вылеты в точках забора и установки груза и по всей траектории.</p>")
    h += "<h3>%s</h3><p>%s</p>" % (esc(d["example_title"]), esc(d["example"]))

    h += reach_plan_html(example_end={21: 16, 34: 18, 46: 20, 56: 22}.get(m_, 21))
    if m_ == 30:
        h += '<p>Для серии подъёмов смотрите <a href="/blog/kran-dlya-montazha-opor-osveshheniya/">пример сметы на шесть опор освещения</a>.</p>'
    if m_ == 40:
        h += '<p>При замене рекламного щита <a href="/blog/kran-dlya-ustanovki-bilborda/">сравните массу и вылет для демонтажа и монтажа</a>.</p>'
    h += "<h2>Типовые работы</h2><p>Автокран со стрелой %d м чаще всего берут под такие типовые работы:</p><ul>%s</ul>" % (
         m_, "".join("<li>%s</li>" % esc(s) for s in d["scenarios"]))

    h += "<h2>Стоимость</h2>"
    if m_ == 21:
        class_price = dict(AVTOKRAN)[tn]
        h += ('<p>Опубликованный ориентир за смену для класса %d т — %s. '
              'Ставку для исполнения со стрелой 21 м и подачу рассчитываем по адресу и задаче.</p>') % (tn, money(class_price).lower())
        h += price_terms(estimate=True)
    elif m_ == 28:
        h += (f'<p>В <a href="/pricing.md">прайсе КРАН365</a> для класса 25 т ориентир за смену '
              f'начинается {money(dict(AVTOKRAN)[tn])}. Ставку именно за стрелу 28 м рассчитываем '
              'по комплектации и адресу. Если нужен полный привод, сообщите об этом при заказе. '
              'Укажите график работы и возможность ночной стоянки между сменами.</p>'
              '<p>Почему важно уточнить длину стрелы? В <a href="/arkona-price-list-2026-03-19.md">'
              'архивном предложении «Арконы» от 19 марта 2026 года</a> смена машины 25 т со стрелой 22 м '
              'стоила 24 000 ₽, а со стрелой 28 м — 25 600 ₽. Разница составляла 1 600 ₽ до оплаты подачи. '
              'Для <a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta">выезда за МКАД</a> '
              'в этом же примере ставка за километр зависела ещё и от шасси.</p>'
              '<p><a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">Сравните две сметы</a> '
              'или <a href="#order">укажите размеры въезда и параметры груза для расчёта</a>.</p>')
        h += price_terms(estimate=True)
    elif m_ in BOOM_MODEL_CLASSES:
        h += boom_model_prices(m_)
    elif m_ == 34:
        h += ("<p>Для стрелы около 34 м сравните ориентиры за смену по трём классам. "
              "Ставку конкретной машины и подачу рассчитываем по адресу, дате и параметрам подъёма.</p>")
        h += tonnage_table(classes=(32, 40, 50)) + price_terms(estimate=True)
    elif m_ in {46, 56}:
        h += boom_class_prices(m_)
    elif pr and tn:
        h += ('<p>Опубликованный ориентир для класса %d т — %s за смену. '
              'Ставку конкретной модели и подачу подтверждаем по адресу, дате и параметрам подъёма.</p>') % (tn, money(pr).lower())
        h += price_terms(estimate=True)
    elif pr:
        h += ('<p>Ориентир за смену для этого варианта — %s. '
              'Доступную модель, конфигурацию и стоимость подачи уточняем для объекта.</p>') % money(pr).lower()
        h += price_terms(estimate=True)
    else:
        h += "<p>Стоимость смены и подачи рассчитываем по модели, адресу и задаче.</p>"
    if tn:
        h += '<p>См. <a href="/avtokrany/%d-tonn/">условия аренды автокранов %d т</a>.</p>' % (tn, tn)
    else:
        h += ('<p>Подробнее о маршруте подачи и противовесах — в разделе '
              '<a href="/krany-na-spetsshassi-all-terrain/">краны All Terrain</a>.</p>')
    h += ('<p><a href="/avtokrany/#arenda-avtokrana-po-dline-strely">'
          'Сравнить классы и цены для других длин стрелы от 21 до 70 м</a>.</p>')
    if m_ == 56:
        prices = dict(AVTOKRAN)
        h += ('<h2 id="kran-60-t">Когда стоит запросить смету на автокран 60 т с гуськом</h2>'
              '<p>Проверьте, что означает «56 м» в двух предложениях. Запись «40 + 16 м» может обозначать '
              '40 м основной стрелы и 16 м удлинителя. Если проект требует основную стрелу не короче 56 м, '
              'такой вариант не отвечает условию. У <a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/mobile-cranes/ltm-mobile-cranes/ltm-1060-3-1-5387256">'
              'Liebherr LTM 1060-3.1</a> класса 60 т основная стрела до 48 м, '
              'у <a href="https://www.sanyglobal.com/product/crane/truck_crane/80/497">SANY STC1000S</a> до 56 м.</p>'
              '<p>Если заказчику нужна высота крюка 56 м и проект допускает гусёк, попросите специалиста проверить '
              '<a href="/avtokrany/60-tonn/#liebherr-1060-3-1-vysota-kryuka-60-m">вариант 60 т на нужном вылете</a>. '
              'Сравнивайте сметы только после подтверждения обеих схем подъёма.</p>'
              f'<p>Ориентиры КРАН365 за смену для класса 60 т — {money(prices[60])}, для 90 т — {money(prices[90])}. '
              f'Разница между базовыми суммами — {money(prices[90] - prices[60], estimate=True)}. '
              'Если на эту же величину дороже окажутся подача, перевозка оснастки, сборка и остальные доплаты '
              'для 60 т, итоговые цены сравняются. Запросите обе сметы на одну дату, адрес и продолжительность работы.</p>')
    if d.get("sources"):
        h += crane_sources_html(d["sources"])

    h += "<h2>Частые вопросы</h2>%s" % faq_html(faqs)
    return h


def pros_cons(pros, cons):
    """Два списка рядом: сильные и слабые стороны. Честные минусы — часть ценности страницы."""
    li_p = "".join("<li>%s</li>" % esc(x) for x in pros)
    li_c = "".join("<li>%s</li>" % esc(x) for x in cons)
    return ('<div class="pc"><div class="pc__col pc__col--plus"><h3>Сильные стороны</h3><ul>%s</ul></div>'
            '<div class="pc__col pc__col--minus"><h3>Что учесть</h3><ul>%s</ul></div></div>') % (li_p, li_c)


IVANOVEC_LINKS = {
    16: '<p>Если в проекте указана марка, <a href="/avtokrany/marki/ivanovec/#primery-modeley-ivanovets">сравните «Ивановцы» 16, 25 и 40 т</a> по высоте въезда и опорному контуру.</p>',
    25: '<p>Для заказа «Ивановца» <a href="/avtokrany/marki/ivanovec/#ivanovec-25-t-1v-1r-3r">сравните КС-45717К-1В, 1Р и 3Р</a>. У этих модификаций различаются длина машины и высота в транспортном положении. Для 1В проверьте <a href="/avtokrany/strela-21-metrov/#parametry-strely-21-m">вылет с основной стрелой 21 м</a>.</p>',
    40: '<p><a href="/avtokrany/marki/ivanovec/#ivanovec-25-t-1v-1r-3r">Сравните «Ивановцы» на 25 и 40 т</a>, если в проекте указана стрела около 30 м. Длина стрелы сама по себе не определяет допустимую нагрузку.</p>',
    "boom21": '<p>Уточните последнюю букву индекса. У <a href="/avtokrany/marki/ivanovec/#ivanovec-25-t-1v-1r-3r">версий КС-45717К-1Р и 3Р</a> основная стрела до 30,7 м, а у КС-45717К-1В — до 21 м.</p>',
}


LIEBHERR_LINKS = {
    60: '<p>Если в проекте указан именно Liebherr, <a href="/avtokrany/marki/liebherr/#ltm-1060-3-1">запросите LTM 1060-3.1 на две смены</a>. Уточните, можно ли оставить машину на площадке до утра.</p>',
    150: '<p>Для проекта со стрелой 66 м <a href="/avtokrany/marki/liebherr/#liebherr-150-tonn">сравните LTM 1150-5.3 и LTM 1150-6.1 в одной заявке</a>. У них разное число осей.</p>',
    90: '<p>Если сравниваете LTM 1090-4.2 с LTM 1100, проверьте <a href="/avtokrany/marki/liebherr/#orientiry-po-sopostavimym-klassam">разницу ставок за одну и две смены</a> и стоимость доставки балласта.</p>',
    250: '<p>Если в задании указано «Liebherr со стрелой 70 м», уточните индекс. У LTM 1250-5.1 основная стрела до 60 м, а у <a href="/avtokrany/marki/liebherr/#ltm-1350-i-mk-80">LTM 1350-6.1 — до 70 м</a>.</p>',
    "boom70": '<p>У Liebherr длина стрелы 70 м встречается и в другом классе. Посмотрите, <a href="/avtokrany/marki/liebherr/#ltm-1350-i-mk-80">что указать в заявке по LTM 1350-6.1</a>, если эта модель предусмотрена проектом.</p>',
}


def class_models():
    return [(tn, tonnage_model_name(row[0]), row[2])
            for tn, card in TONNAGE.items() for row in card["models"]]


def brand_model_table(data, name, slug, model_classes):
    anchor = {"ivanovec": "ivanovets", "klincy": "klintsy"}.get(slug, slug)
    headers = ["Модель и источник", "Макс. груз", "Основная стрела",
               "Шасси" if slug == "liebherr" else "Шасси и размеры"]
    domestic = slug in {"galichanin", "klincy"}
    if domestic:
        headers = ["Модель", "Макс. груз", "Основная стрела", "Особенности"]
    parts = [f'<div class="ptable-wrap"><table class="ptable model-list" role="table" aria-labelledby="primery-modeley-{anchor}">',
             '<thead role="rowgroup"><tr role="row">']
    parts.extend(f'<th role="columnheader" scope="col">{label}</th>' for label in headers)
    parts.append('</tr></thead><tbody role="rowgroup">')
    rows = []
    for model, *spec in data["lineup"]:
        if domestic:
            rows.append((model, *spec))
            continue
        source = crane_brands.source_url(slug, model, data)
        label = model if slug == "terex" else f"{crane_brands.brand_name(slug, name)} {model}"
        rows.append((f'<a href="{esc(source)}">{esc(label)}</a>', *spec))
    for model, *spec in tonnage_model_rows(rows, model_classes):
        parts.append(f'<tr role="row"><td role="cell">{model}</td>')
        for label, value in zip(headers[1:], spec):
            parts.append(f'<td role="cell"><span aria-hidden="true" class="mobile-label">{label}</span>{esc(value)}</td>')
        parts.append('</tr>')
    parts.append('</tbody></table></div>')
    return "".join(parts)


def marka_prose(slug, name):
    """Уникальный текст страницы марки. Ось раскрытия — эксплуатация:
    модельный ряд в аренде, сильные и слабые стороны, сервис, кому подходит."""
    d = MARKI_DATA[slug]
    classes = d.get("price_classes")
    h = ""
    # intro[0] вынесен в hero-lead (intro-ответ) — в теле со второго абзаца.
    for p in d["intro"][1:]:
        h += "<p>%s</p>" % esc(p)
    if d.get("linked_intro"):
        h += "<p>%s</p>" % d["linked_intro"]

    h += "<h2>Примеры моделей %s</h2>" % esc(name)
    model_classes = model_plan.classes(slug, name, d, class_models())
    if slug == "kato":
        h += ('<p>Выберите модель для расчёта. В заявке можно указать срок и допустимость замены. '
              'Если уже получили два предложения, <a href="#smeta-kato">сравните итоговые суммы за весь заказ</a>.</p>')
    else:
        h += ('<p>Выберите одну или две смены, чтобы перенести модель и срок в заявку. '
              'Цены указаны для класса грузоподъёмности с оператором и топливом, без подачи и доплат. '
              'Наличие и ставку конкретной машины проверим на дату работ.</p>')
    h += brand_model_table(d, name, slug, model_classes)
    if slug == "kato":
        h += kato_rental.comparison()
    if slug == "liebherr":
        h += model_plan.liebherr(dict(AVTOKRAN), money)
        h += crane_comparisons.liebherr(dict(AVTOKRAN), money)
        h += model_plan.pair(dict(AVTOKRAN), money)
    if slug == "grove":
        h += model_plan.grove(dict(AVTOKRAN), money)
    additional = list(crane_brands.secondary_models(slug, name, d, class_models()))
    if additional:
        h += "<h3>Другие модели в каталоге по грузоподъёмности</h3><ul>"
        for model, tonnes, boom in additional:
            h += (f'<li><a href="/avtokrany/{tonnes}-tonn/#pasportnye-harakteristiki-modeley">'
                  f'{esc(model)} · {tonnes} т</a>, основная стрела {esc(boom)}. '
                  f'<span hidden><a href="#order" data-request-model="{esc(model)}" '
                  f'aria-label="Указать в заявке {esc(model)}">Указать в заявке</a></span></li>')
        h += "</ul>"
    h += d.get("load_example_html", "")
    if d.get("sources"):
        h += crane_sources_html(d["sources"])

    if classes:
        h += "<h2>Что влияет на аренду и подачу</h2>"
        h += d.get("delivery_html", "")
        h += "<ul>%s</ul>" % "".join("<li>%s</li>" % esc(p) for p in d["pros"] + d["cons"])
        h += "<p>%s</p>" % esc(d["service"])
        h += "<p>%s</p>" % esc(d["who"])
        if slug == "kato":
            h += kato_rental.road_alternative()
        elif len(classes) == 1:
            h += ("<h2>Ориентир за смену автокрана %d т</h2>"
                  "<p>В таблице приведён общий ориентир каталога за смену этого класса.</p>" % classes[0])
            h += ("<p>Ставку выбранной модели, подачу и комплектацию КРАН365 подтверждает по заявке.</p>")
        else:
            h += ('<h2 id="orientiry-po-gruzopodyomnosti">Ориентиры по классам 100 и 250 т</h2>'
                  if slug == "terex" else "<h2>Ориентиры по сопоставимым классам</h2>")
            h += ("<p>В таблице приведены общие ориентиры каталога за смену для сопоставимых классов. "
                  "Ставку для конкретной модели %s, подачу и комплектацию КРАН365 подтверждает по заявке.</p>" % esc(name))
    else:
        h += "<h2>Плюсы и минусы в работе</h2>"
        h += "<p>У техники %s есть сильные и слабые стороны, которые видно на объекте:</p>" % esc(name)
        h += pros_cons(d["pros"], d["cons"])
        h += "<h2>Обслуживание и запчасти</h2><p>Сервис и запчасти для %s. %s</p>" % (esc(name), esc(d["service"]))
        h += "<h2>Кому подходит</h2><p>Кран %s чаще всего берут под такие задачи. %s</p>" % (esc(name), esc(d["who"]))
        h += "<h2>Ориентиры по грузоподъёмности</h2>"
        h += "<p>Таблица показывает опубликованные ориентиры по классам автокранов. Итоговая смета зависит от модели, комплектации и адреса объекта.</p>"
    if slug == "liebherr":
        rates = dict(AVTOKRAN)
        difference = f"{2 * (rates[100] - rates[90]):,}".replace(",", " ")
        h += ('<p>Если по проекту подходят обе машины, сравните стоимость двух смен с оператором и топливом. '
              f'Для 90 т это {money(rates[90] * 2)}, для 100 т — {money(rates[100] * 2)}. '
              f'Разница за две смены составит {difference} ₽ до учёта подачи и перевозки противовеса.</p>')
    if slug != "kato":
        h += tonnage_table(classes=classes) + price_terms(estimate=True)
    if slug == "ivanovec":
        h += ('<p>Например, для разгрузки на складе в Химках запланированы две смены крана 25 т. '
              'Работа по ориентиру класса обойдётся от 47 760 ₽. Если кран уезжает после первой смены, '
              'запросите расчёт повторной подачи до тех же ворот.</p>'
              '<p><a href="/geo/himki/#tehnika-i-tseny">Рассчитать смены в Химках</a> · '
              f'<a href="{video_sitemap.WATCH}">Посмотреть пример расчёта за 36 секунд</a></p>')

    h += "<h2>Как заказать эту марку</h2>"
    h += ('<p>Укажите нужную марку и модель в <a href="#order">заявке на расчёт</a>. Добавьте дату, адрес, '
          'массу груза и рабочий вылет. По этим данным КРАН365 проверит доступность и подготовит расчёт.</p>')

    h += "<h2>Частые вопросы</h2>%s" % faq_html(d["faqs"])
    return h


def sign_link():
    return (f'<p><a href="/uslugi/{sign_platform.SLUG}/">Автовышка для монтажа вывесок</a>. '
            'Укажите высоту крепления и часы доступа по каждому адресу в одной заявке.</p>')


def vyshka_prose(h_, pr, faqs):
    """Уникальный текст страницы автовышки. Ось — работа человека на высоте."""
    d = VYSHKI_DATA[h_]
    out = ""
    # intro[0] вынесен в hero-lead (intro-ответ) — в теле со второго абзаца.
    for p in d["intro"][1:]:
        out += "<p>%s</p>" % esc(p)

    height = f"{h_} {parameter_unit(h_, 'метров')}"
    out += f'<h2 id="harakteristiki-vyshki-{h_}-metrov">Характеристики вышки {height}</h2>'
    out += spec_table(d["specs"], ["Параметр", "Значение"])
    out += "<p>%s</p>" % esc(d["range_note"])
    out += crane_sources_html(d["sources"])
    if h_ == 45:
        out += lift_45.comparison()

    out += "<h2>Для каких работ подходит</h2><ul>%s</ul>" % ( "".join("<li>%s</li>" % esc(x) for x in d["works"]))

    out += "<h2>Что важно знать</h2><p>%s</p>" % d["note"]
    winter = {
        18: "Для доступа к водостоку над входом укажите высоту и выступ козырька.",
        21: "Для удаления сосулек со стороны двора укажите, где свободен проезд и когда откроют ворота.",
        28: "Для нескольких домов укажите время въезда к каждому и сравните стоимость одной и двух смен.",
        32: "Для работы вдоль карниза укажите длину участка и расстояние от стоянки до фасада.",
    }
    if h_ in winter:
        out += f'<p>{winter[h_]} <a href="{winter_platform.URL}" data-winter-link>Заявка на вышку для очистки крыши от снега</a>.</p>'
    if h_ in (18, 40, 45):
        out += (f'<p>Для нескольких опор или фасадов <a href="/uslugi/{lighting.SLUG}/">'
                'укажите светильники по зонам</a>. Высоту крепления и часы доступа можно задать отдельно для каждой группы.</p>')
    if h_ == 21:
        out += ('<h3>Замена вывески над входом</h3><p>Если крепёж находится на отметке 20 м, '
                'в заявке укажите 20 м в поле «Высота точки работы». Высоту пола люльки заполняйте, '
                'только если она задана отдельно. Укажите глубину козырька и отступ стоянки от фасада. '
                'По одной отметке крепежа нельзя подтвердить, что MX 210 подойдёт.</p>'
                '<p><a href="/blog/avtovyshka-arenda-vysota-teleskop-ili-kolenchataya/#kolenchataya-kogda-nuzhno-oboyti-prepyatstvie">'
                'Как учитывают препятствия при выборе стрелы</a> · '
                '<a href="/avtovyshki/#kolenchataya">Заказать коленчатую автовышку для работы над козырьком</a></p>')
    elif h_ == 32:
        out += ('<h3>Как посчитать нагрузку для ремонта фасада</h3>'
                '<p>Допустим, два работника в экипировке весят 85 и 90 кг. С инструментом массой 15 кг '
                'получается 190 кг. Если на второй участок нужны ещё 20 кг материалов, для него укажите '
                '210 кг. Обе нагрузки выше 120 кг, поэтому ориентироваться на табличный вылет 24,7 м нельзя. '
                'Пришлите высоту и расстояние до каждого участка для проверки.</p>'
                '<p><a href="/blog/avtovyshka-arenda-vysota-teleskop-ili-kolenchataya/#vylet-v-storonu-vtoroy-reshayuschiy-parametr">'
                'Как измерить расстояние до фасада</a></p>')
    elif h_ == 40:
        out += ('<h3>Как проверить подъезд во двор</h3>'
                '<p>Для Horyong SKY400VK-A40V0 ширина машины в пути составляет 2,48 м, а ширина выдвижения '
                'опор на месте достигает 7,89 м. Измерьте отдельно проём ворот и свободное место у фасада. '
                'На схеме отметьте, куда будет обращена кабина. Полная масса машины не показывает нагрузку '
                'на одну опору.</p>'
                '<p><a href="/blog/avtovyshka-arenda-vysota-teleskop-ili-kolenchataya/#opory-ploschadka-i-chto-sprosit-do-zakaza">'
                'Какие сведения о площадке передать диспетчеру</a></p>')

    if h_ == 50:
        out += lift_footprint.high()
        out += platform_prices.high_reach()
    out += "<h2>Стоимость аренды автовышки %d м</h2>" % h_
    if pr is None:
        out += ('<p>Для 50 м ставку за смену с оператором и подачу считаем по модели, адресу и дате. '
                '<a href="#order">Запросить цену на нужные даты</a>.</p>')
    else:
        out += (f'<p>Аренда автовышки 28 м в Москве и Московской области стоит '
                f'<strong>{money(pr, estimate=True)} за 8 часов</strong>. Оператор и топливо включены. '
                'Подачу рассчитываем отдельно по адресу. ' if h_ == 28 else
                f'<p>Ориентир за смену автовышки {h_} м — {money(pr)}. ')
        out += (
                f'При той же ставке две смены обойдутся в {money(2 * pr, estimate=True)}, '
                f'пять смен — в {money(5 * pr, estimate=True)} без подачи и доплат. '
                'Если машина выезжает каждый день, уточните стоимость повторной подачи.</p>'
                '<p>Для расчёта <a href="#order">укажите число смен и параметры рабочей точки</a>. '
                'Для короткой работы отметьте «Нужно на несколько часов» и укажите время доступа. '
                'Минимальную оплату и стоимость дополнительных часов согласуем отдельно.</p>')
    if h_ == 28:
        out += window_height.day(pr)
        out += rental_terms.lift_28_payment(pr) + order_blanks.pointer("avtovyshku")
        out += ('<p>Если фасад выходит на улицу, укажите адрес стоянки и время доступа с этой стороны здания. '
                '<a href="/geo/moskva/#podacha-v-centr">Пример для двух дней в центре Москвы</a>. '
                '<a href="#f-route-quote">Сравнить ночную стоянку и повторную подачу</a>.</p>')
    if h_ == 18:
        out += lift_footprint.compare(dict(VYSHKI))
    if h_ in (28, 45):
        out += '<p>Нужна <a href="/avtovyshki/na-chas/">автовышка на час</a>? Укажите время въезда и выезда, чтобы узнать минимальную оплату и стоимость подачи.</p>'

    out += price_terms(estimate=True, confirmed=h_ == 28)
    if h_ == 28:
        out += f'<p>{shifts.sheet_link()}. Подача и доплаты в таблицу не входят.</p>'

    if h_ in (40, 45):
        out += ('<p>Для заказа от компании <a href="/avtovyshki/#avtovyshka-dlya-organizacii">сравните две сметы с подачей</a> '
                'и укажите <a href="#f-quote-documents">требования к счёту, НДС и ЭДО</a>. Условия согласуем по заявке.</p>')
    out += param_table(VYSHKI, "/avtovyshki/", ("метров", "metrov"), active=h_, show_hour=False,
                       estimate=True)

    if h_ == 45:
        out += platform_prices.compare(dict(VYSHKI))
    if h_ in (40, 45):
        out += platform_prices.compare_40_45(dict(VYSHKI), h_)
    if h_ in (45, 50):
        out += platform_prices.two_offers(h_, dict(VYSHKI))
    out += "<h2>Частые вопросы</h2>%s" % faq_html(faqs)
    return out


def manip_prose(t_, pr):
    """Условия аренды и вводные для подбора борта и стрелы по задаче."""
    d = MANIP_DATA[t_]
    out = "<h2>Стоимость смены и перевозки</h2>"
    if pr:
        out += "<p>Расчётный ориентир за смену манипулятора со стрелой класса %d т — %s.</p>" % (t_, money(pr, estimate=True))
        out += price_terms(estimate=True)
        if t_ == 7:
            out += ("<p>В архивном прайсе Аркона от %s ставка для этого класса была %s ₽ за смену. "
                    "На ней основан опубликованный ориентир сайта.</p>"
                    % (MANIP_REFERENCE_DATE, format(MANIP_REFERENCE_PRICE, ",").replace(",", " ")))
    else:
        out += "<p>Для этого класса стоимость рассчитываем по месту погрузки и выгрузки, размерам груза и условиям работы.</p>"
    out += '<p><a href="/manipulyatory/">Сравнить ориентиры по грузоподъёмности стрелы</a></p>'

    for p in d["intro"][1:]:
        out += "<p>%s</p>" % esc(p)

    out += "<h2>Что проверить по борту и стреле</h2>"
    out += spec_table(d["specs"], ["Параметр", "Что уточнить"])
    out += ("<p>Цифра в названии класса относится к стреле. Сколько грузовик перевозит на борту, "
            "зависит от платформы и комплектации машины. Допустимую нагрузку при подъёме "
            "определяют по рабочему вылету и характеристике установки.</p>")
    if d.get("selection_example"):
        out += "<h2>Как проверить подъём на двух адресах</h2>" + d["selection_example"]
    elif d.get("load_examples"):
        out += "<h2>Сколько поднимает манипулятор 3 т на вылете</h2>"
        out += spec_table(d["load_examples"],
                          ["Заводской пример", "Нагрузка на коротком вылете", "Нагрузка на большем вылете", "Условия источника"])
        out += ("<p>Для груза на объекте проверяем диаграмму установленной КМУ, шасси и положение опор. "
                "Грузовая таблица UNIC включает массу крюка, стропов и другой оснастки в предельную нагрузку.</p>")
    elif t_ in MANIP_CHARTS:
        model, figures, url, maker = MANIP_CHARTS[t_]
        out += ('<h2>Как меняется нагрузка с вылетом</h2>'
                '<p>Для модели <a href="%s">%s</a> %s указывает %s. '
                'Эти данные относятся к конкретной установке. Для заказа подбираем нужную конфигурацию и проверяем её паспорт.</p>'
                % (esc(url), esc(model), esc(maker), esc(figures)))

    out += "<h2>Типовые задачи</h2><ul>%s</ul>" % "".join("<li>%s</li>" % esc(x) for x in d["cargo"])
    out += "<h2>Когда выбрать манипулятор</h2><p>%s</p>" % d["economy"]
    request = d.get("request", "Пришлите массу и габариты груза, адреса погрузки и выгрузки, дату и расстояние от машины до точки установки. "
                               "Если подъезд узкий или есть арки, провода и другие препятствия, приложите фотографии площадки через Telegram.")
    out += ("<h2>Что указать в заявке</h2><p>%s</p>"
            '<p><a href="#order">Запросить стоимость и подачу</a> · '
            '<a href="%s" target="_blank" rel="noopener">Отправить фото в Telegram</a></p>' % (esc(request), TG))
    out += "<h2>Частые вопросы</h2>%s" % faq_html(d["faqs"])
    return out


def zemlya_prose(group, slug, name, price, table):
    """Уникальный текст страниц экскаваторов и самосвалов."""
    d = (EKSK_DATA if group == "ekskavatory" else SAMOSVAL_DATA)[slug]
    out = ""
    # intro[0] вынесен в hero-lead (intro-ответ) — в теле со второго абзаца.
    for p in d["intro"][1:]:
        out += "<p>%s</p>" % esc(p)

    if group == "ekskavatory":
        out += "<h2>Характеристики и рабочие параметры</h2>"
        out += spec_table(d["specs"], ["Параметр", "Значение"])
        if d.get("sources"):
            out += crane_sources_html(d["sources"])
        out += "<h2>Для каких работ</h2><ul>%s</ul>" % "".join("<li>%s</li>" % esc(x) for x in d["works"])
        out += "<h2>Что учесть по грунту</h2><p>%s</p>" % esc(d["ground"])
    else:
        out += "<h2>Что вмещает и что вывозит</h2>"
        out += spec_table(d["specs"], ["Параметр", "Значение"])
        out += "<p><small>Объём грунта «в плотном теле» — это сколько кубов вынутого котлована "\
               "помещается в кузов. Он меньше объёма кузова, потому что при выемке грунт разрыхляется "\
               "и занимает на 20–30 % больше места.</small></p>"
        out += "<h2>Что возим</h2><p>Самосвал %s возит с объекта такие типы грузов и материалов:</p><ul>%s</ul>" % (
               esc(name), "".join("<li>%s</li>" % esc(x) for x in d["cargo"]))
        out += "<h2>Как считать вывоз</h2><p>Объём под %s считают по грунту, а не по кузову. %s</p>" % (esc(name), esc(d["logistics"]))

    out += "<h2>Стоимость аренды</h2>"
    if group == "ekskavatory":
        out += ("<p>Опубликованный ориентир — %s за смену с оператором и топливом. "
                "Подачу, длительность смены и навесное оборудование согласуем по адресу и дате.</p>" % money(price))
        out += table + price_terms(estimate=True)
    else:
        out += ("<p>Ориентир за смену с водителем и топливом — %s. Для расчёта за рейс нужны "
                "адреса погрузки и разгрузки, время ожидания и число рейсов за смену. "
                "Подачу, продолжительность смены и переработку согласуем отдельно.</p>" % money(price))
        out += table + price_terms(estimate=True)

    out += "<h2>Частые вопросы</h2>%s" % faq_html(d["faqs"])
    return out


LOCAL_AUTOCRANE_PAGES = {
    "volokolamsk", "mozhaysk", "serpuhov", "kashira", "elektrostal", "pavlovskiy-posad", "kolomna", "zhukovskiy", "solnechnogorsk", "chekhov", "stupino",
    "sergiev-posad", "noginsk",
    "istra", "vidnoe", "dmitrov", "kotelniki",
    "odincovo", "lyubercy", "reutov", "shchelkovo", "pushkino", "korolev", "ramenskoe", "podolsk",
    "mytishchi", "himki", "balashiha", "krasnogorsk", "domodedovo",
}
LOCAL_CRANE_PRICE_PAGES = {"shchelkovo", "pushkino", "domodedovo", "podolsk"}
MO_DELIVERY_PATH = "/geo/moskovskaya-oblast/"
MO_DELIVERY_FAQS = [
    ("Сколько стоят автокран и автовышка на одном объекте в Подмосковье?",
     f"По ставкам КРАН365 одна смена крана 25 т и две смены вышки 28 м стоят {money(dict(AVTOKRAN)[25]+2*dict(VYSHKI)[28])} без подачи и доплат. "
     "Если кран разгружает материалы утром, а вышка нужна только со следующего дня, укажите две даты в одной заявке. "
     "Выезд и возврат считаем отдельно для каждой машины."),
    ("Сколько стоит подача автокрана за МКАД?",
     "КРАН365 рассчитывает стоимость по адресу рабочего въезда, дате, маршруту и комплектации машины. "
     "Смену и подачу указываем отдельно. Если расчёт идёт за километр, применяем ставку к согласованному пробегу. "
     "Уточняем, входят ли обратный выезд, платные участки и отдельный рейс с противовесом."),
    ("Платные участки ЦКАД входят в стоимость подачи?",
     "Платный участок учитываем, если он есть на согласованном маршруте. Тариф зависит от фактических участков проезда и категории транспортного средства. "
     "Если противовес или оснастка едут отдельной машиной тем же маршрутом, её проезд проверяем отдельно."),
    ("Можно ли подать автокран на участок в СНТ?",
     "Рассматриваем заявки из СНТ. Пришлите отметку ворот, фотографии узких поворотов, размеры въезда и данные о покрытии. "
     "Проверим проезд и место для опор по габаритам машины, схеме подъёма и условиям площадки."),
    ("Как считается аренда, если объектов несколько?",
     "Укажите адреса, рабочие въезды и последовательность работ. По ним согласуем смены, перебазировку между площадками "
     "и вывоз после последней смены."),
    ("Можно ли заказать автокран в городе, которого нет в списке?",
     "Да, можно отправить заявку с адресом любого объекта в Московской области. Доступность машины, срок и цену подачи "
     "подтвердим после проверки маршрута и параметров подъёма."),
]


def mo_delivery_prose():
    scenarios = spec_table([
        ("Участок или СНТ", "Ширина ворот и дороги, самый тесный поворот, уклон и покрытие перед въездом. "
         "На плане отметьте место под опоры, провода и точку установки груза."),
        ("Склад или производство", "Номер КПП и корпуса, время допуска, место ожидания и разгрузки. "
         "Если груз приходит на фуре, укажите её время прибытия и где она встанет."),
        ("Объекты по нескольким адресам", "Въезд на каждый объект, очередность работ и рабочие окна. "
         "Подтвердите, остаётся ли кран на площадке между сменами и где заканчивается маршрут."),
    ], ["Объект", "Что указать диспетчеру"])
    directions = [
        ("Запад", ("odincovo", "krasnogorsk", "istra", "volokolamsk", "mozhaysk")),
        ("Север и северо-восток", ("klin", "solnechnogorsk", "dmitrov", "taldom", "lobnya", "dolgoprudny", "himki", "mytishchi", "korolev", "pushkino", "sergiev-posad", "shchelkovo")),
        ("Восток", ("balashiha", "reutov", "noginsk", "elektrostal", "pavlovskiy-posad")),
        ("Юго-восток", ("kotelniki", "lyubercy", "ramenskoe", "zhukovskiy", "bronnitsy", "voskresensk", "egoryevsk", "kolomna")),
        ("Юго-запад", ("naro-fominsk",)),
        ("Юг", ("vidnoe", "podolsk", "domodedovo", "chekhov", "stupino", "serpuhov", "kashira")),
    ]
    city_names = {slug: name for slug, _, name, *_ in GEO} | {"klin": klin.TOWN, "lobnya": lobnya.TOWN, "voskresensk": voskresensk.TOWN, "naro-fominsk": naro.TOWN, "bronnitsy": bronnitsy.TOWN, "taldom": "Талдом", "egoryevsk": "Егорьевск"}
    city_rows = ''.join(
        f'<li><strong>{direction}</strong> — ' + ', '.join(
            '<a href="/geo/dolgoprudny/">Долгопрудный</a>' if slug == "dolgoprudny"
            else f'<a href="/geo/{slug}/">{esc(city_names[slug])}</a>' for slug in slugs
        ) + '</li>' for direction, slugs in directions
    )
    return (
        mo_locations.picker(dict(AVTOKRAN), dict(VYSHKI), {g[2]: g[0] for g in GEO} | {"Руза": "ruza", dolgoprudny.TOWN: "dolgoprudny", klin.TOWN: "klin", lobnya.TOWN: "lobnya", voskresensk.TOWN: "voskresensk", naro.TOWN: "naro-fominsk", bronnitsy.TOWN: "bronnitsy", "Талдом": "taldom", "Егорьевск": "egoryevsk"}).replace(
            '<h3 id="ceny-vyshek-mo">', brand_routes.menu() + '<h3 id="ceny-vyshek-mo">') +
        mo_lift_delivery.LINK.replace('<a href=', '<a id="mo-route-lift" href=') +
        '<h2>Из чего складывается смета</h2>'
        '<p><strong>Стоимость подачи автокрана за МКАД</strong> КРАН365 рассчитывает по адресу рабочего въезда, '
        'дате, маршруту и комплектации машины. Смену и подачу показываем отдельно. Если расчёт идёт за километр, '
        'ставку умножают на согласованный пробег. В смете уточняем обратный выезд, платные участки и отдельную '
        'перевозку противовеса. Для нескольких объектов учитываем перебазировку между адресами.</p>'
        f'<p>Для <a href="/avtokrany/50-tonn/#podacha-i-smeny">автокрана 50 т с подачей в область</a> '
        f'ориентир за смену с крановщиком и топливом — {money(dict(AVTOKRAN)[50])} без подачи. '
        'Если противовес или гусёк везут отдельно, уточните число рейсов до объекта и обратно. '
        'В расчёте укажите согласованную сумму за все выезды.</p>'
        '<h2 id="raschet-za-mkad">Сколько стоит автокран 25 т с подачей за МКАД</h2>'
        f'<div class="price-terms"><p>В Московской области <a href="/avtokrany/25-tonn/">дорожный автокран 25 т</a> стоит '
        f'<strong>{money(shifts.PRICES[shifts.CRANE], estimate=True)} за 8 часов</strong> с крановщиком и топливом по '
        f'<a href="/pricing.md">прайсу КРАН365 от {shifts.STAMP}</a>. '
        'Подача, возврат и переработка оплачиваются отдельно. Для вездехода 6×6 запросите другую смету.</p></div>'
        '<p>Например, за два дня кран может приехать один раз и остаться на объекте либо приехать дважды. '
        'При 18 оплачиваемых километрах туда и 22 обратно это 40 или 80 км за заказ. '
        f'К сумме {money(shifts.PRICES[shifts.CRANE] * 2, estimate=True)} за две смены по 8 часов прибавьте стоимость согласованного пробега.</p>'
        '<p>Выберите 25 т или другой класс. Если стоимость подачи известна, укажите сумму за весь заказ или вашу ставку за километр. '
        'Если её ещё нет, оставьте «Уточнить подачу» и укажите рабочие ворота в <a href="#order">заявке</a>.</p>'
        + autocrane_shift_calculator(regional=True) +
        '<h3>Входит ли пробег за МКАД в час подачи?</h3>'
        '<p>Это два разных условия. Если в смете «7+1» означает семь часов на площадке и один на подачу, '
        'для восьми часов работы на объекте нужно уточнить ставку за дополнительный рабочий час. '
        'Пробег за МКАД может оплачиваться отдельно. Сверьте точку отсчёта, обратный путь и число выездов. '
        '<a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">Сравните два предложения на одинаковое время работы</a>.</p>'
        '<h3>Архивный пример расчёта за МКАД</h3>'
        '<p>Сравним дорожный автокран 25 т и вездеход за одну смену и 10 оплачиваемых километров за МКАД в одну сторону. '
        'По <a href="/arkona-price-list-2026-03-19.md">архивному КП «Арконы» от 19 марта 2026 года</a> '
        'пробег стоил 80 ₽/км для дорожного крана и 120 ₽/км для вездехода.</p>'
        '<ul><li><a href="/blog/skolko-stoit-arenda-krana/#kak-komplektatsiya-vliyaet-na-stavku-avtokrana-25-t">Стрела 28 м</a>. '
        'Смена обеих машин стоила по 25 600 ₽. С пробегом получалось 26 400 ₽ и 26 800 ₽. Разница в 400 ₽ возникла только за счёт пробега.</li>'
        '<li><a href="/avtokrany/#primer-smeny-i-podachi-za-mkad">Стрела 31 м</a>. '
        'Смена вездехода стоила на 1 000 ₽ больше. С пробегом получалось 29 000 ₽ и 30 400 ₽. Разница составила 1 400 ₽.</li></ul>'
        '<p>Для текущей сметы пришлите адрес или точку рабочих ворот, дату и число смен. '
        'Укажите, остаётся ли кран на объекте после работы.</p>'
        '<p><a href="/avtokrany/#raschyot-odnoy-ili-neskolkih-smen">Рассчитать ориентир за смены</a> · <a href="/avtokrany/#avtokrany-po-markam">Найти модель</a> · '
        '<a href="#order">Запросить смету с подачей</a></p>'
        '<h2>Как проверяем маршрут и платные участки</h2>'
        '<p>Маршрут заканчивается у ворот, через которые машина фактически попадёт к месту работ. '
        'Проверяем съезд с трассы и местный проезд: ограничение высоты, ширину, положение шлагбаума и возможность разворота. '
        'Габариты для проезда сверяем с транспортной конфигурацией крана. '
        'Сравните <a href="/avtokrany/25-tonn/#massa-i-vysota-avtokrana-25-t">массу и высоту автокранов 25 т</a> и '
        '<a href="/avtokrany/50-tonn/#transportnye-gabarity-galichanin-50-t">габариты двух моделей на 50 т</a>.</p>'
        '<p>Плата за ЦКАД (А‑113) относится к фактически пройденным платным участкам. Если согласованный маршрут проходит по ним, '
        'сверяем развязки въезда и съезда и категорию каждой машины по '
        '<a href="https://avtodor-tr.ru/business/road/tariffs/">тарифам «Автодора»</a> на дату поездки. '
        'Для маршрутов по МКАД или через Москву отдельно проверяем применимость '
        '<a href="https://transport.mos.ru/gruzoviki/ovnesenii">городских условий въезда</a>. '
        'Если габариты или масса транспортной конфигурации требуют спецразрешения, учитываем его при согласовании маршрута.</p>'
        '<p>При выезде на запад через Северный обход Одинцова сверяем <a href="https://m-road.ru/tariffs/">тариф оператора</a> '
        'для конкретного пункта оплаты, направления, времени, категории машины и способа оплаты. '
        'Если туда и обратно кран едет по разным дорогам, в смете учитываем платные участки каждого согласованного рейса.</p>'
        '<p>На ЦКАД у <a href="/geo/domodedovo/">Домодедова</a> съезды на А‑107 и М‑4 «Дон» обозначены отдельными '
        '<a href="https://avtodor-tr.ru/upload/iblock/165/wiri43iwx18q7t9xc6izr4qeds5odt3z.pdf#page=4">развязками в схеме оператора</a>. '
        'Для расчёта нужен конкретный въезд в терминал или на стройплощадку. В Верее областной портал сообщил о продлении '
        '<a href="https://mosreg.ru/sobytiya/novosti/myn-obrazovaniya/naro-fominskiy-rayon/ogranichenie-dvizheniya-gruzovikov-po-centru-verei-naro-fominska-prodlili-eshe-na-2-goda">ограничения для грузовых машин свыше 8 т на отдельных центральных улицах</a> '
        'до 1 ноября 2027 года. Для заказа сверяем конкретную улицу и действующие знаки.</p>'
        '<h3>Какую Верею указать для подачи</h3>'
        '<p>В справочнике есть три адреса с таким названием. Выберите '
        '<a href="https://welcome.mosreg.ru/route/putesestvie-po-naro-fominskomu-okrugu-kraevedceskie-muzei-starinnyj-sobor-i-zamok-konusna">город в Наро-Фоминском округе</a>, '
        '<a href="https://mosreg.ru/download/document/1365888#page=133">деревню в Раменском округе</a> или '
        '<a href="https://mosreg.ru/download/document/1365888#page=119">посёлок в Орехово-Зуевском округе</a>. '
        'Округ попадёт в заявку вместе с названием. Для расчёта по километрам приложите точку въезда.</p>'
        + mo_locations.projects(dict(AVTOKRAN), dict(VYSHKI)) +
        '<h2 id="podacha-avtokrana-v-obukhovo">Подача автокрана в Обухово</h2>'
        '<p>С 00:00 <time datetime="2027-01-01">1 января 2027 года</time> до 00:00 '
        '<time datetime="2029-01-01">1 января 2029 года</time> на участке дороги «Обухово — Балобаново» (46К‑7420) '
        'от 1 км 220 м до 1 км 470 м ограничат движение машин с разрешённой максимальной массой свыше 8 т. '
        'Ограничение действует с грузом и без. <a href="https://mosreg.ru/download/document/1379046#page=2">'
        'Распоряжение Московской области № 970‑РП</a>.</p>'
        '<p>Для местных складских комплексов <a href="https://mtdi.mosreg.ru/sobytiya/novosti-ministerstva/'
        'v-posyolke-obukhovo-budet-ogranicheno-dvizhenie-gruzovogo-transporta-massoi-svyshe-8-tonn">'
        'Минтранс Подмосковья указывает</a> въезд со стороны Горьковского шоссе и выезд через улицы Ходорова '
        'и Молодёжную. Пришлите точки въезда и выезда, а также дату работ. КРАН365 сверит маршрут '
        'с действующими знаками и документами на выбранную машину. <a data-order-area="Обухово" href="#order">Запросить смету подачи в Обухово</a>.</p>'
        '<h2 id="podacha-avtokrana-v-vidnom">Аренда автокрана в Видном и Ленинском округе</h2>'
        '<p>КРАН365 подбирает автокраны с оператором для объектов в Видном и Ленинском округе. Для расчёта смены и подачи '
        'пришлите дату, точку рабочего въезда, массу и габариты груза, высоту подъёма и рабочий вылет. Если вылет неизвестен, '
        'отметьте на схеме стоянку крана и точки забора и установки груза.</p>'
        '<p>На Южно-Лыткаринской автодороге (ЮЛА) открыты участки от ЖК «Видный город» до Каширского шоссе и от Каширского '
        'шоссе до А‑105. Это <a '
        'href="https://mosreg.ru/sobytiya/novosti/news-submoscow/yula-polnostyu-otkryta-v-podmoskove-novaya-doroga-svyazala-sem-federalnykh-trass/amp">подтверждает '
        'сообщение правительства Московской области</a>. Маршрут проверяем до конкретных ворот, с учётом шлагбаума, габаритов '
        'машины и места для разворота.</p>'
        '<p>На <time datetime="2026-12-12">12 декабря 2026 года</time> <a href="https://www.rusdor-telematika.ru/">оператор '
        'ЮЛА</a> сообщает, что плата за проезд по этой дороге пока не взимается. На дату подачи сверяем статус оплаты на каждом '
        'участке согласованного маршрута, включая обратный выезд, если он входит в смету.</p>'
        '<p><a data-order-area="Видное" href="#order">Запросить смету подачи в Видное</a></p>'
        + mo_access_examples.site_example("vidnoe") +
        '<p>Для склада <a href="/geo/vidnoe/#konteyner-40">сравните краны 40 и 50 т в Видном</a>. '
        'Для фасада <a href="/geo/vidnoe/#lyulka-26">укажите ширину раскладной люльки</a>.</p>'
        '<h2 id="podacha-avtokrana-v-dolgoprudnom">Аренда автокрана в Долгопрудном</h2>'
        '<p>Для разгрузки фуры в Долгопрудном сообщите, привозите вы груз на склад или забираете его. Например, для '
        '<a href="https://3plmo.ru/">склада 3PLmo на Новом шоссе, 34А</a> в <a '
        'href="https://citi-el.ru/upload/docs/shema_skladNew.pdf">схеме проезда (PDF)</a> указаны разные часы приёмки '
        'и отгрузки. Перед заказом крана подтвердите у склада время своей операции и уточните, где могут одновременно '
        'встать фура и кран.</p>'
        f'<p>Если рассматриваете <a href="/avtokrany/25-tonn/#rent?place={quote("Долгопрудный")}">автокран 25 т</a>, приложите габариты и массу самого '
        'тяжёлого места с оснасткой. На схеме отметьте кузов, точку разгрузки и стоянку крана. КРАН365 проверит вылет '
        'на обеих точках и отдельно посчитает подачу до нужных ворот.</p>'
        '<p><a data-order-area="Долгопрудный" href="#order">Рассчитать подачу в Долгопрудный</a> или <a href="/geo/dolgoprudny/#ceny">сравнить стоимость смен крана и вышки</a>.</p>'
        + mo_locations.orehovo() + mo_locations.klin(dict(AVTOKRAN), dict(VYSHKI)) +
        '<h2>Что проверить на объекте</h2>' + scenarios +
        '<p>Для подбора укажите массу груза с оснасткой, высоту установки и рабочий вылет. '
        'Если вылет ещё неизвестен, на плане отметьте стоянку крана и места забора и установки. '
        'Въезд и пригодность основания под опоры проверяются отдельно.</p>'
        '<p><a href="#order">Запросить расчёт по адресу</a></p>'
        '<h2 id="svyaz-i-dokumenty">Адрес выезда и оформление документов</h2>'
        '<p>Для выезда по области укажите в <a href="#order">заявке</a> населённый пункт и рабочий въезд на объект. '
        'Проспект Андропова, 10 в Москве — <a href="/kontakty/#adres">адрес офиса КРАН365</a>. '
        'Время визита согласуйте по телефону.</p>'
        '<p>Заявки принимаем круглосуточно. <a href="/kontakty/#zayavki-i-dokumenty">Документы оформляем по будням</a>. '
        f'Заказы КРАН365 оформляет {CRANE_RENTAL_OPERATOR}. Перед оплатой сверьте реквизиты исполнителя с данными в счёте.</p>'
        '<p>Для заявки от компании проверьте <a href="/avtokrany/#arenda-avtokrana-dlya-organizacii">условия аренды по договору</a>. '
        'Для сравнения ставок <a href="/kran365-avtokrany.csv" download>скачайте прайс на автокраны (CSV)</a>. '
        'В таблице указаны ориентиры за смену без подачи за МКАД.</p>'
        '<p><a href="https://yandex.ru/maps/org/kran365/70687106645/reviews/">Отзывы о КРАН365 на Яндекс Картах</a></p>'
        '<h2>Города и направления подачи</h2><ul>' + city_rows + '</ul>'
        '<p>На северо-востоке уточняйте <a href="/geo/shchelkovo/#chto-proverit-pri-podezde-k-obektu">'
        'проезд через мост и рабочие КПП в Щёлкове</a>, а на Ярославском направлении '
        '<a href="/geo/pushkino/#chto-proverit-pri-podezde-k-obektu">подъезд к складам в Пушкино</a>.</p>'
        '<p>Для подачи на западном направлении <a href="/geo/krasnogorsk/#chto-proverit-pri-podezde-k-obektu">'
        'сверьте адреса площадок в Красногорске и Нахабине</a>. На востоке смотрите '
        '<a href="/geo/balashiha/#avtokran-vezdehod-v-dyatlovku">подбор машины для площадки в Дятловке</a>. '
        'Для складов и объектов рядом с аэропортом проверьте '
        '<a href="/geo/domodedovo/#chto-proverit-pri-podezde-k-obektu">порядок допуска спецтехники в Домодедово</a>.</p>'
        '<p>Для складов Богородского округа смотрите <a href="#podacha-avtokrana-v-obukhovo">'
        'ограничение проезда для машин свыше 8 т в Обухове</a>.</p>'
        '<p>Для Видного и Ленинского округа смотрите <a href="#podacha-avtokrana-v-vidnom">расчёт подачи через развязки '
        'ЮЛА</a>.</p>'
        '<p><a href="/geo/troitsk/">Троицк</a>, Щербинка и Коммунарка находятся в Москве. Для них смотрите '
        '<a href="/geo/moskva/#podacha-avtokrana-v-novoy-moskve">условия подачи автокрана в Новой Москве</a>. '
        'Площадка «Алабушево» ОЭЗ находится в Зеленограде, а одноимённое село — в Солнечногорском округе области. '
        '<a href="/geo/zelenograd/#alabushevo">Сверить адреса для подачи в Алабушево</a>. '
        'Для расчёта отправьте название населённого пункта и точку рабочего въезда.</p>'
        '<h2>Частые вопросы</h2>' + faq_html(MO_DELIVERY_FAQS)
    )


def geo_mo_prose(slug, prep, neigh, faqs):
    """Уникальный текст гео-страницы по Москве и области.
    Ось — логистика подачи и то, что реально мешает работать именно здесь."""
    d = GEO_MO_DATA[slug]
    out = ""
    for p in d["intro"]:
        out += "<p>%s</p>" % esc(p)

    place = next(g[2] for g in GEO if g[0] == slug)
    if slug == "moskva":
        out += moscow_districts.picker() + brand_routes.menu() + moscow_districts.examples()
        out += moscow_districts.delivery(dict(AVTOKRAN), dict(VYSHKI))
    if slug == 'odincovo':
        out += west_rental.region(dict(AVTOKRAN))
    lift_section = city_lifts.section(slug, place, prep, dict(AVTOKRAN), dict(VYSHKI), PRICE_UPDATED_HUMAN)
    if slug in ("reutov", "korolev"):
        out += crane_clock.section(slug)
    if slug == "reutov":
        out += lift_section
    if slug == 'podolsk':
        out += district_lifts.section(slug, place, prep, dict(VYSHKI), PRICE_UPDATED_HUMAN)
    out += city_crane_pair.city(slug, dict(AVTOKRAN))
    out += regional_loads.section(slug, dict(AVTOKRAN))
    out += mo_city_examples.render(slug, dict(AVTOKRAN), dict(VYSHKI))
    out += brand_routes.project(slug)
    out += local_rental.details(slug)
    out += northeast_rental.render(slug, dict(AVTOKRAN), dict(VYSHKI))
    if lift_section:
        if slug != "reutov":
            out += lift_section
    elif slug == 'podolsk':
        pass  # Цены на вышки уже показаны перед примером расчёта крана.
    elif slug in local_rental.PLANS:
        out += district_lifts.section(slug, place, prep, dict(VYSHKI), PRICE_UPDATED_HUMAN)
    else:
        out += mo_locations.local(slug, place, prep, dict(VYSHKI))
    out += cabin_move.city(slug)
    out += mo_lift_delivery.city_link(slug, place)
    if slug == "moskva":
        out += moscow_districts.prices(dict(VYSHKI), PRICE_UPDATED_HUMAN)
        out += rental_terms.moscow_pair(dict(AVTOKRAN), dict(VYSHKI))
    if slug != "vidnoe":
        out += mo_access_examples.site_example(slug)
    out += lighting.local_link(slug, place)
    out += "<h2>Подача техники в %s</h2>" % esc(prep)
    out += "<p>Подачу рассчитываем по маршруту до конкретного въезда, условиям проезда и согласованному времени работ.</p>"
    out += spec_table(d["logistics"], ["Параметр", "Как обстоит"])
    if d.get("quote"):
        out += '<h2>Что указать при заказе</h2><p>%s</p>' % esc(d["quote"])
        if slug == "moskva":
            out += (f'<p>Заказы КРАН365 оформляет {CRANE_RENTAL_OPERATOR}. Перед заказом можно сверить реквизиты исполнителя '
                    f'и <a href="{fix_schema.YANDEX_MAPS_URL}reviews/">почитать отзывы о КРАН365 на Яндекс Картах</a>.</p>')
        if slug != "himki":  # The warehouse section includes its own call to action.
            if d.get("entrance_example"):
                out += "<p>%s</p>" % d["entrance_example"]
            out += '<p><a href="#order">Перейти к заявке</a></p>'
    if d.get("guides"):
        out += "<h2>Техника для этих задач</h2><ul>%s</ul>" % "".join(
            '<li><a href="%s">%s</a></li>' % (esc(url), esc(label)) for url, label in d["guides"])

    tasks = "".join("<li>%s</li>" % esc(x) for x in d["objects"])
    local = d["local"]
    local_html = "".join("<p>%s</p>" % p for p in local) if isinstance(local, list) else "<p>%s</p>" % local
    if slug in LOCAL_AUTOCRANE_PAGES:
        task_id = ' id="chto-chasche-vsego-zakazyvayut"' if slug == "odincovo" else ""
        access_id = ' id="mestnaya-osobennost"' if slug == "odincovo" else ""
        out += f"<h2{task_id}>Для каких задач подбираем технику</h2><ul>{tasks}</ul>"
        out += f"<h2{access_id}>Что проверить при подъезде к объекту</h2>{local_html}"
    else:
        out += "<h2>Что чаще всего заказывают</h2><p>В %s под кран, манипулятор и другую технику берут несколько типовых задач:</p><ul>%s</ul>" % (
            esc(prep), tasks)
        if slug == "moskva":
            out += moscow_quote.courtyard() + local_html
        else:
            out += "<h2>Местная особенность</h2><p>У работы в %s есть местная специфика, которую стоит учесть до заказа техники.</p>%s" % (esc(prep), local_html)

    if slug == "moskva":
        out += (
            '<h2 id="avtokran-na-proezzhey-chasti">Автокран на проезжей части или у тротуара</h2>'
            '<p>Если машина, опоры или рабочая зона займут полосу либо тротуар, отметьте на схеме точный адрес, '
            'границы участка, места под опоры и предполагаемое окно работ. Покажите, где в это время '
            'могут пройти пешеходы и проехать машины. С владельцем дороги или площадки уточните, кто согласует '
            'временную организацию движения.</p>'
            '<p>Для строительных и ремонтных работ, требующих согласования ограничения движения на городской '
            'улично-дорожной сети, <a href="https://transport.mos.ru/mostrans/komissia_perekrytia">Комиссия Москвы</a> '
            'перечисляет заявку, проект организации дорожного движения на время работ и предварительные согласования. '
            'Грузовой пропуск проверяют отдельно по маршруту подачи машины.</p>'
            '<p>В <a href="https://www.mos.ru/upload/documents/files/8527/AktRochdelskayaylsprilojeniyami.pdf#page=142">'
            'опубликованном проекте на Рочдельской улице, 15, стр. 5</a> на плане отдельно показаны стоянка крана, '
            'границы работ и крытая пешеходная галерея. Для расчёта подачи пришлите схему своего участка '
            'и уточните, кто со стороны объекта отвечает за согласование окна. '
            '<a href="#order">Передать адрес и условия подачи</a>.</p>'
            '<h2 id="podacha-avtokrana-v-novoy-moskve">Подача автокрана в Новой Москве</h2>'
            '<p>Троицк, Щербинка и Коммунарка входят в Москву. Для расчёта согласуем маршрут до рабочего въезда. '
            'Если машина идёт по МКАД или через другую зону ограничения, проверим требования к конкретному шасси и маршруту. '
            '<a href="https://www.mos.ru/upload/documents/docs/343/Zakon13-ajbn2.pdf#page=2">Границы города</a> · '
            '<a href="https://transport.mos.ru/gruzoviki/ovnesenii">Зоны действия грузовых пропусков</a>.</p>'
            '<p>Пришлите отметку ворот и фото последнего поворота. Если на территории несколько въездов, укажите тот, который '
            'открыт для техники на дату работ. Например, на <a href="https://t.mos.ru/mostrans/closures">карте ограничений движения</a> '
            '12 декабря 2026 года отмечено перекрытие местного проезда между домами 87, корп. 2 и 87, корп. 1 '
            'на улице Александры Монаховой в Коммунарке. Перед подачей сверим действующие ограничения.</p>'
            '<p>Если технике нужен один проезд, <a href="/geo/troitsk/#grafik">сверьте график автокрана и автовышки в Троицке</a>.</p>'
            '<p><a href="#order">Рассчитать подачу по адресу в Новой Москве</a></p>'
            '<h2 id="podacha-avtokrana-v-zelenograde">Аренда автокрана в Зеленограде</h2>'
            '<p><a href="/geo/zelenograd/">Цены на автовышку и автокран в Зеленограде</a> за одну и несколько смен, примеры адресов КПП и корпусов.</p>'
            '<p>КРАН365 подбирает автокран с оператором в Зеленограде по адресу и параметрам подъёма. '
            'В заявке на подачу в Алабушево укажите полный адрес. '
            '<a href="https://technomoscow.ru/ploshchadki/alabushevo/">Площадка «Алабушево» ОЭЗ «Технополис Москва»</a> '
            'находится в Зеленограде, а <a href="https://solreg.ru/docs/doc/postanovlenie-ot-29-08-2025-g-no-2100-'
            'ob-ustanovlenii-publichnogo-servituta-v-otnoshenii-chasti-zemel-490269">село Алабушево</a> '
            'входит в Солнечногорский городской округ Московской области.</p>'
            '<p>У площадки ОЭЗ <a href="https://technomoscow.ru/press-tsentr/novosti/marshruty-nazemnogo-transporta-'
            'v-zelenograde-izmenyatsya-s-21-iyunya/">несколько КПП</a>. Укажите корпус, согласованный с площадкой '
            'рабочий въезд и время приёмки. Для монтажа металлоконструкций приложите массу самого тяжёлого элемента '
            'с оснасткой, рабочий вылет и высоту установки. Эти данные нужны для подбора машины и расчёта смены.</p>'
            '<p>Подачу считаем до согласованного въезда. Если маршрут включает платный участок М‑11 Москва — Солнечногорск, '
            'учитываем <a href="https://m11-neva.ru/rate/">плату за проезд</a> по категории машины, местам въезда и съезда. '
            'Требования к проезду сверяем по маршруту и параметрам машины. '
            '<a href="#order">Рассчитать подачу автокрана в Зеленограде</a>.</p>'
        )

    if slug == "balashiha":
        out += ('<h2 id="avtokran-vezdehod-v-dyatlovku">Автокран-вездеход 25 т для площадки в Дятловке</h2>'
                '<p>У <a href="https://realitek.ru/projects/milovanov/">индустриального парка «Милованов Балашиха»</a> '
                'в Дятловке несколько КПП. Для расчёта подачи укажите согласованный КПП, номер участка или корпуса '
                'и покрытие последнего отрезка проезда до места работ.</p>'
                '<p>Если на подъезде нужен полный привод, сравните '
                '<a href="/avtokrany/25-tonn/#avtokran-vezdehod-25-t-6x6">автокраны 25 т на шасси 6×6</a>. '
                'Длину стрелы подбираем по массе груза с оснасткой, высоте и рабочему вылету, '
                'а размеры проезда и площадки под опоры проверяем для конкретной модели. '
                '<a href="#order" data-order-area="Дятловка" data-local-offroad>Запросить автокран 25 т на шасси 6×6 в Дятловку</a>.</p>')
        out += '<span id="stoimost-arendy-avtokrana-v-balashihe"></span>'
    if slug in shifts.REGIONAL:
        out += (f'<h2 id="tehnika-i-tseny">Стоимость аренды автокрана в {esc(prep)}</h2>'
                f'<div class="price-terms"><p><a href="{shifts.CRANE}">Дорожный автокран 25 т</a> стоит '
                f'<strong>{local_rental.rub(shifts.PRICES[shifts.CRANE])} за 8 часов</strong>, '
                f'<a href="{shifts.LIFT}">автовышка 28 м</a> — '
                f'<strong>{local_rental.rub(shifts.PRICES[shifts.LIFT])} за 8 часов</strong>. '
                f'В обе ставки на {shifts.STAMP} входят оператор и топливо. '
                'Подачу каждой машины до рабочего въезда рассчитываем отдельно. Для полного привода цена по запросу.</p>')
        if d.get("estimate_note"):
            out += f'<p>{esc(d["estimate_note"])}</p>'
        out += ('<p><a href="#order" data-local-mode="crane" data-class="25">Запросить кран 25 т</a> · '
                '<a href="#order" data-local-mode="lift" data-class="28">Запросить вышку 28 м</a></p></div>')
        out += east_requests.example(slug)
        if slug in LOCAL_CRANE_PRICE_PAGES and slug not in city_estimate.ENTRIES:
            out += price_table_types(show_hour=False, fixed_crane=True)
    elif slug == "korolev":
        out += (
            '<h2 id="tehnika-i-tseny">Стоимость аренды автокрана в Королёве</h2>'
            f'<p>Дорожный автокран 25 т стоит {local_rental.rub(shifts.PRICES[shifts.CRANE])} '
            f'за 8 часов с машинистом и топливом. Ставка на {shifts.STAMP}. Подачу считаем отдельно.</p>'
            '<p>Для разгрузки у цеха отметьте, сможет ли вышка встать у соседнего входа, пока кран '
            'занимает проезд. Если доступ один, согласуйте с получателем, когда уедет машина с грузом.</p>')
    elif slug in shifts.CITIES:
        crane = shifts.PRICES[shifts.CRANE]
        lift = shifts.PRICES[shifts.LIFT]
        if slug == "mytishchi":
            example = ("Если у торгового центра кран поднимает вентиляционный блок на кровлю, а с вышки крепят вывеску, "
                       "покажите на схеме сервисный въезд и оба места установки. Если они в одном проезде, "
                       "укажите, когда после разгрузки его можно занять вышкой.")
        elif slug == "zhukovskiy":
            example = ("Если в Жуковском фура с оборудованием и вышка для замены светильников используют один док, "
                       "укажите два интервала доступа. Уточните, можно ли поставить вышку у соседних ворот "
                       "или придётся ждать, пока уедет фура.")
        else:
            example = ("Если в Мамонтовке нужно поставить бытовку и отремонтировать водосток, "
                       "отметьте на плане, где окажется бытовка после разгрузки. "
                       "Если она перекроет подъезд к карнизу, укажите в заявке, что вышка нужна первой.")
        out += (
            f'<h2 id="tehnika-i-tseny">Стоимость аренды автокрана в {esc(prep)}</h2>'
            f'<div class="price-terms"><p><a href="{shifts.CRANE}">Дорожный автокран 25 т</a> стоит '
            f'<strong>{local_rental.rub(crane)} за 8 часов</strong> с оператором и топливом. '
            'Подачу считаем отдельно до рабочего въезда.</p>'
            f'<p>{example}</p>'
            f'<p>Если подходят кран 25 т и <a href="{shifts.LIFT}">автовышка 28 м</a>, '
            f'за одну смену каждой машины в сумме получится {local_rental.rub(crane + lift)}. '
            f'Если на второй день нужна только вышка, три смены обойдутся в {local_rental.rub(crane + 2*lift)}. '
            f'Расчёт без подачи и доплат по ставкам на {shifts.STAMP}.</p>'
            '<p><a href="#order" data-local-plan="25,1,28,1">Выбрать по смене каждой машины</a> · '
            '<a href="#order" data-local-plan="25,1,28,2">Добавить вторую смену вышки</a></p></div>')

    elif slug in city_jobs.TOWNS:
        out += city_jobs.section(slug)
    else:
        out += "<h2>Техника и цены</h2>"
        out += ("<p>В таблице указаны стартовые ориентиры по видам техники. "
                "Подачу и итоговую цену рассчитываем по адресу, технике и условиям работы.</p>")
        out += price_table_types(show_hour=False)
        out += ('<div class="price-terms"><p class="price-terms__note">Итоговая стоимость и состав оплаты '
                'зависят от модели, даты и задачи. Срок и цену подачи подтвердим по адресу.</p></div>')

    if slug in city_estimate.ENTRIES:
        out += city_estimate.cost_example(slug, dict(AVTOKRAN))
        out += city_estimate.calculator(AVTOKRAN, fixed=slug in shifts.WITH_LOCAL)
        out += '<h3>Цены на спецтехнику за смену</h3>'
        out += price_table_types(show_hour=False, fixed_crane=slug in shifts.WITH_LOCAL).replace('class="ptable"', 'class="ptable city-rates"')
    if slug == "moskva":
        out += (
            '<p>Для заказа в Москве <a href="/avtokrany/#raschyot-odnoy-ili-neskolkih-smen">рассчитайте ориентир за смены '
            'автокрана</a> или <a href="/avtokrany/#avtokrany-po-markam">найдите модель по индексу</a>. В заявке можно указать, остаётся ли машина на объекте между сменами. Подачу и возможный повторный '
            'выезд согласуем по рабочему въезду и датам.</p>'
            '<p>Если кран нужен на несколько часов, <a href="/blog/skolko-stoit-arenda-krana/#kak-sravnit-tsenu-za-chas-i-za-smenu">'
            'сравните сметы на короткий заказ</a> с учётом минимального времени и подачи.</p>'
        )
        out += crane_quote.SHORT_LINK + video_sitemap.WATCH_LINK
        out += ('<p>Ориентир в строке «Манипуляторы» относится к классу стрелы 3 т. Для '
                '<a href="/manipulyatory/5-tonn/#stoimost-smeny-i-perevozki">манипулятора со стрелой 5 т</a> '
                'смотрите ориентир за смену и условия подачи и перевозки.</p>'
                '<h2>Москва и выезды в область</h2><p>КРАН365 принимает заявки из всех округов Москвы. '
                'Если подъёмы запланированы по нескольким адресам, укажите порядок работ. '
                'Для объектов в области смотрите <a href="/geo/moskovskaya-oblast/">расчёт подачи по Московской области</a>.</p>'
                '<p>Организации могут <a href="/avtokrany/#arenda-avtokrana-dlya-organizacii">оформить аренду автокрана дистанционно</a>. '
                'Если нужен визит в <a href="/kontakty/#adres">офис у метро «Технопарк»</a>, согласуйте время по телефону. '
                'Для расчёта подачи укажите адрес работ.</p>'
                '<p>Для работ после 23:00 отдельно проверьте <a href="/blog/rabota-krana-nochyu-moskva/">московские требования к ночной работе крана</a>.</p>'
                '<p>Для <a href="/uslugi/montazh-metallokonstrukciy/">монтажа колонн и балок</a> приложите ведомость подъёмов. '
                'При <a href="/uslugi/montazh-angara/">заказе крана на монтаж ангара</a> отметьте на схеме въезд, '
                'место разгрузки ферм и точки стоянки крана.</p>')
    else:
        out += "<h2>Куда ещё выезжаем с этого направления</h2>"
        out += ("<p>Кроме работ в %s обслуживаем ближние точки: %s. "
                "Если объектов несколько, пришлите все адреса и порядок работ для расчёта маршрута.</p>"
                % (esc(prep), linkify_geo_neighbors(neigh, slug)))
        out += ('<p>Платные участки и переезды между объектами описаны в '
                '<a href="%s">условиях подачи автокрана по Московской области</a>.</p>' % MO_DELIVERY_PATH)
        if slug == "domodedovo":
            out += (
                '<p>Для объектов в Видном и Ленинском округе смотрите <a '
                'href="/geo/moskovskaya-oblast/#podacha-avtokrana-v-vidnom">условия подачи автокрана и проезда по ЮЛА</a>.</p>'
            )

    out += "<h2>Частые вопросы</h2>%s" % faq_html(faqs)
    return out


def geo_rf_prose(slug, prep, neigh):
    """Уникальный текст гео-страницы по городу России.
    Ось — региональная специфика: грунты, климат, отрасли, логистика.
    Модель работы (партнёрская сеть) проговаривается честно и явно."""
    d = GEO_RF_DATA[slug]
    out = ""
    for p in d["intro"]:
        out += "<p>%s</p>" % esc(p)

    out += "<h2>Что влияет на работу в регионе</h2>"
    out += "<p>На работу техники в %s влияет несколько региональных факторов:</p>" % esc(prep)
    out += spec_table(d["factors"], ["Фактор", "Как обстоит"])

    out += "<h2>Типовые объекты и задачи</h2><p>В %s спецтехнику заказывают под такие объекты и задачи:</p><ul>%s</ul>" % (
           esc(prep), "".join("<li>%s</li>" % esc(x) for x in d["objects"]))
    out += GEO_RF_CROSSLINK.get(slug, "")

    local = d["local"]
    local_html = "".join("<p>%s</p>" % p for p in local) if isinstance(local, list) else "<p>%s</p>" % local
    out += "<h2>Местная особенность</h2><p>У работы в %s есть местная специфика, которую стоит учесть до заказа техники.</p>%s" % (esc(prep), local_html)

    out += "<h2>Как мы работаем в %s</h2>" % esc(prep)
    out += ("<p>Заявку оформляет КРАН365, технику подбираем через партнёров. "
            "Проверяем возможность выезда по направлениям %s. "
            "В смете согласуем место отправления машины, маршрут и время подачи. "
            "Укажите рабочий въезд, дату и задачу.</p>" % esc(neigh))

    out += "<h2>Частые вопросы</h2>%s" % faq_html(d["faqs"])
    return out


def tower_mast_configurations_html():
    configurations = spec_table([
        ("Без крепления к зданию", "До 50 м", "65,6 м"),
        ("Без крепления к зданию", "70 м", "60,6 м"),
        ("С креплением к зданию", "65 м", "210 м при ветровом профиле C25 и пяти рамах крепления"),
    ], ["Схема башни", "Длина стрелы", "Высота в заводском примере"])
    return (
        '<h2 id="vysota-bashni-i-kreplenie-k-zdaniyu">Свободностоящий башенный кран и крепление к зданию</h2>'
        '<p>При той же модели крана высота установки зависит от башенной системы, стрелы и крепления к зданию. '
        'В <a href="https://www.manitowoc.com/company/news/manitowoc-announces-largest-potain-luffing-jib-crane-bauma-2025">'
        'примере Manitowoc для Potain MR 819 на башенной системе K 880</a> при более длинной стреле '
        'свободностоящая высота ниже. Для высоты 210 м производитель приводит отдельную схему с креплением к зданию.</p>'
        + configurations +
        '<p>Для сметы укажите требуемую высоту под крюком в начале работ и на следующих этапах, '
        'рабочий вылет и сроки готовности здания. Если по проекту нужны дополнительные секции и крепления, '
        'согласуем их доставку, монтаж, наращивание башни и демонтаж отдельными строками. '
        '<a href="#order">Рассчитать аренду по этапам строительства</a>.</p>'
    )


def crawler_transport_html():
    models = spec_table([
        ('<a href="https://www.xcmgglobal.com/product/lattice-boom-crawler-crane/xgc55/">XCMG XGC55</a><br>Стрела 13–52 м',
         "55 т", "Максимальные габариты одной транспортной единицы 12,04 × 3,45 × 3,36 м. Максимальная масса единицы 28,6 т."),
        ('<a href="https://www.xcmg.co.id/product/crawler-crane/xgc85/">XCMG XGC85</a><br>Стрела 13–58 м',
         "85 т", '<span>В одной схеме базовая машина весит 23 т при высоте 2,80 м, в другой — 41,2 т при высоте 3,30 м. '
         'Длина и ширина в обеих схемах 13,05 × 3,40 м.</span> '
         '<a href="https://robinsonequipment.com/Product_Photo/files/XGC85%281%29.pdf#page=14">Чертежи XCMG, стр. 14 PDF</a>.'),
        ('<a href="https://www.liebherr.com/en-int/mobile-and-crawler-cranes/crawler-cranes/lr-crawler-cranes/lr-1100-5387354">Liebherr LR 1100.1</a>',
         "100 т", '<span>В варианте со снятыми гусеничными рамами ширина базовой машины 2,98 м, масса 32,5 т. '
         'В варианте с неотсоединяемыми гусеничными рамами ширина 3,495 м, масса 45,1 т. '
         'Массы указаны без подъёмного каната и противовесов.</span> '
         '<a href="https://www-assets.liebherr.com/media/bu-media/lhbu-lwe/lwe_crat_brochures/lwn-crawler-cranes-up-to-400-t/'
         'lwn-data-sheets/lwn-lr/liebherr-lr-1100-crawler-crane-technical-data-sheet-specifications-english.pdf#page=9">Паспорт Liebherr, стр. 9</a>.'),
    ], ["Модель", "Грузоподъёмность до", "Транспортные данные производителя"])
    return (
        '<h2 id="transportnye-bloki-gusenichnyh-kranov">Гусеничные краны 55, 85 и 100 т: как их перевозят</h2>'
        '<p>Чтобы сравнить доставку гусеничных кранов в Москве и области, запросите перечень транспортных единиц '
        'с массой и габаритами каждой. По заводским примерам видно, как меняются параметры базовой машины при другой '
        'схеме перевозки той же модели.</p>'
        + models +
        '<p>При расчёте перебазировки учитывают базовую машину, секции стрелы, противовесы и отдельно перевозимые '
        'гусеничные рамы. Тралы и маршрут подбирают по габаритам загруженного автопоезда, полной массе и нагрузкам '
        'на оси. В смете запросите количество рейсов, разгрузку, сборку, разборку и вывоз. '
        '<a href="/traly/#skolko-eto-stoit">Как рассчитать перевозку крана на трале</a>.</p>'
    )


def hub_prose(slug, lead):
    """Уникальный текст хаба техники, у которого нет собственной ветки с таблицей моделей."""
    d = HUBS_DATA[slug]
    t = TYPE_BY_SLUG[slug]
    market = t.get("market")
    out = "".join("<p>%s</p>" % esc(p) for p in d["intro"])

    if market:
        model, url = t["reference"]
        period = "в месяц" if t.get("unit") == "месяц" else "за смену"
        prefix = money(t["price"])
        cost_heading = "Сколько стоит аренда башенного крана в месяц" if period == "в месяц" else "От чего зависит цена смены гусеничного крана"
        out += ('<h2>%s</h2>'
                '<div class="price-terms"><p class="price-terms__note">КРАН365 рассчитывает смету для выбранной модели и объекта. '
                'Состав аренды, подачу, монтаж или сборку и демонтаж или разборку согласуем отдельными строками.</p>'
                '<p>Для сравнения в <a href="%s">открытом прайсе другого арендодателя</a> указано %s %s для %s. '
                'Это рыночный пример для конкретной модели. Ставку КРАН365 уточняем по заявке.</p></div>'
                % (cost_heading, esc(url), prefix, period, esc(model)))
        if slug == "bashennye-krany":
            out += ('<p><a href="#order">Запросить смету на свой срок</a> · '
                    '<a href="/blog/bashennyy-kran-arenda-montazh-demontazh/#primer-iz-otkrytogo-praysa-v-moskve">'
                    'Разбор сметы на три месяца по открытому прайсу</a></p>')
        else:
            out += '<p><a href="#order">Запросить смету</a></p>'

    out += "<h2>%s</h2>" % esc(d["table_title"])
    out += spec_table(d["table_rows"], d["table_head"])
    if d.get("example"):
        out += "<p>%s</p>" % d["example"]
    if slug == "bashennye-krany":
        out += tower_mast_configurations_html()
    if slug == "gusenichnye-krany":
        out += crawler_transport_html()
    out += "<h2>%s</h2><p>%s</p>" % (esc(d["key_title"]), esc(d["key_text"]))

    out += "<h2>Типовые задачи</h2><ul>%s</ul>" % "".join("<li>%s</li>" % esc(x) for x in d["points"])
    out += "<h2>Что советуем перед заказом</h2><p>%s</p>" % d["advice"]

    if slug == "traly":
        out += (
            '<h2 id="skolko-eto-stoit">Сколько стоит перевозка крана на трале</h2>'
            '<div class="price-terms">'
            f'<p>По <a href="/pricing.md">прайсу КРАН365 от <time datetime="{PRICE_UPDATED}">{PRICE_UPDATED_HUMAN} года</time></a> ориентир за смену '
            f'низкорамного трала грузоподъёмностью 20 т — {money(t["price"])}. '
            'Для тралов 30 и 40 т запрашивайте отдельные ставки. Стоимость рейса уточняем по маршруту.</p>'
            '<p>Основа расчёта — <a href="/arkona-price-list-2026-03-19.md">архивный прайс Арконы</a>. '
            'При заказе согласуем продолжительность смены, подачу, ожидание и обратный пробег.</p></div>'
            '<h3>Почему ставку для 20 т нельзя применять к любому крану</h3>'
            '<p>У гусеничного крана XCMG XGC85 класса 85 т масса базовой машины по '
            '<a href="https://robinsonequipment.com/Product_Photo/files/XGC85%281%29.pdf#page=14">чертежу XCMG, стр. 14 PDF</a> '
            'составляет 41,2 т в первой схеме перевозки и 23 т во второй. В обоих случаях для одной только базы '
            'грузоподъёмности 20 т недостаточно. В первой схеме масса базы превышает и 40 т.</p>'
            '<p>В ведомость включите все части, которые едут отдельно. Например, у XGC85 каждая из двух снятых '
            'гусеничных рам весит 9,5 т. Для сметы нужны размеры и масса каждой единицы, включая секции стрелы и противовесы. '
            '<a href="/gusenichnye-krany/#transportnye-bloki-gusenichnyh-kranov">Сравнить транспортные схемы трёх кранов</a>.</p>'
            '<p>Сложите согласованные цены всех рейсов к объекту и обратно. Прибавьте только те расходы на погрузку, '
            'согласования и ожидание, которые не включены в ставки. Для отдельных секций можно запросить расчёт '
            '<a href="/bortovye-dlinnomery/">бортового длинномера</a> после проверки габаритов.</p>'
            '<p><a href="#order">Указать маршрут и состав груза для расчёта</a></p>'
        )
    elif not market:
        out += ("<h2>Сколько это стоит</h2>"
                "<p>Стоимость зависит от срока работ, схемы доставки и подготовки площадки. "
                "Пришлите адреса и параметры груза для расчёта. "
                "Цены на технику с посменной ставкой смотрите в разделах "
                '<a href="/avtokrany/">автокранов</a>, <a href="/avtovyshki/">автовышек</a> '
                'и <a href="/manipulyatory/">манипуляторов</a>.</p>')

    out += CAT_CROSSLINK.get(slug, "")
    out += "<h2>Частые вопросы</h2>%s" % faq_html(d["faqs"])
    return out


def haul_price_html():
    rate = next(p for slug, _, _, p in SAMOSVAL if slug == "20-m3")
    return (
        '<h2>Сколько стоит смена самосвала для вывоза грунта</h2>'
        f'<p>Для <a href="/samosvaly/20-m3/">самосвала 20 м³</a> ориентир за смену с водителем и топливом — {money(rate)}. '
        'Если на объекте уже есть экскаватор, сообщите его производительность и время начала погрузки. '
        'При заказе с погрузкой в смету добавим работу экскаватора.</p>'
        '<div class="price-terms"><p class="price-terms__note">Ставка относится к одной машине. '
        'Подачу, продолжительность смены и приём грунта согласуем по адресу и маршруту.</p></div>'
    )


def snow_price_html():
    """Коммерческий блок страницы вывоза снега: таблица цен по технике и пример
    пересчёта площади в рейсы. Все цены — из тех же списков, что и страницы
    техники (SAMOSVAL, EKSK, TASKS): реальный прайс, не отдельные цифры «для снега».
    Цены за м³ здесь нет намеренно — парк сдаётся сменами, а стоимость кубометра
    зависит от плеча до снегоприёмного пункта; выдуманный тариф «от N ₽/м³» был бы
    ровно тем, что запрещает KONTENT-PRAVILA."""
    def cell(p):
        return '<b>%s</b> <span style="color:var(--muted-2);font-size:.82rem">/ смена</span>' % money(p)
    roles = {
        "10-14-m3": "вывоз снега из дворов и с узких проездов",
        "15-m3": "вывоз снега с парковок и придомовых территорий",
        "20-m3": "вывоз снега с больших площадок, максимум объёма за рейс",
        "vezdehod": "вывоз снега с площадок без твёрдого покрытия",
    }
    rows = ""
    for s, n, _, p in SAMOSVAL:
        rows += '<tr><td><a href="/samosvaly/%s/" style="color:var(--ink)">%s</a></td><td>%s</td><td>%s</td></tr>' % (
            s, esc(n), esc(roles.get(s, "вывоз снега")), cell(p))
    eksk = dict((s, (n, p)) for s, n, _, p in EKSK)
    for s, role in (("pogruzchik-3cx", "погрузка снега в самосвал, расчистка проездов"),
                    ("pogruzchik-4cx", "погрузка снега на больших площадках")):
        n, p = eksk[s]
        rows += '<tr><td><a href="/ekskavatory/%s/" style="color:var(--ink)">%s</a></td><td>%s</td><td>%s</td></tr>' % (
            s, esc(n), esc(role), cell(p))
    mtz = dict((s, p) for s, _, _, _, _, p, _ in TASKS)["uborka-snega-mtz"]
    rows += ('<tr><td><a href="/uslugi/uborka-snega-mtz/" style="color:var(--ink)">Трактор МТЗ-82 со щёткой</a></td>'
             '<td>сметание свежего снега перед вывозом</td><td>%s</td></tr>' % cell(mtz))
    rows += ('<tr><td><a href="/frontalnye-pogruzchiki/" style="color:var(--ink)">Фронтальный погрузчик</a></td>'
             '<td>погрузка больших объёмов снега</td><td><b>под запрос</b></td></tr>')

    out = "<h2>Цены на вывоз снега в Москве и области</h2>"
    truck = next(p for slug, _, _, p in SAMOSVAL if slug == "20-m3")
    loader = eksk["pogruzchik-3cx"][1]
    out += (
        '<p>В таблице каждый ориентир относится к смене одной машины. '
        'Вместе погрузку и перевозку рассчитываем по составу техники и графику рейсов.</p>'
        '<p><strong>Пример расчёта за одну смену каждой машины.</strong> '
        f'Один самосвал 20 м³ и один экскаватор-погрузчик 3CX по ориентирам КРАН365 дают '
        f'{money(truck, estimate=True)} + {money(loader, estimate=True)} = <strong>{money(truck + loader, estimate=True)}</strong>. '
        'Это стоимость смен техники до учёта подачи, приёма снега и возможной переработки.</p>'
        '<div class="price-terms"><p class="price-terms__note">В примере учтены работа водителя, машиниста и топливо. '
        'Действующие ставки и длительность смены подтвердим по адресу и дате.</p></div>'
    )
    out += ('<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Техника</th>'
            '<th>Задача при вывозе снега</th><th>Цена</th></tr></thead><tbody>%s</tbody></table></div>' % rows)
    out += ('<figure style="margin:22px 0"><picture>'
            '<source srcset="/assets/img/loader-snow-removal-1200.webp" type="image/webp">'
            '<img src="/assets/img/loader-snow-removal-1200.jpg" width="1200" height="900" loading="lazy" '
            'decoding="async" style="width:100%;height:auto;border-radius:12px" '
            'alt="Фронтальный погрузчик сгребает снег в вал на расчищенной площадке перед вывозом">'
            '</picture><figcaption style="color:var(--muted-2);font-size:.85rem;margin-top:6px">'
            'Погрузчик собирает снег в вал — из вала его грузят в самосвалы и вывозят.</figcaption></figure>')
    out += "<h2>Сколько рейсов нужно на вывоз снега: пример расчёта</h2>"
    out += ("<p>Для парковки площадью 1 000 м² со средним слоем 0,3 м объём до погрузки — 300 м³. "
            "Если для предварительной оценки принять коэффициент 1,25, объём в кузовах составит 375 м³. "
            "Это 19 рейсов при загрузке 20 м³ или 25 при загрузке 15 м³ на рейс. "
            "Фактическую загрузку ограничивает грузоподъёмность самосвала, а число рейсов за смену зависит от маршрута и времени приёма.</p>")
    return out


def roof_schedule_html():
    routes = spec_table([
        ('<a href="/blog/razgruzka-chillera-avtokranom/">Чиллер</a>',
         "Исполнение агрегата, масса с рамой и упаковкой, точка разгрузки.",
         "Подача сразу на основание или перемещение от точки приёмки до рамы."),
        ('<a href="/blog/podem-ventilyacionnoy-ustanovki-avtokranom/">Вентиляционная установка</a>',
         "Номер, масса и размеры каждой секции по упаковочной ведомости.",
         "Порядок подачи секций, место приёмки каждой из них и сборка на крыше."),
        ('<a href="/blog/montazh-kryshnogo-ventilyatora-avtokranom/#massa-vkr-8">Крышный вентилятор</a>',
         "Полная маркировка, масса в поставке и положение монтажного стакана на плане.",
         "Спуск старого вентилятора, крепление нового и подключение."),
    ], ["Что поднимаем", "Что указать для расчёта", "Что согласовать отдельно"])
    fields = [
        ("Агрегат или секция", "Секция П1, место 2"),
        ("Масса одного места, кг", "По документам поставки"),
        ("Точка приёмки", "Например, у края кровли"),
        ("Конечная точка установки", "Рама по оси А"),
        ("Количество, шт.", "1"),
        ("Габариты Д × Ш × В, м", "С упаковкой, если остаётся"),
        ("Упаковка и рама", "Что входит в массу места"),
        ("Масса оснастки, кг", "Если известна"),
        ("Точка забора", "Например, с машины"),
        ("Высота приёмки, м", "По проекту"),
        ("Вылет при заборе, м", "Если известен"),
        ("Вылет при подаче, м", "Если известен"),
        ("Очередность и время", "Вторая партия, к 13:00"),
        ("Дополнительные работы", "Спуск старого блока"),
    ]
    return (
        '<h2 id="oborudovanie-na-krovlyu">Что включить в заявку на подъём оборудования</h2>'
        '<p>Укажите, где кран забирает груз, куда его подаёт и кто принимает оборудование. '
        'Если от места приёмки до основания груз перемещают по кровле, включите этот участок в запрос отдельной строкой.</p>'
        + routes +
        '<h2 id="vedomost">Ведомость грузовых мест для подъёма на кровлю</h2>'
        '<p>При замене чиллера заполните две строки. В графе «Агрегат или секция» укажите '
        '«Спуск старого» и «Подъём нового». Для первого блока запишите, когда он будет готов к спуску '
        'и где его примут внизу. Для второго укажите время доставки и место установки на крыше.</p>'
        '<p>Для каждого агрегата или секции с отдельным маршрутом добавьте строку. '
        'В ведомости масса одного места указана в килограммах. Оснастку запишите отдельно. '
        'Если кран подаёт груз сразу на основание, точки приёмки и установки совпадают.</p>'
        '<h3 id="dve-ramy">Как запросить цену подъёма двух одинаковых блоков на разные рамы</h3>'
        '<p>Допустим, на крыше склада в Подмосковье для первого блока согласовали подачу прямо на раму А. '
        'Второй блок бригада принимает в точке Б, откуда до рамы В ещё 12 м по кровле. Заполните две строки по одной штуке.</p>'
        '<ul><li><strong>Блок № 1.</strong> В полях «Точка приёмки» и «Конечная точка установки» укажите «Рама А».</li>'
        '<li><strong>Блок № 2.</strong> Укажите приёмку в точке Б и установку на раме В. В дополнительных работах попросите '
        'отдельно рассчитать перемещение на 12 м и установку на раму.</li></ul>'
        '<p>В этом примере 12 м — путь по кровле. Для графы «Вылет при подаче» нужно расстояние по горизонтали от оси вращения '
        'крана до груза в точке Б. Если стоянку ещё выбирают, приложите план с отметками А, Б и В. '
        'Возможность приёмки и маршрут по кровле согласуйте с проектировщиком и эксплуатирующей организацией. '
        'Уточните, кто выполнит каждый этап и когда можно будет отпустить кран.</p>'
        + schedule_form_html(fields)
    )


def roof_chiller_lift_html():
    transport_weights = spec_table([
        ("Carrier 30RBA160", "4 944 кг", "5 511 кг"),
        ("Carrier 30RBA160-CU", "5 491 кг", "6 058 кг"),
    ], ["Исполнение чиллера", "Без упаковки", "С упаковкой"])
    return (
        roof_schedule_html() +
        '<h2 id="massa-chillera-dlya-podema">Какую массу чиллера указать для подъёма</h2>'
        '<p>Укажите массу чиллера в том состоянии, в котором его поднимут. Возьмите полное обозначение модели '
        'с шильдика, проверьте массу по транспортным документам и уточните, остаются ли упаковка и транспортная рама. '
        'Массу подъёмной оснастки передайте отдельно.</p>'
        '<p>У двух исполнений Carrier 30RBA160 максимальная транспортная масса с упаковкой отличается '
        'на <strong>547 кг</strong>. В таблице приведены максимальные значения из '
        '<a href="https://www.carrier.com.pr/pdf/products_pdf/30RB_installation.pdf#page=37">инструкции Carrier, рисунок 25</a>.</p>'
        + transport_weights +
        '<p>Агрегат массой 4 944 кг превышает табличную грузоподъёмность Ивановца КС-65740-7 '
        '(3,60 т на вылете 20 м при стреле 30,34 м и противовесе 7 т). '
        'В этом случае для подбора проверяем другую стоянку крана или другую машину по высоте и всей траектории. '
        '<a href="/avtokrany/40-tonn/#gruzopodyomnost-ivanovtsa-40-t-na-vylete">Условия заводского примера 40 т</a>. '
        'Для проверки въезда <a target="_blank" rel="noopener" href="/avtokrany/marki/ivanovec/#primery-modeley-ivanovets">сравните габариты «Ивановцев»</a>.</p>'
        '<h2 id="chiller-priemka-na-krovle">Если кран не достаёт до рамы на кровле</h2>'
        '<p>Для подъёма сразу на проектное основание проверяют вылет до рамы и высоту крюка над препятствиями. '
        'Если прямой подъём невозможен, проектировщик и эксплуатирующая организация могут согласовать '
        'доступную для крана точку приёмки на кровле и маршрут дальнейшего перемещения. '
        'Оба способа для холодильных центров описаны в '
        '<a href="https://gostassistent.ru/doc/8469636f-d824-423c-b59e-2cd687aed3b9">ГОСТ Р 71541‑2024, п. 6.2.1.7</a>.</p>'
        '<p>Если пока известна только высота здания, посмотрите '
        '<a href="/avtokrany/strela-40-metrov/#stroenie-40-m">пример для кровли на отметке 40 м</a>. '
        'При узком въезде сравните <a href="/avtokrany/strela-56-metrov/#shirina-na-kpp">ширину Liebherr и SANY на КПП</a>. '
        'Для стеснённой площадки сверьте <a href="/avtokrany/strela-46-metrov/#gabarity-sany">расстояния между опорами двух моделей SANY</a>.</p>'
        '<p>Передайте план с проектной рамой, возможной точкой приёмки и парапетом. '
        'До работ согласуйте допустимые нагрузки в точке приёмки и по маршруту, защиту покрытия, '
        'а также кто примет груз, переместит его и установит на раму. В смете уточните, какие операции входят в заказ. '
        '<a href="#order">Указать точки приёмки и установки для сметы</a>.</p>'
    )


def steel_budget_html(slug, terms):
    hangar = slug == "montazh-angara"
    rates = dict(AVTOKRAN)
    classes = (25, 32, 50)
    assert rates[25] == shifts.PRICES[shifts.CRANE] and dict(VYSHKI)[28] == shifts.PRICES[shifts.LIFT]
    suffix = "angara" if hangar else "metallokonstruktsiy"
    task = "ангара" if hangar else "металлоконструкций"
    rows = [
        (f'<a href="/avtokrany/{t}-tonn/" target="_blank" rel="noopener" aria-label="Автокран {t} т, в новой вкладке">{t} т</a>',
         money(rates[t], estimate=t == 25), money(rates[t] * 2, estimate=t == 25))
        for t in classes if rates.get(t)
    ]
    example = (
        "Если разгрузка комплекта и сборка рам запланированы в разные дни, запросите два варианта подачи. "
        "Уточните, где кран может остаться между сменами и сколько стоит повторный выезд."
        if hangar else
        "Если колонны и фермы подают за одну смену, учтите её один раз. "
        "Когда для дальнего пролёта согласован другой кран, запросите подачу каждой машины отдельно."
    )
    stages = ("Разгрузка комплекта", "Сборка рам") if hangar else ("Колонны и балки", "Фермы и связи")
    intro = (
        f'<p>В Москве и области смена автокрана 32 т с оператором и топливом стоит {money(rates[32])}. '
        f'Две смены по той же ставке — {money(rates[32] * 2)} без подачи. '
        'Это стоимость работы крана. Сборку и крепление конструкций в неё не включаем.</p>'
        if hangar else
        f'<p>Если для подачи колонн и ферм подходит дорожный автокран 25 т, восемь часов работы с машинистом и топливом стоят {money(rates[25], estimate=True)}. '
        f'За два дня по восемь часов аренда составит {money(rates[25] * 2, estimate=True)}. Подача, сборка и крепление оплачиваются отдельно.</p>'
        f'<p>При сравнении смет на два дня уточните, остаётся ли кран на площадке. '
        'К стоимости смен прибавьте одну подачу и стоянку либо две подачи. '
        'Если по тарифу «7+1» на работу отведено семь часов, а восьмой уходит на дорогу, добавьте в смету стоимость двух дополнительных часов — по одному на каждый день. Сверьте условия по НДС.</p>'
        f'<p>{shifts.sheet_link()}. {shifts.yandex_link(shifts.CRANE, "Согласовать выезд крана в Яндексе")}.</p>'
    )
    return (f'<h2 id="ot-chego-zavisit-stoimost-montazha-{suffix}">Сколько стоит аренда автокрана для монтажа {task}</h2>'
            + intro
            + spec_table(rows, ["Класс", "1 смена", "2 смены"]).replace('<th>', '<th scope="col">') +
            f'<p><strong>Дорожный автокран 25 т</strong> — {money(rates[25], estimate=True)} за 8 часов, '
            f'<a href="/avtovyshki/28-metrov/">автовышка 28 м</a> — {money(dict(VYSHKI)[28], estimate=True)} за 8 часов. '
            'Оператор и топливо включены. Подача отдельно. На кран 6×6 запросите другую смету.</p>'
            f'<p><small>Ставки за 8 часов подтверждены {shifts.STAMP}. Для остальных классов приведены ориентиры '
            f'от {PRICE_UPDATED_HUMAN} года. Срок смены для них уточняйте отдельно. Наличие проверяем на дату заказа.</small></p>'
            f'<p>{terms}</p><p>{example}</p>'
            + f'<div id="steel-budget" style="scroll-margin-top:100px"><h3>Кран и вышка на разные сроки</h3>'
            f'<p>Например, на одну смену крана 32 т и две смены вышки 28 м заложите '
            f'<strong>{money(rates[32] + 2 * dict(VYSHKI)[28])}</strong> без подачи и доплат. '
            'Если нужен другой график, укажите сроки обеих машин в <a href="#order">заявке</a>.</p>'
            + ('' if hangar else lift_terms.installation(rates[25], dict(VYSHKI)[28]))
            + stage_calculator(classes, stages, metal=True) + '</div>')


def stage_calculator(classes, stages, metal=False):
    rates = dict(AVTOKRAN)
    options = ''.join(f'<option value="{rates[t]}" data-tonnes="{t}">{t} т</option>' for t in classes if rates.get(t))
    controls = ''.join(f"""<fieldset data-stage style="border:0;padding:0;margin:16px 0;min-width:0">
      <legend style="font-weight:700">{stage}</legend>
      <div class="price-terms__cols">
        <label class="field">Класс автокрана<select class="input"><option value="">Не выбран</option>{options}</select></label>
        <label class="field">Полных смен<input class="input" inputmode="numeric" maxlength="3" placeholder="От 1 до 999"></label>
      </div></fieldset>""" for stage in stages)
    panel_id = "steel-controls" if metal else "steel-budget"
    return (f'<div id="{panel_id}" class="price-terms" style="scroll-margin-top:100px" hidden><h3>Расчёт смен по этапам</h3>'
            '<p>Выберите согласованный класс крана. Если смены разные, заполните этапы по отдельности. '
            'Расчёт не проверяет грузоподъёмность.</p>'
            '<label style="display:flex;align-items:baseline;gap:10px;font-weight:600;cursor:pointer">'
            '<input type="checkbox" data-joint-shift style="flex:none;width:18px;height:18px">'
            'Один кран, одна смена на оба этапа</label>'
            '<div data-joint-panel hidden style="margin-top:14px">'
            f'<label class="field">Класс крана на общую смену<select class="input"><option value="">Не выбран</option>{options}</select></label>'
            '<p>Учитываем одну смену. Снимите отметку, чтобы вернуться к отдельным этапам.</p></div>'
            + controls + (roof_access.budget(dict(VYSHKI), metal=True) if metal else "") +
            '<p role="status" data-budget-result></p>'
            '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:12px">'
            '<a class="btn btn--primary" style="color:var(--ink);text-decoration:none" href="#order">К заявке</a>'
            '<button class="btn btn--ghost" type="button" data-reset-budget>Очистить расчёт</button></div></div>')


def roof_shift_examples():
    rates = dict(AVTOKRAN)
    unload, lift = rates[25], rates[50]
    return (
        '<p>Сколько стоит работа крана, если разгрузку и подъём согласовали на один день? '
        'Сравним два варианта по ставкам КРАН365 без подачи и оснастки.</p>'
        '<ul><li><strong>Одна общая смена.</strong> Если <a href="/avtokrany/50-tonn/">автокран 50 т</a> '
        f'выполнит обе работы за одну смену, ориентир за работу крана — {money(lift)}.</li>'
        '<li><strong>Две отдельные смены.</strong> Если для разгрузки заказали '
        f'<a href="/avtokrany/25-tonn/">кран 25 т</a> на смену, а для подъёма — 50 т ещё на смену, '
        f'ориентир за обе смены — {money(unload + lift)} ({money(unload, estimate=True)} + {money(lift, estimate=True)}).</li></ul>'
        '<p>Это пример расчёта стоимости. Возможность выполнить обе операции одним краном уточняют по массе груза, '
        'вылетам в обеих точках, высоте крюка и доступному времени на объекте.</p>'
        '<h3 id="smena-60-t">Когда одна смена 60 т обойдётся дешевле двух выездов</h3>'
        '<p>Например, чиллер можно подать с полуприцепа прямо на раму. Для этого варианта в проекте предусмотрен '
        f'<a href="/avtokrany/60-tonn/">автокран 60 т</a>. Ориентир за одну смену — {money(rates[60])}. '
        f'Разница со сменами 25 и 50 т из примера выше — {money(unload + lift - rates[60], estimate=True)} '
        'в пользу прямого подъёма до учёта подачи и доплат.</p>'
        f'<p>Если подача и доплаты за прямой подъём окажутся на {money(unload + lift - rates[60], estimate=True)} '
        'дороже, чем за два выезда вместе, итоговые суммы сравняются. '
        'Сопоставьте подачу и возврат всех машин, <a href="/avtokrany/60-tonn/#dostavka-protivovesa">перевозку противовеса</a>, '
        'сборку гуська и ожидание полуприцепа. Уточните одинаковые условия по НДС. '
        'Для прямой подачи проверьте, готова ли рама к моменту прибытия груза.</p>'
    )


def equipment_budget(roof=False):
    stages = ("Разгрузка на объекте", "Подъём на кровлю") if roof else ("Разгрузка", "Подача на фундамент")
    terms = (
        "Если кран поднимает агрегат с машины прямо на кровлю, заполните только этап подъёма. "
        "Перемещение от места приёмки до рамы согласуйте отдельно."
        if roof else
        "Если кран ставит блок с машины сразу на фундамент, учтите эту смену только один раз. "
        "Для разгрузки на склад и монтажа в разные дни уточните стоимость повторной подачи."
    )
    return (
        '<h3 id="raschet-smen-na-obekte">Как учесть разгрузку и подъём в одной смете</h3>'
        + (roof_shift_examples() if roof else "")
        + f'<p>{terms}</p>'
        f'<p>Расчёт по <a href="/pricing.md" target="_blank" rel="noopener">ставкам КРАН365 от {PRICE_UPDATED_HUMAN} года</a> '
        'показывает стоимость полных смен с крановщиком и топливом. Ставку и длительность смены уточните на дату заказа. '
        'Подачу считаем отдельно по <a href="/geo/moskva/#podacha-tehniki-v-moskve" target="_blank" rel="noopener">въезду в Москве</a> '
        'или <a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta" target="_blank" rel="noopener">маршруту по области</a>. '
        'Ссылки открываются в новой вкладке. Для <a href="/avtokrany/16-tonn/" target="_blank" rel="noopener">16 т</a> и '
        '<a href="/avtokrany/200-tonn/#podacha-komplekta-200-t" target="_blank" rel="noopener">200 т с доставкой комплекта</a> '
        'цену запрашивайте у диспетчера.</p>'
        + stage_calculator([t for t, rate in AVTOKRAN if rate], stages)
        + (roof_access.compare_visits(dict(AVTOKRAN), PRICE_UPDATED_HUMAN) if roof else "")
        + ('<p><a href="#order">Запросить смету с подачей и оснасткой</a></p>' if roof else "")
    )


def ktp_schedule_html():
    fields = [
        ("Грузовое место", "Блок или отдельный трансформатор"),
        ("Масса одного места, т", "По ведомости поставки"),
        ("Количество, шт.", "1"),
        ("Комплектация блока", "Трансформатор внутри или отдельно"),
        ("Габариты, мм", "Длина × ширина × высота"),
        ("Оснастка и её масса, т", "По проекту, если известна"),
        ("Вылет при заборе, м", "От оси вращения"),
        ("Вылет при установке, м", "До точки установки"),
        ("Высота установки, м", "Отметка по проекту"),
        ("Маршрут и время", "С машины на фундамент, дата поставки"),
    ]
    return (
        '<h2 id="vedomost">Ведомость для разгрузки и монтажа КТП</h2>'
        '<p>Укажите массу каждого грузового места в тоннах. Если трансформатор уже входит в массу блока, '
        'достаточно одной строки с указанием комплектации. Для отдельной поставки добавьте строку с массой и точками '
        'подъёма трансформатора. Передайте данные оснастки отдельно от массы блока.</p>'
        + schedule_form_html(fields)
    )


def steel_schedule_html():
    fields = [
        ("Элемент и марка", "Колонна К1"),
        ("Количество, шт.", "4"),
        ("Масса одного элемента, т", "По чертежу"),
        ("Масса оснастки, т", "Если известна"),
        ("Габариты Д × Ш × В, м", "Размеры одной детали"),
        ("Высота приёмки, м", "По проекту"),
        ("Откуда забрать", "С машины, ворота 2"),
        ("Куда установить", "Ось А, ряд 3"),
        ("Вылет при заборе, м", "Если известен"),
        ("Вылет при установке, м", "Если известен"),
        ("Этап и время подачи", "Вторая партия, к 13:00"),
        ("Стоянка и препятствия", "Отметьте также на плане"),
    ]
    return """
    <h2 id="vedomost">Ведомость подъёмов для расчёта аренды</h2>
    <p>Запишите отдельной строкой каждую группу одинаковых элементов с одним маршрутом подачи.
    Если меняется стоянка крана, вылет или место приёмки, добавьте строку даже для той же марки.
    Неизвестные значения оставьте пустыми. Для проверки приложите к сообщению схему объекта.</p>
    <p>Ведомость нужна для предварительной сметы. Машину и условия подъёма проверяют по проекту
    и характеристикам крана. <a href="/blog/montazh-metallokonstrukciy-avtokranom/#primer-vedomosti" target="_blank" rel="noopener">Пример для колонн и ферм (в новой вкладке)</a>.</p>
    """ + schedule_form_html(fields, columns=True)


def schedule_form_html(fields, columns=False):
    inputs = [
        f'<label class="field"><span style="font-weight:600;font-size:.9rem">{esc(name)}</span>'
        f'<input class="input" maxlength="100" placeholder="{esc(example)}"></label>'
        for name, example in fields
    ]
    preset = """<div style="margin:12px 0" data-columns>
        <p>Два ряда колонн и фермы? Начните с трёх строк и впишите свои марки, количество и места приёмки. Сами числа из примера не переносятся.</p>
        <button type="button" class="btn btn--ghost" style="white-space:normal;height:auto;max-width:100%" data-add-columns>Добавить две строки «Колонна» и одну «Ферма»</button>
      </div>""" if columns else ""
    return f"""<div id="steel-list" class="price-terms" hidden>{preset}
      <p>Позиции добавятся в заявку. Перед уходом со страницы сохраните CSV.
      Для пустого шаблона скачайте файл до заполнения.</p>
      <template>
        <fieldset style="min-width:0;padding:0 0 16px;border:0;border-bottom:1px solid var(--line);margin:16px 0">
          <legend style="font-weight:700;margin-bottom:10px"></legend>
          <div class="price-terms__cols">{"".join(inputs[:4])}</div>
          <details>
            <summary style="cursor:pointer;font-weight:600;padding:14px 0">Размеры, вылеты и время подачи</summary>
            <div class="price-terms__cols">{"".join(inputs[4:])}</div>
          </details>
          <button type="button" class="btn btn--ghost" style="margin-top:10px">Убрать строку</button>
        </fieldset>
      </template>
      <div data-rows></div>
      <div style="display:flex;flex-wrap:wrap;gap:8px">
        <button type="button" class="btn btn--primary" data-add>Добавить строку</button>
        <button type="button" class="btn btn--ghost" data-save>Скачать CSV</button>
        <button type="button" class="btn btn--ghost" data-undo hidden>Вернуть строку</button>
      </div>
      <p role="status" data-summary></p>
      <a href="#order">К заявке на расчёт</a>
    </div>
    <script defer src="/assets/steel-list.js?v=3"></script>"""


# Блоки для первичного расчёта идут до подробного описания услуги.
TASK_TOP_BLOCK = {
    "montazh-angara": steel_schedule_html,
    "montazh-metallokonstrukciy": steel_schedule_html,
    "vyvoz-snega": snow_price_html,
    "vyvoz-grunta": haul_price_html,
    "podem-na-kryshu": roof_chiller_lift_html,
}


def task_prose(slug, tech, faqs, rod=None, skip_intro0=False):
    """Уникальный текст страницы услуги. Ось — ход самой работы:
    этапы, что готовит заказчик, где ошибаются, из чего складывается цена.

    rod — название услуги в родительном падеже («вывоза снега»): подставляется в
    заголовки разделов, чтобы каждый H2 называл услугу по имени, а не «работа» —
    фрагмент под таким заголовком понятен и без остальной страницы."""
    d = TASKS_DATA[slug]
    out = ""
    # intro иногда намеренно содержит доверенную ссылку <a href="..."> на другую
    # страницу услуги (например uborka-snega-mtz → vyvoz-snega) — тот же приём,
    # что в faq_html()/cat_deepdive_html()/task_deepdive_html(), иначе esc()
    # превращает такую ссылку в видимый текст "<a href=...>" на странице.
    for p in (d["intro"][1:] if skip_intro0 else d["intro"]):
        out += "<p>%s</p>" % (p if "<a " in p else esc(p))

    if slug in {"montazh-angara", "montazh-metallokonstrukciy"}:
        suffix = "angara" if slug == "montazh-angara" else "metallokonstruktsiy"
        out += (f'<p><a href="#ot-chego-zavisit-stoimost-montazha-{suffix}">Сравнить стоимость смен для кранов 25, 32 и 50 т</a>. '
                'Укажите срок вышки отдельно, если после отъезда крана бригада продолжит монтаж. '
                '<a href="#vedomost">Заполнить ведомость подъёмов</a>.</p>')
    if slug in TASK_TOP_BLOCK:
        out += TASK_TOP_BLOCK[slug]()

    out += task_deepdive_html(slug)

    of = (" " + esc(rod)) if rod else ""
    project_lift = slug in PROJECT_LIFT_TASKS
    stages_heading = "Как согласуем работы" if project_lift else ("Этапы" + of if rod else "Как проходит работа")
    stages_lead = "" if project_lift else "<p>Работа по этому заказу разбита на этапы, и всего их %d по порядку:</p>" % len(d["stages"])
    out += "<h2>%s</h2>%s<ol>%s</ol>" % (
        stages_heading, stages_lead, "".join("<li>%s</li>" % esc(x) for x in d["stages"]))

    needs_lead = "" if project_lift else "<p>Со стороны заказчика нужно подготовить несколько пунктов, их %d:</p>" % len(d["need"])
    out += "<h2>Что подготовить заказчику%s</h2>%s<ul>%s</ul>" % (
        (" для" + of) if rod else "", needs_lead, "".join("<li>%s</li>" % esc(x) for x in d["need"]))

    mistakes_lead = "" if project_lift else "По опыту КРАН365, при заказе%s чаще всего ошибаются в одном. " % of
    if slug in {"montazh-angara", "montazh-metallokonstrukciy"}:
        anchor = "angara" if slug == "montazh-angara" else "metallokonstruktsiy"
        out += f'<h2 id="gde-oshibayutsya-pri-zakaze-montazha-{anchor}">Частые ошибки при заказе крана для{of}</h2><p>{esc(d["mistake"])}</p>'
    else:
        out += "<h2>Где ошибаются при заказе%s</h2><p>%s%s</p>" % (of, mistakes_lead, esc(d["mistake"]))

    out += "<h2>Какая техника нужна%s</h2>" % ((" для" + of) if rod else "")
    tech_lead = "Техника для расчёта:" if slug == "takelazhnye-raboty" else "Под эту задачу КРАН365 обычно подаёт"
    steel = slug in {"montazh-metallokonstrukciy", "montazh-angara"}
    tech_label = f'<a href="/avtokrany/">{esc(tech)}</a>' if steel or slug == "podem-na-kryshu" else esc(tech)
    out += "<p>%s <b>%s</b>. %s</p>" % (
        tech_lead, tech_label,
        esc(TASK_TECH_NOTE.get(slug, "Точный выбор зависит от массы груза, высоты подъёма и подъезда "
                                     "к объекту — подберём бесплатно по фото или чертежу.")))

    if not steel:
        out += "<h2>От чего зависит стоимость%s</h2>" % of
    if steel:
        out += steel_budget_html(slug, d["price"])
        if slug == "montazh-metallokonstrukciy":
            out += ('<p><a href="/blog/montazh-metallokonstrukciy-avtokranom/#dva-grafika-montazha">'
                    'Пример сметы на две смены для четырёх колонн и двух ферм</a>. '
                    'В заявке можно попросить сравнить два выезда с ночной стоянкой крана.</p>')
    elif slug == "demontazh-zdaniy":
        out += ('<p>Демонтаж рассчитываем по смете для конкретного здания. Ставка за смену одного экскаватора '
                'покрывает только работу этой машины на согласованных условиях. Отдельно уточните стоимость навесного '
                'оборудования, погрузки, вывоза и приёма отходов.</p>'
                '<p><a href="/uslugi/#smeta-na-tehniku">Сравнить затраты на смены экскаватора и самосвалов</a>.</p>')
    elif slug in {"ustanovka-stolbov", "uborka-snega-mtz"}:
        out += (f'<p>{d["price"]}</p>'
                f'<p>Ориентир опубликован {PRICE_UPDATED_HUMAN} года. '
                '<a href="/uslugi/#smeta-na-tehniku">Рассчитать смены техники для объекта</a>.</p>')
    elif slug == "razgruzka-fur":
        out += ('<h3>Разгрузка барабанов с кабелем</h3>'
                '<p>Укажите, сколько барабанов прибудет в каждой фуре и какие нужно поставить на стойки для размотки. '
                'В <a href="/blog/razgruzka-kabelnogo-barabana-avtokranom/#vedomost-barabanov">расчёте массы кабельных барабанов</a> '
                'можно сгруппировать одинаковые грузы и перенести ведомость в заявку на кран.</p>')
        out += ('<h3 id="fbs-s-koles">Разгрузка ФБС с фуры на фундамент</h3>'
                '<p>Если блоки разных марок приезжают одной машиной, сверьте порядок выгрузки с планом укладки. '
                'Запишите отдельно, сколько блоков можно сразу поставить на место, а сколько придётся переложить на площадку. '
                'Во втором случае эти блоки потребуется поднять ещё раз.</p>'
                '<p>Если нужен кран только для выгрузки, <a href="/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/#mass-stage">выберите разгрузку без монтажа</a>. '
                'Для 20 блоков при поштучной выгрузке на площадку это 20 подъёмов. Укладку в другой день можно рассчитать отдельно.</p>'
                '<p>Перед заказом <a href="/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/#prostoy-fur">сравните доплату за ожидание двух фур и расходы на повторный выезд автокрана</a>. '
                'Запросите у перевозчика время на разгрузку для каждой машины и правило округления неполного часа.</p>')
        out += ('<h3 id="smena-25-t">Сколько стоит смена автокрана для разгрузки фуры?</h3>'
                '<p>Если по массе самого тяжёлого места и вылету подходит '
                '<a href="/avtokrany/25-tonn/">дорожный автокран 25 т</a>, '
                f'8 часов с машинистом и топливом стоят {money(shifts.PRICES[shifts.CRANE], estimate=True)}. '
                'Подачу рассчитываем отдельно по адресу. '
                'Чтобы оценить, хватит ли одной смены, укажите число подъёмов и время прибытия каждой машины.</p>')
        out += ('<p>Нужно снять с платформы сам контейнер? '
                '<a href="/uslugi/razgruzka-konteynerov/">Рассчитайте установку контейнера 20 или 40 футов автокраном</a>. '
                'Для расчёта укажите фактическую массу и расстояние до места установки.</p>')
        out += ('<h3 id="vezd-na-sklad">Как согласовать разгрузку на складе в Подмосковье</h3>'
                '<ul><li>Если фура приедет раньше, чем освободят док, '
                '<a href="/geo/chekhov/#sklad">укажите время приёмки груза на складе в Чехове</a>.</li>'
                '<li>Если на территории несколько КПП, '
                '<a href="/geo/solnechnogorsk/#esipovo">выберите въезд для каждой машины в Есипове</a>.</li>'
                '<li>Если к фуре можно подъехать с двух сторон, '
                '<a href="/geo/zhukovskiy/#dve-stoyanki">сравните две стоянки автокрана 25 т у дока в Жуковском</a>.</li>'
                '<li>Если склад берёт на себя часть работ, '
                '<a href="/geo/moskovskaya-oblast/#orehovo-zuevo">уточните, нужен ли автокран для разгрузки в Орехово-Зуеве</a> '
                'или только для подъёма после приёмки.</li>'
                '<li>Если в накладной только Индустриальная, вл. 4, '
                '<a href="/geo/stupino/#industrialnaya">уточните, в Ступино или Шматово направить автокран</a>.</li></ul>')
        out += ('<p>Для <a href="/manipulyatory/3-tonn/">манипулятора со стрелой класса 3 т</a> опубликован '
                'ориентир <strong>%s за смену с оператором и топливом</strong>. %s</p>'
                % (money(dict(MANIP)[3], estimate=True), d["price"]))
        out += price_terms(estimate=True)
    else:
        out += "<p>Стоимость%s КРАН365 считает по нескольким факторам. %s</p>" % (of, d["price"])

    if slug == "podem-na-kryshu":
        out += equipment_budget(roof=True)

    if slug == "montazh-metallokonstrukciy":
        out += steel_example.unit_price(dict(AVTOKRAN))
        out += ('<h3 id="smeta-po-etapam">Как сравнить две сметы на монтаж колонн и ферм</h3>'
                '<p>Даже при одинаковой массе каркаса цена может отличаться. Например, в одном предложении '
                'колонны уже лежат на площадке, а в другом кран сначала разгружает машины. '
                'Сравните, какие операции заложены в каждую смену.</p>')
        out += spec_table([
            ("Подача", "Адрес въезда, число выездов и повторная подача между партиями."),
            ("Время крана", "Смены по этапам, перестановки, ожидание поставки и переработка."),
            ("Разгрузка и монтаж", "Кто разгружает машины, стропит, принимает и крепит элементы. Какие работы оплачиваются отдельно."),
            ("Оснастка и документы", "Кто предоставляет оснастку, организует доставку противовеса и готовит документацию."),
        ], ["Строка сметы", "Что сопоставить"])
        out += ('<p>В <a href="https://yellty.ru/zakazy/avtokran-moskva-0872f541">заявке на Yellty от 5 декабря 2026 года</a> '
                'для монтажа металлоконструкций в <a href="/geo/domodedovo/">Домодедово</a> искали '
                '<a href="/avtokrany/32-tonn/">автокран 32 т</a> на одну смену к 08:00. '
                'Это пример стороннего запроса с договорной ценой. Для проверки класса крана и расчёта подачи '
                'нужны ещё ведомость элементов, схема стоянок и график поставок.</p>')

    if slug == "razgruzka-fur":
        out += (f'<p>Для временной дороги <a href="{road_slabs.URL}#s-koles">сравните укладку дорожных плит с колёс '
                'и через штабель</a>. Посчитайте, сколько раз придётся поднять каждую плиту до установки на основание.</p>')
    out += mo_city_examples.related_estimate(slug)
    out += winter_platform.context(slug)
    # Заголовок FAQ оставлен без названия услуги: для «Частые вопросы о …» нужен
    # предложный падеж, а в TASKS хранится только родительный.
    out += "<h2>Частые вопросы</h2>%s" % faq_html(faqs)

    src = TASK_SOURCES.get(slug)
    if src:
        out += editorial_sources_html(src["checked"], src["sources"])
    return out


# Источники для страниц услуг — тот же формат, что у статей блога (BLOG_EXTRA).
# Только документы, на которые страница ссылается в тексте; ссылка проверена поиском
# в указанную дату. Пусто для услуг, где внешних нормативных ссылок в тексте нет.
STEEL_INSTALLATION_SOURCES = {
    "checked": "12.12.2026",
    "sources": [
        ("СП 70.13330.2012, раздел 4.1 — документы и организация монтажа стальных конструкций",
         "https://www.kontur-extern.ru/info/normativ/document/9/500238-svod-pravil-aktualizirovannaya-redaktsiya-snip-3-03-01-87-nesushchie-i-ograzhdayushchie"),
        ("ФНП Ростехнадзора, пункт 98 — ППР и технологические карты для работ в сфере действия правил",
         "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
    ],
}

TASK_SOURCES = {
    "vyvoz-snega": {
        "checked": "27.09.2026",
        "sources": [
            ("ГОСТ Р 50597-2017 «Дороги автомобильные и улицы. Требования к эксплуатационному состоянию» — "
             "допустимая толщина рыхлого снега и сроки его устранения",
             "https://docs.cntd.ru/document/1200147085"),
        ],
    },
    "montazh-angara": STEEL_INSTALLATION_SOURCES,
    "montazh-metallokonstrukciy": STEEL_INSTALLATION_SOURCES,
    "takelazhnye-raboty": {
        "checked": "12.12.2026",
        "sources": [
            ("Руководство Haas VF-7SSZT/50 — маршрут и подготовка места установки станка",
             "https://haascnc.com/pre-install-guide/vf-7sszt-50"),
            ("Правила охраны труда при погрузке и разгрузке, пункты 37–38 — схема и данные изготовителя",
             "https://www.consultant.ru/document/cons_doc_LAW_370924/ad1dc57942269ca2c26ba410d6c4d03ba00cdfd8/"),
        ],
    },
    "ustanovka-septika": {
        "checked": "12.12.2026",
        "sources": [
            ("ФНП Ростехнадзора, пункты 108–111 — основание, опоры и установка крана у откоса при применимости правил",
             "https://www.consultant.ru/document/cons_doc_LAW_373321/f7815d9c6eac8483e35e0b74950da570d45ad998/"),
        ],
    },
    "demontazh-zdaniy": {
        "checked": "27.09.2026",
        "sources": [
            ("ГрК РФ, ст. 55.31 — осуществление сноса объекта капитального строительства "
             "(проект организации работ по сносу как обязательный документ)",
             "https://www.consultant.ru/document/cons_doc_LAW_51040/00bde8c90dadbd124e5d991aea7c4c0eec011ef8/"),
            ("СП 325.1325800.2017 «Здания и сооружения. Правила производства работ при демонтаже и утилизации»",
             "https://docs.cntd.ru/document/556794137"),
        ],
    },
}


# Контекстная ссылка из статьи блога на коммерческую страницу того же запроса.
# Вставляется после основного текста, перед FAQ. Факты — со страницы-получателя.
BLOG_CROSSLINK = {
    "arenda-avtokrana-50-tonn": (
        '<p>Опубликованный ориентир за смену и параметры заводских примеров '
        'собраны в <a href="/avtokrany/50-tonn/">карточке аренды автокрана 50 тонн</a>. '
        'Стоимость подачи и доступность техники подтверждаем после заявки.</p>'),
}

ROOF_GUIDES = {
    "montazh-kryshnogo-ventilyatora-avtokranom",
    "podem-ventilyacionnoy-ustanovki-avtokranom",
    "razgruzka-chillera-avtokranom",
}

BLOG_CREW_DOCUMENTS = {"stropalshik-i-takelazh", "dokumenty-na-avtokran-chto-proverit-pered-arendoy"}
BLOG_SITE_ORDERS = {
    "arenda-krana-bez-ekipazha": (
        "Срок и график аренды с машинистом", "Например, 2 смены в разные дни",
        'В заявке на автокран с машинистом укажите место работ, груз и даты. Если кран нужен на несколько дней, '
        'сообщите, можно ли оставить машину на объекте.'),
    "paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora": (
        "Ограничения на пути во двор", "Ширина и высота арки, место поворота",
        'Для сравнения двух вариантов укажите размеры самого узкого проезда, где стоит машина с грузом и куда его нужно подать. '
        'Если масса или вылет пока неизвестны, оставьте соответствующее поле пустым.'),
    "opasnaya-zona-raboty-krana-raschet-ograzhdenie": (
        "Что находится рядом с местом подъёма", "Например, тротуар и въезд в паркинг",
        'Для расчёта аренды укажите, откуда и куда нужно переместить груз. Опишите проходы и проезды рядом с площадкой. '
        'Сравните <a href="/avtokrany/#skolko-stoit-smena-avtokrana-v-moskve-i-oblasti">цены за смену</a> '
        'и уточните условия подачи <a href="/geo/moskva/#podacha-tehniki-v-moskve">в Москве</a> '
        'или <a href="/geo/moskovskaya-oblast/#raschet-za-mkad">за МКАД</a>.'),
    "kran-u-lep-ohrannaya-zona": (
        "Сведения о ЛЭП из документов", "Например, есть схема участка с линией",
        'В заявке укажите массу груза и отметьте, есть ли у вас схема участка с ЛЭП. Если сведений о линии пока нет, так и напишите. '
        'Расходы на подачу можно оценить отдельно для <a href="/geo/moskva/#tehnika-i-tseny">Москвы</a> '
        'и <a href="/geo/moskovskaya-oblast/#raschet-za-mkad">Московской области</a>.'),
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": (
        "Ограничения на въезде и во дворе", "Например, арка на въезде, узкий поворот",
        'Для предварительного подбора укажите массу груза и известные размеры въезда. Если на участке есть арка, напишите её высоту и ширину. '
        'Сравните <a href="/avtokrany/#gabarity-avtokrana-dlya-vezda-i-ustanovki">габариты автокранов</a> '
        'и проверьте условия подачи <a href="/geo/moskva/#mestnaya-osobennost">во двор в Москве</a> '
        'или <a href="/geo/moskovskaya-oblast/#kak-proveryaem-marshrut-i-platnye-uchastki">на объект в области</a>.'),
}


def site_order_fields(doc, label, example):
    doc = moscow_quote.add_location_fields(doc, area=False)
    marker = '<div class="hp" aria-hidden="true">'
    if doc.count(marker) != 1:
        raise ValueError("Проверьте форму заявки на объект")
    field = (f'<div class="field" style="margin-top:12px"><label for="f-site-detail">{label}</label>'
             f'<input class="input" id="f-site-detail" name="site-detail" type="text" '
             f'data-lift-detail="{label}" placeholder="{example}"></div>')
    doc = doc.replace(marker, field + marker).replace("Например, разгрузить фуру", "Например, поднять блок 2 т на крышу")
    return re.sub(r'/assets/app\.js\?v=\d+(?:&(?:amp;)?calc=\d+)?', '/assets/app.js?v=17', doc)


BLOG_LIFT_GUIDES = ROOF_GUIDES | BLOG_CREW_DOCUMENTS | {
    "montazh-lestnichnyh-marshey-kranom",
    "arenda-avtokrana-50-tonn",
    "kak-vybrat-avtokran", "skolko-stoit-arenda-krana", "arenda-na-mesyac",
    "montazh-metallokonstrukciy-avtokranom",
    "kran-dlya-montazha-angara",
    "montazh-ktp-kranom",
    "montazh-vitrazhey-ferm-stenovyh-paneley-kranom-fnp-461-p-163",
    "kran-dlya-montazha-kns",
    "skolko-vesit-blok-fbs-kakoy-kran-nuzhen",
    "skolko-vesit-bortovoy-kamen-kakoy-kran-nuzhen",
    "razgruzka-plit-perekrytiya-kranom",
    "skolko-vesit-plita-perekrytiya-pk-kakoy-kran-nuzhen",
    "avtokran-25-ili-32-tonny",
    "avtokran-32-ili-50-tonn-chto-vybrat",
    "gruzovaya-harakteristika-avtokrana",
}

BLOG_COVERS = {
    'razgruzka-dvuh-fur-za-smenu-avtokrana': ('/assets/img/avtokran-kamaz-galichanin.jpg', 1400, 933, 'Автокран «Галичанин» на шасси КАМАЗ', 'Для расчёта нужны два времени прибытия и крайний срок выезда крана.'),
    'avtovyshka-dlya-remonta-dymohoda': ('/assets/img/avtovyshka-s-pustoy-lyulkoy-moskva.jpg', 1400, 933, 'Автовышка на улице у фонарного столба', 'Если вышка останется на улице, укажите расстояние от места стоянки до забора и от забора до дома.'),
    'vylet-avtovyshki-18-metrov-nagruzka-v-lyulke': ('/assets/img/avtovyshka-s-pustoy-lyulkoy-moskva.jpg', 1400, 933, 'Автовышка на улице у фонарного столба', 'Пришлите фотографию, где одновременно видно место стоянки, опору и кронштейн светильника.'),
    'kran-vyshka-dlya-zameny-vyveski': ('/assets/img/avtovyshka-s-pustoy-lyulkoy-moskva.jpg', 1400, 933, 'Автовышка с пустой рабочей люлькой', 'Для подбора вышки укажите общий вес бригады, инструмента и материалов в люльке.'),
    'avtovyshka-na-dva-chasa-dlya-vyveski': ('/assets/img/avtovyshka-s-pustoy-lyulkoy-moskva.jpg', 1400, 933, 'Автовышка с люлькой', 'Уточните, с какого момента начинается оплата времени у магазина.'),
    **{slug: ("/assets/img/avtokran-podacha-konstrukciy-na-krovlyu.jpg", 1400, 1050,
              "Автокран с поднятой стрелой у многоэтажного здания", caption)
       for slug, caption in {
           "montazh-kryshnogo-ventilyatora-avtokranom": "Для заказа отметьте на плане стоянку крана и монтажный стакан вентилятора.",
           "podem-ventilyacionnoy-ustanovki-avtokranom": "На схеме подачи секций обозначьте положение крана и точки приёмки на крыше.",
           "razgruzka-chillera-avtokranom": "Разгрузку у здания и подъём агрегата на кровлю оценивают по разным точкам приёмки.",
       }.items()},
    "opasnaya-zona-raboty-krana-raschet-ograzhdenie": (
        "/assets/img/crane-truck-street.jpg", 1400, 933,
        "Автокран со сложенной стрелой на открытой площадке",
        "Для ограждения рабочей зоны на схеме отмечают стоянку крана и путь груза.",
    ),
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": (
        "/assets/img/avtokran-podacha-konstrukciy-na-krovlyu.jpg", 1400, 1050,
        "Автокран с поднятой стрелой рядом с многоэтажным зданием",
        "При работе рядом со зданием на схеме отмечают кран, препятствия и точки забора и установки груза.",
    ),
    "kran-u-lep-ohrannaya-zona": (
        "/assets/img/crane-construction-1.jpg", 1400, 1050,
        "Стрелы кранов на стройплощадке и провода воздушной линии на переднем плане",
        "Положение проводов и траекторию стрелы фиксируют до начала работ у воздушной линии.",
    ),
    "kak-vybrat-avtokran": (
        "/assets/img/crane-100.jpg", 650, 430,
        "Жёлтый автокран со сложенной телескопической стрелой",
        "Проезд проверяют по габаритам машины в транспортном положении, место установки — по её опорному контуру.",
    ),
    "skolko-stoit-arenda-krana": (
        "/assets/img/crane-truck-street.jpg", 1400, 933,
        "Автокран на колёсном шасси на строительной площадке",
        "Для расчёта подачи укажите адрес и координаты рабочего въезда.",
    ),
    "avtokran-25-ili-32-tonny": (
        "/assets/img/avtokran-kamaz-galichanin.jpg", 1400, 933,
        "Автокран «Галичанин» на шасси КамАЗ",
        "У разных модификаций на одном шасси могут различаться стрела и грузовая характеристика.",
    ),
    "avtokran-32-ili-50-tonn-chto-vybrat": (
        "/assets/img/crane-allterrain-50t.jpg", 1400, 933,
        "Автокран с поднятой стрелой рядом со строящимся зданием",
        "Для подачи груза к зданию указывают высоту установки, рабочий вылет и размеры площадки под опоры.",
    ),
    "gruzovaya-harakteristika-avtokrana": (
        "/assets/img/crane-25.jpg", 650, 430,
        "Автокран «Галичанин» со стрелой в транспортном положении",
        "Маркировка 25 т обозначает паспортный максимум. Допустимую массу на рабочем вылете смотрят в таблице модели.",
    ),
    "podgotovka-ploshchadki": (
        "/assets/img/obj-1.jpg", 1280, 960,
        "Щебёночный подъезд и земляные работы на участке",
        "Подъезд и основание под опоры проверяют отдельно. Обе точки отмечают на плане площадки.",
    ),
}

ARTICLE_RELATED = {
    tree_platform.SLUG: (
        "vylet-avtovyshki-18-metrov-nagruzka-v-lyulke",
        "rabochiy-lyulki-avtovyshki-udostoverenie",
        "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya",
        "avtovyshka-na-dva-chasa-dlya-vyveski",
        "dogovor-arendy-spectehniki-s-ekipazhem",
        "avtovyshka-dlya-remonta-dymohoda",
        "kran-vyshka-dlya-zameny-vyveski",
        "podgotovka-ploshchadki",
    ),
    "kak-vybrat-avtokran": (
        "avtokran-32-ili-50-tonn-chto-vybrat", "kran-ili-manipulyator", "podgotovka-ploshchadki",
        "skolko-stoit-arenda-krana", "dokumenty-na-avtokran-chto-proverit-pered-arendoy",
    ),
    "skolko-stoit-arenda-krana": (
        "arenda-na-mesyac", "prostoy-tehniki-na-obekte-kto-platit",
        "dogovor-arendy-spectehniki-s-ekipazhem", "kak-vybrat-avtokran",
    ),
    "avtokran-25-ili-32-tonny": (
        "avtokran-16-ili-25-tonn", "podgotovka-ploshchadki",
        "skolko-stoit-arenda-krana", "dokumenty-na-avtokran-chto-proverit-pered-arendoy",
    ),
    "arenda-avtokrana-50-tonn": (
        "avtokran-32-ili-50-tonn-chto-vybrat", "gruzovaya-harakteristika-avtokrana",
        "podgotovka-ploshchadki", "skolko-stoit-arenda-krana",
        "dokumenty-na-avtokran-chto-proverit-pered-arendoy",
    ),
    "avtokran-32-ili-50-tonn-chto-vybrat": (
        "podgotovka-ploshchadki", "skolko-stoit-arenda-krana",
        "dokumenty-na-avtokran-chto-proverit-pered-arendoy",
    ),
    "kran-v-stesnennyh-usloviyah-ppr-koordinatnaya-zashchita": (
        "podgotovka-ploshchadki", "paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora",
        "razreshenie-na-rabotu-krana-moskva", "ppr-na-kran-kto-sostavlyaet",
    ),
}

# Контекстная ссылка на гео-странице РФ: только там, где по запросам Search Console
# читателю нужен именно этот класс техники (Красноярск, 10.10.2026: «аренда башенных
# кранов в красноярске» — 16 показов за 28 дней при том, что башенный кран на странице
# не упоминался). Вставляется после списка типовых объектов.
GEO_RF_CROSSLINK = {
    "krasnoyarsk": (
        '<p>Под многоэтажную жилую застройку в Красноярске на весь срок монтажа коробки берут не автокран '
        'посменно, а <a href="/bashennye-krany/">аренду башенного крана</a>: через партнёрскую сеть региона '
        'КРАН365 подбирает и согласует его так же, как автокран, с подтверждением наличия на дату.</p>'),
}

# Контекстные ссылки с точным анкором на страницы, которые уже стоят близко к топу
# выдачи. Только там, где читателю по смыслу нужен именно этот класс техники;
# формулировки опираются на факты из самих страниц-получателей.
CAT_CROSSLINK = {
    "mostovye-krany": (
        '<p>Для площадки с наземным крановым путём сравните условия '
        '<a href="/kozlovye-krany/">аренды козлового крана</a>. '
        'Пролёт и высоту подъёма определяют по объекту и паспорту машины.</p>'),
    "kran-balki-konsolnye-krany": (
        '<p>Для открытой площадки с наземным рельсовым путём можно рассмотреть '
        '<a href="/kozlovye-krany/">аренду козлового крана</a>. '
        'Модель подбирают по параметрам пути, пролёту, высоте подъёма и массе груза.</p>'),
    "samomontiruyushchiesya-bashennye-krany": (
        '<p>Сравните обозначения и способы монтажа в разделе '
        '<a href="/bystromontiruemye-bashennye-krany/">быстромонтируемых башенных кранов</a>.</p>'),
    "bashennye-krany": (
        '<p>Если проекту подходит компактная установка, посмотрите примеры '
        '<a href="/samomontiruyushchiesya-bashennye-krany/">самомонтирующихся башенных кранов</a> '
        'и <a href="/bystromontiruemye-bashennye-krany/">сравнение способов монтажа</a>.</p>'),
}


def grove_grt655_access_html():
    dimensions = spec_table([
        ("Ширина по стандартным шинам", "3,079 м"),
        ("Ширина по узким шинам", "2,938 м"),
        ("Ширина рамы", "2,990 м"),
        ("Поперечное расстояние между осями втянутых опор", "2,790 м"),
        ("Поперечное расстояние между осями опор в промежуточном положении", "4,799 м"),
        ("Поперечное расстояние между осями полностью выдвинутых опор", "6,809 м"),
    ], ["Что показывает чертёж", "Заводской размер"])
    guide = "https://www.manitowoc.com/sites/default/files/media/divers/file/2020-01/GRT655-655L-Product-Guide-Metric.pdf"
    return (
        '<h2 id="grove-grt655-gabarity-vezda-i-opory">Габариты въезда и место под опоры Grove GRT655</h2>'
        '<p>У пневмоколёсного Grove GRT655 ширина по узким шинам 2,938 м, а рама шириной 2,990 м '
        f'выступает за них. Рама на 4 см шире проёма 2,95 м. <a href="{guide}#page=5">'
        'Чертёж машины, стр. 5</a>.</p>'
        + dimensions +
        f'<p>Размеры опор взяты с <a href="{guide}#page=7">фронтального чертежа, стр. 7</a>. '
        'Место установки проверяют с учётом подпятников, подкладок и препятствий. '
        'Допустимое положение опор и нагрузку проверяют по грузовой характеристике выбранного крана.</p>'
        '<p>Для расчёта сообщите минимальную ширину и высоту въезда, размеры места установки и препятствия на повороте. '
        'Подбор конкретной машины и способ доставки подтверждаем по адресу и дате. '
        '<a href="#order">Указать размеры въезда и площадки</a>.</p>'
    )


def wheel_cost(pneumatic):
    if pneumatic:
        intro = (
            '<h2 id="smena-i-dostavka">Сколько стоит аренда пневмоколёсного крана с доставкой?</h2>'
            '<p>КРАН365 рассчитывает стоимость по смете. Умножьте ставку за смену на число смен и прибавьте '
            'подачу, возврат и разовые работы, если они оплачиваются отдельно. Сравнивайте одинаковые условия '
            'по длительности смены, работе машиниста, топливу и НДС.</p>'
            '<p>Если в проекте указан КС-4361А или КС-5363, впишите полный индекс в поле «Техника и задача» '
            'и уточните, можно ли предложить замену. Наличие конкретной машины проверим на дату работ.</p>'
            '<p><strong>Пример сравнения.</strong> В смете А доставка туда и обратно дороже на 30 000 ₽, '
            'а смена дешевле на 6 000 ₽. При одной смене смета Б выгоднее на 24 000 ₽. '
            'При пяти сменах суммы равны. С шестой смены выгоднее А, если повторных выездов нет. '
            'Это условные разницы для расчёта, а не ставки аренды.</p>')
    else:
        intro = (
            '<h2 id="smena-i-dostavka">Как сравнить сметы на All Terrain с перевозкой противовеса</h2>'
            '<p>Сравните две сметы для одной задачи и одинаковой продолжительности смены. '
            'Уточните, где учтены работа машиниста, топливо и НДС. К стоимости всех смен добавьте '
            'подачу и возврат крана, доставку секций противовеса в обе стороны и сборку, если они оплачиваются отдельно.</p>'
            '<p>Например, кран остаётся на площадке на три смены. Если за все перевозки оборудования в обе стороны '
            'начислили 45 000 ₽ один раз, на смену приходится 15 000 ₽ сверх ставки. '
            'Это пример деления затрат. При повторных рейсах сложите их стоимость за весь срок.</p>')
    return intro + (Path(__file__).parent / 'templates' / 'wheel-quotes.html.inc').read_text(encoding='utf-8').strip()


def wheel_order(doc):
    doc = moscow_quote.add_location_fields(doc, area=False)
    doc = doc.replace('Модель крана (необязательно)', 'Тип или модель для проверки')
    doc = doc.replace('data-lift-detail="Модель крана"', 'data-lift-detail="Тип или модель для проверки"')
    doc = doc.replace('Укажите технику, адрес и дату работ.', 'Заполните известные параметры. Если модели нет в списке, впишите её в поле «Техника и задача».')
    marker = '<label for="f-crane-access">'
    extra = """<label for="f-replacement">Можно предложить аналог?</label>
      <select class="input" id="f-replacement" data-lift-detail="Замена крана">
        <option value="">Уточним при расчёте</option>
        <option>Только модель по проекту</option>
        <option>Можно предложить аналог для согласования</option>
      </select>
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-wheel-size">Габариты груза, м</label>
      <input class="input" id="f-wheel-size" data-lift-detail="Габариты груза (м)" maxlength="80" placeholder="Длина × ширина × высота">
    </div>
    <div class="field" style="margin-top:12px">
      <label for="f-wheel-route">Маршрут на площадке</label>
      <input class="input" id="f-wheel-route" data-lift-detail="Маршрут на площадке" maxlength="240" placeholder="Перемещение с грузом, покрытие, повороты">
    </div>
    <div class="field" style="margin-top:12px">
      """
    assert doc.count(marker) == 1
    doc = doc.replace(marker, extra + marker)
    doc = doc.replace('/assets/app.js?v=9', '/assets/app.js?v=15')
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/wheel-quotes.css?v=1">\n</head>')
    return doc.replace('</body>', '<script src="/assets/wheel-quotes.js?v=1"></script>\n</body>')


def gantry_single_lift(rates):
    """Сопоставление цены смен дорожного крана с отдельной сметой на козловой."""
    rate = rates[25]
    return f"""<h2 id="razovaya-razgruzka">Козловой кран или автокран для разгрузки на складе</h2>
<p>Если нужно один раз снять станок с фуры у ворот, запросите стоимость выезда автокрана и отдельно
<a href="/uslugi/takelazhnye-raboty/">перемещения станка в цех</a>. Для регулярной работы по всей длине склада
уточните пролёт, длину пути и график перемещений. Эти данные нужны для сметы на козловой кран.</p>
<p>Допустим, на открытой площадке есть место для опор, а по массе груза и вылету подходит
<a href="/avtokrany/25-tonn/">дорожный автокран 25 т</a>. КРАН365 считает его работу по {money(rate, estimate=True)}
за 8 часов с машинистом и топливом. Подача отдельно.</p>
<div class="ptable-wrap"><table class="ptable"><thead><tr><th scope="col">График поставок</th>
<th scope="col">Работа автокрана 25 т</th><th scope="col">Что добавить</th></tr></thead><tbody>
<tr><th scope="row">Две фуры за одну смену</th><td>{money(rate, estimate=True)}</td><td>Одна подача, ожидание сверх смены при задержке.</td></tr>
<tr><th scope="row">По одной фуре в два дня, по смене в день</th><td>{money(2 * rate, estimate=True)}</td><td>Два выезда либо стоянка на объекте по согласованию.</td></tr>
</tbody></table></div>
<p>Это стоимость работы автокрана. Для козлового крана сравните за тот же период аренду, подготовку путей, монтаж,
демонтаж и вывоз. В обеих сметах укажите одну и ту же конечную точку, например место установки станка в цехе.</p>
<p><a href="/avtokrany/25-tonn/#autocrane-estimate">Рассчитать смены и подачу автокрана</a> ·
<a href="#order">Запросить смету на козловой кран</a></p>"""



def gantry_template(part):
    return (Path(__file__).parent / "templates" / f"gantry-{part}.html.inc").read_text(encoding="utf-8").rstrip()


def gantry_wheel_load_html():
    wheel_loads = spec_table([
        ("16 м", "160 кН"),
        ("20 м", "200 кН"),
        ("25 м", "210 кН"),
        ("32 м", "210 кН"),
    ], ["Пролёт", "Нагрузка на одно колесо при работе, не более"])
    return (
        '<h2 id="nagruzka-na-koleso-kozlovogo-krana">Нагрузка на рельсы козлового крана 10 т</h2>'
        '<p>У четырёх исполнений ККС‑10 из <a href="https://sptehkran.ru/kran/kozlovoy-kran/10t/">таблицы завода «Техкран»</a> '
        'грузоподъёмность 10 т, высота подъёма 9 м и тип рельса Р65. Таблица относится к режиму 3К (А3). '
        'При пролёте 20 м предельная нагрузка на колесо на 40 кН выше, чем у исполнения с пролётом 16 м.</p>'
        + wheel_loads +
        '<p>Для подбора под готовые пути приложите <a href="#chto-proverit-pri-ispolzovanii-suschestvuyuschih-putey">'
        'схему, паспорт или проект пути</a> с расстоянием между осями рельсов и допустимыми нагрузками. '
        'По проекту проверяем совместимость пути с нагрузками и базой колёс выбранного исполнения. '
        '<a href="#order" data-gantry-choice="rail">Запросить расчёт по существующим путям</a>.</p>'
    )


def cat_deepdive_html(slug):
    """Доп. блок реального контента для категорий (data_cat.py), которые
    Яндекс.Вебмастер 01.09.2026 пометил «малоценная/маловостребованная
    страница» — интро+таблица+FAQ давали ~250-300 слов прозы. Написано
    воркфлоу kran365-thin-page-deepdive через WebSearch, факты перепроверены
    (см. докстринг data_cat_deepdive.py). Пусто, если для слага нет записи."""
    items = CAT_DEEPDIVE.get(slug)
    if not items:
        return ""
    return ("".join("<h2>%s</h2><p>%s</p>" % (esc(h), t if "<a " in t else esc(t)) for h, t in items)
            + CAT_CROSSLINK.get(slug, ""))


# Источники для категорий, где в тексте (cat_deepdive) названа конкретная норма.
# Только реальные нормы, ссылки сверены WebSearch 28.09.2026 (правило №2/№8).
CAT_SOURCES = {
    "avtobetonosmesiteli": {"checked": "2026-09-28", "sources": [
        ("ГОСТ 7473-2010 «Смеси бетонные. Технические условия» — предельная продолжительность транспортирования смеси, docs.cntd.ru",
         "https://docs.cntd.ru/document/1200085075")]},
    "kran-balki-konsolnye-krany": {"checked": "2026-09-28", "sources": [
        ("ГОСТ 34017-2016 «Краны грузоподъёмные. Классификация режимов работы» (классы A1–A8) — docs.cntd.ru",
         "https://docs.cntd.ru/document/1200144610"),
        ("ФНП «Правила безопасности ОПО с подъёмными сооружениями» — приказ Ростехнадзора от 26.11.2020 № 461 (сроки освидетельствования), КонсультантПлюс",
         "https://www.consultant.ru/document/cons_doc_LAW_373321/")]},
    "mostovye-krany": {"checked": "2026-09-28", "sources": [
        ("ГОСТ 34017-2016 «Краны грузоподъёмные. Классификация режимов работы» — docs.cntd.ru",
         "https://docs.cntd.ru/document/1200144610")]},
}


def cat_sources_html(slug):
    """Блок «Источники» для категории, если у слага есть проверенная норма (CAT_SOURCES)."""
    src = CAT_SOURCES.get(slug)
    if not src:
        return ""
    checked = fix_geo2026._fmt(src["checked"])
    return editorial_sources_html(checked, src["sources"])


def task_deepdive_html(slug):
    """То же самое, для услуг (data_tasks.py) — см. cat_deepdive_html()."""
    items = TASK_DEEPDIVE.get(slug)
    if not items:
        return ""
    return "".join("<h2>%s</h2><p>%s</p>" % (esc(h), t if "<a " in t else esc(t)) for h, t in items)


def hub_extra_intro(slug):
    """Уникальный вводный блок хаба: два абзаца плюс практическое замечание."""
    d = HUB_EXTRA[slug]
    out = "".join("<p>%s</p>" % esc(p) for p in d["intro"])
    out += "<h2>Что важно учесть при выборе</h2><p>%s</p>" % esc(d["note"])
    return out


# ---------------------------------------------------------------- SEO: длины сниппета
TITLE_LIMIT = 60      # запас до 65: кириллица шире латиницы в пикселях
DESC_LIMIT  = 155     # верхняя граница, после которой Google обрезает

BRAND = "КРАН365"


def _clean(s):
    """Схлопывает пробелы и убирает повтор гео, если он уже есть в основе."""
    return re.sub(r"\s+", " ", s).strip()



def lc_first(s):
    """Строчная только первая буква — чтобы «Москвы» внутри фразы не превращалось в «москвы»."""
    s = _clean(s)
    return s[:1].lower() + s[1:] if s else s

def seo_title(core, geo=None, extra=None):
    """Собирает title в пределах лимита выдачи.

    core  — обязательная основа («Аренда автокрана 25 тонн»)
    geo   — регион, присоединяется без тире и только если его ещё нет в основе
    extra — уточнение через тире. Можно передать НЕСКОЛЬКО вариантов, от
            длинного к короткому: («цена от 16 300 ₽», «от 16 300 ₽»).
            Берётся первый поместившийся.

    Части, которые не помещаются, не добавляются вовсе — обрывов на полуслове нет.
    Лесенка вариантов нужна там, где уточнение несёт факт, который жалко терять:
    цену из title лучше сократить до «от 16 300 ₽», чем выкинуть совсем — в
    выдаче она работает на клик, а слово «цена» рядом с суммой ничего не добавляет.
    """
    out = _clean(core)
    tail = " | " + BRAND
    if len(out) > TITLE_LIMIT:                     # длинный заголовок статьи
        cut = out[:TITLE_LIMIT - 1]
        out = cut[:cut.rfind(" ")].rstrip(" ,;:—-") + "…"
        return out

    if geo:
        geo = _clean(geo)
        has_geo = ("Москв" in out) or ("Росси" in out)
        if not has_geo and len(out) + 1 + len(geo) + len(tail) <= TITLE_LIMIT:
            out = out + " " + geo

    if extra:
        variants = [extra] if isinstance(extra, str) else list(extra)
        for variant in variants:
            variant = _clean(variant)
            if len(out) + 3 + len(variant) + len(tail) <= TITLE_LIMIT:
                out = out + " — " + variant
                break

    if len(out) + len(tail) <= TITLE_LIMIT:
        out += tail
    return out


def seo_desc(*parts):
    """Собирает description из предложений, пока укладывается в лимит.
    Обрывов на полуслове не бывает: предложение либо входит целиком, либо нет."""
    out = ""
    for p in parts:
        if not p:
            continue
        p = _clean(p)
        if not p.endswith((".", "!", "?")):
            p += "."
        cand = (out + " " + p).strip()
        if len(cand) <= DESC_LIMIT:
            out = cand
        elif not out:                      # первое предложение длиннее лимита
            cut = p[:DESC_LIMIT]
            i = cut.rfind(" ")
            out = cut[:i].rstrip(" ,;:—-") + "…"
    return out


BLOG_FOR_TYPE = {
    "avtokrany":         ("avtokrana-50", "gruzovaya-harakteristika", "kak-vybrat-avtokran"),
    "avtovyshki":        ("avtovyshka", "stropalshik", "podgotovka-ploshchadki"),
    "manipulyatory":     ("manipulyatora", "kran-ili-manipulyator", "razgruzka-fury"),
    "ekskavatory":       ("ekskavatora", "vyvoz-grunta", "podgotovka-ploshchadki"),
    "samosvaly":         ("vyvoz-grunta", "arenda-na-mesyac", "dogovor-arendy"),
    "traly":             ("perevozka-negabarita", "arenda-gusenichnogo", "dogovor-arendy"),
    "gusenichnye-krany": ("arenda-gusenichnogo", "montazh-metallokonstrukciy", "ppr-na-kran"),
    "bashennye-krany":   ("bashennyy-kran", "ppr-na-kran", "razreshenie-na-rabotu"),
}

# Хабовый FAQ — раньше один и тот же блок из 4 вопросов дословно повторялся
# на /avtokrany/, /avtovyshki/, /manipulyatory/, /ekskavatory/, /samosvaly/
# (внешний SEO-аудит, 31.08.2026: 100% совпадение текста и разметки FAQPage).
# Вопросы и ответы здесь — про то, что у каждого вида техники устроено
# по-своему; общие организационные вопросы (ЭДО, минимальный заказ) остались
# только там, где для них есть особенность (иначе смысла разводить нет).
HUB_FAQS = {
  "avtokrany": [
    ("Сколько стоит смена автокрана с оператором?",
     f"Дорожный автокран 25 т в Москве и области стоит {money(shifts.PRICES[shifts.CRANE], estimate=True)} за 8 часов с крановщиком и топливом. "
     f"Ставка КРАН365 на {shifts.DATE_RU} года. Подачу рассчитываем отдельно. Для 6×6 стоимость уточняйте по адресу и дате."),
    ("Какой автокран заказать, если груз весит 14 тонн?",
     "По одной массе груза класс крана выбрать нельзя. Уточните массу вместе с оснасткой, вылет при заборе и установке, "
     "высоту подъёма и место для опор. В форме КРАН365 выберите «Груз без оснастки 14 т». "
     "Диспетчер проверит доступные машины по грузовым характеристикам. Стоимость уточним по адресу и дате."),
    ("Можно ли заказать автокран на несколько часов?",
     'КРАН365 уточняет возможность короткого заказа по адресу, дате и задаче. В заявке укажите, '
     'когда груз будет готов и сколько часов кран нужен на площадке. В смете согласуем минимальное оплачиваемое время, '
     'начало отсчёта смены и учёт подачи. <a href="/blog/skolko-stoit-arenda-krana/#minimalnyy-zakaz-i-pererabotka">Как учитывают минимальный заказ и переработку</a>.'),
    ("Как понять, какая грузоподъёмность нужна?", "Сообщите массу груза и оснастки, высоту подъёма и рабочий вылет. "
     "Подходящую модель проверяем по её грузовой характеристике, а смету рассчитываем по адресу и задаче. "
     "На страницах тоннажей можно сравнить опубликованные ориентиры за смену."),
    ("Какой автокран рассмотреть для груза 5 т на вылете 20 м?",
     'Для общей массы 5 т с подвеской и оснасткой можно рассмотреть Liebherr LTM 1070-4.2 со стрелой 39,7 м: '
     'на вылете 20 м таблица даёт 6,0 т с противовесом 14,5 т. У Grove GMK3050-1 со стрелой 38 м и '
     'противовесом 11,6 т в <a href="#primery-gruzopodyomnosti-na-rabochem-vylete">сравниваемой конфигурации</a> '
     'табличная нагрузка 4,1 т. Для подъёма проверяем высоту, опоры и всю траекторию груза.'),
    ("Нужен ли пропуск для въезда в Москву?", 'Требования к въезду проверяем по категории, разрешённой массе и маршруту конкретной машины. '
     'Сообщите адрес объекта при заказе. Порядок проверки собрали в <a href="/blog/propusk-avtokrana-v-moskvu-mkad-ttk/">разборе пропусков для автокрана в Москве</a>.'),
    ("Такелажники и стропы — отдельно?", "При заказе сообщите, есть ли у вас стропальщик и оснастка под этот груз. КРАН365 согласует, какие стропы, приспособления и услуги специалистов понадобятся и как учесть их в смете."),
    ("Как заказать автокран на сегодня или завтра?", 'Позвоните и сообщите адрес, желаемое время, массу груза и вылет. '
     'Диспетчер проверит наличие подходящей машины, маршрут и условия въезда. '
     '<a href="/blog/avtokran-srochno-segodnya-moskva/">Какие данные ускоряют проверку срочной подачи</a>.'),
    ("Можно ли взять автокран с водителем?", "Да, автокран подбираем с крановщиком. "
     "Стропальщиков и оснастку уточняем отдельно при расчёте заявки."),
  ],
  "avtovyshki": [
    ("Можно ли арендовать автовышку на несколько часов?", "Укажите адрес, дату и время работ. КРАН365 проверит возможность короткого заказа и уточнит минимальную оплату с подачей. Опубликованные ставки относятся к смене, почасовую стоимость согласуем отдельно."),
    ("Как выбрать телескопическую или коленчатую автовышку?", "КРАН365 сравнит доступ к рабочей точке по диаграмме выбранной модели. Пришлите высоту, расстояние по горизонтали и фото препятствий между машиной и местом работ."),
    ("Как проверить нагрузку и количество людей в люльке?", "Сообщите КРАН365 число работников, общую массу людей, инструмента и материалов. Допустимую нагрузку и положение люльки сверяем по документам выбранной машины."),
    ("Что указать о подъезде и площадке?", "Для расчёта КРАН365 нужны ширина и высота проезда, фото покрытия, место для опор и график доступа на объект. Отметьте провода и другие препятствия."),
    ("Можно ли работать в дождь или мороз?", "КРАН365 уточняет допустимость работ по руководству производителя, условиям объекта и фактической погоде. Срок и режим согласуем для конкретной машины."),
    ("Из чего складывается стоимость аренды автовышки?", "Ориентиры КРАН365 указаны за смену с оператором и топливом. Подачу, длительность смены и дополнительные расходы подтверждаем по адресу и дате."),
  ],
  "manipulyatory": [
    ("Что означают 7 тонн в каталоге манипуляторов?", "В каталоге КРАН365 7 тонн обозначают класс стрелы. Допустимый вес на борту и размеры платформы уточняют по машине, а массу для подъёма — по рабочему вылету."),
    ("Входит ли перевозка и разгрузка в цену?", "Одной машиной можно погрузить, перевезти и выгрузить груз, если подходят платформа, грузовая характеристика установки и площадка. Маршрут, время и состав работ подтверждаем при расчёте."),
    ("Сколько стоит смена манипулятора?", "В таблице показаны опубликованные ориентиры по классам стрелы. Уточните дату, адреса, массу, габариты груза и перечень работ. По этим данным согласуем действующую ставку и подачу."),
    ("Когда лучше выбрать автокран?", 'Если груз уже на объекте либо манипулятору не хватает рабочей характеристики для установки, '
     'проверьте вариант с <a href="/avtokrany/">автокраном</a>. Итог зависит от адреса, вылета и схемы работ.'),
  ],
  "ekskavatory": [
    ("Как выбрать класс экскаватора?", "КРАН365 сравнивает мини-экскаватор, колёсную и гусеничную машину по размерам проезда, глубине выемки, грунту и объёму работ. Для копания и фронтальной погрузки на одном объекте проверим экскаватор-погрузчик."),
    ("Что входит в цену смены экскаватора?", "Опубликованные ориентиры КРАН365 за смену включают оператора и топливо. Подачу, продолжительность смены, навесное оборудование и возможные доплаты подтверждаем по адресу и дате."),
    ("Можно заказать экскаватор с гидромолотом?", "Укажите материал, задачу и доступ к месту работ. КРАН365 уточнит совместимость навесного оборудования с выбранной машиной и рассчитает его отдельно."),
    ("Можно заказать вывоз грунта вместе с экскаватором?", 'Да, КРАН365 считает <a href="/uslugi/vyvoz-grunta/">вывоз грунта</a> отдельной строкой. Укажите объём выемки, размеры въезда и место, где сможет встать самосвал.'),
    ("Как рассчитывается доставка на объект?", "КРАН365 согласует перевозку по модели, адресу, маршруту и месту выгрузки. Трал для гусеничной машины и возможность самостоятельной подачи колёсной обсуждаем отдельно."),
  ],
  "samosvaly": [
    ("Сколько рейсов делает самосвал за смену?", "КРАН365 уточняет время погрузки, маршрут в обе стороны, очередь и выгрузку. Укажите адреса и время доступа для расчёта."),
    ("Что входит в ориентир за смену?", "Работа водителя и топливо. Длительность смены, подачу, ожидание, погрузку и оплату приёма согласуем в смете."),
    ("Можно ли заказать только машину под погрузку?", "Да, укажите, чем грузите и сколько времени занимает загрузка. Для подбора кузова нужны объём и масса материала."),
    ("Что указать для вывоза грунта?", 'Сообщите тип грунта, примеси и адрес приёма. Для <a href="/uslugi/vyvoz-grunta/">вывоза грунта с погрузкой</a> уточните, нужен ли экскаватор.'),
  ],
}
GENERIC_HUB_FAQ = [
    ("Что входит в стоимость смены?", "В стоимость смены входят работа опытного оператора и топливо. Дополнительно оплачивается только подача до объекта и, при необходимости, переработка сверх смены."),
    ("Как быстро подадите технику?", "По Москве и ближней области подаём технику в день обращения, в среднем в течение 2 часов. Срочную подачу согласуем по телефону."),
    ("Работаете с юрлицами и по ЭДО?", "Оформляем договор, счёт и закрывающие документы. Условия расчёта НДС и требования к ЭДО согласуем по заявке."),
    ("Есть ли минимальный заказ?", "Минимальный заказ — одна смена. Точные условия зависят от типа техники и удалённости объекта."),
]


# ---------------------------------------------------------------- генерация
def build():
    pages = 0
    home = ("Главная","/")

    # --- хабы типов
    for t in TYPES:
        crumbs = [home, (t["name"], "/%s/" % t["slug"])]
        faqs = HUB_FAQS.get(t["slug"], GENERIC_HUB_FAQ)
        if t["slug"]=="avtokrany":
            mo_links = "".join(
                '<a href="/geo/%s/">%s</a>' % (slug, esc(name))
                for slug, _, name, _, _, _ in GEO if slug != "moskva"
            )
            city_examples = spec_table(
                [
                    ('<a href="https://www.avtokran.ru/catalog/avtomobilnye-krany/avtokran-ivanovets-ks-45717k-1r/">Ивановец КС-45717К-1Р</a>',
                     "2,55 м", "3,936 м", "5,43 × 6,00 м"),
                    ('<a href="https://www.gakz.ru/rus/catalog/archive/kc-55713-1v">Галичанин КС-55713-1В Евро-5</a>',
                     "2,55 м", "3,76 м", "4,90 × 6,10 м"),
                    ('<a href="https://oaokaz.ru/avtokrany/tproduct/903404738522-avtomobilnii-kran-ks-55713-5k-1">Клинцы КС-55713-5К-1</a>',
                     "2,55 м", "3,84 м", "5,00 × 6,10 м"),
                ],
                ["Заводской пример 25 т", "Ширина", "Высота", "Полный опорный контур"],
            )
            model_examples = spec_table(
                [
                    (model_request("Галичанин КС-55713-1В Евро-5", 25, "/avtokrany/25-tonn/#pasportnye-harakteristiki-modeley"),
                     "25 т при 3,2 м", "9,5–28 м"),
                    (model_request("Галичанин КС-55729-5В", 32, "/avtokrany/32-tonn/"), "32 т", "9,6–30,2 м"),
                    (model_request("SANY STC500T5", 50, "/avtokrany/50-tonn/"), "50 т при 3 м", "11,55–44,5 м"),
                    (model_request("Liebherr LTM 1100-5.2", 100, "/avtokrany/100-tonn/"), "100 т при 2,7 м", "11,5–52 м"),
                    (model_request("Liebherr LTM 1150-5.3", 150, "/avtokrany/150-tonn/#pasportnye-harakteristiki-modeley"),
                     "150 т при 3 м", "12,3–66 м"),
                    (model_request("Liebherr LTM 1250-5.1", 250, "/avtokrany/250-tonn/#pasportnye-harakteristiki-modeley"),
                     "250 т при 3 м", "13,1–60 м"),
                ],
                ["Заводской пример", "Максимальная грузоподъёмность", "Длина основной стрелы"],
            )
            reach_examples = spec_table(
                [
                    ("10 м",
                     '<a href="/blog/gruzovaya-harakteristika-avtokrana/#primer-na-vylete-10-m-dlya-galichanina-ks-55713-1v">Галичанин КС-55713-1В, 25 т</a><br>'
                     'Режим «миди», основная стрела 20 м, опоры 4,9 × 6,1 м, противовес 1,67 т, запасовка 4 ветви.',
                     '4,65 т в секторе 240° вокруг положения «стрела назад».\n2,40 т при секторе 360°'),
                    ("12 м",
                     '<a href="/avtokrany/50-tonn/#sany-stc500t5-opory">SANY STC500T5, 50 т</a><br>'
                     'Основная стрела 32,1 м без развёрнутого гуська, противовес 4,8 т, сектор 360° с выставленной пятой опорой.',
                     '10,6 т при полном выдвижении опор.\n4,6 т при выдвижении опор наполовину'),
                    ("20 м",
                     '<a href="/avtokrany/50-tonn/#grove-gmk3050-1-na-vylete-20-m">Grove GMK3050-1, 50 т</a><br>'
                     'Основная стрела 38 м без гуська, ширина опорного контура 6,2 м, сектор 360°.',
                     '4,1 т с противовесом 11,6 т.\n2,7 т с противовесом 6,6 т'),
                    ("20 м",
                     '<a href="/avtokrany/70-tonn/#liebherr-1070-4-2-na-vylete-20-m">Liebherr LTM 1070-4.2, 70 т</a><br>'
                     'Основная стрела 39,7 м, гусёк снят, сектор 360°. Схема опор как в таблице Liebherr.',
                     '6,0 т с противовесом 14,5 т.\n5,1 т с противовесом 10,7 т'),
                    ("20 м",
                     '<a href="/avtokrany/100-tonn/#liebherr-ltm-1100-5-3-protivoves">Liebherr LTM 1100-5.3, 100 т</a><br>'
                     'Основная стрела 26,5 м, сектор 360°, радиус противовеса 5,09 м. Схема опор как в таблице Liebherr.',
                     '11,2 т с противовесом 22,5 т.\n10,1 т с противовесом 16,9 т'),
                ],
                ["Рабочий вылет", "Модель и конфигурация", "Табличная грузоподъёмность"],
            )
            crane25_rate = dict(AVTOKRAN)[25]
            dispatch_example = spec_table([
                ("Дорожный", "28 200 ₽ + 10 км × 80 ₽/км", "29 000 ₽"),
                ("Вездеход", "29 200 ₽ + 10 км × 120 ₽/км", "30 400 ₽"),
            ], ["Исполнение", "Смена и пробег", "Сумма"]).replace(
                '<table class="ptable">', '<table class="ptable"><caption>Архивное КП «Арконы» от 19 марта 2026 года. '
                'Автокран 25 т со стрелой 31 м, смена и 10 км за МКАД</caption>', 1)
            prose = ('<h2>Сколько стоит смена автокрана в Москве и области</h2>'
                     '<p>КРАН365 подтвердил <time datetime="%s">%s года</time> ставку для '
                     '<a href="/avtokrany/25-tonn/">дорожного автокрана 25 т</a> — <strong>%s за 8 часов</strong>. '
                     'Включены крановщик и топливо. Подачу считаем отдельно по адресу. '
                     f'Ориентиры за смену для <a href="/avtokrany/32-tonn/">32 т</a> — {money(dict(AVTOKRAN)[32])}, '
                     f'<a href="/avtokrany/50-tonn/">50 т</a> — {money(dict(AVTOKRAN)[50])}. '
                     'Доплаты и условия по НДС уточняем в смете. '
                     'Для <a href="/avtokrany/25-tonn/#avtokran-vezdehod-25-t-6x6">вездехода 25 т с приводом 6×6</a> ставка по запросу.</p>'
                     '<p><a href="#avtokrany-po-markam">Найти модель по шасси</a> · '
                     '<a href="/geo/moskovskaya-oblast/#okruga">Выбрать город в Подмосковье</a> · '
                     '<a href="#raschyot-odnoy-ili-neskolkih-smen">Рассчитать смены и подачу</a> · '
                     '<a href="#avtokran-na-neskolko-chasov">Заказ на 2–4 часа</a> · '
                     '<a href="#primer-smeny-i-podachi-za-mkad">Пример сметы за МКАД</a> · '
                     '<a href="#raschet-vyleta">Рассчитать вылет по плану</a></p>'
                     f'<p>Если кран нужен сегодня, <a href="tel:{PHONE_TEL}">позвоните и уточните наличие</a>. '
                     '<a href="/blog/avtokran-srochno-segodnya-moskva/">Что сообщить для срочной подачи</a> · '
                     '<a href="#nochnaya-smena">Выезд ночью и в выходные</a>.</p>'
                     '<h2>Аренда автокрана по грузоподъёмности</h2>'
                     '<p>В таблице 15 классов от 16 до 250 т. Для десяти указана ставка или ориентир за смену. '
                     'Для <a href="/avtokrany/16-tonn/">16 т</a>, <a href="/avtokrany/35-tonn/">35 т</a>, <a href="/avtokrany/80-tonn/">80 т</a>, <a href="/avtokrany/120-tonn/">120 т</a>, <a href="/avtokrany/160-tonn/">160 т</a> и <a href="/avtokrany/200-tonn/">200 т</a> стоимость рассчитываем по объекту. '
                     'Подходящую модель проверяем по массе с оснасткой, высоте подъёма и горизонтальному вылету.</p>'
                     '<p><a href="/kran365-avtokrany.csv" download>Скачать прайс на 12 классов автокранов (CSV)</a>. '
                     f'{shifts.sheet_link()}.</p>'
                     '<p>Для разгрузки у склада <a href="/avtokrany/16-tonn/#razgruzka-so-sklada">сравните цену автокрана 16 т с подачей</a> '
                     'и <a href="/avtokrany/16-tonn/#ivanovets-10-m">проверьте пример для груза 2 т на вылете 10 м</a>.</p>'
                     '%s%s'
                     + order_blanks.pointer("avtokran") +
                     f'<p>Заказы КРАН365 оформляет {CRANE_RENTAL_OPERATOR}. '
                     '<a href="/uslugi/#smeta-na-tehniku">Рассчитать автокран вместе с другой техникой</a>. '
                     'В <a href="/pricing.md">прайсе КРАН365 по классам</a> приведены расчётные ориентиры на основе <a href="/arkona-price-list-2026-03-19.md">архивного КП «Арконы»</a>. '
                     'Сравнение комплектаций и пример подачи за МКАД есть в <a href="/blog/skolko-stoit-arenda-krana/">разборе сметы</a>.</p>'
                     '<p>В <a href="https://yandex.ru/maps/org/kran365/70687106645/reviews/">отзыве о КРАН365 на Яндекс Картах</a> заказчик рассказал, '
                     'что команда подала кран и помогла с работами на площадке. Время подачи и состав работ согласуем по адресу и задаче.</p>'
                     '<h2 id="nochnaya-smena">Как заказать автокран в Москве на ночь или выходной</h2>'
                     '<p>КРАН365 выезжает на заказы круглосуточно, семь дней в неделю. Наличие машины на нужный час проверим по адресу. '
                     'Если фура приходит в ночь с воскресенья на понедельник, укажите в заявке обе даты. Например, в воскресенье в 23:30 охрана впустит кран, '
                     'а в понедельник в 00:30 склад начнёт принимать груз. Уточните на площадке, разрешена ли ночная разгрузка.</p>'
                     '<p>До заказа попросите указать в смете время начала смены, стоимость подачи, условия оплаты ожидания и возможные доплаты за ночную работу. '
                     'Если склад перенесёт приёмку, сообщите об этом диспетчеру до выезда крана.</p>'
                     '<p><a href="/blog/rabota-krana-nochyu-moskva/#zayavka-na-nochnuyu-smenu-chto-peredat-dispetcheru">Что передать диспетчеру для ночной смены</a> · '
                     '<a href="#order">Уточнить наличие и стоимость выезда</a>.</p>'
                     '%s'
                     '<h2 id="avtokran-na-neskolko-chasov">Сколько стоит аренда автокрана на 2 или 4 часа в Москве?</h2>'
                     '<p>Если минимальный заказ — смена, за два и за четыре часа разгрузки вы заплатите одинаково. '
                     f'Для <a href="/avtokrany/25-tonn/#avtokran-na-2-ili-4-chasa">автокрана 25 т</a> это {money(crane25_rate, estimate=True)}, '
                     f'для <a href="/avtokrany/32-tonn/">32 т</a> — {money(dict(AVTOKRAN)[32], estimate=True)}, '
                     f'для <a href="/avtokrany/50-tonn/">50 т</a> — {money(dict(AVTOKRAN)[50], estimate=True)} '
                     'за смену с оператором и топливом, без подачи и доплат. Возможность почасовой оплаты и минимум уточним по адресу и дате.</p>'
                     '<p>Допустим, разгрузка идёт с 10 до 14 часов. В одной смете минимум четыре часа, включая час дороги. '
                     'Тогда за четыре часа на объекте придётся оплатить пять. Во второй смете указана цена смены с подачей. '
                     'Сравните её со стоимостью пяти часов по первой смете.</p>'
                     '<p>Для сравнения используйте почасовую ставку за сам выезд. '
                     'Если в смете цена за час относится только к переработке после смены, запросите условия короткого выезда.</p>'
                     '%s'
                     '<h2 id="primer-smeny-i-podachi-za-mkad">Пример расчёта смены и подачи за МКАД</h2>'
                     '<p>По <a href="/arkona-price-list-2026-03-19.md">архивному КП «Арконы» от <time datetime="2026-03-19">19 марта 2026 года</time></a> '
                     'посчитали одну смену 7+1 ч и условные 10 оплачиваемых километров за МКАД в одну сторону '
                     'для двух автокранов 25 т со стрелой 31 м. Суммы в примере включают НДС 22%%.</p>%s'
                     '<p>Для стрелы 31 м разница в 1 400 ₽ складывается из 1 000 ₽ за смену и 400 ₽ за пробег. '
                     'У <a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta">автокранов 25 т со стрелой 28 м</a> '
                     'в том же КП ставка за смену одинаковая. Для заказа укажите рабочий въезд, дату и тип подъезда. '
                     'Действующую ставку, маршрут и условия обратного выезда подтвердим в '
                     '<a href="#order">смете по адресу</a>.</p>'
                     '<h2>Расчёт одной или нескольких смен</h2>'
                     '<p>Ориентир за одну или несколько смен — ставка из таблицы, умноженная на количество смен. '
                     'Подачу рассчитываем по маршруту. Для разового подъёма укажите рабочее окно, а для нескольких смен — '
                     'график, перестановки крана и возможное ожидание. Для короткого заказа '
                     '<a href="/blog/skolko-stoit-arenda-krana/#kak-sravnit-tsenu-za-chas-i-za-smenu">'
                     'сверьте минимальное время заказа</a>. Затем <a href="/blog/skolko-stoit-arenda-krana/#sravnit-smety">'
                     'сравните две сметы с подачей и переработкой</a>.</p>'
                     '<p>Например, две смены автокрана 25 т по опубликованному ориентиру %s за смену дают %s за работу. Если кран '
                     'остаётся на объекте, укажите место стоянки. Если уезжает между сменами, сообщите, когда нужна повторная подача. '
                     'Смены и согласованные выезды указываем в смете отдельными строками.</p>'
                     f'<p>Если в вашей смете за подачу и возврат за весь заказ указано, например, 6 000 ₽, '
                     f'две смены 25-тонного автокрана с этой суммой обойдутся ориентировочно в {money(crane25_rate * 2 + 6000, estimate=True)} '
                     'без других доплат. Введите сумму из своей сметы или ставку за километр и число выездов. '
                     'При смене класса проверьте условия подачи заново.</p>'
                     '%s%s'
                     '<h2 id="avtokran-14-tonn">Аренда автокрана 14 тонн в Москве и области</h2>'
                     '<p>Что означают 14 тонн в вашей заявке? Выберите условие для расчёта. Наличие машины, '
                     'стоимость смены и подачу уточним по адресу и дате.</p>'
                     '<ul><li><a href="#autocrane-estimate" data-tz14="exact">Автокран ровно 14 т</a> — '
                     'в проекте задан класс без замены.</li>'
                     '<li><a href="#autocrane-estimate" data-tz14="min">Автокран не менее 14 т</a> — '
                     'допускается больший класс, если он подходит по габаритам и условиям работы.</li>'
                     '<li><a href="#autocrane-estimate" data-tz14="cargo">Сам груз весит 14 т</a> — '
                     'класс ещё предстоит подобрать. В заявке укажите общую массу с оснасткой '
                     'и вылеты при снятии и установке груза.</li></ul>'
                     '<p><strong>Почему важны обе точки?</strong> В <a href="https://www.ckd-jeraby.cz/media/cache/file/20/ad14tatra.pdf">'
                     'таблице ČKD AD 14 (PDF, Mod 03)</a> для стрелы 7,5 м на вылете 3 м в обоих секторах указано 14 т. '
                     'На вылете 4 м в колонке 2×60° указано 9,9 т, в колонке 2×120° — 11,4 т. '
                     'Проверяют всю траекторию по документации конкретной машины.</p>'
                     '<p><strong>На что смотреть при въезде?</strong> У <a href="https://www.ckd-jeraby.cz/ru/ad-14-tatra">'
                     'AD 14 на шасси TATRA</a> ширина в пути 2,5 м, с вынесенными опорами — 4,7 м. '
                     'Сообщите отдельно ширину ворот и размеры площадки. Это пример для сравнения.</p>'
                     '<p>Если в задании написано <a href="https://avtokran.ru/catalog/avtomobilnye-krany/avtokran-ivanovets-ks-35714/">'
                     'Ивановец КС-35714 на УРАЛ-5557</a>, завод указывает максимум <a href="/avtokrany/16-tonn/">16 т</a>. '
                     'Передайте индекс целиком. Цифры в конце модели не определяют её класс.</p>'
                     '<h2>Как сравнить модели по грузу и длине стрелы</h2>'
                     '<p>Выберите «Уточнить наличие», чтобы перенести модель в заявку. Наличие и ставку проверим по адресу и дате. Максимум в таблице относится '
                     'к условиям производителя. Для груза на рабочем вылете смотрят полную грузовую характеристику машины.</p>%s'
                     '%s'
                     '<p><a href="/avtokrany/35-tonn/">Аренда автокрана 35 тонн</a> — цена по запросу. '
                     'Сравните смены по времени на объекте и проверьте высоту проезда. '
                     'Для подбора противовеса откройте <a href="/avtokrany/marki/galichanin/#galichanin-35-tonn">'
                     'грузовые таблицы Галичанина 35 т</a>.</p>'
                     '<p>По заводским данным сравните <a href="/blog/avtokran-25-ili-32-tonny/">автокраны 25 и 32 т</a> '
                     'или <a href="/blog/avtokran-32-ili-50-tonn-chto-vybrat/">автокраны 32 и 50 т</a> '
                     'по стреле, вылету и месту под опоры.</p>'
                     '<h2 id="primery-gruzopodyomnosti-na-rabochem-vylete">Примеры грузоподъёмности на рабочем вылете</h2>'
                     '<p>По ссылкам в таблице указаны заводские источники. Для конкретного подъёма сверяем требуемую высоту '
                     'и допустимую нагрузку по всей траектории, учитывая массу груза, подвески и оснастки.</p>%s'
                     '<p>На примере <a href="/avtokrany/40-tonn/#gruzopodyomnost-ivanovtsa-40-t-na-vylete">'
                     'Ивановца 40 т на вылете 10 м</a> можно сравнить нагрузку с противовесом и без него.</p>'
                     '%s<p>Если вылет неизвестен, оставьте поле пустым. На плане отметьте стоянку крана, точки забора и установки '
                     'груза и препятствия. <a href="#order">Укажите известные размеры в заявке</a> или <a href="%s" target="_blank" rel="noopener">пришлите план в Telegram</a>.</p>'
                     '<h2>Габариты автокрана для въезда и установки</h2>'
                     '<p>У трёх 25-тонных моделей транспортная ширина 2,55 м, а высота — от 3,76 до 3,936 м. '
                     'Разница в 17,6 см важна при въезде через арку или ворота. Место под опоры сверяют отдельно. '
                     'Галичанин указан в архивной заводской комплектации Евро-5.</p>%s'
                     '<p>Для заявки уточняем габариты и грузовую характеристику доступной машины. '
                     'Смотрите <a href="/avtokrany/25-tonn/#massa-i-vysota-avtokrana-25-t">массу и транспортную высоту моделей 25 т</a> '
                     'и <a href="/geo/moskva/">условия подачи крана на объект в Москве</a>.</p>'
                     '<p>Для монтажа на нескольких участках запросите <a href="/avtokrany/vezdehod/">аренду автокрана-вездехода 6×6 или 8×8</a> '
                     'с расчётом подачи и переездов между стоянками.</p>'
                     '<p>Если к объекту ведёт грунтовый участок, сравните '
                     '<a href="/avtokrany/25-tonn/#avtokran-vezdehod-25-t-6x6">дорожный автокран и вездеход 25 т</a> '
                     'по шасси, высоте и массе. Для класса 32 т сравните '
                     '<a href="/avtokrany/32-tonn/#pasportnye-harakteristiki-modeley">вездеходы 6×6 и 8×8</a> по длине стрелы и опорному контуру.</p>'
                     f'{access_compare.prose("crane")}'
                     '<p>Для тяжёлой машины сравните '
                     '<a href="/avtokrany/50-tonn/#transportnye-gabarity-galichanin-50-t">транспортные габариты двух автокранов 50 т</a> '
                     'и уточните ограничения проезда по длине и массе.</p>'
                         '<p>Если в заявке указан <a href="/pnevmokolesnye-krany/">пневмоколёсный кран</a>, '
                         'уточните тип шасси и модель. Для перебазировки между площадками сравните '
                         '<a href="/krany-na-spetsshassi-all-terrain/">краны All Terrain на спецшасси</a>.</p>'
                     '<h2>Как получить смету и подтвердить наличие</h2>'
                     '<p>Сообщите адрес и дату, массу и габариты груза, высоту подъёма и вылет. '
                     'Если у объекта узкий въезд, ограниченное место для опор или пропускной режим, пригодятся план и фото. '
                     'Для тяжёлой машины в расчёте отдельно уточним перебазировку и доставку противовеса.</p>'
                     '<p>Для короткого заказа укажите время готовности груза и сколько часов кран нужен на объекте. '
                     'Перед выездом согласуем минимальный заказ, начало отсчёта смены и учёт времени подачи. '
                     'Если есть КПП или приёмка по графику, уточните '
                     '<a href="/blog/prostoy-tehniki-na-obekte-kto-platit/#pochemu-za-prostoy-vsyo-ravno-platyat">'
                     'как учитывать ожидание до начала работ</a>.</p>'
                     '<p>Для <a href="/uslugi/montazh-angara/">монтажа каркаса ангара</a> укажите очередность работ и стоянки крана. '
                     'При <a href="/uslugi/montazh-metallokonstrukciy/">подаче металлоконструкций на монтаж</a> '
                     'подготовьте ведомость масс и схему точек забора и установки. Для '
                     '<a href="/uslugi/takelazhnye-raboty/">перемещения станка</a> укажите, где заканчивается крановая подача '
                     'и начинается маршрут внутри здания.</p>'
                     '<p><a href="#order">Указать параметры для расчёта</a> · '
                     '<a href="%s" target="_blank" rel="noopener">Отправить фото и план в Telegram</a></p>%s'
                     '<h2>Аренда автокрана по длине стрелы</h2>'
                     '<p>В первой колонке выберите ближайшую длину из заявки. По ссылке указаны точные длины и варианты исполнения. '
                     'Вторая колонка показывает ставки классов по прайсу КРАН365 без подачи. Цену конкретной машины уточняем по адресу и дате. '
                     'Для <a href="/avtokrany/strela-28-metrov/#stoimost">стрелы 28 м</a> показано, '
                     'почему у двух машин одного класса может различаться стоимость смены. '
                     'Допустимую нагрузку на нужном вылете проверяют по грузовой характеристике конкретной модели.</p>%s'
                     '<h2 id="arenda-avtokrana-v-moskovskoy-oblasti">Выезд автокрана в Московскую область</h2>'
                     '<p>Стоимость подачи рассчитываем по адресу объекта и маршруту машины. '
                     'Для адресов в Москве уточните <a href="/geo/moskva/">условия подачи по столице</a>. '
                     'Для <a href="/geo/troitsk/#avtokran">разгрузки автокраном в Троицке</a> проверьте адрес склада. '
                     'Для Щербинки и Коммунарки есть отдельные '
                     '<a href="/geo/moskva/#podacha-avtokrana-v-novoy-moskve">условия подачи в Новой Москве</a>. '
                     'Для объектов в Зеленограде смотрите <a href="/geo/zelenograd/#avtokran">'
                     'условия аренды и согласования въезда в Алабушево</a>. '
                     'Если вашего города нет в списке, можно <a href="#order">запросить расчёт по адресу</a>. '
                     'Укажите дату, рабочий въезд и задачу. Подачу и смену считаем отдельными строками.</p>'
                     '<p>Какие сведения нужны для разных объектов и как учитывают платные участки, разобрали на странице '
                     '<a href="/geo/moskovskaya-oblast/">подачи автокрана в Московской области</a>.</p>'
                     '<p>Для <a href="/geo/krasnogorsk/#podacha-tehniki-v-krasnogorske">подачи крана в Красногорске</a> '
                     'укажите рабочий въезд к корпусу или КПП, например в Павшинской пойме. '
                     'Для выезда <a href="/geo/odincovo/#podacha-tehniki-v-odintsovo">в Одинцово и Одинцовский округ</a> '
                     'нужны населённый пункт и точка въезда. Если на подъезде узкий поворот или ворота, пригодится фото.</p>'
                     '<div class="related-grid">%s</div>'
                     '<p><a class="btn btn--primary" style="color:var(--ink);text-decoration:none" href="#order">Рассчитать подачу в Московской области</a></p>'
                     '<h2>Для каких задач</h2><ul>'
                     '<li>Монтаж металлоконструкций и оборудования. '
                     '<a href="/geo/pavlovskiy-posad/#peredacha-stanka">Как передать станок у ворот цеха в Павловском Посаде</a></li>'
                     '<li><a href="/uslugi/razgruzka-konteynerov/">Разгрузка контейнеров 20 и 40 футов с установкой на участке</a></li>'
                     '<li>Разгрузка фур и подача материалов на высоту. '
                     '<a href="/geo/zhukovskiy/#dve-stoyanki">Сравнение кранов 25 и 32 т у дока в Жуковском</a></li>'
                     '<li>Установка модульных зданий и бытовок</li>'
                     '<li><a href="/blog/skolko-vesit-blok-fbs-kakoy-kran-nuzhen/#arenda-krana-dlya-fbs">'
                     'Монтаж ФБС на фундамент — стоимость аренды автокрана в расчёте на блок</a></li>'
                     '<li>Подъём ЖБИ, плит и ферм. '
                     '<a href="/geo/kolomna/#primer-smety-kran-i-vyshka">Стоимость разгрузки плит краном 25 т в Коломне</a></li>'
                     '<li><a href="/uslugi/podem-na-kryshu/">Подъём чиллеров и вентиляции на кровлю</a></li>'
                     '<li><a href="/blog/montazh-ktp-kranom/">Подбор автокрана для монтажа КТП и БКТП</a></li>'
                     '<li><a href="/blog/montazh-vitrazhey-ferm-stenovyh-paneley-kranom-fnp-461-p-163/#vakuumnyy-zahvat-dlya-steklopaketov">'
                     'Как учесть вакуумный захват при монтаже стеклопакетов</a></li>'
                     '<li><a href="/blog/kran-dlya-montazha-kns/">Подбор крана для монтажа КНС</a></li></ul>'
                     '<h2>Частые вопросы</h2>%s') % (shifts.DATE, shifts.DATE_RU, money(crane25_rate, estimate=True),
                     tonnage_table(request_links=True), price_terms(estimate=True, package="Дорожный автокран 25 т"), fix_geo2026.TOC_MARKER, crane_quote.hourly_comparison(), dispatch_example,
                     money(crane25_rate, estimate=True), money(crane25_rate * 2, estimate=True),
                     video_sitemap.WATCH_LINK + autocrane_shift_calculator(), grafit_25t_request_html(),
                     model_examples, crane_brands.directory(MARKI, MARKI_DATA, class_models()), reach_examples, reach_plan_html(), TG, city_examples, TG, autocrane_business_quote_html(),
                     boom_directory(), mo_links, faq_html(faqs))
            rel = (related_tonnages(-1) + related_param(STRELA,"/avtokrany/strela-",("метров","metrov"),-1,"Длина стрелы")
                   + related_blog(*BLOG_FOR_TYPE["avtokrany"]) + related_tasks()
                   + related_types(t["slug"]))
            prose = mo_locations.with_link(prose, "автокрана", moscow=True)
        elif t["slug"] == "avtovyshki":
            faqs = [*lift_terms.questions(dict(AVTOKRAN), dict(VYSHKI)), lift_spec.QUESTION_20, lift_spec.QUESTION, lift_spec.QUESTION_30, *faqs, rental_terms.LIFT_DOCS]
            lift_rates = dict(VYSHKI)
            prose = ('<h2 id="arenda-avtovyshki-po-vysote-podyoma">Сколько стоит аренда автовышки в Москве и области</h2>'
                     f'<p>Аренда <a href="/avtovyshki/28-metrov/">автовышки 28 м</a> в КРАН365 стоит '
                     f'<strong>{money(lift_rates[28], estimate=True)} за 8 часов</strong> с оператором и топливом. '
                     f'Ставка подтверждена {shifts.STAMP}. Подача оплачивается отдельно.</p>'
                     f'<p>{shifts.sheet_link()}. В примере расчёта кран нужен на день, а вышка на два.</p>'
                     f'<p>По <a href="/kran365-avtovyshki.csv" download>прайсу КРАН365 (CSV)</a> ориентир за смену для '
                     f'<a href="/avtovyshki/18-metrov/">18 м</a> — {money(lift_rates[18])}, '
                     f'<a href="/avtovyshki/21-metrov/">21 м</a> — {money(lift_rates[21])}. Для 50 м цена по запросу.</p>'
                     '<p>Нужна вышка на несколько часов? Уточните минимальную оплату и стоимость выезда по адресу. '
                     'Сменную ставку на часы не делим. Продолжительность смены, доплаты и условия по НДС подтверждаем в смете.</p>%s%s'
                     + order_blanks.pointer("avtovyshku") + dolgoprudny.urgent() +
                     '<h2 id="vyezd-v-centr">Как заказать автовышку в центр Москвы</h2>'
                     '<p>Если объект внутри ТТК или Садового кольца, укажите адрес и пришлите точку въезда во двор. '
                     'Например, для <a href="/blog/avtovyshka-na-dva-chasa-dlya-vyveski/">монтажа вывески на два часа</a> к фасаду нужно подъехать через арку с переулка. '
                     'Пришлите фото арки с обеих сторон, её ширину и высоту. Отметьте на плане поворот сразу за аркой и место для опор.</p>'
                     '<p>КРАН365 организует выезды круглосуточно, включая выходные. Если монтаж разрешён только до открытия магазина, '
                     'сообщите, когда охрана откроет ворота, к какому часу нужно освободить двор и когда передать данные для пропуска. '
                     'Диспетчер проверит условия въезда для конкретной машины и уточнит стоимость подачи отдельно от смены.</p>'
                     '<p><a href="/geo/moskva/#podacha-v-centr">Как согласовать подачу в центр Москвы</a> · '
                     '<a href="#order">Запросить расчёт по адресу и времени</a>.</p>'
                     '<h2 id="rabochaya-vysota-i-pol-lyulki">На какой высоте будет пол люльки</h2>'
                     '<p>Для подбора укажите, где должны находиться ноги работника и на какой высоте он будет работать. '
                     'Например, для вывески с точкой крепления на высоте 21 м и для задачи с полом люльки на 21 м '
                     'могут понадобиться разные машины.</p>'
                     '<ul><li><a href="/avtovyshki/18-metrov/">18 м, «Клинцы» АГП-18-4К</a>. На диаграмме разные зоны '
                     'для нагрузок 150 и 300 кг. <a href="/avtovyshki/18-metrov/#opory-18">Сравнить место под опоры двух моделей</a>.</li>'
                     '<li><a href="/avtovyshki/21-metrov/">21 м, Multitel MX 210</a>. Рабочая высота до 21,2 м, платформа до 19,2 м.</li>'
                     '<li><a href="/avtovyshki/28-metrov/">28 м, PALFINGER P 280 CK</a>. При рабочей высоте до 28 м пол люльки '
                     'поднимается до 26 м.</li>'
                     '<li><a href="/avtovyshki/32-metrov/">32 м, Multitel MJ 320</a>. Рабочая высота до 32,2 м, '
                     'платформа до 30,2 м.</li>'
                     '<li><a href="/avtovyshki/50-metrov/#opory-50">Класс 50 м, RUTHMANN T 510 HF и XCMG GKH50TL</a>. '
                     'Сравните транспортную высоту и ширину при установке опор.</li></ul>'
                     '<p>Это примеры из каталогов производителей. <a href="#order">Укажите параметры объекта</a>, '
                     'чтобы подобрать доступную машину по рабочей диаграмме.</p>'
                     '<p>На странице <a href="/avtovyshki/40-metrov/">автовышки 40 м</a> есть заводской пример Horyong: '
                     'максимальные высота и радиус указаны отдельно, достижимость рабочей точки проверяют по диаграмме.</p>'
                     '<p>В карточке <a href="/avtovyshki/45-metrov/">автовышки 45 м</a> показано, как направление '
                     'поворота влияет на доступную рабочую зону. У <a href="/avtovyshki/50-metrov/">автовышки 50 м</a> '
                     'на заводском примере отдельно указаны рабочая высота и высота пола люльки.</p>'
                     '<p>Если в задании указан <a href="/avtovyshki/45-metrov/#kamaz-45">КАМАЗ с автовышкой 45 м</a>, сравните габариты двух машин для въезда во двор. Стоимость выезда на шасси 6×6 уточняем отдельно.</p>'
                     f'{access_compare.prose("lift")}'
                     '<h2>Для каких работ</h2><ul><li><a href="/uslugi/avtovyshka-dlya-zameny-svetilnikov/">Замена светильников и обслуживание уличного освещения</a></li><li><a href="/uslugi/avtovyshka-dlya-ochistki-krysh-ot-snega/">Очистка крыш от снега и наледи силами вашей бригады</a></li><li><a href="/uslugi/avtovyshka-dlya-montazha-kondicionerov/">Монтаж и обслуживание кондиционеров на фасаде вашей бригадой</a></li><li>Работы на фасадах и остеклении</li><li>Установка вывесок и рекламных конструкций</li><li><a href="/blog/avtovyshka-spil-vysokih-derevev/">Обрезка и спил деревьев</a></li><li>Клининг высотных объектов</li></ul>'
                     '<h2>Частые вопросы</h2>%s') % (lift_terms.grid(dict(VYSHKI)),
                                                     price_terms(estimate=True, package="Автовышка 28 м"), faq_html(faqs))
            short = platform_prices.short_rental(dict(VYSHKI)) + lift_terms.short()
            short += '<p><a href="/avtovyshki/na-chas/">Автовышка на час в Москве и области</a> — посчитайте время с учётом перерыва и запросите цену за весь выезд.</p>'

            marker = '<h2 id="rabochaya-vysota-i-pol-lyulki">'
            prose = prose.replace(marker, fix_geo2026.TOC_MARKER + sign_link() + hub_extra_intro("avtovyshki")
                                  + lift_terms.choose() + lift_spec.catalog() + lift_basket.entry() + short + rental_terms.lift_budget(lift_rates)
                                  + platform_prices.compare_40_45(lift_rates) + marker)
            quick_lift = ('<p><a href="/geo/moskovskaya-oblast/#okruga">Выбрать город в Подмосковье</a> · '
                          '<a href="#avtovyshka-16-m">Вышки 15 и 16 м</a> · <a href="#avtovyshka-20-m">Вышка 20 м</a> · '
                          '<a href="#kolenchataya">Коленчатая автовышка</a> · '
                          '<a href="#avtovyshka-24-25-m">Вышки 24 и 25 м</a> · '
                          '<a href="/avtovyshki/30-metrov/">Автовышка 30 м</a> · '
                          '<a href="/avtovyshki/35-metrov/">Автовышка 35 м</a> · '
                          '<a href="#avtovyshka-vyshe-50-m">Высоты 60 и 70 м по запросу</a></p>')
            quick_lift += ('<p><a href="/avtovyshki/28-metrov/#na-kakoy-etazh">На какой этаж достанет автовышка 28 м</a> · '
                           '<a href="/avtovyshki/28-metrov/#na-sutki">Как рассчитать аренду на сутки</a></p>')
            prose = quick_lift + mo_lift_delivery.LINK + mo_locations.with_link(prose, "вышки", moscow=True)
            prose = prose.replace('<h2>Частые вопросы</h2>', city_lifts.catalog_links(dict(VYSHKI)) + '<h2>Частые вопросы</h2>', 1)
            rel = (related_param(VYSHKI,"/avtovyshki/",("метров","metrov"),-1,"Высота подъёма")
                   + related_blog(*BLOG_FOR_TYPE["avtovyshki"]) + related_types(t["slug"]) + related_geo())
        elif t["slug"] == "manipulyatory":
            prose = (
                     '<h2>Стоимость аренды манипулятора за смену</h2>'
                     '<p>В таблице — опубликованные ориентиры по классам стрелы. Класс стрелы помогает начать подбор. '
                     'Чтобы узнать грузоподъёмность борта, размеры платформы и нагрузку на вылете, нужна конкретная модель.</p>%s%s'
                     '<p>Если нужен <a href="/manipulyatory/3-tonn/">манипулятор класса 3 т</a>, '
                     'сравните заводские значения на коротком и рабочем вылетах. '
                     'Масса всей партии нужна для расчёта перевозки и допустимой нагрузки на борт.</p>'
                     '<p>При подборе <a href="/manipulyatory/5-tonn/#stoimost-smeny-i-perevozki">манипулятора со стрелой 5 т</a> '
                     'уточните массу всей партии и самого тяжёлого места. '
                     'Для перевозки нужны два адреса, для погрузки на площадке достаточно одного.</p>'
                     '<h2>Чем отличаются борт, стрела и вылет</h2>'
                     '<ul><li><b>Борт</b> — допустимая масса груза на платформе. Проверьте также длину и ширину платформы.</li>'
                     '<li><b>Стрела</b> — крановая установка для погрузки и выгрузки. Грузоподъёмность меняется с рабочим вылетом.</li>'
                     '<li><b>Рабочий вылет</b> — расстояние по горизонтали от оси вращения до груза. Для заказа нужны точки забора и установки.</li></ul>'
                     '<p>Как проверить эту связку, показывает <a href="/blog/arenda-manipulyatora-gruzopodemnost-borta-i-strely/">разбор грузоподъёмности борта и стрелы</a>.</p>'
                     '<h2 id="s-lyulkoy">Манипулятор с люлькой или отдельная автовышка для монтажа?</h2>'
                     '<p>Если вам нужна аренда манипулятора с люлькой в Москве или Подмосковье, укажите, '
                     'должна ли стрела держать груз во время крепления. Пока стрела держит вывеску, '
                     'использовать её же как подъёмник для монтажников нельзя. Для такой работы запросите '
                     'расчёт грузовой машины и отдельной <a href="/avtovyshki/#kran-ili-vyshka">автовышки для бригады</a>.</p>'
                     '<p>Если короб можно выгрузить заранее, укажите время доставки и отдельно время доступа к фасаду. '
                     'Уточним, можно ли выполнить этапы по очереди. Машину со штатной люлькой нужно согласовать '
                     'отдельно. Цены в таблице относятся к грузовым работам.</p>'
                     '<h3>Сколько заложить на доставку и работу у фасада</h3>'
                     '<p>Например, короб весит 180 кг, а два монтажника с инструментом — 205 кг. '
                     'К 180 кг прибавьте массу оснастки и укажите вылет до крепления. '
                     'Для люльки проверим 205 кг, число работников и вылет до фасада. '
                     'Если подойдёт <a href="/avtovyshki/28-metrov/">вышка 28 м</a>, её смена стоит '
                     '<strong>%s за 8 часов</strong> с оператором и топливом. Подачу, доставку и подъём короба считаем отдельно.</p>'
                     '<p><a href="#f-install-plan">Указать порядок работ и параметры люльки в заявке</a> · '
                     '<a href="/geo/korolev/#montazh-u-ceha">Сравнить расходы на кран и вышку в Королёве</a></p>'
                     '<h2>Как заказать манипулятор в Москве и области</h2>'
                     '<p>Укажите адреса погрузки и выгрузки, дату, массу и размеры груза. Если нужен только подъём на объекте, '
                     'достаточно адреса объекта. Для места с ограниченным въездом добавьте фотографии проезда и площадки.</p>'
                     '<p><a href="#order">Запросить расчёт и подачу</a> · '
                     '<a href="%s" target="_blank" rel="noopener">Отправить фото и схему в Telegram</a></p>'
                     '<h2>Для каких грузов подходит манипулятор</h2>'
                     '<p>Частые задачи — <a href="/uslugi/ustanovka-bytovki/">перевозка и установка бытовок</a>, '
                     '<a href="/uslugi/ustanovka-septika/">доставка ёмкостей</a>, '
                     '<a href="/uslugi/razgruzka-fur/">разгрузка стройматериалов</a> и перевозка оборудования. '
                     'Для груза, который не помещается на платформу или требует большего вылета, сравним отдельную перевозку и подъём автокраном.</p>'
                     '<h2>Частые вопросы</h2>%s'
            ) % (param_table(MANIP, "/manipulyatory/", ("тонн по стреле", "tonn"), show_hour=False, estimate=True),
                 price_terms(estimate=True), money(shifts.PRICES[shifts.LIFT], estimate=True), TG, faq_html(faqs))
            rel = (related_blog(*BLOG_FOR_TYPE["manipulyatory"]) + related_tasks()
                   + related_types(t["slug"]) + related_geo())
        elif t["slug"] in ("ekskavatory", "samosvaly"):
            items = EKSK if t["slug"] == "ekskavatory" else SAMOSVAL
            base = "/%s/" % t["slug"]
            rows = "".join('<tr><td><a href="%s%s/" style="color:var(--ink)">%s</a></td><td>%s</td><td><b>%s</b> <span style="color:var(--muted-2);font-size:.82rem">/ смена</span></td></tr>' % (
                base, s2, esc(n2), esc(d2), money(p2)) for s2, n2, d2, p2 in items)
            tbl = '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Техника</th><th>Параметры</th><th>Цена</th></tr></thead><tbody>%s</tbody></table></div>' % rows
            if t["slug"] == "ekskavatory":
                d = HUB_EXTRA[t["slug"]]
                prose = (
                    '<h2>Цены на аренду экскаватора за смену</h2>'
                    '<p>В таблице — ориентиры по десяти позициям каталога. Первая ставка относится к мини-экскаватору '
                    'класса 3 т с ковшом. Основа — <a href="/arkona-price-list-2026-03-19.md">архивный прайс Арконы</a>. '
                    'Итоговую ставку и доступную комплектацию подтверждаем по заявке.</p>'
                    + tbl + price_terms(estimate=True) + hub_extra_intro(t["slug"])
                    + '<h2>Паспортные примеры четырёх типов экскаваторов</h2>'
                    '<p>Параметры приведены для указанных версий и помогают сравнить классы. '
                    'В заявке уточняем комплектацию конкретной машины.</p>'
                    + spec_table(d["examples"], ["Класс и модель", "Паспортный пример", "Что сообщить при заказе"])
                    + crane_sources_html(d["sources"])
                    + '<h2>Подача в Москве и Московской области</h2>'
                    '<p>Для <a href="/gusenichnye-ekskavatory/">гусеничных экскаваторов 20–36 т</a> уточняем '
                    'маршрут трала и место разгрузки. Для колёсных и мини-экскаваторов согласуем способ доставки '
                    'по габаритам машины, адресу и условиям подъезда.</p>'
                    '<p>В Московской области ИП Камнев А. Д. заключил с МКУ «ГХ Рублёво-Успенское» договор '
                    'на аренду экскаватора-погрузчика с водителем. '
                    '<a href="/kontakty/#dogovor-ekskavator-pogruzchik">Номер договора, дата и реквизиты исполнителя</a>.</p>'
                    '<p><a href="#order">Отправить параметры для расчёта</a> · '
                    '<a href="%s" target="_blank" rel="noopener">Передать фото и схему в Telegram</a></p>' % TG
                    + '<h2>Частые вопросы</h2>' + faq_html(faqs)
                )
            else:
                prose = hub_extra_intro(t["slug"]) + ('<h2>Модели и цены</h2><p>В таблице указаны ориентиры за смену для %d вариантов. В стоимость входят работа водителя и топливо. Подачу считаем отдельно.</p>%s'
                         '<p>В Москве ИП Камнев А. Д. заключил с ГБУ «Жилищник района Раменки» договор '
                         'на аренду автосамосвала с водителем. '
                         '<a href="/kontakty/#dogovor-avtosamosval-ramenki">Номер договора, дата и реквизиты исполнителя</a>.</p>'
                         '<p>В <a href="/kontakty/#dogovor-pogruzchik-sneg">контракте для Донского района</a> '
                         'отдельно указаны самосвал с водителем и фронтальный погрузчик с экипажем. '
                         'Для <a href="/uslugi/vyvoz-snega/">расчёта вывоза снега</a> уточните, есть ли своя техника для погрузки.</p>'
                         '<h2>Частые вопросы</h2>%s') % (
                         len(items), tbl + price_terms(estimate=True), faq_html(faqs))
            rel = ('<div class="related"><h3>Модели</h3><div class="related-grid">%s</div></div>' %
                   "".join('<a href="%s%s/">%s</a>' % (base, s2, esc(n2)) for s2, n2, _, _ in items)) + related_blog(*BLOG_FOR_TYPE.get(t["slug"], ())) + related_tasks() + related_types(t["slug"]) + related_geo()
        elif t["slug"] in HUBS_DATA:
            prose = hub_prose(t["slug"], t["lead"])
            faqs = HUBS_DATA[t["slug"]]["faqs"]
            rel = related_blog(*BLOG_FOR_TYPE.get(t["slug"], ())) + related_types(t["slug"]) + related_tasks() + related_geo()
        else:
            # Лид уже показан в hero() как .lead — здесь не повторяем его вторым <p>.
            prose = ('<h2>Цены на аренду</h2><p>Стоимость указана «от», за смену — включает работу оператора и топливо. Точную цену под вашу задачу назовём по телефону.</p>%s'
                     '<h2>Частые вопросы</h2>%s') % (
                     price_table_types(t["slug"]), faq_html(faqs))
            rel = related_types(t["slug"]) + related_geo()
        rel += related_cats(limit=8)
        h1 = "Аренда %s в Москве и области" % t["one"]
        if t["slug"] == "ekskavatory":
            h1 = "Аренда экскаватора с оператором в Москве и области"
        _month = t.get("unit") == "месяц"
        market = t.get("market", False)
        is_autocrane_hub = t["slug"] == "avtokrany"
        is_manip_hub = t["slug"] == "manipulyatory"
        is_tower_hub = t["slug"] == "bashennye-krany"
        # Расчётные суммы из прайса не являются действующими предложениями.
        estimate_class = {
            "avtovyshki": "18 м",
            "samosvaly": "10–14 м³",
            "ekskavatory": "мини 1,5–3 т",
            "traly": "трал 20 т",
        }.get(t["slug"])
        if market:
            displayed_price = None
            extra_title = "цена за месяц" if _month else "цена смены"
            desc = seo_desc(h1, "Подбор модели и расчёт доставки, аренды, монтажа и демонтажа по адресу объекта")
        elif is_autocrane_hub:
            displayed_price = dict(AVTOKRAN)[25]
            desc = (f"Автокраны в Москве и области 24/7. Дорожный 25 т — {money(displayed_price, estimate=True)} за 8 часов, "
                    f"32 т {money(dict(AVTOKRAN)[32])}, 50 т {money(dict(AVTOKRAN)[50])}. "
                    "Крановщик и топливо включены. Подача отдельно.")
        elif is_manip_hub:
            displayed_price = dict(MANIP)[3]
            extra_title = None
            desc = seo_desc("Аренда манипулятора с оператором в Москве и области",
                            f"{money(displayed_price, estimate=True)} — ориентир за смену класса 3 т по стреле",
                            "Подача по адресу")
        elif t["slug"] == "traly":
            displayed_price = t["price"]
            desc = seo_desc(f"Перевозка кранов и спецтехники в Москве и области. Трал 20 т — ориентир {money(displayed_price)} за смену",
                            "Расчёт по маршруту и числу рейсов")
        elif estimate_class:
            displayed_price = t["price"]
            extra_title = shift_title_options(displayed_price)
            desc = seo_desc(h1, f"Ориентир за смену ({estimate_class}) {money(displayed_price)}",
                            "Работа и топливо включены. Подача отдельно")
        else:
            displayed_price = t["price"]
            extra_title = title_price(displayed_price)
            desc = seo_desc("Аренда %s в Москве и области: %s" % (t["one"], t["meta"]),
                            ("Цена %s/месяц, монтаж и демонтаж отдельно" if _month else "Цена %s/смена, оператор и топливо включены") % money(t["price"]).lower(),
                            "Срок подачи согласуем по адресу и дате")
        if t["slug"] == "avtovyshki":
            desc = (f"Автовышки в Москве и Подмосковье. Смена 18 м {money(displayed_price)}, "
                    f"28 м — {money(dict(VYSHKI)[28], estimate=True)} за 8 часов. Оператор и топливо включены. "
                    "Подача отдельно. Выезды 24/7.")
        if t["slug"] == "traly":
            title = seo_title("Аренда трала в Москве", None, "перевозка кранов и техники")
        elif is_autocrane_hub or t["slug"] == "avtovyshki":
            title = (f"Аренда автокрана в Москве — 25 т, {money(displayed_price, estimate=True)} за 8 ч | КРАН365"
                     if is_autocrane_hub else seo_title("Аренда автовышки в Москве", None,
                     (f"18 м {money(displayed_price)}/смена", "18 м — цена смены")))
        else:
            title = (seo_title("Аренда " + t["one"], "в Москве", extra_title) if market else
                     seo_title(h1, None, extra_title))
        price_estimate = is_autocrane_hub or is_manip_hub or bool(estimate_class)
        service_name = "Аренда автокрана с оператором" if is_autocrane_hub else "Аренда " + t["one"]
        hub_lead = t["lead"]
        if is_autocrane_hub:
            hub_lead = ("КРАН365 выезжает круглосуточно, без выходных. В смену входят работа крановщика и топливо. "
                        "Подачу по Москве и Подмосковью рассчитываем отдельно. Для подбора сообщите массу груза с оснасткой, "
                        "высоту подъёма и вылет стрелы при заборе и установке.")
        service_text = hub_lead
        if is_autocrane_hub or t["slug"] == "avtovyshki":
            service_text = desc
        service = service_ld(service_name, service_text, None if price_estimate else displayed_price,
                             unit_code="MON" if _month else None)
        price_unit = "/ месяц" if _month else "/ смена"
        if is_autocrane_hub:
            price_unit = "за 8 часов (25 т, дорожный)"
        elif is_manip_hub:
            price_unit = "ориентир за смену (3 т по стреле)"
        elif estimate_class:
            price_unit = f"ориентир за смену ({estimate_class})"
        trust = TRUST.replace("Оператор входит в стоимость", "Состав работ по смете") if market or t["slug"] == "traly" else TRUST
        ld = [breadcrumb_ld(crumbs), service, faq_ld(faqs), local_business_ld(include_registration=is_autocrane_hub)]
        comparison_link = (
            ("#arenda-avtokrana-po-gruzopodyomnosti", "Сравнить цены по тоннажу") if is_autocrane_hub else
            ("#avtovyshka-22-m", "Вышки 22 и 30 м, тип стрелы") if t["slug"] == "avtovyshki" else None
        )
        page("%s/index.html" % t["slug"], title, desc, crumbs,
             hero("Аренда спецтехники", h1, hub_lead, displayed_price, price_unit,
                  show_hour=not price_estimate, cta_label="Рассчитать аренду и подачу" if price_estimate else "Заказать",
                  comparison_link=comparison_link, from_price=bool(estimate_class)),
             body(prose, rel, lift_details=is_autocrane_hub or is_manip_hub or t["slug"] == "gusenichnye-krany",
                  freight=t["slug"] in ("traly", "gusenichnye-krany"), accepts_rental_plan=is_autocrane_hub,
                  quote_documents=is_autocrane_hub, access_details=is_autocrane_hub, tower_schedule=is_tower_hub,
                  two_points=is_autocrane_hub,
                  platform=t["slug"] == "avtovyshki") + trust, ld)
        pages += 1

        # --- страницы автокранов по тоннажу
        if t["slug"]=="avtokrany":
            for tn, pr in AVTOKRAN:
                d = TONNAGE[tn]
                weight = "%d %s" % (tn, "тонны" if tn == 32 else "тонн")
                crumbs2 = [home, ("Автокраны","/avtokrany/"), (weight, "/avtokrany/%d-tonn/" % tn)]
                h1b = "Аренда автокрана " + weight
                title2 = seo_title(h1b, "в Москве", title_price(pr, estimate=True))
                if tn in (60, 70) and pr:
                    title2 = f"Аренда автокрана {tn} тонн в Москве {money(pr)} за смену | КРАН365"
                if tn == 50:
                    title2 = f"Аренда автокрана {tn} тонн в Москве — цена за смену | КРАН365"
                summary = d.get("search_summary")
                desc2 = seo_desc("Автокран %s с оператором в Москве и области" % weight,
                                 ("Ориентир %s за смену" % money(pr)) if pr else "Стоимость по расчёту",
                                 summary or "Подача по адресу и подбор по вылету",
                                 None if summary else lc_first(d["klass"]))
                leadb = d["intro"][0]
                if tn == 50:
                    leadb = ("Аренда автокрана 50 т в Москве и Московской области включает работу крановщика и топливо. "
                             "Подачу КРАН365 считает отдельно по маршруту. Длительность смены, доступную модель и итоговую цену уточняем по адресу и дате работ.")
                faqs = [(q, a.replace("{shift_rate}", money(pr, estimate=tn == 25))) for q, a in d["faqs"]]
                if tn == 60:
                    faqs.append(("Как рассчитать ночную смену автокрана 60 т в Москве?",
                                 "Укажите время въезда и выезда с датами, отдельно начало и конец монтажа. "
                                 "Например, с 21:00 пятницы до 07:00 субботы кран будет на объекте 10 часов. "
                                 "Если монтаж идёт с 22:00 до 06:00, на него приходится 8 часов. "
                                 "Уточните оплачиваемый период, условия ночной работы, переработки и подачи противовеса."))
                    desc2 = (f"Аренда крана 60 тонн в Москве и области {money(pr)} за смену с крановщиком и топливом. "
                             "Подача отдельно. Сравните габариты Liebherr и Grove для въезда.")
                if tn in (50, 70):
                    desc2 = rental_terms.crane_snippet(tn, pr)
                if tn == 50:
                    faqs.append(rental_terms.NIGHT)
                service_text = rental_terms.description(leadb, f"{tn} т", pr)
                prose2 = mo_locations.crane_route(tonnage_prose(tn, pr, faqs), tn)
                rel2 = related_tonnages(tn) + related_geo()
                if tn in (25, 32):
                    rel2 = ('<p><a href="/avtokrany/vezdehod/#marshrut">Как рассчитать аренду автокрана-вездехода '
                            'с переездами между точками монтажа</a></p>') + rel2
                ld2 = [breadcrumb_ld(crumbs2), service_ld(h1b, service_text, None), faq_ld(faqs),
                       local_business_ld(include_registration=tn in CRANE_PRICING_REGISTRATION_CLASSES)]
                if tn == 25:
                    title2 = f"Аренда автокрана 25 тонн в Москве — {money(pr, estimate=True)} за 8 ч | КРАН365"
                    desc2 = (f"Дорожный автокран 25 т в Москве и области — {money(pr, estimate=True)} за 8 часов. "
                             "Крановщик и топливо включены. Подача отдельно. Для вездехода 6×6 цена по запросу.")
                    ld2[1].update(description=desc2, offers=shifts.offer(shifts.CRANE))
                if tn == 150:
                    desc2 = (f"Аренда автокрана 150 тонн в Москве и области {money(pr)} за смену. "
                             "Сравните габариты Liebherr и доставку противовеса для Liebherr и Grove. Подача по смете.")
                page("avtokrany/%d-tonn/index.html" % tn, title2, desc2, crumbs2,
                     crane_quote.intro(tn, leadb, money(pr) if pr else None, PHONE_TEL, PHONE_DISP, money(2 * pr) if pr else None),
                     body(prose2, rel2, lift_details=True, accepts_rental_plan=True, access_details=True, two_points=True,
                          crane_class=tn, quote_documents=True,
                          crane_models=tuple(tonnage_model_name(row[0]) for row in d["models"])), ld2)
                pages += 1

    crumbs = [home, ("Автокраны", "/avtokrany/"), ("160 тонн", crane_160.URL)]
    prose = (crane_160.TERMS + autocrane_shift_calculator(160)
             + crane_quote.models(tonnage_model_rows(crane_160.MODELS), 160)
             + crane_160.DETAILS + "<h2>Частые вопросы</h2>" + faq_html(crane_160.FAQ)
             + crane_160.LIEBHERR + '<script src="/assets/crane-break.js?v=1" defer></script>')
    page(crane_160.FILE, crane_160.TITLE, crane_160.DESC, crumbs,
         crane_quote.intro(160, crane_160.LEAD, None, PHONE_TEL, PHONE_DISP),
         body(prose, related_tonnages(160) + related_geo(), lift_details=True, accepts_rental_plan=True,
              access_details=True, two_points=True, crane_class=160, quote_documents=True,
              crane_models=tuple(tonnage_model_name(row[0]) for row in crane_160.MODELS)),
         [breadcrumb_ld(crumbs), service_ld("Аренда автокрана 160 тонн", crane_160.LEAD, None),
          faq_ld(crane_160.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автокраны", "/avtokrany/"), ("35 тонн", crane_35.URL)]
    prose = (crane_35.TERMS + autocrane_shift_calculator(35)
             + crane_quote.models(tonnage_model_rows(crane_35.MODELS), 35)
             + crane_35.PLANNING + "<h2>Частые вопросы</h2>" + faq_html(crane_35.FAQ))
    page(crane_35.FILE, crane_35.TITLE, crane_35.DESC, crumbs,
         crane_quote.intro(35, crane_35.LEAD, None, PHONE_TEL, PHONE_DISP),
         body(prose, related_tonnages(35) + related_geo(), lift_details=True, accepts_rental_plan=True,
              access_details=True, two_points=True, crane_class=35, quote_documents=True,
              crane_models=tuple(tonnage_model_name(row[0]) for row in crane_35.MODELS)),
         [breadcrumb_ld(crumbs), service_ld("Аренда автокрана 35 тонн", crane_35.LEAD, None),
          faq_ld(crane_35.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автокраны", "/avtokrany/"), ("80 тонн", crane_80.URL)]
    prose = (crane_80.TERMS + autocrane_shift_calculator(80)
             + crane_quote.models(tonnage_model_rows(crane_80.MODELS), 80)
             + crane_80.PLANNING + "<h2>Частые вопросы</h2>" + faq_html(crane_80.FAQ))
    page(crane_80.FILE, crane_80.TITLE, crane_80.DESC, crumbs,
         crane_quote.intro(80, crane_80.LEAD, None, PHONE_TEL, PHONE_DISP),
         body(prose, related_tonnages(80) + related_geo(), lift_details=True, accepts_rental_plan=True,
              access_details=True, two_points=True, crane_class=80, quote_documents=True,
              crane_models=tuple(tonnage_model_name(row[0]) for row in crane_80.MODELS)),
         [breadcrumb_ld(crumbs), service_ld("Аренда автокрана 80 тонн", crane_80.LEAD, None),
          faq_ld(crane_80.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автокраны", "/avtokrany/"), ("120 тонн", crane_120.URL)]
    prose = (crane_120.TERMS + autocrane_shift_calculator(120)
             + crane_quote.models(tonnage_model_rows(crane_120.MODELS), 120)
             + crane_120.PLANNING + "<h2>Частые вопросы</h2>" + faq_html(crane_120.FAQ))
    page(crane_120.FILE, crane_120.TITLE, crane_120.DESC, crumbs,
         crane_quote.intro(120, crane_120.LEAD, None, PHONE_TEL, PHONE_DISP),
         body(prose, related_tonnages(120) + related_geo(), lift_details=True, accepts_rental_plan=True,
              access_details=True, two_points=True, crane_class=120, quote_documents=True,
              crane_models=tuple(tonnage_model_name(row[0]) for row in crane_120.MODELS)),
         [breadcrumb_ld(crumbs), service_ld("Аренда автокрана 120 тонн", crane_120.LEAD, None),
          faq_ld(crane_120.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автокраны", "/avtokrany/"), ("Вездеходы", crane_offroad.URL)]
    prose = crane_offroad.prose() + "<h2>Частые вопросы</h2>" + faq_html(crane_offroad.FAQ)
    page(crane_offroad.FILE, crane_offroad.TITLE, crane_offroad.DESC, crumbs,
         hero("Автокраны · 6×6 и 8×8", crane_offroad.H1, crane_offroad.LEAD, None,
              cta_label="Рассчитать подачу", comparison_link=("#proezd", "Сравнить шасси")),
         body(prose, related_geo(), lift_details=True, access_details=True, two_points=True,
              quote_documents=True, crane_models=crane_offroad.OPTIONS),
         [breadcrumb_ld(crumbs), service_ld(crane_offroad.H1, crane_offroad.LEAD, None),
          faq_ld(crane_offroad.FAQ), local_business_ld()])
    pages += 1

    # --- автовышки по высоте
    for h, pr in VYSHKI:
        d = VYSHKI_DATA[h]
        height = f"{h} {parameter_unit(h, 'метров')}"
        crumbs = [home, ("Автовышки","/avtovyshki/"), (height, "/avtovyshki/%d-metrov/" % h)]
        h1 = "Аренда автовышки " + height
        lead = d["intro"][0]
        faqs = (platform_prices.faq45(d["faqs"], dict(VYSHKI), PRICE_UPDATED_HUMAN) + [lift_45.FAQ]
                if h == 45 else d["faqs"])
        if h == 28:
            faqs = [rental_terms.lift_28_question(pr), window_height.FAQ, *faqs]
        prose = lift_spec.nearby(h, dict(VYSHKI))
        if h == 28:
            prose += window_height.windows()
        if h == 32:
            prose += site_hire.PLATFORM
            prose += ('<p>Нужно дотянуться до окна девятого этажа? '
                      '<a href="/avtovyshki/28-metrov/#na-kakoy-etazh">Рассчитайте высоту окна от стоянки</a> '
                      'и сравните два варианта подъезда к фасаду.</p>')
        if h in (28, 32):
            prose += mo_lift_delivery.LINK
        if h == 18:
            prose += lift_footprint.yard()
        if h in (28, 32, 50):
            prose += lift_basket.entry(h)
        if h == 32:
            prose += '<p>Если для рабочего задания 32 м мало, сравните <a href="/avtovyshki/35-metrov/">автовышки 35 м по высоте пола и нагрузке</a>.</p>'
        if h == 40:
            prose += '<p>Если в проекте достаточно 35 м рабочей высоты, <a href="/avtovyshki/35-metrov/">запросите смету на вышку 35 м</a> для того же времени на объекте.</p>'
        prose += vyshka_prose(h, pr, faqs)
        prose = mo_locations.with_link(prose, "вышки", h)
        prose = district_jobs.lift_routes(prose, h, dict(AVTOKRAN), dict(VYSHKI))
        rel = related_param(VYSHKI,"/avtovyshki/",("метров","metrov"),h,"Другие высоты") + related_geo() + related_types("avtovyshki")
        service_text = rental_terms.description(lead, f"{h} м", pr)
        ld = [breadcrumb_ld(crumbs), service_ld(h1, service_text, None), faq_ld(faqs), local_business_ld()]
        if h == 50:
            desc = ("Аренда автовышки 50 м с оператором в Москве и области. Ставка и подача по запросу. "
                    "Сравните габариты и опоры XCMG и RUTHMANN, запросите сметы на 45 и 50 м.")
        else:
            desc = seo_desc("Аренда автовышки %d м в Москве и области" % h,
                            "Ориентир %s за смену" % money(pr), d["focus"])
        if h in (40, 45):
            desc = rental_terms.lift_snippet(h, dict(VYSHKI))
        lift_title = seo_title(h1, "в Москве", shift_title_options(pr))
        if h == 40:
            lift_title = f"Аренда автовышки 40 м в Москве — {money(pr)} за смену | КРАН365"
        if h == 18:
            lift_title = f"Аренда автовышки 18 м в Москве — {money(pr)} за смену | КРАН365"
            desc = (f"Автовышка 18 м в Москве и области {money(pr)} за смену с оператором и топливом. "
                    "Подача отдельно. Сравните место под опоры и стоимость вышек 18 и 21 м.")
        if h in (18, 40, 50):
            ld[1].update(description=desc)
        if h == 45:
            desc = (f"Автовышка 45 м с оператором в Москве и области от {money(pr, estimate=True)} за смену без подачи. "
                    "Сравните вылет и габариты АГП-45Т и ML-45. Цена для КАМАЗа 6×6 по запросу.")
        if h == 32:
            lift_title = seo_title(f"Аренда автовышки {h} м в Москве", None,
                                   (f"{money(pr)}/смена", "цена смены"))
            detail = "Сравните высоту люльки и вылет у вышек 30 и 32 м."
            desc = (f"Автовышка {h} м в Москве и области {money(pr)} за смену с оператором и топливом. "
                    "Подача отдельно. " + detail)
        if h == 28:
            lift_title = f"Аренда автовышки 28 м в Москве — {money(pr, estimate=True)} за 8 ч | КРАН365"
            desc = (f"Автовышка 28 м в Москве и области — {money(pr, estimate=True)} за 8 часов с оператором и топливом. "
                    "Подача отдельно. Рассчитайте итог с подачей и сравните с тарифом 7+1.")
            ld[1].update(description=desc, offers=shifts.offer(shifts.LIFT))
        page("avtovyshki/%d-metrov/index.html" % h,
             lift_title, desc, crumbs,
             hero("Автовышки · %d м" % h, h1, lead, pr,
                  price_unit="за 8 часов" if h == 28 else "ориентир за смену", show_hour=False, from_price=h != 28,
                  cta_label="Запросить смету" if h == 50 else "Рассчитать стоимость и подачу",
                  comparison_link={18: ("#smena-18-21", "Сравнить 18 и 21 м"),
                                   40: ("#lyulka-40", "Размеры люльки"),
                                   50: ("#dve-smety", "Сравнить 45 и 50 м"),
                                   28: ("#smena-28", "Сравнить с тарифом 7+1")}.get(h)),
             body(prose, rel, platform=h), ld)
        pages += 1

    # Класс по техзаданию, без ставки в таблице цен.
    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("15 и 16 метров", lift_16.URL)]
    prose = lift_16.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_16.FAQ)
    page(lift_16.FILE, lift_16.TITLE, lift_16.DESC, crumbs,
         hero("Автовышки · 15 и 16 м", lift_16.H1, lift_16.LEAD, None, show_hour=False,
              cta_label="Запросить смету", comparison_link=("#avtovyshka-15-m", "Сравнить мини-автовышки")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_16.H1, lift_16.LEAD, None),
          faq_ld(lift_16.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("20 метров", lift_20.URL)]
    prose = lift_20.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_20.FAQ)
    page(lift_20.FILE, lift_20.TITLE, lift_20.DESC, crumbs,
         hero("Автовышки · 20 м", lift_20.H1, lift_20.LEAD, None, show_hour=False,
              cta_label="Запросить стоимость", comparison_link=("#sravnenie-20", "Сравнить 20 и 21 м")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_20.H1, lift_20.LEAD, None),
          faq_ld(lift_20.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("22 метра", lift_22.URL)]
    prose = lift_22.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_22.FAQ)
    page(lift_22.FILE, lift_22.TITLE, lift_22.DESC, crumbs,
         hero("Автовышки · 22 м", lift_22.H1, lift_22.LEAD, None, show_hour=False,
              cta_label="Запросить стоимость", comparison_link=("#proezd-22", "Проверить въезд")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_22.H1, lift_22.LEAD, None),
          faq_ld(lift_22.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("24 метра", lift_24.URL)]
    prose = lift_24.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_24.FAQ)
    page(lift_24.FILE, lift_24.TITLE, lift_24.DESC, crumbs,
         hero("Автовышки · 24 м", lift_24.H1, lift_24.LEAD, None, show_hour=False,
              cta_label="Запросить стоимость", comparison_link=("#modeli", "Сравнить модели")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_24.H1, lift_24.LEAD, None),
          faq_ld(lift_24.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("25 метров", lift_25.URL)]
    prose = lift_25.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_25.FAQ)
    page(lift_25.FILE, lift_25.TITLE, lift_25.DESC, crumbs,
         hero("Автовышки · 25 м", lift_25.H1, lift_25.LEAD, None, show_hour=False,
              cta_label="Запросить цену", comparison_link=("#smeta-25", "Сравнить две сметы")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_25.H1, lift_25.LEAD, None),
          faq_ld(lift_25.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("60 и 70 метров", lift_high.URL)]
    prose = lift_high.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_high.FAQ)
    page(lift_high.FILE, lift_high.TITLE, lift_high.DESC, crumbs,
         hero("Автовышки · по запросу", lift_high.H1, lift_high.LEAD, None, show_hour=False,
              cta_label="Запросить стоимость", comparison_link=("#vylet", "Сравнить вылет")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_high.H1, lift_high.LEAD, None),
          faq_ld(lift_high.FAQ), local_business_ld()])

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("35 метров", lift_35.URL)]
    prose = lift_35.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_35.FAQ)
    page(lift_35.FILE, lift_35.TITLE, lift_35.DESC, crumbs,
         hero("Автовышки · 35 м", lift_35.H1, lift_35.LEAD, None, show_hour=False,
              cta_label="Запросить цену", comparison_link=("#vylet-35", "Сравнить вылет")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_35.H1, lift_35.LEAD, None),
          faq_ld(lift_35.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("30 метров", lift_30.URL)]
    prose = lift_30.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_30.FAQ)
    page(lift_30.FILE, lift_30.TITLE, lift_30.DESC, crumbs,
         hero("Автовышки · 30 м", lift_30.H1, lift_30.LEAD, None, show_hour=False,
              cta_label="Запросить стоимость", comparison_link=("#zona-30", "Проверить вылет")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_30.H1, lift_30.LEAD, None),
          faq_ld(lift_30.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("На час", lift_hour.URL)]
    prose = lift_hour.prose(dict(VYSHKI)[28]) + "<h2>Частые вопросы</h2>" + faq_html(lift_hour.FAQ)
    page(lift_hour.FILE, lift_hour.TITLE, lift_hour.DESC, crumbs,
         hero("Автовышки · короткий выезд", lift_hour.H1, lift_hour.LEAD, None, show_hour=False,
              cta_label="Запросить смету", comparison_link=("#vremya", "Рассчитать время")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_hour.H1, lift_hour.LEAD, None),
          faq_ld(lift_hour.FAQ), local_business_ld()])
    pages += 1

    region = mo_lift_delivery
    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("Московская область", region.URL)]
    prose = region.content(dict(VYSHKI)) + "<h2>Частые вопросы</h2>" + faq_html(region.FAQ)
    service = service_ld(region.H1, region.LEAD, None, area="Московская область")
    service["offers"] = shifts.offer(shifts.LIFT)
    page(region.FILE, region.TITLE, region.DESC, crumbs,
         hero("Автовышки · Подмосковье", region.H1, region.LEAD, None, show_hour=False,
              cta_label="Запросить смету", comparison_link=("#podacha", "Рассчитать подачу")),
         body(prose, related_geo(), platform=28),
         [breadcrumb_ld(crumbs), service, faq_ld(region.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("С люлькой", lift_basket.URL)]
    prose = lift_basket.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_basket.FAQ)
    page(lift_basket.FILE, lift_basket.TITLE, lift_basket.DESC, crumbs,
         hero("Автовышки · подбор люльки", lift_basket.H1, lift_basket.LEAD, None, show_hour=False,
              cta_label="Запросить расчёт", comparison_link=("#razmery-lyulki", "Сравнить люльки")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_basket.H1, lift_basket.LEAD, None),
          faq_ld(lift_basket.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("Телескопическая", lift_telescope.URL)]
    prose = lift_telescope.prose(dict(VYSHKI)[28]) + "<h2>Частые вопросы</h2>" + faq_html(lift_telescope.FAQ)
    page(lift_telescope.FILE, lift_telescope.TITLE, lift_telescope.DESC, crumbs,
         hero("Автовышки · тип стрелы", lift_telescope.H1, lift_telescope.LEAD, None, show_hour=False,
              cta_label="Рассчитать смену", comparison_link=("#vylet", "Проверить вылет")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_telescope.H1, lift_telescope.LEAD, None),
          faq_ld(lift_telescope.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Автовышки", "/avtovyshki/"), ("Вездеход", lift_offroad.URL)]
    prose = lift_offroad.prose() + "<h2>Частые вопросы</h2>" + faq_html(lift_offroad.FAQ)
    page(lift_offroad.FILE, lift_offroad.TITLE, lift_offroad.DESC, crumbs,
         hero("Автовышки · 4×4 и 6×6", lift_offroad.H1, lift_offroad.LEAD, None, show_hour=False,
              cta_label="Запросить смету", comparison_link=("#rasstoyanie", "Рассчитать расстояние")),
         body(prose, related_geo(), platform=True),
         [breadcrumb_ld(crumbs), service_ld(lift_offroad.H1, lift_offroad.LEAD, None),
          faq_ld(lift_offroad.FAQ), local_business_ld()])
    pages += 1

    # --- манипуляторы по грузоподъёмности стрелы
    for t, pr in MANIP:
        d = MANIP_DATA[t]
        weight = "%d %s" % (t, "тонны" if t == 3 else "тонн")
        crumbs = [home, ("Манипуляторы", "/manipulyatory/"), (weight, "/manipulyatory/%d-tonn/" % t)]
        h1 = "Аренда манипулятора " + weight
        lead = d["intro"][0]
        prose = manip_prose(t, pr)
        rel = related_param(MANIP, "/manipulyatory/", ("тонн", "tonn"), t, "Другие классы по стреле") + related_tasks() + related_geo()
        ld = [breadcrumb_ld(crumbs), service_ld(h1, lead, None), faq_ld(d["faqs"]), local_business_ld()]
        page("manipulyatory/%d-tonn/index.html" % t,
             seo_title(h1, "в Москве", title_price(pr, estimate=True)),
             seo_desc("Манипулятор %s по стреле с оператором в Москве и области" % weight,
                      ("Ориентир %s за смену" % money(pr, estimate=True)) if pr else "Стоимость по расчёту",
                      "Подбор по вылету и параметрам борта." if t == 3 else
                      "Подача отдельно. Расчёт подъёма или перевозки по адресам." if t == 5 else
                      "Два адреса, груз на вылете и размеры борта." if t == 7 else "Борт и подача по адресу"),
             crumbs, hero("Манипуляторы · %d т по стреле" % t, h1 + " в Москве", lead, pr,
                          price_unit="ориентир за смену", show_hour=False,
                          cta_label="Рассчитать работу и подачу" if t in (3, 5, 7) else "Заказать"),
             body(prose, rel, lift_details=t in (3, 5, 7)), ld)
        pages += 1

    # --- марки автокранов
    for slug, name, txt in MARKI:
        d = MARKI_DATA[slug]
        verified_lineup = bool(d.get("price_classes"))
        sany = slug == "sany"
        crane_models = crane_brands.model_names(slug, name, d)
        crane_models += tuple(model for model, _, _ in crane_brands.secondary_models(slug, name, d, class_models()))
        crane_models += tuple((key, label) for key, label, _ in model_plan.comparisons(slug))
        crumbs = [home, ("Автокраны","/avtokrany/"), (name, "/avtokrany/marki/%s/" % slug)]
        h1 = MARKA_H1_OVERRIDE.get(slug, "Аренда автокрана %s" % name)
        lead = d["intro"][0]
        prose = marka_prose(slug, name)
        rel = related_marki(slug) + related_tonnages(-1) + related_geo(all_cities=True)
        service = service_ld(h1, lead, None)
        ld = [breadcrumb_ld(crumbs), service, faq_ld(d["faqs"]), local_business_ld()]
        description = (seo_desc("Аренда автокранов SANY в Москве и области",
                                "Сравните модели от 25 до 120 т. Для крана 80 т выберите STC800 или STC800T5",
                                "Смета по адресу и дате") if sany else
                       seo_desc("Аренда автокранов Terex Demag в Москве и области",
                                "Модели AC 100-4L и AC 250-5, обозначения Tadano, габариты и расчёт подачи") if slug == "terex" else
                       seo_desc("Аренда автокранов XCMG в Москве и области",
                                "Модели 25, 50, 70 и 100 т. Габариты XCT50G5-1S и XCT70_S",
                                "Укажите модель в заявке") if slug == "xcmg" else
                       seo_desc("Аренда автокранов Liebherr в Москве и области",
                                "Модели LTM, в том числе LTM 1160-5.2 класса 180 т",
                                "Расчёт по вылету, адресу и дате") if slug == "liebherr" else
                       seo_desc("Аренда автокранов %s в Москве и области" % name,
                                "Заводские модели, рабочий вылет и условия подачи",
                                "Смета по адресу и дате") if verified_lineup else
                       seo_desc("Аренда автокранов %s в Москве и области: модели, характеристики и ориентиры по тоннажу" % name,
                                "Расчёт техники и подачи по адресу"))
        title = ("Аренда автокрана KATO (Като) в Москве — 25 и 35 т | КРАН365" if slug == "kato" else
                 seo_title(h1, "в Москве", "модели" if verified_lineup and slug != "xcmg" else "модели и цены"))
        if sany:
            title = "Аренда автокрана SANY в Москве — модели и цены за смену | КРАН365"
        if slug == "liebherr":
            title = "Аренда автокрана Liebherr в Москве — цены на 1 и 2 смены | КРАН365"
            description = ("Аренда автокрана Либхер в Москве и области с оператором. Сравните 12 моделей LTM от 50 до 250 т. "
                           f"Класс 60 т {money(dict(AVTOKRAN)[60])} за смену. Подача отдельно.")
        if slug == "ivanovec":
            title = "Аренда автокрана «Ивановец» в Москве — 16, 25 и 40 т | КРАН365"
            description = ("Автокраны «Ивановец» с оператором в Москве и области. Для класса 25 т смена от 23 880 ₽. "
                           "Сравните стрелы 21 и 30,7 м и размеры восьми моделей. Подача отдельно.")
        if slug == "grove":
            title = "Аренда автокрана Grove GMK в Москве — модели и цены | КРАН365"
        if slug in ("kato", "grove"):
            description = rental_terms.brand_snippet(slug, dict(AVTOKRAN))
        if slug in ("sany", "xcmg", "zoomlion"):
            small, large = brand_quotes.MODELS[name]
            description = (f"Аренда автокрана {name} в Москве и области. {small} на 25 т и {large} на 50 т. "
                           "Запросите наличие, цену смены с машинистом и стоимость подачи.")
        page("avtokrany/marki/%s/index.html" % slug,
             title, description,
             crumbs, hero("Автокраны · %s" % name, h1, lead, None,
                          cta_label="Рассчитать аренду и подачу" if verified_lineup else "Заказать"),
             body(prose, rel, lift_details=True, crane_models=crane_models, access_details=True, two_points=True), ld)
        pages += 1

    # --- страницы под задачи клиента
    for slug, name, rod, lead, tech, pr, faqs in TASKS:
        crumbs = [home, ("Услуги","/uslugi/"), (name, "/uslugi/%s/" % slug)]
        project_title = PROJECT_LIFT_TASKS.get(slug)
        h1 = project_title + " в Москве и области" if project_title else TASK_H1_OVERRIDE.get(slug, name + " краном в Москве и области")
        # intro[0] — развёрнутый ответ с фактом; выносим его в hero-lead (это intro-ответ страницы),
        # кроме случая с доверенной ссылкой в первом абзаце (hero экранирует). Тогда — angle.
        if slug == "podem-na-kryshu":
            faqs = [("Как оценить время ожидания автокрана при замене оборудования на кровле?",
                     "Сложите две паузы без другой работы. Первая длится от готовности крана до допуска на крышу, "
                     "вторая — от готовности снятого блока к погрузке до прибытия машины за ним. "
                     "Две паузы по два часа дают четыре часа ожидания. Какая часть войдёт в смену и сколько придётся доплатить, уточните в смете."),
                    site_hire.ROOF_FAQ,
                    *roof_access.questions(dict(AVTOKRAN), dict(VYSHKI)), *faqs]
        if slug == "montazh-metallokonstrukciy":
            crane32 = dict(AVTOKRAN)[32]
            lift28 = dict(VYSHKI)[28]
            faqs = [
                ("Сколько стоят кран на одну смену и вышка на две при монтаже металлоконструкций?",
                 f"Если по схеме работ согласованы кран 32 т и автовышка 28 м, аренда обойдётся {money(crane32 + 2*lift28)}. "
                 f"Смена крана стоит {money(crane32)}, две смены вышки по 8 часов — {money(2*lift28, estimate=True)}. "
                 "Включены операторы и топливо. Подачу каждой машины, оснастку и работу монтажников считают отдельно."),
                ("Как посчитать долю аренды автокрана на тонну металлоконструкций?",
                 f"Разделите стоимость смен автокрана на массу всей партии. Например, две смены крана 32 т стоят {money(2*crane32)}. "
                 f"Для партии 20 т на каждую тонну приходится {money(round(2*crane32/20))} аренды крана без подачи. "
                 "Работа монтажников и вышки сюда не входит. Для подбора крана нужны масса каждого элемента с оснасткой, высота и вылет."),
                *faqs]
        if slug == "ustanovka-bytovki":
            faqs = [cabin_move.FAQ, *faqs]
        _t_intro = TASKS_DATA[slug]["intro"]
        _t_promote = bool(_t_intro) and "<a " not in _t_intro[0]
        _hero_lead = _t_intro[0] if _t_promote else TASKS_DATA[slug]["angle"]
        prose = task_prose(slug, tech, faqs, rod, skip_intro0=_t_promote)
        cabin = slug == "ustanovka-bytovki"
        roof_lift = slug == "podem-na-kryshu"
        if roof_lift:
            prose = ('<p><a href="#materialy-na-krovlyu">Подача кровельных материалов</a> · '
                     '<a href="#pauzy-krana">Посчитать время ожидания крана по графику работ</a>. '
                     'Если перевозчик заберёт старый блок позже, укажите время его приезда. '
                     'Ставка за простой для этого расчёта не нужна.</p>') + prose
            prose = prose.replace('<h2>Частые вопросы</h2>', site_hire.ROOF + '<h2>Частые вопросы</h2>', 1)
            crane_price = money(dict(AVTOKRAN)[50])
            _hero_lead = ("Подберём автокран для подъёма оборудования и материалов на кровлю в Москве и области. Укажите массу с оснасткой, высоту и вылет. "
                          f"Если подходит кран 50 т, ориентир за смену с машинистом и топливом — {crane_price}. "
                          "Подачу и оснастку считаем отдельно. При замене сравним один выезд с ожиданием и две подачи.")
        unloading = slug == "razgruzka-fur"
        haulage = slug in {"vyvoz-grunta", "vyvoz-snega"}
        single_machine = slug in {"ustanovka-stolbov", "uborka-snega-mtz"}
        estimate = cabin or roof_lift or unloading or project_title is not None or haulage or slug == "demontazh-zdaniy" or single_machine
        rel = related_tasks(slug) + related_types() + related_geo()
        service = service_ld(project_title or name, _hero_lead if roof_lift else lead, None if single_machine else pr)
        ld = [breadcrumb_ld(crumbs), service, faq_ld(faqs), local_business_ld()]
        description = (
            f"Подъём оборудования и материалов на крышу в Москве. Автокран 50 т — {crane_price} за смену. "
            "Подача и оснастка отдельно. Расчёт по точкам и графику."
            if roof_lift else seo_desc("%s в Москве и области: %s" % (name, lc_first(TASKS_DATA[slug]["angle"])),
                                      "Как проходит работа и что подготовить",
                                      "Расчёт с учётом адреса и вылета" if estimate else "Оператор в стоимости, подача от 1 дня")
        )
        steel = slug in {"montazh-metallokonstrukciy", "montazh-angara"}
        if steel:
            description = seo_desc(project_title + " в Москве и области", "Сравните цены для 25, 32 и 50 т, рассчитайте аренду по этапам и скачайте ведомость подъёмов")
        if slug == "montazh-metallokonstrukciy":
            crane25 = dict(AVTOKRAN)[25]
            price25 = money(crane25, estimate=True).replace(" ", "\u00a0")
            price32 = money(crane32).replace(" ", "\u00a0")
            _hero_lead = (f"В КРАН365 аренда дорожного автокрана 25 т для подачи колонн, балок и ферм стоит {price25} за 8 часов. "
                          f"Автокран 32 т — {price32} за смену. Крановщик и топливо включены. Подачу, сборку и крепление считают отдельно.")
            description = (f"Дорожный автокран 25 т для монтажа металлоконструкций в Москве и области — {price25} за 8 часов без подачи. "
                           "Составьте ведомость колонн и ферм и рассчитайте смены.")
            service.update({"url": SITE + f"/uslugi/{slug}/", "description": _hero_lead,
                            "offers": [shifts.task_offer(shifts.CRANE, "Аренда с машинистом и топливом для подъёма колонн, балок и ферм. Без подачи, сборки и крепления.")]})
        if haulage:
            description = lead
        if slug == "demontazh-zdaniy":
            description = "Демонтаж зданий в Москве и области. Расчёт по объекту с учётом техники, погрузки и вывоза. Что передать для сметы."
        if single_machine:
            description = f"{name} в Москве и области. Ориентир за смену машины, условия подачи и расчёт по адресу. Техника — {tech}."
        trust = TRUST
        if cabin or roof_lift or project_title:
            trust = trust.replace("Подбираем технику под задачу", "Подбираем кран под объект")
        if estimate:
            trust = trust.replace("Оператор входит в стоимость", "Состав работ по смете")
        cta_label = {
            "ustanovka-bytovki": "Рассчитать перевозку и установку",
            "podem-na-kryshu": "Запросить смету по объекту",
            "razgruzka-fur": "Рассчитать разгрузку",
            "vyvoz-grunta": "Рассчитать вывоз грунта",
            "vyvoz-snega": "Рассчитать вывоз снега",
            "montazh-angara": "Рассчитать кран для ангара",
            "montazh-metallokonstrukciy": "Запросить смету",
            "takelazhnye-raboty": "Рассчитать такелаж",
            "ustanovka-septika": "Рассчитать перевозку и подачу",
        }.get(slug, "Заказать")
        if unloading:
            price25 = money(dict(AVTOKRAN)[25], estimate=True)
            description = (f"Разгрузка фуры в Москве и области. Дорожный автокран 25 т — {price25} за 8 часов "
                           "с машинистом и топливом. Подача отдельно. Расчёт для двух фур.")
            _hero_lead = (f"Если для разгрузки фуры подходит дорожный автокран 25 т, в КРАН365 смена 8 часов "
                          f"стоит {price25} с машинистом и топливом. Подачу считаем отдельно. "
                          "Укажите массу самого тяжёлого места, вылет и время прибытия фуры. "
                          "Подберём автокран или манипулятор с учётом графика склада.")
            service.update({"url": SITE + "/uslugi/razgruzka-fur/", "description": _hero_lead})
        if cabin:
            _hero_lead = cabin_move.LEAD
            description = cabin_move.DESC
            service.update({"url": SITE + cabin_move.URL, "description": _hero_lead})
            prose = cabin_move.COST + prose
        lift_details = cabin or roof_lift or project_title is not None or slug == "razgruzka-fur"
        page("uslugi/%s/index.html" % slug,
             f"Автокран для монтажа металлоконструкций в Москве — 25 т за {money(crane25, estimate=True)}" if slug == "montazh-metallokonstrukciy" else
             f"Разгрузка фуры в Москве — автокран 25 т за {price25}/8 ч" if unloading else
             cabin_move.TITLE if cabin else
             f"Подъём оборудования на кровлю в Москве — кран 50 т {crane_price}" if roof_lift else
             seo_title(project_title or TASK_TITLE_CORE.get(slug, name), "в Москве", ["ставка за смену"] if single_machine else title_price(pr)),
             description,
             crumbs, hero("Услуги", h1, _hero_lead, pr, show_hour=not estimate,
                          price_unit=("ориентир за смену · " + tech) if single_machine else "/ смена",
                          cta_label=cta_label, comparison_link=("#raschet-smen-na-obekte", "Рассчитать смены") if roof_lift else
                          ("#steel-budget", "Смены крана и вышки") if steel else None),
             body(prose, rel, lift_details=lift_details, access_details=cabin or steel or roof_lift, loading=haulage,
                  equipment_route=roof_lift, roof_order=roof_lift, two_points=cabin or steel or roof_lift, steel_schedule=steel) + trust, ld)
        pages += 1

    rates = dict(VYSHKI)
    for task, cta, anchor in (
        (sign_platform, "Указать адреса и время", "#sign-rates"),
        (lighting, "Указать зоны и время", "#light-rates"),
        (winter_platform, "Указать дома и время", "#winter-rates"),
    ):
        crumbs = [home, ("Услуги", "/uslugi/"), (task.H1, f"/uslugi/{task.SLUG}/")]
        faqs = task.faqs(rates)
        prose = (mo_locations.with_link(task.prose(rates, PRICE_UPDATED_HUMAN), "вышки")
                 + (ruza.lighting_link() if task is lighting else "")
                 + city_lifts.service_links(task.SLUG) + mo_city_examples.related_estimate(task.SLUG)
                 + "<h2>Частые вопросы</h2>" + faq_html(faqs))
        rel = related_param(VYSHKI, "/avtovyshki/", ("метров", "metrov"), -1, "Высота подъёма") + related_geo()
        service = service_ld(task.H1, task.LEAD, None)
        if task is winter_platform:
            service.update({"url": SITE + task.URL,
                            "offers": [shifts.task_offer(shifts.LIFT, "Аренда с оператором и топливом для бригады заказчика. Без подачи и очистки кровли.")]})
        page(task.FILE, task.TITLE, task.DESC, crumbs,
             hero("Услуги", task.H1, task.LEAD, None, show_hour=False,
                  cta_label=cta, comparison_link=(anchor, "Сравнить смены")),
             body(prose, rel, platform=True),
             [breadcrumb_ld(crumbs), service, faq_ld(faqs), local_business_ld()])
        pages += 1

    task = hire_request
    crumbs = [home, ("Для организаций", "/dlya-organizaciy/"), ("Заявка к договору", task.URL)]
    service = service_ld(task.H1, task.LEAD, None)
    service.update({"name": task.H1, "url": SITE + task.URL})
    prose = task.prose() + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.DESC, crumbs,
         hero("Москва и Московская область", task.H1, task.LEAD, None, show_hour=False,
              cta_label="Составить график", cta_href="#grafik", comparison_link=("#blanki", "Скачать бланки")),
         body(prose, related_geo(), quote_documents=True),
         [breadcrumb_ld(crumbs), service, faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    task = reutov_cranes
    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), ("Реутов", "/geo/reutov/"), ("Автокраны", task.URL)]
    service = service_ld(task.H1, task.LEAD, None, area="Реутов")
    service.update({"name": task.H1, "url": SITE + task.URL, "offers": [shifts.offer(shifts.CRANE)]})
    prose = task.prose(dict(AVTOKRAN)) + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.DESC, crumbs,
         hero("Реутов · Московская область", task.H1, task.LEAD, None, show_hour=False,
              cta_label="Рассчитать подачу", comparison_link=("#ceny", "Сравнить цены")),
         body(prose, "", quote_documents=True, lift_details=True, access_details=True, two_points=True),
         [breadcrumb_ld(crumbs), service, faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    task = brand_quotes
    crumbs = [home, ("Автокраны", "/avtokrany/"), ("SANY, XCMG и Zoomlion", task.URL)]
    service = service_ld(task.H1, task.LEAD, None)
    service.update({"name": task.H1, "url": SITE + task.URL})
    prose = task.prose() + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.DESC, crumbs,
         hero("Аренда с машинистом", task.H1, task.LEAD, None, show_hour=False,
              cta_label="Запросить расчёт", comparison_link=("#sravnenie", "Сравнить модели")),
         body(prose, related_geo(), quote_documents=True, lift_details=True, access_details=True, two_points=True),
         [breadcrumb_ld(crumbs), service, faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    task = two_machines
    crumbs = [home, ("Услуги", "/uslugi/"), ("Автокран и автовышка", task.URL)]
    service = service_ld(task.H1, task.LEAD, None)
    service["name"] = task.H1
    service["offers"] = {"@type": "Offer", "name": "По одной смене 8 часов на каждую машину",
                         "url": SITE + task.URL, "priceCurrency": "RUB", "price": task.CRANE + task.LIFT,
                         "description": task.LEAD}
    prose = task.prose() + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.DESC, crumbs,
         hero("Аренда двух машин", task.H1, task.LEAD, None, show_hour=False,
              cta_label="Указать сроки", comparison_link=("#smeny", "Сравнить смены")),
         body(prose, related_geo(), quote_documents=True),
         [breadcrumb_ld(crumbs), service, faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    task = facade_ac
    crumbs = [home, ("Услуги", "/uslugi/"), ("Вышка для кондиционера", task.URL)]
    service = service_ld(task.H1, task.LEAD, None)
    service["offers"] = shifts.offer(shifts.LIFT)
    prose = task.prose(dict(VYSHKI)) + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.DESC, crumbs,
         hero("Москва и Московская область", task.H1, task.LEAD, None, show_hour=False,
              cta_label="Запросить технику", comparison_link=("#dve-steny", "Рассчитать время бригады")),
         body(prose, related_geo(), quote_documents=True),
         [breadcrumb_ld(crumbs), service, faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    task = road_slabs
    rate = dict(AVTOKRAN)[25]
    assert rate == shifts.PRICES[shifts.CRANE]
    lead = task.lead(rate)
    crumbs = [home, ("Услуги", "/uslugi/"), ("Автокран для дорожных плит", task.URL)]
    service = service_ld(task.H1, lead, None)
    service["offers"] = shifts.offer(shifts.CRANE)
    prose = task.prose(rate) + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.description(rate), crumbs,
         hero("Москва и Московская область", task.H1, lead, None, show_hour=False,
              cta_label="Запросить кран", comparison_link=("#raschet", "Рассчитать стоимость на плиту")),
         body(prose, related_geo(), lift_details=True, two_points=True, access_details=True),
         [breadcrumb_ld(crumbs), service, faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    task = container_unloading
    crumbs = [home, ("Услуги", "/uslugi/"), ("Разгрузка контейнеров", "/uslugi/razgruzka-konteynerov/")]
    prose = task.body(dict(AVTOKRAN), shifts.DATE_RU) + "<h2>Частые вопросы</h2>" + faq_html(task.FAQ)
    page(task.FILE, task.TITLE, task.DESC, crumbs,
         hero("Автокраны · Москва и область", task.H1, task.LEAD, None, show_hour=False,
              cta_label="Запросить стоимость", comparison_link=("#cena-ustanovki", "Сравнить сметы")),
         body(prose, related_geo(), lift_details=True),
         [breadcrumb_ld(crumbs), service_ld(task.H1, task.LEAD, None), faq_ld(task.FAQ), local_business_ld()])
    pages += 1

    # --- хаб услуг
    crumbs = [home, ("Услуги","/uslugi/")]
    cards = "".join('<tr><td><a href="/uslugi/%s/" style="color:var(--ink)">%s</a></td><td>%s</td><td><b>%s</b></td></tr>' % (
        s, esc(n), esc(t), (money(p, estimate=True) + " за смену машины") if p else "По смете") for s, n, _, _, t, p, _ in TASKS)
    cards += (f'<tr><td><a href="{two_machines.URL}">Аренда автокрана и автовышки вместе</a></td>'
              f'<td>Кран 25 т и вышка 28 м с операторами и топливом</td><td><b>{two_machines.BOTH} за 8 часов каждой машины без подачи</b></td></tr>')
    cards += (f'<tr><td><a href="{facade_ac.URL}">Автовышка для монтажа кондиционеров</a></td>'
              f'<td>Вышка 28 м с оператором для вашей бригады</td><td><b>{facade_ac.LIFT} за 8 часов без подачи</b></td></tr>')
    cards += (f'<tr><td><a href="{road_slabs.URL}">Автокран для укладки дорожных плит</a></td>'
              f'<td>25 т при подтверждении подбора</td><td><b>{road_slabs.rub(rate)} за 8 часов без подачи</b></td></tr>')
    cards += ('<tr><td><a href="/uslugi/razgruzka-konteynerov/">Разгрузка и установка контейнеров 20 и 40 футов</a></td>'
              '<td>Автокран с оператором</td><td><b>По массе и вылету</b></td></tr>')
    cards += (f'<tr><td><a href="/uslugi/{sign_platform.SLUG}/">Монтаж и замена вывесок</a></td>'
              '<td>Автовышка с оператором</td><td><b>По адресу и высоте</b></td></tr>')
    cards += (f'<tr><td><a href="/uslugi/{lighting.SLUG}/">Автовышка для замены светильников</a></td>'
              '<td>С оператором, без электромонтажа</td><td><b>По адресу и высоте</b></td></tr>')
    cards += (f'<tr><td><a href="{winter_platform.URL}">Автовышка для очистки крыш от снега</a></td>'
              '<td>С оператором, для вашей бригады</td><td><b>По высоте и графику</b></td></tr>')
    prose = (
        '<p>Заказчику редко нужен «автокран 32 тонны» — ему нужно поставить ангар, поднять оборудование '
        'на крышу или вывезти грунт. КРАН365 подбирает технику, рассчитывает подачу по адресу '
        'и согласует состав работ.</p>'
        '<p><a href="#ceny-za-smenu">Прайс по видам техники</a> · '
        '<a href="#smeta-na-tehniku">Рассчитать смены нескольких машин</a></p>'
        '<p>Подъём оборудования на кровлю рассчитываем по объекту. В смете отдельными строками '
        'указываем подачу и смены автокрана, согласованную оснастку и дополнительные работы. '
        '<a href="/uslugi/podem-na-kryshu/#ot-chego-zavisit-stoimost-podyoma-oborudovaniya-na-krovlyu">Из чего складывается смета на подъём</a>.</p>'
        '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Услуга</th><th>Техника</th><th>Ориентир</th></tr></thead><tbody>%s</tbody></table></div>' % cards)
    prose += fleet_estimate.price_section(AVTOKRAN, VYSHKI, MANIP, EKSK, SAMOSVAL, TASKS, PRICE_UPDATED, PRICE_UPDATED_HUMAN, TYPE_BY_SLUG["traly"]["price"])
    prose += (
        '<h2>Что мы спрашиваем при заявке</h2>'
        '<p>Для расчёта нужны адрес и параметры задачи. Для вывоза грунта или снега укажите объём, способ погрузки и пункт приёма. '
        'Если ответов пока нет — присылайте фото площадки или чертёж, разберёмся сами.</p>'
        '<ul>'
        '<li><b>Что поднимаем или перевозим</b> — масса и габариты груза</li>'
        '<li><b>Куда подать груз</b> — высота установки и препятствия на пути</li>'
        '<li><b>Где встанет техника</b> — расстояние до точки работ и что между ними</li>'
        '<li><b>Когда и на сколько</b> — дата, время и предполагаемая длительность</li>'
        '</ul>'
        '<h2>Три вещи, которые чаще всего срывают работы</h2>'
        '<p>По нашему опыту, техника простаивает не из-за поломок, а из-за неготовности объекта — вот 3 частые причины. '
        'Проверьте эти пункты до того, как машина выедет.</p>'
        '<ul>'
        '<li><b>Негде встать.</b> Согласуйте место установки и размеры опорного контура по модели крана. '
        'Пришлите фото проезда и площадки, особенно во дворах.</li>'
        '<li><b>Груз не готов.</b> Конструкции не разложены, ёмкость не привезена, котлован не выкопан — '
        'смена идёт, работа стоит.</li>'
        '<li><b>Нет ответственного.</b> Нужен человек, который встретит технику, покажет точки работ '
        'и примет груз. Без него крановщик ждёт.</li>'
        '</ul>'
        '<h2>Как считается стоимость</h2>'
        '<div class="price-terms"><p class="price-terms__note">В таблице показаны ориентиры по разным услугам. '
        'Ставку, продолжительность работ, подачу и доплаты согласуем по адресу и дате. '
        'При тяжёлом монтаже отдельно уточняем потребность в доставке противовеса и подготовке маршрута.</p></div>'
        '<p>Для расчёта выезда смотрите <a href="/geo/moskva/#podacha-tehniki-v-moskve">условия подачи техники в Москве</a> и '
        '<a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta">состав сметы подачи автокрана по области</a>.</p>')
    faqs_u = [("Как понять, какая техника нужна?","Опишите задачу, массу груза, высоту и расстояние до точки работ. Приложите фото площадки или чертёж. По этим данным подберём модель и рассчитаем стоимость."),
              ("Что делать, если я не знаю точную массу груза?","Назовите, что это за груз и его габариты — по типовым конструкциям масса известна. Для нестандартного оборудования подойдёт паспорт или чертёж."),
              ("Работаете с частными лицами?","Да, работаем и с организациями, и с частными заказчиками. Для юрлиц — договор, счёт, закрывающие документы и ЭДО."),
              ("Есть ли работа в выходные и ночью?","Запросы принимаем круглосуточно. Возможность работы, условия доступа и стоимость согласуем по объекту и дате."),
              ("Можно ли объединить несколько работ в один выезд?","Пришлите список задач, все адреса и порядок работ. Уточним, подходит ли одна машина и сколько времени и выездов нужно.")]
    prose += "<h2>Частые вопросы</h2>" + faq_html(faqs_u)
    services = service_ld("Услуги спецтехники", "Аренда спецтехники под конкретные задачи в Москве и области", None)
    ld = [breadcrumb_ld(crumbs), services, faq_ld(faqs_u), local_business_ld()]
    page("uslugi/index.html", "Услуги спецтехники в Москве и области — цены за смену | КРАН365",
         "Прайс на аренду спецтехники в Москве и области. Сравните ставки и рассчитайте смены автокрана, манипулятора, автовышки и другой техники в одной заявке.",
         crumbs, hero("Услуги", "Услуги спецтехники под вашу задачу",
                      "Подбираем технику под монтаж, разгрузку, подъём оборудования и земляные работы в Москве "
                      "и Московской области. Для расчёта сообщите адрес, дату и параметры задачи.", None),
         fleet_estimate.attach_order(body(prose, related_tasks() + related_types())) + TRUST, ld)
    pages += 1

    # --- автокраны по длине стрелы
    for m_, pr, tn in STRELA:
        d = STRELA_DATA[m_]
        models = (("Ивановец КС-45717К-1В",) if m_ == 21 else
                  tuple(tonnage_model_name(row[0]) for row in d["model_examples"]))
        crumbs = [home, ("Автокраны","/avtokrany/"), ("стрела %d м" % m_, "/avtokrany/strela-%d-metrov/" % m_)]
        h1 = "Аренда автокрана со стрелой %d м" % m_
        lead = d["intro"][0]
        if m_ == 40:
            lead = lead.format(rate50=money(pr).lower())
        if m_ in BOOM_MODEL_CLASSES:
            rates = dict(AVTOKRAN)
            highlights = {
                30: f'Смена крана 25 т — {money(rates[25])}, 32 т — {money(rates[32])}',
                50: f'Смена крана 70 т — {money(rates[70])}. Для 80 т цену уточняем по запросу',
                60: f'Смена крана 90 т — {money(rates[90])}, 100 т — {money(rates[100])}',
                70: f'Смена крана 250 т — {money(rates[250])}. Для 120, 200 и 230 т цену уточняем по запросу',
            }
            lead += f' {highlights[m_]}. Подачу рассчитываем отдельно.'
        faqs = d["faqs"]
        if m_ in (60, 70):
            faqs = [(q, a.format(rate90=money(rates[90]), rate100=money(rates[100]),
                                 rate250=money(rates[250]))) for q, a in faqs]
        prose = strela_prose(m_, pr, tn, faqs)
        rel = related_param(STRELA,"/avtokrany/strela-",("метров","metrov"),m_,"Другие длины стрелы") + related_tonnages(-1) + related_geo()
        class_rate = bool(pr and tn)
        service = service_ld(h1, lead, None)
        ld = [breadcrumb_ld(crumbs), service, faq_ld(faqs), local_business_ld()]
        if class_rate:
            description = seo_desc(f"Аренда автокрана со стрелой {m_} м в Москве и области",
                                   f"Ориентир для класса {tn} т {money(pr).lower()} за смену",
                                   "Подбор по высоте и вылету, расчёт подачи по адресу")
            title_detail = "расчёт по адресу"
            price_unit = f"ориентир за смену · класс {tn} т"
        else:
            description = seo_desc("Автокран со стрелой %d м: %s" % (m_, lc_first(d["focus"])),
                                   "Высота подъёма, вылет, расчёт геометрии",
                                   ("Ориентир %s за смену" % money(pr).lower()) if pr else "Стоимость по расчёту")
            title_detail = title_price(pr, estimate=True)
            price_unit = "ориентир за смену"
        if m_ in {21, 34, 46, 56}:
            detail = {21: "Ивановец КС-45717К-1В, вылет с гуськом и без него, габариты и условия заказа",
                      34: "Сравнение машин 32, 40 и 50 т по въезду, опорам и цене смены",
                      46: "SANY STC600T5 и STC700T, габариты, расстояния между опорами и стоимость смены",
                      56: "Ширина Liebherr LTM 1090-4.2 и SANY STC1000S для въезда, цены смены 90 и 100 т"}
            description = seo_desc(f"Аренда автокрана со стрелой {m_} м в Москве и области", detail[m_])
        if m_ == 28:
            description = seo_desc("Аренда автокрана со стрелой 28 м в Москве и области",
                                   "Четыре модели 25 т на шасси 6×4 и 6×6, габариты, расчёт вылета и условия смены")
        if m_ == 40:
            description = seo_desc(f"Аренда автокрана со стрелой {m_} м в Москве и области",
                                   f"Класс {tn} т {money(pr).lower()} за смену", "Пример для кровли и проверка вылета по таблице SANY")
        if m_ in BOOM_MODEL_CLASSES:
            models += (boom_quote_option(m_),)
            details = {
                30: "Галичанин 25 и 32 т, цены за одну и две смены, расчёт высоты и вылета",
                50: "Сравните условия аренды кранов 70 и 80 т, включая SANY STC800. Запросите расчёт подачи",
                60: f"Смена 90 т {money(rates[90])}, 100 т {money(rates[100])} без подачи. Сравните шесть моделей",
                70: f"SANY STC1200T5 на 120 т по запросу. Смена 250 т {money(rates[250])} без подачи. Расчёт перевозки противовеса",
            }
            description = seo_desc(f"Аренда автокрана со стрелой {m_} м в Москве и области", details[m_])
        page("avtokrany/strela-%d-metrov/index.html" % m_,
             seo_title(h1, "в Москве", title_detail),
             description, crumbs, hero("Автокраны · стрела %d м" % m_, h1, lead, None if m_ in BOOM_MODEL_CLASSES else pr, price_unit=price_unit,
                                       show_hour=False, cta_label="Рассчитать стоимость и подачу",
                                       comparison_link=("#stoimost", "Стоимость смены") if m_ == 28 or m_ in BOOM_MODEL_CLASSES else
                                                       ("#raschet-vyleta", "Расчёт вылета")),
             body(prose, rel, lift_details=True, two_points=True, boom_dimension=m_,
                  access_details=True, crane_models=models), ld)
        pages += 1

    # --- экскаваторы и самосвалы по моделям/параметрам
    for group, items, base, parent, kicker in (
        ("ekskavatory", EKSK, "/ekskavatory/", "Экскаваторы", "Экскаваторы"),
        ("samosvaly", SAMOSVAL, "/samosvaly/", "Самосвалы", "Самосвалы")):
        rows = "".join('<tr><td><a href="%s%s/" style="color:var(--ink)">%s</a></td><td>%s</td><td><b>%s</b> <span style="color:var(--muted-2);font-size:.82rem">/ смена</span></td></tr>' % (
            base, s, esc(n), esc(d_), money(p)) for s, n, d_, p in items)
        table = '<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Техника</th><th>Параметры</th><th>Цена</th></tr></thead><tbody>%s</tbody></table></div>' % rows
        data = EKSK_DATA if group == "ekskavatory" else SAMOSVAL_DATA
        for s, n, d_, p in items:
            dd = data[s]
            crumbs = [home, (parent, base), (n, base + s + "/")]
            h1 = "Аренда: %s" % n
            lead = dd["intro"][0]
            prose = zemlya_prose(group, s, n, p, table)
            rel = ('<div class="related"><h3>Другая техника этого класса</h3><div class="related-grid">%s</div></div>' %
                   "".join('<a href="%s%s/">%s</a>' % (base, s2, esc(n2)) for s2, n2, _, _ in items if s2 != s)) + related_tasks() + related_geo()
            ld = [breadcrumb_ld(crumbs), service_ld(n, lead, None), faq_ld(dd["faqs"]), local_business_ld()]
            page("%s/%s/index.html" % (group, s),
                 seo_title(n, "в Москве", shift_title_options(p)),
                 seo_desc("%s в аренду в Москве и области: %s" % (n, d_),
                          dd["focus"],
                          "Ориентир %s за смену" % money(p).lower()),
                 crumbs, hero(kicker, h1, lead, p, price_unit="ориентир за смену", from_price=True, show_hour=False,
                              cta_label="Рассчитать аренду и подачу"), body(prose, rel), ld)
            pages += 1

    # --- блог
    blog_titles = {slug: title for slug, title, _, _ in BLOG}
    sections = blog_sections(blog_titles)
    section_by_slug = {slug: section for section in sections for slug in section[2]}
    for s, t, lead, blocks in BLOG:
        if s == "skolko-stoit-arenda-krana":
            rate = shifts.PRICES[shifts.CRANE]
            lead = (
                f"В Москве и Московской области аренда дорожного автокрана 25 т стоит {money(rate, estimate=True)} "
                f"за 8 часов с машинистом и топливом. Две такие смены стоят {money(2*rate, estimate=True)}. "
                "Подачу считаем отдельно по адресу. В калькуляторе ниже можно сравнить два предложения на одинаковое время работы."
            )
        crumbs = [home, ("Блог","/blog/"), (t, "/blog/%s/" % s)]
        parts = []
        if s == "skolko-stoit-arenda-krana":
            heading, summary, table = autocrane_price_block()
            parts.append('<h2>%s</h2><p>%s</p>%s' % (esc(heading), esc(summary), table))
            parts.append('<div class="price-terms"><p class="price-terms__note">'
                         '<a href="/pricing.md">Прайс КРАН365</a> · <a href="/avtokrany/25-tonn/#stoimost-arendy-za-smenu">Рассчитать смены и подачу крана 25 т</a>.</p></div>')
            question, answer = site_hire.one_pick()
            parts.append('<h2 id="odin-podem">%s</h2><p>%s</p>%s' % (esc(question), esc(answer), site_hire.SHORT))
        if s == "podyom-vanny-kranom-na-etazh":
            lead = (
                "Цена подъёма ванны краном в Москве и области зависит от минимального заказа, подачи машины и переноса по этажу. Пример ставки за смену и запрос на расчёт."
            )
            parts.append(
                '<h2>Сколько заложить на аренду техники</h2>'
                '<p>По <a href="/pricing.md">прайсу КРАН365 от %s года</a> смена '
                '<a href="/avtokrany/25-tonn/">автокрана 25 т</a> стоит %s с крановщиком и топливом. '
                'Это пример ставки за машину. Подходит ли она для вашего двора, проверит подрядчик. '
                'Подачу, работу бригады и перенос до ванной комнаты уточняйте отдельно.</p>'
                '<p>Даже для одного подъёма уточните минимальный заказ. Если оплачивается целая смена, '
                'делить её стоимость на часы для расчёта одного подъёма нельзя. '
                'В Москве укажите <a href="/geo/moskva/#podacha-tehniki-v-moskve">рабочий въезд</a>, '
                'для объекта за МКАД сверьте <a href="/geo/moskovskaya-oblast/#iz-chego-skladyvaetsya-smeta">расчёт подачи по маршруту</a>.</p>'
                % (PRICE_UPDATED_HUMAN, money(dict(AVTOKRAN)[25]))
            )
        if s == cable_hire.SLUG:
            parts.append(cable_hire.prices(dict(AVTOKRAN), PRICE_UPDATED_HUMAN))
        if s in unload_lot.DATA:
            parts.append(unload_lot.panel(s, money(dict(AVTOKRAN)[25], estimate=True)))
        article_cover = BLOG_COVERS.get(s)
        for index, b in enumerate(blocks):
            h_, txt = b[0], b[1]
            anchor = b[3] if len(b) > 3 else None
            heading_id = ' id="%s"' % esc(anchor) if anchor else ""
            parts.append('<h2%s>%s</h2>' % (heading_id, esc(h_)))
            if txt:
                parts.append('<p>%s</p>' % esc(txt))
            if len(b) > 2 and b[2]:
                parts.append(b[2])   # готовая разметка: таблица или список
            if s == slab_order.SLUG:
                if index == 0:
                    parts.append(slab_order.options())
                if anchor == slab_order.PRICE_ID:
                    parts.append(slab_order.prices(dict(AVTOKRAN), PRICE_UPDATED_HUMAN))
            if s == tree_platform.SLUG and anchor == "sroki-i-stoimost":
                rows = tree_platform.prices(dict(VYSHKI), PRICE_UPDATED_HUMAN)
                parts.append(rows.replace('<a href=', '<a style="color:#963b00;font-weight:600" href='))
            if s == "montazh-ktp-kranom":
                if anchor == "transformator-otdelnyy-podyom-a-ne-chast-obschego-vesa":
                    parts.append(ktp_schedule_html())
                if anchor == "skolko-stoit-arenda-krana-dlya-montazha-ktp":
                    parts.append(equipment_budget())
            if s == "skolko-stoit-arenda-krana" and anchor == "sravnit-smety":
                parts.append(compare_quotes_html())
            if (anchor == "massa-blokov-fbs-po-gost-13579-2018" or
                    (index == 0 and s in MASS_CALCULATORS and MASS_CALCULATORS[s] != "fbs")):
                parts.append(lot_mass_html(MASS_CALCULATORS[s]))
            if index == 0 and article_cover:
                path, width, height, alt, caption = article_cover
                parts.append('<figure class="article-cover" style="margin:24px 0">'
                             '<img src="%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async" '
                             'style="width:100%%;height:auto;border-radius:14px">'
                             '<figcaption style="margin-top:8px;color:var(--muted);font-size:.9rem">%s</figcaption>'
                             '</figure>' % (esc(path), esc(alt), width, height, esc(caption)))
        pair_models = crane_comparisons.choices(s)
        local_plan = s in {"arenda-avtokrana-50-tonn", "gruzovaya-harakteristika-avtokrana", "kak-vybrat-avtokran"}
        if pair_models:
            parts.append(crane_comparisons.comparison(s, dict(AVTOKRAN), PRICE_UPDATED_HUMAN, money, spec_table))
        if local_plan:
            if s == "kak-vybrat-avtokran":
                parts = [part.replace('href="/avtokrany/#raschet-vyleta"', 'href="#raschet-vyleta"') for part in parts]
            parts.append(reach_plan_html())
        content = "".join(parts) + BLOG_CROSSLINK.get(s, "")
        # лид уже выведен в шапке страницы — в тексте его не повторяем
        terms = lift_terms.article(s, dict(AVTOKRAN), dict(VYSHKI))
        prose = terms + content if s == "arenda-krana-bez-ekipazha" else content + terms
        extra = BLOG_EXTRA.get(s)
        if s == "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya":
            prose += '<p>Нужна прямая стрела? <a href="/avtovyshki/teleskopicheskaya/">Рассчитайте аренду телескопической автовышки</a> с одной или двумя стоянками вдоль фасада.</p>'
            prose += platform_prices.guide(dict(VYSHKI)) + sign_link()
        prose += road_slabs.from_blog(s)
        if s == "montazh-metallokonstrukciy-avtokranom":
            lead = steel_example.opening(dict(AVTOKRAN))
            prose = steel_example.link_request(prose)
            prose += steel_example.example(dict(AVTOKRAN))
        if s == "avtovyshka-arenda-vysota-teleskop-ili-kolenchataya":
            prose += '<p><a href="/avtovyshki/#kolenchataya">Аренда коленчатой автовышки с оператором</a> · <a href="/avtovyshki/22-metra/#kolenchataya-22">Как описать доступ к окну за пристройкой для заказа вышки 22 м</a></p>'
            prose += '<p><a href="/video/kak-vybrat-avtovyshku-dlya-fasada/">Как выбрать автовышку для работы у фасада</a> · видео, 42 секунды. Показываем, как перепад между дворами меняет нужную высоту для одной вывески.</p>'
        if s == "kak-vybrat-avtokran":
            prose += '<p><a href="/video/kak-opredelit-vylet-avtokrana/">Как определить вылет автокрана при захвате и установке груза</a> · видео, 42 секунды. На плане разбираем, почему стрелы 31,2 м может не хватить для вылета 30 м.</p>'
        if extra:
            prose += "<h2>Частые вопросы</h2>" + faq_html(extra["faqs"])
            # Блок ставим, когда в статье есть источники для приведённых норм или цифр.
            # FAQ-backfill старых статей несёт только faqs, без sources.
            if extra.get("sources"):
                checked = fix_geo2026._fmt(extra["checked"])
                prose += editorial_sources_html(checked, extra["sources"])
        order_help = (BLOG_SITE_ORDERS[s][2] if s in BLOG_SITE_ORDERS else
                      "Опишите задачу, адрес и дату. Подберём машину и рассчитаем стоимость.")
        prose += ('<div class="article-cta"><h2>Нужна техника под вашу задачу?</h2><p>%s '
                  'Консультация бесплатна, приём заявок круглосуточно: <a href="tel:%s">%s</a>.</p></div>'
                  % (order_help, PHONE_TEL, PHONE_DISP))
        rel = (article_navigation(s, prose, blog_titles, section_by_slug[s])
               + related_types() + related_tasks())
        ld = [breadcrumb_ld(crumbs),
              {"@context":"https://schema.org","@type":"Article","headline":t,"description":lead,
               "author":editorial_organization_ld(),
               "publisher":{"@id":fix_schema.ORG_ID},
               "mainEntityOfPage":SITE+"/blog/%s/" % s},
              local_business_ld()]
        if article_cover:
            ld[1]["image"] = [SITE + article_cover[0]]
        lift_guide = s in BLOG_LIFT_GUIDES or s in BLOG_SITE_ORDERS or s.startswith("skolko-vesit-") or bool(pair_models)
        sheet_target = {"montazh-metallokonstrukciy-avtokranom": "montazh-metallokonstrukciy",
                        "kran-dlya-montazha-angara": "montazh-angara"}.get(s)
        sheet_link = (f"/uslugi/{sheet_target}/#vedomost", "Заполнить ведомость") if sheet_target else None
        if s == "montazh-metallokonstrukciy-avtokranom":
            sheet_link = ("#dva-grafika-montazha", "Сравнить два графика")
        if s == cable_hire.SLUG:
            sheet_link = ("#" + cable_hire.PRICE_ID, "Рассчитать массу партии")
        if s == slab_order.SLUG:
            sheet_link = ("#" + slab_order.PRICE_ID, "Сравнить цены за смену")
        if s == tree_platform.SLUG:
            sheet_link = ("#sroki-i-stoimost", "Сравнить цены за смену")
        if s == "montazh-ktp-kranom":
            sheet_link = ("#vedomost", "Заполнить ведомость")
        if s in unload_lot.DATA:
            sheet_link = ("#raschet-partii", "Рассчитать массу партии")
        if s in MASS_CALCULATORS:
            sheet_link = ("#raschet-massy", "Рассчитать массу и аренду" if MASS_CALCULATORS[s] == "fbs" else "Рассчитать массу")
        if s in ROOF_GUIDES:
            sheet_link = ("/uslugi/podem-na-kryshu/#vedomost", "Ведомость для кровли")
        if s == "skolko-stoit-arenda-krana":
            sheet_link = ("#sravnit-smety", "Сравнить две сметы")
        elif pair_models:
            sheet_link = ("#sravnit-varianty", "Сравнить стоимость")
        elif local_plan:
            sheet_link = ("#raschet-vyleta", "Рассчитать вылет")
        elif s == "arenda-na-mesyac":
            sheet_link = ("/blog/skolko-stoit-arenda-krana/#sravnit-smety", "Сравнить две сметы")
        hero_html = hero("Блог", t, lead, None, comparison_link=sheet_link,
                         cta_label="Рассчитать подъём" if s == "podyom-vanny-kranom-na-etazh" else
                         "Рассчитать аренду и подачу" if lift_guide else "Заказать")
        if extra:
            # Строка автора/дат своя, а не из fix_geo2026: в ней есть «факты
            # проверены» и время чтения. fix_geo2026 видит meta-row и не дублирует.
            published, updated = fix_geo2026._git_dates("blog/%s/index.html" % s)
            ld[1]["datePublished"] = published
            ld[1]["dateModified"] = updated or published
            ld.append(faq_ld(extra["faqs"]))
            words_n = len(re.sub(r"<[^>]+>", " ", lead + prose).split())
            row = [fix_geo2026.EDITORIAL_BYLINE,
                   'опубликовано <time datetime="%s">%s</time>' % (published, fix_geo2026._fmt(published))]
            if updated:
                row.append('обновлено <time datetime="%s">%s</time>' % (updated, fix_geo2026._fmt(updated)))
            # «факты проверены DATE» — только когда у статьи есть блок источников
            # (внешняя сверка). У FAQ-backfill без источников эту пометку не даём.
            if extra.get("sources"):
                row.append("факты проверены %s" % fix_geo2026._fmt(extra["checked"]))
            row.append("%d мин чтения" % max(1, round(words_n / 180.0)))
            i = hero_html.find('<p class="lead">')
            j = hero_html.find("</p>", i) + len("</p>")
            hero_html = hero_html[:j] + '<p class="small muted meta-row">%s</p>' % " · ".join(row) + hero_html[j:]
        desc = seo_desc(BLOG_META_DESCRIPTION.get(s, lead))
        if s == slab_order.SLUG:
            desc = ("Разгрузка плит перекрытия в Москве и области. Дорожный автокран 25 т — 23 880 ₽ за 8 часов "
                    "с машинистом и топливом без подачи. Расчёт на партию плит.")
        page("blog/%s/index.html" % s, seo_title(BLOG_TITLE_SHORT.get(s, t)), desc, crumbs,
             hero_html, body(prose, rel, lift_details=lift_guide, equipment_route=s in ROOF_GUIDES,
                             bath_lift=s == "podyom-vanny-kranom-na-etazh",
                             accepts_rental_plan=s == "skolko-stoit-arenda-krana",
                             quote_documents=s in BLOG_CREW_DOCUMENTS,
                             crane_models=pair_models,
                             two_points=s in unload_lot.DATA or s in (slab_order.SLUG, "montazh-metallokonstrukciy-avtokranom") or bool(pair_models) or local_plan or s in MASS_CALCULATORS
                             or s in {"montazh-lestnichnyh-marshey-kranom", "montazh-ktp-kranom"},
                             steel_schedule=s == "montazh-ktp-kranom",
                             access_details=s in unload_lot.DATA or s == slab_order.SLUG or bool(pair_models) or local_plan or MASS_CALCULATORS.get(s) == "fbs" or s in {"montazh-ktp-kranom", "skolko-stoit-arenda-krana", "arenda-na-mesyac"}),
             ld, article_cover=article_cover)
        pages += 1

    # --- хаб блога
    crumbs = [home, ("Блог","/blog/")]
    jump_links = "".join('<li><a href="#%s">%s</a></li>' % (esc(topic), esc(title))
                         for topic, title, _ in sections)
    prose = (f'<p>{fix_geo2026.EDITORIAL_BYLINE} готовит материалы и объясняет, '
             'как проверяет цены, характеристики техники и нормативы.</p>')
    prose += '<nav class="toc" aria-label="Темы блога"><b>Темы блога</b><ul>%s</ul></nav>' % jump_links
    for topic, title, articles in sections:
        links = "".join('<li><a href="/blog/%s/">%s</a></li>' % (slug, esc(blog_titles[slug]))
                        for slug in articles)
        prose += '<h2 id="%s">%s</h2><ul>%s</ul>' % (esc(topic), esc(title), links)
    ld = [breadcrumb_ld(crumbs), local_business_ld()]
    page("blog/index.html", seo_title("Блог о спецтехнике", None,
                                      ["как выбрать кран и не переплатить", "выбор крана и цены аренды"]),
         "Практические статьи об аренде спецтехники: выбор автокрана, стоимость смены, кран или манипулятор, подготовка площадки, расчёт вывоза грунта.",
         crumbs, hero("Блог", "Блог о спецтехнике",
                      "Статьи о выборе кранов и другой спецтехники, стоимости аренды, подготовке площадки и документах.", None),
         body(prose, related_types()), ld)
    pages += 1

    # --- подача автокранов по Московской области
    mo_h1 = "Аренда автокрана и автовышки в Московской области"
    mo_lead = (f"В Подмосковье дорожный автокран 25 т стоит {local_rental.rub(shifts.PRICES[shifts.CRANE])}, "
               f"автовышка 28 м — {local_rental.rub(shifts.PRICES[shifts.LIFT])} за 8 часов с оператором и топливом. "
               "Выберите округ и населённый пункт. Подачу и возврат рассчитаем отдельно.")
    mo_crumbs = [home, ("Автокраны", "/avtokrany/"), ("Московская область", MO_DELIVERY_PATH)]
    mo_service = service_ld(mo_h1, mo_lead, None, area="Московская область")
    mo_service["offers"] = [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]
    mo_ld = [breadcrumb_ld(mo_crumbs), mo_service, faq_ld(MO_DELIVERY_FAQS), local_business_ld(include_registration=True)]
    page(MO_DELIVERY_PATH.strip('/') + "/index.html",
         seo_title(mo_h1), seo_desc(f"Дорожный автокран 25 т — {local_rental.rub(shifts.PRICES[shifts.CRANE])}, автовышка 28 м — {local_rental.rub(shifts.PRICES[shifts.LIFT])} за 8 часов с оператором и топливом. Расчёт подачи по 56 округам Подмосковья."),
         mo_crumbs, hero("Московская область", mo_h1, mo_lead, None,
                         cta_label="Выбрать округ и технику", cta_href="#okruga"),
         body(mo_delivery_prose(), "", lift_details=True, two_points=True, access_details=True, accepts_rental_plan=True), mo_ld)
    pages += 1

    # Самостоятельная страница аренды вышек с общей формой каталога.
    rates = dict(VYSHKI)
    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), ("Руза", ruza.URL)]
    lead = ruza.lead(rates)
    faqs = ruza.faqs()
    prose = ruza.prose(rates, PRICE_UPDATED_HUMAN) + "<h2>Частые вопросы</h2>" + faq_html(faqs)
    page(ruza.FILE, ruza.TITLE, ruza.DESC, crumbs,
         hero("Московская область", ruza.H1, lead, None, show_hour=False,
              cta_label="Выбрать место подачи", cta_href="#vyezd", comparison_link=("#ceny", "Сравнить смены")),
         body(prose, "", platform=True),
         [breadcrumb_ld(crumbs), {**service_ld(ruza.H1, lead, None, area="Рузский муниципальный округ"),
                                  "offers": [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]},
          faq_ld(faqs), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), ("Егорьевск", egoryevsk.URL)]
    prose = egoryevsk.prose(rates) + "<h2>Частые вопросы</h2>" + faq_html(egoryevsk.FAQ)
    page(egoryevsk.FILE, egoryevsk.TITLE, egoryevsk.DESC, crumbs,
         hero("Московская область", egoryevsk.H1, egoryevsk.LEAD, None, show_hour=False,
              cta_label="Рассчитать подачу", comparison_link=("#smena", "Цены за смену")),
         body(prose, "", platform=True),
         [breadcrumb_ld(crumbs), {**service_ld(egoryevsk.H1, egoryevsk.LEAD, None, area="Муниципальный округ Егорьевск"),
                                  "url": SITE + egoryevsk.URL, "offers": [shifts.offer(shifts.LIFT)]},
          faq_ld(egoryevsk.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), ("Талдом", taldom.URL)]
    lead = taldom.lead(rates)
    faqs = taldom.faqs()
    prose = taldom.prose(rates, PRICE_UPDATED_HUMAN) + "<h2>Частые вопросы</h2>" + faq_html(faqs)
    page(taldom.FILE, taldom.TITLE, taldom.DESC, crumbs,
         hero("Московская область", taldom.H1, lead, None, show_hour=False,
              cta_label="Выбрать место подачи", cta_href="#vyezd", comparison_link=("#marshrut", "Рассчитать два адреса")),
         body(prose, "", platform=True),
         [breadcrumb_ld(crumbs), {**service_ld(taldom.H1, lead, None, area="Талдомский городской округ"),
                                  "offers": [shifts.offer(shifts.LIFT)]},
          faq_ld(faqs), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), ("Подольск", "/geo/podolsk/"), ("Автовышки", podolsk_lifts.URL)]
    lead = podolsk_lifts.LEAD
    faqs = podolsk_lifts.FAQ
    prose = podolsk_lifts.prose(rates, PRICE_UPDATED_HUMAN) + cabin_move.podolsk(rates) + "<h2>Частые вопросы</h2>" + faq_html(faqs)
    page(podolsk_lifts.FILE, podolsk_lifts.TITLE, podolsk_lifts.DESC, crumbs,
         hero("Московская область", podolsk_lifts.H1, lead, None, show_hour=False,
              cta_label="Узнать стоимость подачи", comparison_link=("#okna-ramp", "Рассчитать время работы")),
         body(prose, "", platform=True),
         [breadcrumb_ld(crumbs), {**service_ld(podolsk_lifts.H1, lead, None, area="Городской округ Подольск"),
                                  "offers": [shifts.offer(shifts.LIFT)]},
          faq_ld(faqs), local_business_ld()])
    pages += 1

    co = company_hire
    crumbs = [home, ("Для организаций", co.URL)]
    service = service_ld(co.H1, co.LEAD, None)
    service["offers"] = [shifts.offer(shifts.LIFT), shifts.offer(shifts.CRANE)]
    page(co.FILE, co.TITLE, co.DESC, crumbs,
         hero("Москва и Московская область", co.H1, co.LEAD, None, show_hour=False,
              cta_label="Рассчитать смены", cta_href="#smeta", comparison_link=("#order", "Запросить КП")),
         co.order(body(co.prose(spec_table) + "<h2>Частые вопросы</h2>" + faq_html(co.FAQ), "", quote_documents=True)),
         [breadcrumb_ld(crumbs), service, faq_ld(co.FAQ), local_business_ld()])
    pages += 1

    blanks = order_blanks
    crumbs = [home, ("Бланки заявок", blanks.URL)]
    page(blanks.FILE, blanks.TITLE, blanks.DESC, crumbs,
         hero("Москва и Московская область", blanks.H1,
              "Выберите бланк для своей машины. Заполните его в Word или распечатайте PDF на одном листе А4. "
              "Ниже показано, какие размеры и условия нужны диспетчеру для расчёта.",
              None, show_hour=False, cta_label="Заявка на автокран", cta_href="#avtokran",
              comparison_link=("#avtovyshku", "Заявка на автовышку")),
         body(blanks.prose(TG, PHONE_TEL, PHONE_DISP), ""),
         [breadcrumb_ld(crumbs), blanks.schema(SITE), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (klin.TOWN, klin.URL)]
    assert dict(AVTOKRAN)[25] == shifts.PRICES[shifts.CRANE] and rates[28] == shifts.PRICES[shifts.LIFT]
    service = service_ld(klin.H1, klin.LEAD, None, area=klin.TOWN)
    service["offers"] = [shifts.offer(path) for path in (shifts.LIFT, shifts.CRANE)]
    prose = klin.prose(dict(VYSHKI)) + price_terms(estimate=True, confirmed=True) + "<h2>Частые вопросы</h2>" + faq_html(klin.FAQ)
    page(klin.FILE, klin.TITLE, klin.DESC, crumbs,
         hero("Московская область", klin.H1, klin.LEAD, None, show_hour=False,
              cta_label="Рассчитать подачу", comparison_link=("#grafik", "Проверить график вышки")),
         klin.order(body(prose, "")),
         [breadcrumb_ld(crumbs), service, faq_ld(klin.FAQ), local_business_ld()])
    pages += 1

    tr = troitsk
    crumbs = [home, ("Москва", "/geo/moskva/"), ("Троицк", tr.URL)]
    service = service_ld(tr.H1, tr.LEAD, None, area="Троицк, Москва")
    service["offers"] = [shifts.offer(path) for path in (shifts.LIFT, shifts.CRANE)]
    prose = tr.prose() + price_terms(estimate=True, confirmed=True) + "<h2>Частые вопросы</h2>" + faq_html(tr.FAQ)
    page(tr.FILE, tr.TITLE, tr.DESC, crumbs,
         hero("Новая Москва", tr.H1, tr.LEAD, None, show_hour=False,
              cta_label="Рассчитать подачу", comparison_link=("#grafik", "Проверить график")),
         tr.order(body(prose, "", quote_documents=True)),
         [breadcrumb_ld(crumbs), service, faq_ld(tr.FAQ), local_business_ld()])
    pages += 1

    z = zelenograd
    crumbs = [home, ("Москва", "/geo/moskva/"), ("Зеленоград", z.URL)]
    service = service_ld(z.H1, z.LEAD, None, area="Зеленоград, Москва")
    service["offers"] = [shifts.offer(path) for path in (shifts.LIFT, shifts.CRANE)]
    prose = z.prose() + price_terms(estimate=True, confirmed=True) + "<h2>Частые вопросы</h2>" + faq_html(z.FAQ)
    page(z.FILE, z.TITLE, z.DESC, crumbs,
         hero("Москва · ЗелАО", z.H1, z.LEAD, None, show_hour=False,
              cta_label="Рассчитать подачу", comparison_link=("#ceny", "Цены за смену")),
         z.order(body(prose, "", quote_documents=True)),
         [breadcrumb_ld(crumbs), service, faq_ld(z.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (lobnya.TOWN, lobnya.URL)]
    page(lobnya.FILE, lobnya.TITLE, lobnya.DESC, crumbs,
         hero("Московская область", lobnya.H1, lobnya.LEAD, None, show_hour=False,
              cta_label="Запросить подачу", comparison_link=("#dva-fasada", "Рассчитать время вышки")),
         body(lobnya.prose(price_terms(estimate=True, confirmed=True)) + "<h2>Частые вопросы</h2>" + faq_html(lobnya.FAQ), ""),
         [breadcrumb_ld(crumbs), {**service_ld(lobnya.H1, lobnya.LEAD, None, area=lobnya.TOWN),
                                  "offers": [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]},
          faq_ld(lobnya.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (voskresensk.TOWN, voskresensk.URL)]
    page(voskresensk.FILE, voskresensk.TITLE, voskresensk.DESC, crumbs,
         hero("Московская область", voskresensk.H1, voskresensk.LEAD, None, show_hour=False,
              cta_label="Запросить подачу", comparison_link=("#grafik", "Сравнить 7+1 и 8 часов")),
         body(voskresensk.prose(price_terms(estimate=True, confirmed=True)) + "<h2>Частые вопросы</h2>" + faq_html(voskresensk.FAQ), ""),
         [breadcrumb_ld(crumbs), {**service_ld(voskresensk.H1, voskresensk.LEAD, None, area=voskresensk.TOWN),
                                  "offers": [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]},
          faq_ld(voskresensk.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (naro.TOWN, naro.URL)]
    page(naro.FILE, naro.TITLE, naro.DESC, crumbs,
         hero("Московская область", naro.H1, naro.LEAD, None, show_hour=False,
              cta_label="Запросить подачу", comparison_link=("#grafik", "Сравнить графики подачи")),
         body(naro.prose(price_terms(estimate=True, confirmed=True)) + "<h2>Частые вопросы</h2>" + faq_html(naro.FAQ), ""),
         [breadcrumb_ld(crumbs), {**service_ld(naro.H1, naro.LEAD, None, area=naro.TOWN),
                                  "offers": [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]},
          faq_ld(naro.FAQ), local_business_ld()])
    pages += 1

    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (bronnitsy.TOWN, bronnitsy.URL)]
    page(bronnitsy.FILE, bronnitsy.TITLE, bronnitsy.DESC, crumbs,
         hero("Московская область", bronnitsy.H1, bronnitsy.LEAD, None, show_hour=False,
              cta_label="Запросить подачу", comparison_link=("#grafik", "Рассчитать время въезда")),
         body(bronnitsy.prose(price_terms(estimate=True, confirmed=True)) + "<h2>Частые вопросы</h2>" + faq_html(bronnitsy.FAQ), ""),
         [breadcrumb_ld(crumbs), {**service_ld(bronnitsy.H1, bronnitsy.LEAD, None, area=bronnitsy.TOWN),
                                  "offers": [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]},
          faq_ld(bronnitsy.FAQ), local_business_ld()])
    pages += 1

    dl = dolgoprudny_lifts
    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (dolgoprudny.TOWN, dolgoprudny.URL), ("Автовышки", dl.URL)]
    prose = dl.prose(rates, PRICE_UPDATED_HUMAN) + "<h2>Частые вопросы</h2>" + faq_html(dl.FAQ)
    page(dl.FILE, dl.TITLE, dl.DESC, crumbs,
         hero("Московская область", dl.H1, dl.LEAD, None, show_hour=False,
              cta_label="Запросить подачу", comparison_link=("#dva-chasa", "Рассчитать время")),
         body(prose, "", platform=True),
         [breadcrumb_ld(crumbs), {**service_ld(dl.H1, dl.LEAD, None, area=dolgoprudny.TOWN),
                                  "offers": [shifts.offer(shifts.LIFT)]},
          faq_ld(dl.FAQ), local_business_ld()])
    pages += 1

    dp = dolgoprudny
    crumbs = [home, ("Московская область", MO_DELIVERY_PATH), (dp.TOWN, dp.URL)]
    prices_dp = (dict(AVTOKRAN)[25], rates[28])
    lead = dp.lead(*prices_dp)
    faqs = dp.questions()
    prose = dp.prose(*prices_dp) + price_terms(estimate=True, confirmed=True) + "<h2>Частые вопросы</h2>" + faq_html(faqs)
    page(dp.FILE, dp.TITLE, dp.DESC, crumbs,
         hero("Московская область", dp.H1, lead, None, show_hour=False,
              cta_label="Рассчитать подачу", comparison_link=("#ceny", "Цены за смену")),
         body(prose, ""),
         [breadcrumb_ld(crumbs), {**service_ld(dp.H1, lead, None, area=dp.TOWN),
                                  "offers": [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]},
          faq_ld(faqs), local_business_ld()])
    pages += 1

    # --- гео-страницы
    for slug, prep, nom, route, neigh, spec in GEO:
        d = GEO_MO_DATA[slug]
        crumbs = [home, ("Зона работы","/#geo"), ("Аренда в %s" % prep, "/geo/%s/" % slug)]
        h1 = "Аренда крана и спецтехники в %s" % prep
        title = seo_title(h1, None, "подача и сроки")
        desc = seo_desc("Аренда спецтехники в %s: %s" % (prep, lc_first(d["angle"])),
                        "Сроки подачи, что учесть на месте",
                        "Какую технику берут чаще всего")
        hero_lead = (
            "КРАН365 сдаёт автокраны, манипуляторы и другую спецтехнику в %s. "
            "Оператор и топливо входят в стоимость стандартной смены. Подачу рассчитываем по адресу объекта."
            % prep
        )
        service_name = "Аренда спецтехники в %s" % prep
        if slug == "moskva":
            h1 = service_name = "Аренда автокрана и автовышки по районам Москвы"
            title = seo_title("Автокраны и автовышки в Москве", None, "аренда по районам")
            desc = (f"Дорожный автокран 25 т — {local_rental.rub(dict(AVTOKRAN)[25])}, "
                    f"автовышка 28 м — {local_rental.rub(dict(VYSHKI)[28])} за 8 часов в Москве. "
                    "Оператор и топливо включены. Подача отдельно. Выберите район и даты.")
            hero_lead = "КРАН365 рассчитает аренду автокрана или автовышки по району Москвы. Для одной площадки можно запросить обе машины на разные дни."
        elif slug in LOCAL_AUTOCRANE_PAGES:
            h1 = "Аренда автокрана в %s" % prep
            title = seo_title(h1, None, "подача по адресу")
            desc = seo_desc("Автокран с оператором в %s: %s" % (prep, lc_first(d["angle"])),
                            "Смена и подача по смете.")
            hero_lead = (
                "КРАН365 подбирает автокран с оператором в %s. Для расчёта нужны адрес, рабочий въезд, дата "
                "и параметры подъёма. Смену и подачу рассчитываем отдельно." % prep
            )
            service_name = h1
        faqs = d["faqs"]
        if slug == "moskva":
            faqs = moscow_districts.questions(dict(AVTOKRAN), dict(VYSHKI)) + faqs
        if slug in LOCAL_CRANE_PRICE_PAGES - shifts.CITIES:
            rate_25 = local_rental.rub(shifts.PRICES[shifts.CRANE])
            faqs = [(f"Сколько стоит смена автокрана 25 т в {prep}?",
                     f"Дорожный кран 25 т в КРАН365 стоит {rate_25} за 8 часов с оператором и топливом. "
                     "Подачу до рабочего въезда рассчитываем отдельно. Укажите дату и адрес.")] + faqs
        if slug in {"krasnogorsk", "lyubercy", "ramenskoe"}:
            prices = {f"rate_{t}": money(dict(AVTOKRAN)[t]) for t in (25, 32, 40)}
            prices["rate_25"] = money(dict(AVTOKRAN)[25], estimate=True) + " за 8 часов"
            faqs = [(question, answer.format(**prices)) for question, answer in faqs]
        if slug in city_estimate.ENTRIES:
            title = f"{h1} — цены за смену и подача | КРАН365"
            hero_lead = desc = city_estimate.lead(slug, prep, money(dict(AVTOKRAN)[25]))
            faqs = [(question, answer.format(rate_25=local_rental.rub(shifts.PRICES[shifts.CRANE]) + " за 8 часов", price_date=shifts.DATE_RU))
                    for question, answer in faqs]
        if slug in local_rental.PLANS:
            title = seo_title(f"Аренда автокрана и автовышки в {prep}")
            h1 = service_name = f"Аренда автокрана и автовышки в {prep}"
            if slug in city_lifts.CITIES or slug in {"volokolamsk", "serpuhov", "elektrostal"}:
                h1 = service_name = f"Аренда автовышки и автокрана в {prep}"
                title = seo_title(h1)
            hero_lead, desc = local_rental.lead(slug, prep, dict(AVTOKRAN), dict(VYSHKI))
            if slug in {"zhukovskiy", "pavlovskiy-posad", "kashira", "mozhaysk"}:
                title = seo_title(f"Аренда автокрана 25 т и автовышки в {prep}")
            if slug == "pushkino":
                title = seo_title(f"Аренда автокрана и автовышки в {prep} — цены за смену")
            elif slug == "shchelkovo":
                title = "Аренда автовышки 28 м и автокрана 25 т в Щёлково — цены за 8 ч"
            faqs = [local_rental.question(slug, dict(VYSHKI)), *faqs]
            if slug == "ramenskoe":
                rates = dict(VYSHKI)
                hero_lead = (f"Автовышка 18 м — от {local_rental.rub(rates[18])} за смену, 28 м — {local_rental.rub(rates[28])} за 8 часов. "
                             "Оператор и топливо включены. Подачу рассчитаем до ваших ворот. "
                             "Для монтажа ангара укажите, когда приедут фермы и сколько дней нужна люлька.")
                faqs.insert(0, (
                    "Сколько стоит аренда автовышки в Раменском на несколько часов?",
                    f"При коротком выезде КРАН365 согласует минимальную оплату по адресу и времени работ. "
                    f"Для сравнения, полная смена вышки 18 м стоит от {local_rental.rub(rates[18])}, "
                    f"28 м — {local_rental.rub(rates[28])} за 8 часов без подачи. Делить эти цены на часы для расчёта короткого выезда нельзя. "
                    "Если нужно заменить светильники у ворот, укажите, когда проезд свободен и сколько точек нужно обслужить."
                ))
        if slug in ("balashiha", "podolsk"):
            faqs = [city_crane_pair.faq(slug, dict(AVTOKRAN)), *faqs]
        if slug == 'odincovo':
            faqs = [west_rental.faq(dict(AVTOKRAN)), *faqs]
            hero_lead = "КРАН365 сравнит краны 50 и 60 т и подберёт вышку для фасада."
            desc = ("Аренда автокрана и автовышки в Одинцово с оператором. "
                    f"Смена крана 50 т {money(dict(AVTOKRAN)[50])}, 60 т {money(dict(AVTOKRAN)[60])}. "
                    "Подача отдельно. Подбор вышки по заданию.")
        if slug in shifts.CITIES:
            rate = local_rental.rub(shifts.PRICES[shifts.CRANE])
            platform = local_rental.rub(shifts.PRICES[shifts.LIFT])
            title = f"Аренда автокрана 25 т и автовышки 28 м в {prep} — цены за 8 часов"
            desc = (f"В {prep} дорожный автокран 25 т стоит {rate}, автовышка 28 м — {platform} "
                    "за 8 часов с оператором и топливом. Подача отдельно.")
            if slug == "korolev":
                title = "Аренда автовышки 28 м и автокрана 25 т в Королёве — цены за 8 ч"
                desc = (f"В Королёве дорожный автокран 25 т стоит {rate}, автовышка 28 м — {platform} за 8 часов "
                        "с оператором и топливом. Подача отдельно. Расчёт разгрузки у цеха и двух смен вышки.")
                hero_lead = (f"Автовышка 28 м с оператором и топливом стоит {platform} за 8 часов. "
                             f"Дорожный автокран 25 т — {rate} за 8 часов. Подачу считаем отдельно до рабочего въезда.")
            elif slug == "zhukovskiy":
                hero_lead = desc + " Для разгрузки укажите док и время прибытия фуры."
            else:
                hero_lead = desc + " " + district_jobs.LEADS[slug]
            access = ("Укажите сервисный въезд, массу блока с оснасткой, высоту кровли и вылет от оси крана."
                      if slug == "mytishchi" else
                      "Для установки бытовки на участке с грунтовым подъездом укажите покрытие. Кран 6×6 рассчитываем отдельно.")
            if slug == "korolev":
                access = ("Для работы у производственного корпуса укажите грузовой КПП, "
                          "массу груза с оснасткой и расстояние от оси крана до места установки.")
            if slug == "zhukovskiy":
                access = ("Для разгрузки плит сообщите адрес получателя, массу самой тяжёлой плиты с оснасткой "
                          "и расстояние от оси крана до точки укладки.")
            faqs = [
                (f"Сколько стоит аренда автокрана 25 тонн в {prep}?",
                 f"Дорожный автокран 25 т стоит {rate} за смену 8 часов с оператором и топливом. "
                 f"Подачу рассчитываем отдельно до рабочего въезда. {access}"),
                (f"Сколько стоят две смены автовышки 28 м в {prep}?",
                 f"Одна смена на 8 часов с оператором и топливом стоит {platform}. Две по той же ставке — "
                 f"{local_rental.rub(2*shifts.PRICES[shifts.LIFT])} без подачи и доплат. Для расчёта выездов укажите даты и время доступа."),
                *faqs]
        if slug == "noginsk":
            title = "Аренда автовышки и автокрана в Ногинске — цены за 8 часов"
            desc = (f"Автовышка 28 м в Ногинске — {local_rental.rub(shifts.PRICES[shifts.LIFT])} за 8 часов с оператором и топливом. "
                    "Подача отдельно. Сравните два графика работ у доков.")
        elif slug == "kolomna":
            title = "Аренда автокрана и автовышки в Коломне — цены за 8 часов"
            desc = (f"Дорожный автокран 25 т в Коломне — {local_rental.rub(shifts.PRICES[shifts.CRANE])} за 8 часов с оператором и топливом. "
                    "Подача отдельно. Расчёт разгрузки у двух рамп и выезда вышки по дворам.")
        if slug in city_jobs.TOWNS:
            desc = city_jobs.description(slug)
        if slug == "reutov":
            h1 = "Аренда автовышки в Реутове"
            title = f"Аренда автовышки в Реутове — 28 м за {local_rental.rub(shifts.PRICES[shifts.LIFT])} на 8 часов | КРАН365"
            hero_lead = (f"Автовышка 28 м — {local_rental.rub(shifts.PRICES[shifts.LIFT])}, "
                         f"дорожный автокран 25 т — {local_rental.rub(shifts.PRICES[shifts.CRANE])} "
                         "за 8 часов с оператором и топливом. Подача отдельно.")
            desc = hero_lead + " Расчёт для двух вывесок за смену."
        if slug in {"mytishchi", "podolsk", "balashiha"}:
            c25, h28 = (local_rental.rub(shifts.PRICES[path]) for path in (shifts.CRANE, shifts.LIFT))
            title = f"Аренда автокрана в {prep} — 25 т за {c25} на 8 часов"
            h1 = service_name = f"Аренда автокрана и автовышки в {prep}"
            cargo = {"mytishchi": "Сравните две партии дорожных плит.",
                     "podolsk": "Рассчитайте укладку плит с фуры.",
                     "balashiha": "Укажите вес поддонов и вылет."}[slug]
            desc = (f"В {prep} дорожный автокран 25 т — {c25}, автовышка 28 м — {h28} "
                    f"за 8 часов с оператором и топливом. Подача отдельно. {cargo}")
            if slug == "mytishchi":
                title = f"Аренда автокрана 25 тонн в Мытищах — {c25} за 8 часов"
                desc = (f"Дорожный автокран 25 т в Мытищах — {c25} за 8 часов с машинистом и топливом без подачи. "
                        "Сравните ночную стоянку и два выезда с учётом платного проезда.")
                hero_lead = (f"В КРАН365 аренда дорожного автокрана 25 т в Мытищах стоит {c25} за 8 часов с машинистом и топливом. "
                             f"Автовышка 28 м на тот же срок — {h28}. Подача отдельно. На два дня сравните один выезд со стоянкой и две подачи.")
            if slug == "mytishchi":
                faqs = [("Сколько стоит аренда автокрана 25 т на два дня в Мытищах?",
                         f"Две смены дорожного автокрана по 8 часов стоят в КРАН365 {local_rental.rub(2 * shifts.PRICES[shifts.CRANE])} с машинистом и топливом. "
                         "Сравните стоимость подачи и возврата с ночной стоянкой и двух выездов. Платный проезд учитывайте отдельно, только если он не входит в подачу."), *faqs]
            if slug in {"podolsk", "balashiha"}:
                hero_lead = (f"В КРАН365 смена дорожного автокрана 25 т стоит {c25}, автовышки 28 м — {h28}. "
                             "Включены 8 часов работы с оператором и топливо. Подача отдельно.")
        if slug == "ramenskoe":
            title = "Аренда автовышки и автокрана в Раменском — цены за смену"
            desc = ("Автовышка 28 м в Раменском — 21 300 ₽ за 8 часов с оператором и топливом. Подача отдельно. "
                    "Выезд на несколько часов и вышка 22 м в Игумново по запросу.")
        if slug in {"reutov", "ramenskoe"}:
            faqs.append(("Можно ли заказать автовышку 22 м в " + prep + "?",
                         "Да, в КРАН365 можно запросить вышку 22 м. Для подбора укажите высоту рабочей точки, "
                         "расстояние до фасада и массу людей с инструментом. Цену и наличие уточним на дату выезда."
                         if slug == "reutov" else
                         "Для заказа в Раменском или Игумнове выберите 22 м и укажите, на сколько часов нужна вышка. "
                         "Пришлите фото подъезда и размеры козырька, если он есть. Стоимость и доступность подтвердим по адресу и дате."))
        if slug == "himki":
            title = 'Аренда автокрана 25 т и автовышки в Химках | КРАН365'
            desc = 'Заказать технику в Химках можно круглосуточно по телефону +7 (905) 553-58-69. Автокран 25 т — 23 880 ₽, автовышка 28 м — 21 300 ₽ за 8 часов. Подача отдельно.'
            hero_lead = 'Позвоните в КРАН365 по номеру +7 (905) 553-58-69. Принимаем заявки круглосуточно. В Химках дорожный автокран 25 т стоит 23 880 ₽ за 8 часов, автовышка 28 м — 21 300 ₽ за 8 часов. Оператор и топливо входят в цену, подача оплачивается отдельно.'
            faqs = [('По какому телефону заказать автокран в Химках?', 'Телефон КРАН365 — +7 (905) 553-58-69. Для расчёта подачи назовите дату, адрес и место въезда. Для подбора крана укажите массу груза, высоту подъёма и вылет.'), *faqs]
        if slug == "shchelkovo":
            faqs.insert(0, (
                "Как рассчитать аренду автовышки 22 м на несколько часов в Щёлково?",
                "Выберите вышку 22 м и срок «Несколько часов». Если светильники в разных частях двора доступны в разное время, "
                "укажите оба интервала в поле «Доступ к опорам». Попросите сравнить короткий выезд с полной сменой. "
                "КРАН365 уточнит минимальную оплату, подачу и наличие машины по адресу и дате."
            ))
        prose = geo_mo_prose(slug, prep, neigh, faqs)
        if slug == "himki":
            prose = prose.replace(", Долгопрудный, Лобня", ', <a href="/geo/dolgoprudny/">Долгопрудный</a>, <a href="/geo/lobnya/">Лобня</a>')
        rel = related_geo(slug) + related_tasks() + related_types()
        service = service_ld(service_name, hero_lead, None, area=nom)
        if slug in shifts.WITH_LOCAL or slug == "moskva":
            assert dict(AVTOKRAN)[25] == shifts.PRICES[shifts.CRANE] and dict(VYSHKI)[28] == shifts.PRICES[shifts.LIFT]
            service["offers"] = [shifts.offer(path) for path in (shifts.CRANE, shifts.LIFT)]
        if slug == "himki":
            service["url"] = SITE + "/geo/himki/"
        ld = [breadcrumb_ld(crumbs), service, faq_ld(faqs), local_business_ld(include_registration=slug == "moskva")]
        page("geo/%s/index.html" % slug, title, desc, crumbs,
             hero("Зона работы", h1, hero_lead, None,
                  cta_label="Запросить смету" if slug in city_estimate.ENTRIES else
                            "Рассчитать подачу по адресу" if d.get("quote") else "Заказать"),
             body(prose, rel, lift_details=slug in LOCAL_AUTOCRANE_PAGES or slug == "moskva",
                  accepts_rental_plan=slug in city_estimate.ENTRIES,
                  access_details=slug in {"korolev", "pushkino", "shchelkovo", "ramenskoe", "odincovo", "lyubercy", "podolsk", "krasnogorsk", "balashiha", "moskva", "istra", "vidnoe", "dmitrov", "kotelniki", "reutov", "sergiev-posad", "noginsk", "volokolamsk", "mozhaysk", "serpuhov", "kashira", "elektrostal", "pavlovskiy-posad", "kolomna", "zhukovskiy", "solnechnogorsk", "chekhov", "stupino"}) + TRUST, ld)
        pages += 1

    # --- гео-страницы по России (через партнёрскую сеть — честная рамка, без «свой парк/сегодня»)
    for slug, prep, nom, route, neigh, spec in GEO_RF:
        d = GEO_RF_DATA[slug]
        crumbs = [home, ("Зона работы","/#geo"), ("Аренда в %s" % prep, "/geo/%s/" % slug)]
        h1 = "Аренда крана и спецтехники в %s" % prep
        title = seo_title(h1, None, "условия и сроки")
        desc = seo_desc("Аренда спецтехники в %s: %s" % (prep, lc_first(d["angle"])),
                        "Подача через партнёрскую сеть в регионе",
                        "Договор и закрывающие документы")
        lead = d["intro"][0]
        hero_lead = ("КРАН365 принимает заявки на аренду автокранов, манипуляторов и другой спецтехники в %s. "
                     "Проверяем варианты у партнёров по адресу и дате. Наличие машины, срок и стоимость подачи "
                     "подтверждаем для конкретного заказа." % prep)
        prose = geo_rf_prose(slug, prep, neigh)
        rel = related_geo_rf(slug) + related_tasks() + related_types()
        ld = [breadcrumb_ld(crumbs), service_ld("Аренда спецтехники в %s" % prep, lead, None, area=nom), faq_ld(d["faqs"]), local_business_ld()]
        page("geo/%s/index.html" % slug, title, desc, crumbs,
             hero("Зона работы", h1, hero_lead, None), body(prose, rel) + TRUST, ld)
        pages += 1

    # --- новые категории спецтехники (диспетчер, максимальный каталог)
    # Для страниц, которые уже стоят близко к топу выдачи (по данным Search Console),
    # таблица классов идёт ПЕРЕД глубокими разделами, а description не обещает
    # «оператор и топливо в смене» там, где кран поставляется и монтируется.
    CAT_TABLE_FIRST = {
        "kozlovye-krany": "Классы козловых кранов и параметры",
        "bystromontiruemye-bashennye-krany": "Примеры моделей и способов монтажа",
        "vezdehodnye-krany": "Классы вездеходных кранов для подбора",
        "gusenichnye-ekskavatory": "Классы гусеничных экскаваторов",
        "pnevmokolesnye-krany": "Какой кран нужен для вашей площадки",
        "krany-na-spetsshassi-all-terrain": "Подбор крана All Terrain по маршруту и вылету",
        "mini-krany-paukoobraznye": "Как выбрать компактный кран для объекта",
    }
    tower_specializations = {"samomontiruyushchiesya-bashennye-krany", "bystromontiruemye-bashennye-krany"}
    stationary_crane_checks = {
        "mostovye-krany": "Сверяем массу груза, пролёт, высоту подъёма, режим работы и готовность подкрановых путей",
        "kran-balki-konsolnye-krany": "Сверяем нагрузку, способ опирания или крепления, пролёт кран-балки либо вылет консоли",
    }
    separate_costs = {
        "buldozery": "В смену входит работа машины с машинистом. Топливо, перевозку тралом и работу сверх смены считаем отдельно.",
    }
    CAT_DESC = {
        "mostovye-krany": ("Поставка мостовых кранов в Москве и области. Подбор по грузу, пролёту и режиму работы. "
                           "Оборудование, доставка и монтаж по проектной смете."),
        "kran-balki-konsolnye-krany": ("Поставка кран-балок и консольных кранов в Москве и области. Подбор по пролёту, "
                                     "вылету и способу крепления. Монтаж по смете."),
        "buldozery": ("Аренда бульдозера с машинистом в Москве и области. Подбор для планировки и разработки грунта. "
                     "Топливо и перевозка тралом рассчитываются отдельно."),
        "avtogreidery": ("Аренда автогрейдера с машинистом в Москве и области. Профилирование дорог и планировка оснований. "
                        "Подбор по грунту и ширине захвата."),
        "dorozhnye-katki": ("Аренда дорожных катков в Москве и области. Гладковальцовые, кулачковые и двухвальцовые варианты. "
                          "Подбор по материалу, толщине слоя и площади."),
        "frontalnye-pogruzchiki": ("Аренда фронтального погрузчика с машинистом в Москве и области. "
                                 "Погрузка снега, щебня и грунта. Сравнение габаритов, расчёт смены и доставки."),
        "teleskopicheskie-pogruzchiki": ("Аренда телескопического погрузчика в Москве и области. Подбор по массе груза, "
                                      "высоте и рабочему вылету. Вилы, ковш или крюк по задаче."),
        "mini-pogruzchiki": ("Аренда мини-погрузчика в Москве и области для дворов и узких площадок. "
                            "Выбор навесного оборудования, расчёт стоимости смены и подачи."),
        "avtobetononasosy": ("Аренда автобетононасоса в Москве и области. Подбор стрелы по высоте и дальности подачи бетона. "
                            "Стоимость смены и подачу уточняем по объекту."),
        "avtobetonosmesiteli": ("Автобетоносмесители в Москве и области для доставки бетона. Подбор объёма барабана и числа "
                              "рейсов по графику заливки. Смета по маршруту."),
        "yamobury": ("Аренда ямобура в Москве и области. Бурение под столбы, опоры и сваи. Подбор по диаметру, глубине и "
                    "грунту. Расчёт за смену или по объёму работ."),
        "vilochnye-pogruzchiki": ("Аренда вилочного погрузчика в Москве и области для склада или открытой площадки. "
                                "Подбор по массе груза, высоте подъёма и условиям аренды."),
        "bortovye-dlinnomery": ("Бортовые длинномеры в Москве и области для труб, металлопроката и ЖБИ. "
                              "Подбор длины платформы, маршрута и способа погрузки."),
        "zheleznodorozhnye-krany": ("Аренда железнодорожных кранов в Москве и области. "
                                  "Подбор по участку пути, грузу и вылету. Перебазировка и работы по смете."),
        "portalnye-krany": ("Подбор и поставка портального крана в Москве и области. "
                            "Проверяем груз на вылете, захват и подкрановый путь. Монтаж по проектной смете."),
        "kozlovye-krany": ("Аренда козлового крана в Москве и области. Мобильные рамы с талью на 1 и 2 т, "
                           "подбор рельсовых кранов на 16, 32 и 70 т по пролёту. Доставка и монтаж по смете."),
        "bystromontiruemye-bashennye-krany": ("Быстромонтируемые башенные краны в Москве и области. Сравнение конструкций, "
                                              "условия доставки и монтажа, расчёт под объект."),
        "samomontiruyushchiesya-bashennye-krany": ("Самомонтирующиеся башенные краны в Москве и области. Сравните паспортные параметры, "
                                                   "уточните требования к площадке и смету."),
        "vezdehodnye-krany": ("Аренда вездеходного крана RT в Москве и области. Паспортные примеры Tadano и Grove. "
                              "Подбор по вылету, основанию и маршруту. Доставка и аренда по смете."),
        "korotkobaznye-gorodskie-krany": ("Аренда короткобазного автокрана в Москве и области. Сравните габариты кранов 16 и 25 т для въезда во двор. Запросите стоимость смены и доставки по адресу."),
        "gusenichnye-ekskavatory": ("Гусеничные экскаваторы 20–36 т с оператором в Москве и области. Сравните паспортные примеры и условия доставки тралом. Смета по объекту."),
        "pnevmokolesnye-krany": ("Аренда пневмоколёсного крана в Москве и области по смете. Сравните стоимость смен с доставкой и возвратом. Укажите модель по проекту и условия въезда."),
        "krany-na-spetsshassi-all-terrain": ("Аренда автокрана на спецшасси в Москве и области. Сравните модели до 45 т и подачу All Terrain 90 т. Запросите цену смены и доставки по адресу."),
        "mini-krany-paukoobraznye": ("Аренда паукообразных мини-кранов в Москве и области. Заводские параметры Maeda и UNIC, проверка проезда, складского пола и условий подъёма."),
    }
    CAT_MODEL_TABLES = {
        "frontalnye-pogruzchiki": (
            "Высота выгрузки и ширина по ковшу",
            "Параметры B, C и W взяты со второй страницы русскоязычных спецификаций LiuGong. "
            "У этих исполнений высота выгрузки различается на 48 мм, а ширина по ковшу — на 510 мм. "
            "Для работы через борт важны также расстояние выгрузки и место для подъезда. "
            "Ссылки ведут на заводские примеры. Наличие и конфигурацию машины проверим по заявке.",
            ["Модель", "Макс. высота выгрузки", "Расстояние выгрузки на этой высоте", "Ширина по ковшу"],
        ),
        "zheleznodorozhnye-krany": (
            "Заводские примеры железнодорожных кранов",
            "Завод приводит эти параметры для кранов на колее 1 520 мм. Допустимую массу на рабочем вылете проверяем по документации конкретной машины.",
            ["Модель", "Максимум на опорах", "Максимум без опор", "Диапазон вылета"],
        ),
        "portalnye-krany": (
            "Заводские примеры портальных кранов",
            "Грузоподъёмность и предельный вылет приведены отдельно. Для рабочей точки сверяют грузовую характеристику и тип захвата.",
            ["Проект или модель", "Максимальная грузоподъёмность", "Предельный вылет", "Особенность"],
        ),
        "vezdehodnye-krany": (
            "Заводские примеры Rough Terrain",
            "Параметры относятся к конкретным моделям. Допустимую нагрузку для подъёма сверяют по таблице выбранной конфигурации.",
            ["Модель", "Паспортный максимум", "Основная стрела", "Особенности"],
        ),
        "kozlovye-krany": (
            "Паспортные примеры козловых кранов",
            "Заводские проекты показывают, как при разной грузоподъёмности меняются пролёт и высота подъёма. "
            "Для аренды проверяем, подходит ли конкретное исполнение под ваш объект.",
            ["Модель", "Номинал", "Пролёт", "Высота подъёма и особенности"],
        ),
        "korotkobaznye-gorodskie-krany": (
            "Паспортные примеры компактных кранов",
            "Транспортные габариты (Д × Ш × В) помогают проверить проезд. Для работы отдельно проверяют место под опоры "
            "и подкладки, высоту крюка и грузоподъёмность на нужном вылете. Доступность модели уточняем по заявке.",
            ["Модель", "Паспортный максимум", "Основная стрела", "Транспортные габариты", "Размеры по опорам"],
        ),
        "gusenichnye-ekskavatory": (
            "Заводские примеры гусеничных экскаваторов",
            "Глубина приведена для указанных комплектаций. Под объект сверяем глубину, место для разворота и габариты перевозки.",
            ["Модель", "Рабочая масса", "Паспортная глубина и комплектация"],
        ),
        "pnevmokolesnye-krany": (
            "Заводские примеры кранов на пневмоколёсном ходу",
            "Паспортные максимумы относятся к конкретным моделям. Для заявки отдельно проверяем грузовой график, опоры и условия движения машины.",
            ["Модель и тип", "Паспортный максимум", "Основная стрела", "Что проверить для заказа"],
        ),
        "krany-na-spetsshassi-all-terrain": (
            "Паспортные примеры кранов All Terrain",
            "Заводская максимальная грузоподъёмность зависит от конфигурации. Для расчёта сверяем вылет, высоту, положение опор и комплект противовесов.",
            ["Модель", "Паспортный максимум", "Телескопическая стрела", "Габариты и логистика"],
        ),
        "mini-krany-paukoobraznye": (
            "Заводские примеры мини-кранов Maeda и UNIC",
            "Транспортная ширина помогает проверить проезд. Размеры для установки, условия работы и нагрузку на нужном вылете сверяют по конкретному крану.",
            ["Модель", "Паспортный максимум и вылет", "Транспортная ширина", "Параметры выбранной версии"],
        ),
    }
    # Keep each starting estimate tied to a specific row, including mixed catalogues.
    shift_examples = {
        "avtobetononasosy": ("Автобетононасос 24 м", "стрела 24 м"),
        "avtobetonosmesiteli": ("Мини-миксер 2–4 м³", "мини-миксер 2–4 м³"),
        "avtogreidery": ("Автогрейдер ДЗ-122", "ДЗ-122"),
        "bortovye-dlinnomery": ("Среднетоннажник борт 5–8 т, 8 м", "борт 5–8 т, 8 м"),
        "buldozery": ("Бульдозер ЧТЗ Б10М", "ЧТЗ Б10М"),
        "dorozhnye-katki": ("Каток тандемный малый ~1,5 т", "малый каток 1,5 т"),
        "mini-pogruzchiki": ("Мини-погрузчик МКСМ-800", "МКСМ-800"),
        "teleskopicheskie-pogruzchiki": ("Телескопический погрузчик Manitou MT 625 (2.5 т / 6 м)", "Manitou MT 625"),
        "vilochnye-pogruzchiki": ("Toyota 8FG15 (газ/бензин 1.5 т)", "Toyota 8FG15"),
        "yamobury": ("Малогабаритный ямобур", "малогабаритный ямобур"),
    }
    shift_answers = {
        ("avtobetononasosy", "Оператор входит в стоимость?"):
            "Смену считают с оператором и топливом. Уточните в смете подачу, дополнительный бетоновод, промывку, простой и переработку.",
        ("avtobetonosmesiteli", "Водитель входит в стоимость?"):
            "Да, в смену включены работа водителя и топливо. Уточните дальность доставки, время ожидания и ставку за рейс. Смесь и работу бетононасоса рассчитывают отдельно.",
        ("yamobury", "Оператор входит в стоимость?"):
            "Да. При заказе уточните, как считают бурение, сколько стоит подача и что входит в ставку. Если потребуется обсадка, согласуйте её стоимость отдельно.",
    }
    for c in CATS:
        crumbs = [home, (c["name_nom"], "/%s/" % c["slug"])]
        faqs = [(q, shift_answers.get((c["slug"], q), a)) for q, a in c["faqs"]]
        rows = ""
        tower = c["slug"] in tower_specializations
        rough_terrain = c["slug"] == "vezdehodnye-krany"
        gantry = c["slug"] == "kozlovye-krany"
        portal = c["slug"] == "portalnye-krany"
        railway = c["slug"] == "zheleznodorozhnye-krany"
        compact = c["slug"] == "korotkobaznye-gorodskie-krany"
        loader = c["slug"] == "frontalnye-pogruzchiki"
        tracked_excavator = c["slug"] == "gusenichnye-ekskavatory"
        spider_crane = c["slug"] == "mini-krany-paukoobraznye"
        pneumatic = c["slug"] == "pnevmokolesnye-krany"
        wheeled_project = pneumatic or c["slug"] == "krany-na-spetsshassi-all-terrain"
        access_details = wheeled_project or rough_terrain or compact or spider_crane
        wheel_models = ()
        if wheeled_project:
            wheel_models = tuple(it["name"] for it in c["items"]) + tuple(row[0] for row in c["model_examples"])
            if c["slug"] == chassis_hire.SLUG:
                wheel_models = tuple(row[0] for row in chassis_hire.LIGHT) + wheel_models
        model_table = CAT_MODEL_TABLES.get(c["slug"])
        stationary_check = stationary_crane_checks.get(c["slug"])
        by_project = tower or bool(model_table) or stationary_check is not None
        if tower:
            table = spec_table([(it["name"], " · ".join(it["specs"])) for it in c["items"]],
                               ["Модель для сравнения", "Паспортные характеристики"])
        elif model_table and not c["items"]:
            table = ""
        elif model_table:
            classes = [(it["name"], " · ".join(it["specs"])) for it in c["items"]]
            table = spec_table(tonnage_model_rows(classes) if wheeled_project else classes, ["Класс", "Что проверить"])
            if wheeled_project:
                table = ('<p><a href="#smena-i-dostavka">Сравнить стоимость смен и доставки</a></p>' + table
                         + wheel_cost(pneumatic))
                if c["slug"] == chassis_hire.SLUG:
                    table += chassis_hire.ballast_section(spec_table)
        else:
            for it in c["items"]:
                specs = " · ".join(esc(s) for s in it["specs"])
                rows += '<tr><td>%s</td><td>%s</td><td><b>%s</b></td></tr>' % (esc(it["name"]), specs, money(it.get("price")))
            table = ('<div class="ptable-wrap"><table class="ptable"><thead><tr><th>Модель</th><th>Характеристики</th>'
                     '<th>Ориентир за смену</th></tr></thead><tbody>%s</tbody></table></div>') % rows
        # intro (>=25 слов) выносим в hero-lead (intro-ответ); в теле не повторяем.
        _price = None
        unit = "/ смена"
        if c["slug"] in shift_examples:
            model, label = shift_examples[c["slug"]]
            _price = {item["name"]: item["price"] for item in c["items"]}[model]
            unit = f"ориентир за смену ({label})"
            if not _price:
                raise ValueError(f"Missing catalogue estimate for {model}")
        elif c.get("price_from") and not by_project:
            raise ValueError(f"Choose a reference model for {c['slug']}")
        if tower:
            _mp = "Модели приведены для сравнения. Комплектацию, доступность и стоимость работ уточняем по заявке."
        elif rough_terrain:
            _mp = "В таблице указаны классы для заявки. Модель, комплектацию, перевозку и состав работ подтверждаем по объекту."
        elif gantry:
            _mp = 'В таблице приведены рельсовые и контейнерные исполнения. Пролёт рельсового крана измеряют между осями рельсов. Для груза за пределами пути отдельно указывают требуемый вылет консоли. Для цеха без подкранового пути рассмотрите <a href="#mobilnye-kozlovye-krany-bez-relsov">мобильные рамы на 1 и 2 т</a>. Сравните <a href="#relsovye-krany-16-32-70-t">пролёты и высоты для 16, 32 и 70 т</a>.'
        elif compact:
            _mp = "Класс подбирают по рабочему вылету, геометрии въезда и месту под опоры. Модель и стоимость согласуем по адресу и дате."
        elif tracked_excavator:
            _mp = "Класс выбираем по глубине выемки, рабочей зоне и условиям доставки. Смену с оператором и подачу рассчитываем по объекту."
        elif c["slug"] == chassis_hire.SLUG:
            _mp = ('Для заявки выберите модель в таблице. Если в проекте разрешена замена, '
                   'отметьте это в форме. Для сравнения полной цены нужны адрес, дата и число смен.')
        elif wheeled_project:
            _mp = "Для расчёта нужны адрес, дата, масса груза с оснасткой, рабочий вылет и высота. Модель и способ доставки подтверждаем по заявке."
        elif spider_crane:
            _mp = "Для расчёта нужны адрес, масса груза, рабочий вылет и размеры проезда. Стоимость уточняем после проверки площадки и выбранной комплектации."
        elif stationary_check:
            _mp = "В таблице приведены варианты для подбора. Стоимость оборудования, доставки и монтажа рассчитываем по проекту."
        elif _price:
            _mp = "Суммы помогают сравнить бюджет аренды. Для заказа укажите модель, дату и адрес объекта."
            if c["slug"] == "avtobetononasosy":
                _mp = "Для подачи смеси по стреле сравните автобетононасосы от 24 м. Прицепной насос работает с отдельным бетоноводом, его ставка указана отдельно."
            elif c["slug"] == "vilochnye-pogruzchiki":
                _mp = "Самоходный штабелёр и вилочный погрузчик одного класса стоят по-разному. Для расчёта укажите тип машины, массу поддона и высоту стеллажа."
            elif c["slug"] == "teleskopicheskie-pogruzchiki":
                _mp = "Для сравнения стоимости Manitou MT 625 и JCB 531-70 укажите массу груза, высоту и рабочий вылет. Грузоподъёмность на нужном вылете проверяют по диаграмме конкретной машины."
            elif c["slug"] == "bortovye-dlinnomery":
                _mp = ("Для доставки секций стрелы <a href='/gusenichnye-krany/#transportnye-bloki-gusenichnyh-kranov'>"
                       "гусеничного крана</a> укажите длину, ширину и массу каждой секции. "
                       "Для базовой машины запросите <a href='/traly/#skolko-eto-stoit'>расчёт перевозки тралом</a>. "
                       "По Москве борт рассчитывают за смену, межгород — по маршруту. Погрузку и разгрузку согласуют отдельно.")
            terms = separate_costs.get(c["slug"], "Состав смены и расходы на подачу уточняем перед заказом.")
            table += ('<div class="price-terms"><p class="price-terms__note">%s '
                      'Действующую ставку подтверждаем по адресу, дате и задаче.</p></div>' % esc(terms))
        else:
            _mp = "Доступную технику и стоимость согласуем по объёму работ и условиям площадки."
        _first = CAT_TABLE_FIRST.get(c["slug"])
        _deep = cat_deepdive_html(c["slug"])
        if model_table:
            model_heading, model_note, model_columns = model_table
            examples = "<h2>%s</h2><p>%s</p>" % (esc(model_heading), esc(model_note))
            models = c["model_examples"]
            if wheeled_project:
                examples += '<p>Это примеры из каталогов производителей. Наличие и ставку проверим по адресу и дате.</p>'
                models = tonnage_model_rows(models)
            examples += spec_table(models, model_columns)
            if compact:
                examples = yard_cranes.COMPARISON + examples
            if gantry:
                examples = (gantry_template("mobile") + gantry_single_lift(dict(AVTOKRAN))
                            + gantry_template("rail") + examples + gantry_wheel_load_html())
            if pneumatic:
                examples += (
                    '<h2 id="dostavka-lrt-1090">Что входит в доставку Liebherr LRT 1090-2.1 на трале</h2>'
                    '<p>По <a href="https://www.liebherr.com/en-us/n/liebherr-presents-rough-terrain-crane-lrt-1090-2-1-at-minexpo-in-las-vegas-22052-3782185">данным Liebherr</a>, '
                    'ширина LRT 1090-2.1 составляет 3,3 м, высота — 3,87 м. Масса с оборудованием и противовесом '
                    'менее 55 т, без них — менее 40 т. Для дорог общего пользования завод указывает низкорамный трал.</p>'
                    '<p>Это размеры крана. Габариты автопоезда после погрузки уточняют у перевозчика. '
                    'Запросите <a href="/traly/">смету на трал</a> в обе стороны и уточните, '
                    'понадобится ли отдельный рейс для оборудования и противовеса.</p>')
                examples += grove_grt655_access_html()
            if loader:
                examples = (
                    '<h2 id="modeli-i-tseny">Модели и цены</h2>'
                    '<p>В архивном каталоге КРАН365 на <time datetime="2026-12-12">12 декабря 2026 года</time> '
                    'смена погрузчика 3 т указана от 12 000 ₽, 5 т — от 16 000 ₽. '
                    'Текущую ставку, модель и наличие подтверждаем по адресу и дате. Вариант с вилами рассчитываем отдельно.</p>'
                    + spec_table([(model, load, money(rate)) for model, load, rate in c["archive_rates"]],
                                 ["Модель в каталоге", "Класс", "Архивный ориентир за смену"]) +
                    '<div class="price-terms"><p class="price-terms__note">В заявке укажите материал и объём. '
                    'Для расчёта смены с машинистом согласуем продолжительность работы, топливо, доставку и навесное оборудование. '
                    'Если нужен вывоз, <a href="/samosvaly/">самосвалы</a> считаем отдельно.</p></div>'
                    '<p><a href="#order">Рассчитать смену и доставку</a></p>'
                    '<h2 id="iz-chego-skladyvaetsya-tsena-i-srok-podachi">Из чего складывается цена и срок подачи</h2>'
                    '<p>Для погрузки грунта на месте важны объём работ и расстояние от отвала до кузова. '
                    'При <a href="/uslugi/vyvoz-grunta/">вывозе грунта</a> учтём график рейсов, чтобы согласовать время работы погрузчика. '
                    'Подачу проверим по адресу рабочего въезда и габаритам выбранной машины.</p>'
                    + examples
                )
            _deep = examples + _deep
        if _first:
            _top = '<h2>%s</h2><p>%s</p>%s' % (esc(_first), _mp, table)
            if c["slug"] == chassis_hire.SLUG:
                _top = chassis_hire.light_section(spec_table, tonnage_model_rows) + _top
            _head, _tail_deep = _top, _deep
            _models_h2 = ""
        elif model_table and not table:
            _head, _tail_deep, _models_h2 = _deep, "", ""
        else:
            _head, _tail_deep = _deep, ""
            table_heading = ("Примеры самомонтирующихся моделей" if tower else
                             "Классы для подбора" if compact else "Модели и цены")
            _models_h2 = '<h2>%s</h2><p>%s</p>%s' % (table_heading, _mp, table)
        delivery_step = ("Уточняем аренду, доставку и монтаж по проекту и адресу объекта" if tower else
                         "Находим и подаём технику из проверенной сети — с оператором и ответственностью за сроки по договору")
        selection_step = ("Подбираем конструкцию по плану площадки, вылету и высоте" if tower else
                          "Подбираем класс машины под ваш объём, грунт и задачу")
        workflow_intro = ("Укажите адрес, срок аренды и дату готовности площадки." if tower else
                          "Технику этого класса подаём по отработанной схеме из 4 шагов:")
        if _price and not by_project:
            delivery_step = "По адресу и дате подтверждаем наличие, подачу и условия смены"
            if c["slug"] == "bortovye-dlinnomery":
                selection_step = "Сверяем длину платформы и грузоподъёмность с габаритами и массой груза"
                workflow_intro = "Для подбора борта укажите оба адреса, дату и условия разгрузки."
        if stationary_check:
            workflow_intro = "Для расчёта пришлите план площадки и параметры груза."
            selection_step = stationary_check
            delivery_step = "Отдельно согласуем комплектацию крана, доставку, монтаж и пусконаладку"
        if portal:
            workflow_intro = "Для поставки согласуем объём проекта и стоимость работ."
            delivery_step = "Согласуем схему поставки и состав работ по монтажу и пусконаладке"
            selection_step = "Сверим грузовую характеристику, оснастку и совместимость с путём"
        if railway:
            workflow_intro = "Для работ на пути согласуем доступ к участку и перечень работ в смете."
            delivery_step = "Уточним станцию или подъездной путь, сроки и маршрут перебазировки"
            selection_step = "Сверим параметры пути, рабочую точку и комплектацию крана"
        if gantry:
            delivery_step = "По адресу, сроку и условиям площадки уточняем доступность, доставку и перечень работ"
            selection_step = "Проверяем подходящую конструкцию по массе груза, пролёту и высоте подъёма"
        if compact:
            delivery_step = "По адресу и дате проверяем маршрут, габариты проезда и время доступа"
            selection_step = "По массе, вылету и высоте выбираем модель и проверяем место установки"
        if loader:
            workflow_intro = "Укажите адрес, дату и задачу для расчёта смены."
            selection_step = "Подберём оборудование под материал и высоту разгрузки"
            delivery_step = "Проверим доступность техники и маршрут до места работ"
        if tracked_excavator:
            delivery_step = "Проверяем маршрут трала, габариты проезда и место разгрузки"
        if wheeled_project:
            delivery_step = "Согласуем маршрут, способ подачи крана и перевозку дополнительного оборудования"
            selection_step = "Проверяем грузовую характеристику, габариты и схему работы выбранной модели"
        if spider_crane:
            delivery_step = "Проверяем габариты доставки до места установки и необходимое электропитание"
            selection_step = "Сверяем нагрузку на рабочем вылете и условия установки по конкретной модели"
        prose = ('%s'
                 '%s'
                 '%s'
                 '<h2>Как мы работаем</h2>'
                 '<p>%s</p><ul>'
                 '<li>%s</li>'
                 '<li>%s</li>'
                 '<li>Договор, счёт, закрывающие документы, ЭДО для юрлиц</li>'
                 '<li>Работаем по Москве, области и регионам России</li></ul>'
                 '<h2>Частые вопросы</h2>%s') % (_head, _models_h2, _tail_deep,
                                                 workflow_intro, delivery_step, selection_step, faq_html(faqs))
        prose += cat_sources_html(c["slug"])
        if c.get("sources"):
            source_heading = ("Источники по моделям и терминалам" if portal else
                              "Документы и заводские источники" if wheeled_project else "Заводские источники")
            prose += crane_sources_html(c["sources"], source_heading)
        rel = related_cats(c["slug"]) + related_types() + related_tasks()
        if compact:
            rel = related_blog("paukoobraznyy-mini-kran-ili-avtokran-dlya-uzkogo-dvora", limit=1) + rel
        service = service_ld(c["h1"], CAT_DESC[c["slug"]] if _price else c["lead"], None)
        trust = TRUST.replace("Оператор входит в стоимость", "Состав работ по смете") if by_project else TRUST
        if _price and not by_project:
            trust = trust.replace("Оператор входит в стоимость", "Условия смены по смете")
        if model_table:
            trust = trust.replace("Подбираем технику под задачу", "Подбираем модель под площадку")
        ld = [breadcrumb_ld(crumbs), service, faq_ld(faqs), local_business_ld()]
        title_core = "Аренда автокрана на спецшасси" if c["slug"] == "krany-na-spetsshassi-all-terrain" else c["h1"]
        title = seo_title(title_core, "в Москве", shift_title_options(_price))
        if c["slug"] == "avtobetononasosy":
            title = seo_title("Аренда автобетононасоса 24–52 м", "в Москве")
        desc = (seo_desc(CAT_DESC[c["slug"]]) if c["slug"] in CAT_DESC else
                seo_desc(c["h1"], "Подбор техники по задаче и условиям площадки", "Стоимость по смете"))
        page("%s/index.html" % c["slug"], title, desc, crumbs,
             hero("Спецтехника", c["h1"], c["intro"], _price, price_unit=unit, show_hour=False, from_price=True,
                  cta_label=("Рассчитать аренду и монтаж" if tower else
                             "Рассчитать аренду и доставку" if loader or rough_terrain or compact or tracked_excavator or wheeled_project or spider_crane else
                             "Рассчитать поставку" if portal or stationary_check else
                             "Рассчитать работу на пути" if railway else "Запросить смету" if gantry else "Заказать"),
                  comparison_link=("#sravnit-16-25", "Сравнить 16 и 25 т") if compact else
                                  ("#do-45", "Сравнить модели до 45 т") if c["slug"] == chassis_hire.SLUG else
                                  ("#mobilnye-kozlovye-krany-bez-relsov", "Мини-краны с талью 1 и 2 т") if gantry else None),
             body(prose, rel, lift_details=portal or railway or tower or access_details, gantry_details=gantry,
                  crane_models=wheel_models, two_points=wheeled_project,
                  access_details=access_details, loading=loader, freight=c["slug"] == "bortovye-dlinnomery") + trust, ld)
        pages += 1

    # --- страница о редакции и методологии (пункт DoD скилла seo-2026-playbook:
    #     страница автора/о проекте с реальными данными; выдуманных людей нет —
    #     подпись «Редакция КРАН365», как и в статьях).
    home = ("Главная", "/")
    o_crumbs = [home, ("О редакции", "/o-redakcii/")]
    o_h1 = "О редакции КРАН365: кто ведёт сайт и как мы проверяем факты"
    o_updated = "2026-12-13"
    o_meta = ('<p class="small muted meta-row">Редакция КРАН365 · '
              f'обновлено <time datetime="{o_updated}">{fix_geo2026._fmt(o_updated)}</time></p>')
    o_intro = (
        '<p>КРАН365 сдаёт спецтехнику с оператором '
        '<a href="/geo/moskva/">в Москве</a> и Московской области. '
        'Подачу согласуем по адресу, дате и виду техники. '
        '<a href="/kontakty/">Контакты КРАН365</a> для заявок и вопросов по сайту.</p>'
    )
    o_prose = o_meta + (
        '<p id="editorial"><strong>Редакция КРАН365</strong> — коллективный автор статей и карточек техники на сайте. '
        'Редакция входит в КРАН365 и отвечает за подбор источников, сверку цифр и обновление материалов.</p>'
        + o_intro +
        '<p>О неточности в статье можно сообщить в <a href="https://t.me/usdctrc2o">Telegram</a>. '
        'Приложите ссылку на материал, спорный фрагмент и источник, если он у вас есть. '
        '<a href="/kontakty/#proverka-ispolnitelya">Проверка исполнителя и реквизиты для договора</a>.</p>'

        '<h2 id="ceny">Откуда берутся цены на сайте</h2>'
        f'<p><a href="/pricing.md">Ориентиры КРАН365 от {PRICE_UPDATED_HUMAN} года</a> помогают сравнить классы техники. '
        'Для части позиций мы использовали <a href="/arkona-price-list-2026-03-19.md">архивное предложение «Арконы» '
        'от 19 марта 2026 года</a>, для остальных — открытые прайсы. Условия архивного предложения относятся к дате его выпуска.</p>'
        '<p>Например, в <a href="/avtokrany/#arenda-avtokrana-po-gruzopodyomnosti">каталоге автокранов</a> '
        'указана начальная цена смены для класса 25 т. <a href="/avtokrany/strela-28-metrov/#stoimost">'
        'Пример со стрелами 22 и 28 м</a> показывает, как на цену влияет комплектация. '
        'Ставку конкретной машины, длительность смены, подачу и доплаты подтверждаем в смете.</p>'

        '<h2 id="fakty">Как мы проверяем факты в статьях</h2>'
        '<p>Для технических характеристик мы сверяем индекс модели и исполнение по заводской карточке, '
        'а нагрузку при заданном вылете — по таблице производителя. Ссылки можно найти в тексте '
        'или в разделе источников. Например, в <a href="/avtokrany/25-tonn/#massa-i-vysota-avtokrana-25-t">'
        'сравнении автокранов 25 т</a> у каждой модели есть ссылка на данные завода.</p>'
        '<p>В статьях о документах сверяем номера пунктов с текстами нормативных актов. '
        'Что именно проверить перед заказом, разобрали в <a href="/blog/dokumenty-na-avtokran-chto-proverit-pered-arendoy/">'
        'памятке по документам на автокран</a>.</p>'

        '<h2 id="daty">Откуда даты на страницах</h2>'
        '<p>Дата публикации показывает, когда материал впервые появился на сайте. Метка «обновлено» '
        'относится к изменениям страницы. Если рядом с источниками указано «проверено», '
        'это дата сверки сведений. Дату прайса указываем отдельно, поскольку статью могли '
        'дополнить примером расчёта при прежних ценах.</p>'

        '<h2 id="chego-net">Где посмотреть отзывы</h2>'
        '<p>Отзывы о КРАН365 опубликованы в <a href="https://yandex.ru/maps/org/kran365/70687106645/">'
        'карточке компании на Яндекс Картах</a>.</p>'
    )
    o_faqs = [
        ("Кто автор статей на КРАН365?",
         "Статьи и карточки техники готовит Редакция КРАН365. Это коллективный автор материалов, который отвечает за сверку источников и обновления."),
        ("Как узнать действующую цену аренды?",
         "Цены в каталоге — стартовые ориентиры. Действующую ставку, подачу и доплаты подтверждаем по адресу объекта и дате работ."),
        ("Откуда берутся цифры и нормы в статьях?",
         "Редакция КРАН365 сверяет характеристики с документацией производителей, нормы — с текстами нормативных актов. "
         "Ссылки на документы ищите в тексте или в разделе источников."),
        ("Где почитать отзывы о КРАН365?",
         "В карточке «Кран365» на Яндекс Картах по адресу Москва, проспект Андропова, 10."),
    ]
    o_prose += "<h2>Частые вопросы</h2>" + faq_html(o_faqs)
    o_related = related_types() + related_tasks() + related_cats(limit=8)
    o_ld = [
        breadcrumb_ld(o_crumbs),
        {"@context": "https://schema.org", "@type": "ProfilePage",
         "name": "О редакции КРАН365", "url": SITE + "/o-redakcii/", "inLanguage": "ru-RU",
         "publisher": {"@id": fix_schema.ORG_ID},
         "mainEntity": editorial_organization_ld()},
        faq_ld(o_faqs), local_business_ld(),
    ]
    page("o-redakcii/index.html",
         seo_title("О редакции КРАН365", None, "методология и проверка фактов"),
         seo_desc("Кто ведёт КРАН365 и как мы проверяем факты: источники цен, "
                  "проверка норм по первоисточникам, даты публикаций и ссылка на отзывы."),
         o_crumbs, hero("О проекте", o_h1,
                        "Редакция КРАН365, откуда берутся цены и как мы проверяем факты в статьях.", None),
         body(o_prose, o_related) + TRUST, o_ld)
    pages += 1

    # --- sitemap.xml
    urls = ["/", "/o-redakcii/"]
    for t in TYPES:
        urls.append("/%s/" % t["slug"])
    for tn,_ in AVTOKRAN:
        urls.append("/avtokrany/%d-tonn/" % tn)
    urls.extend((crane_35.URL, crane_80.URL, crane_120.URL, crane_160.URL, crane_offroad.URL))
    for m_,_,_ in STRELA:
        urls.append("/avtokrany/strela-%d-metrov/" % m_)
    for h,_ in VYSHKI:
        urls.append("/avtovyshki/%d-metrov/" % h)
    urls.extend((lift_hour.URL, mo_lift_delivery.URL, lift_basket.URL, lift_telescope.URL, lift_16.URL, lift_20.URL, lift_22.URL, lift_24.URL, lift_25.URL, lift_30.URL, lift_35.URL, lift_high.URL, lift_offroad.URL))
    for s,_,_,_ in EKSK:
        urls.append("/ekskavatory/%s/" % s)
    for s,_,_,_ in SAMOSVAL:
        urls.append("/samosvaly/%s/" % s)
    urls.append("/blog/")
    for s,_,_,_ in BLOG:
        urls.append("/blog/%s/" % s)
    for t,_ in MANIP:
        urls.append("/manipulyatory/%d-tonn/" % t)
    for s,_,_ in MARKI:
        urls.append("/avtokrany/marki/%s/" % s)
    urls.append("/uslugi/")
    for s,_,_,_,_,_,_ in TASKS:
        urls.append("/uslugi/%s/" % s)
    urls.append(f"/uslugi/{sign_platform.SLUG}/")
    urls.append(f"/uslugi/{lighting.SLUG}/")
    urls.append("/uslugi/razgruzka-konteynerov/")
    urls.append(road_slabs.URL)
    urls.append(hire_request.URL)
    urls.append(brand_quotes.URL)
    urls.append(two_machines.URL)
    urls.append(facade_ac.URL)
    urls.append(winter_platform.URL)
    urls.append(MO_DELIVERY_PATH)
    urls.append(ruza.URL)
    urls.extend((dolgoprudny.URL, dolgoprudny_lifts.URL))
    urls.append(lobnya.URL)
    urls.append(voskresensk.URL)
    urls.append(naro.URL)
    urls.extend((bronnitsy.URL, taldom.URL, egoryevsk.URL, podolsk_lifts.URL, reutov_cranes.URL))
    urls.append(troitsk.URL)
    urls.append(zelenograd.URL)
    urls.append(klin.URL)
    urls.append(company_hire.URL)
    urls.append(order_blanks.URL)
    for g in GEO:
        urls.append("/geo/%s/" % g[0])
    for g in GEO_RF:
        urls.append("/geo/%s/" % g[0])
    for c in CATS:
        urls.append("/%s/" % c["slug"])
    # Страницы, которые этот генератор не собирает, но которые обязаны быть
    # в карте сайта: контакты и правовые документы (см. tools/make_legal_pages.py).
    urls += [CONTACTS_URL, POLICY_URL, CONSENT_URL]
    urls.extend("/" + p.parent.relative_to(ROOT).as_posix() + "/"
                for p in sorted((Path(ROOT) / "video").glob("*/index.html")))
    # lastmod здесь не проставляется: дата сборки — не дата изменения страницы.
    # Её подставляет fix_sitemap_lastmod по git-истории, отдельно для каждого
    # адреса. Страница, которой в истории ещё нет, останется без lastmod —
    # это честнее, чем поставить ей сегодняшнее число.
    priorities = {"/geo/%s/" % city[0]: "0.8" for city in GEO}
    priorities.update({
        "/": "1.0",
        "/avtokrany/": "1.0",
        "/geo/moskva/": "0.9",
        MO_DELIVERY_PATH: "0.9",
        ruza.URL: "0.8",
        dolgoprudny.URL: "0.8",
        dolgoprudny_lifts.URL: "0.8",
        company_hire.URL: "0.8",
        lobnya.URL: "0.8",
        voskresensk.URL: "0.8",
        naro.URL: "0.8",
        bronnitsy.URL: "0.8",
        taldom.URL: "0.8",
        egoryevsk.URL: "0.8",
        podolsk_lifts.URL: "0.8",
        reutov_cranes.URL: "0.8",
        troitsk.URL: "0.8",
        zelenograd.URL: "0.8",
        klin.URL: "0.8",
        "/avtokrany/25-tonn/": "0.8",
        "/avtokrany/32-tonn/": "0.8",
        "/avtokrany/50-tonn/": "0.8",
    })
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for url in urls:
        priority = priorities.get(url)
        priority_tag = "<priority>%s</priority>" % priority if priority else ""
        sm += "<url><loc>%s%s</loc>%s</url>\n" % (SITE, url, priority_tag)
    sm += "</urlset>\n"
    sitemap_path = Path(ROOT) / "sitemap.xml"
    sitemap_path.write_text(sm, encoding="utf-8")
    if (Path(ROOT) / "video").is_dir():
        (Path(ROOT) / video_sitemap.FILE).write_bytes(video_sitemap.build_video_sitemap(Path(ROOT)))
    fix_sitemap_lastmod.apply(quiet=True, sitemap_path=sitemap_path)
    with open(os.path.join(ROOT,"robots.txt"),"w",encoding="utf-8") as f:
        f.write(robots_txt())
    with open(os.path.join(ROOT,"pricing.md"),"w",encoding="utf-8") as f:
        f.write(pricing_md())
    groups = fleet_estimate.price_groups(AVTOKRAN, VYSHKI, MANIP, EKSK, SAMOSVAL, TASKS, TYPE_BY_SLUG["traly"]["price"])
    by_name = dict(groups)
    for name, rows in (("kran365-prices.csv", groups),
                       ("kran365-avtokrany.csv", [("Автокраны", by_name["Автокраны"])]),
                       ("kran365-avtovyshki.csv", [("Автовышки", by_name["Автовышки"])])):
        with open(os.path.join(ROOT, name), "wb") as csv_file:
            csv_file.write(fleet_estimate.price_csv(rows, PRICE_UPDATED, SITE, PHONE_DISP))

    print("OK: %d страниц + sitemap.xml (%d URL) + robots.txt + pricing.md" % (pages, len(urls)))

if __name__ == "__main__":
    build()
