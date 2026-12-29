"""Расчёт смен для городов области. Данные о ставках берём из общего каталога."""
from html import escape
import re

ENTRIES = {
    "podolsk": ("КПП предприятия", "График приёмки фур", "Первая фура в 9:00, вторая после 14:00"),
    "shchelkovo": ("рабочих ворот", "Пропуск и окно въезда", "КПП со стороны Хотовского проезда, до 11:00"),
    "balashiha": ("въезда на объект", "Корпус или номер участка", "Дятловка, корпус и номер КПП"),
    "himki": ("ворот склада или КПП", "Окно разгрузки и график фур", "Две фуры, с 10 до 12 и с 15 до 16"),
    "mytishchi": ("сервисного въезда", "Время доступа и место для крана", "До открытия ТЦ, у служебного входа"),
    "pushkino": ("ворот склада или участка", "Условия подъезда", "Последние 200 м по грунту"),
}


def lead(slug, prep, rate):
    return (f"Дорожный автокран 25 т в {prep} — {rate} за 8 часов с крановщиком и топливом. "
            f"Подачу до {ENTRIES[slug][0]} рассчитываем отдельно.")


def add_controls(doc, slug, prep, rate, *, keep_lead=False):
    intro = escape(lead(slug, prep, rate)).replace(escape(rate), f"<strong>{escape(rate)}</strong>", 1)
    jump = '<p class="small"><a href="#tehnika-i-tseny" data-shift-link>Стоимость смены и подача</a></p>'
    lead_html = r'\g<0>' if keep_lead else f'<p class="lead">{intro}</p>'
    doc, count = re.subn(r'<p class="lead">.*?</p>', lead_html + jump, doc)
    if count != 1:
        raise ValueError(f"Проверьте заголовок для {slug}")
    label, example = ENTRIES[slug][1:]
    marker = '<label for="f-rental-plan">'
    if doc.count(marker) != 1:
        raise ValueError(f"Не найдено поле смен в {slug}")
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/city-estimate.css?v=1">\n'
                      '<link rel="stylesheet" href="/assets/shift-sheet.css?v=1">\n</head>')
    doc = doc.replace('</body>', '<script src="/assets/shift-sheet.js?v=4"></script>\n</body>')
    pos = doc.index('</div></div>', doc.index(marker)) + len('</div></div>')
    field = (f'\n    <div class="field" style="margin-top:12px"><label for="f-lift-window">{escape(label)}</label>'
             f'<input class="input" id="f-lift-window" type="text" maxlength="140" placeholder="{escape(example)}" '
             f'data-lift-detail="{escape(label)}"></div>')
    if slug in ("balashiha", "pushkino"):
        field += """
    <div class="field" style="margin-top:12px" hidden>
      <label for="f-drive">Шасси для автокрана 25 т</label>
      <select class="input" id="f-drive" data-lift-detail="Требования к крану">
        <option value="">По условиям</option>
        <option value="Автокран 25 т, шасси 6×6 — уточнить наличие и ставку">6×6 по запросу</option>
      </select>
    </div>"""
    return doc[:pos] + field + doc[pos:]


def cost_example(slug, rates):
    def rub(n):
        return f"{n:,} ₽".replace(",", " ")

    if slug == "podolsk":
        return ("<h3>Разгрузка двух фур в Подольске</h3><p>Если обе фуры разгружают за 8 часов, "
                f"смена дорожного автокрана 25 т стоит {rub(rates[25])} с машинистом и топливом. "
                f"Если склад принимает грузы в разные дни, две такие смены стоят {rub(rates[25] * 2)}. "
                "До заказа уточните интервалы приёмки, оплату ожидания и возможность оставить кран на территории. "
                "Подача и возврат в эти суммы не входят.</p>")
    if slug == "shchelkovo":
        return ("<h3>Сколько стоит смена крана 25 и 32 т в Щёлково</h3><p>"
                f'Дорожный <a href="/avtokrany/25-tonn/">автокран 25 т</a> стоит {rub(rates[25])} за 8 часов, '
                f'смена <a href="/avtokrany/32-tonn/">крана 32 т</a> — от {rub(rates[32])}. '
                f"Разница до подачи — от {rub(rates[32] - rates[25])}. Длительность смены для 32 т уточните при заказе. "
                "Если подходят обе машины, сравните полную смету до одного и того же КПП. "
                "Уточните, пройдёт ли выбранная модель в рабочие ворота и где она сможет развернуться.</p>")
    if slug == "pushkino":
        return ('<h3>Автокран 25 т с полным приводом для установки бытовки в Пушкино</h3>'
                '<p>Если до участка в Мамонтовке последние 200 м идут по грунту, опишите покрытие и ширину поворота '
                'у ворот. Отдельно отметьте, где остановится машина с бытовкой и где можно поставить кран. '
                'Для шасси 6×6 наличие, ставку и подачу уточним по адресу. '
                f'Ставка {rub(rates[25])} за 8 часов дорожного крана 25 т к этому выезду не применяется.</p>'
                '<p><a href="#order" data-local-offroad>Запросить в Пушкино автокран 25 т на шасси 6×6</a></p>')
    if slug == "balashiha":
        return ("<p>Для выезда в Дятловку на полноприводном шасси запросите отдельную ставку. "
                f"Ставка дорожного крана 25 т за 8 часов — {rub(rates[25])}. В заявке укажите, нужна ли машина 6×6, "
                "и уточните, до какого КПП считать подачу.</p>")
    return ""


def calculator(rates, *, fixed=False):
    options = ''.join(
        f'<option{" selected" if t == 25 else ""} value="/avtokrany/{t}-tonn/" data-rate="{price or ""}"{marker}>Автокран {t} т</option>'
        for t, price in rates for marker in [' data-shift-hours="8"' if fixed and t == 25 else ""]
    )
    return f"""<div class="price-terms" id="autocrane-estimate" hidden>
  <div class="price-terms__cols">
    <div class="field"><label for="kk-type">Грузоподъёмность</label>
      <select class="input" id="kk-type"><option value="">Выберите автокран</option>{options}</select>
    </div>
    <div class="field"><label for="kk-shifts">Количество смен</label>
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
  <p role="status" aria-atomic="true">{"Стоимость смен" if fixed else "Ориентир за смены"}: <strong id="kk-price">—</strong>. <span id="kk-note">Выберите технику</span></p>
  <p class="small">Подачу, возврат и ожидание согласуем отдельно.</p>
  <p class="city-links"><a href="#order" id="kk-request">Перенести в заявку</a><a id="kk-details" href="/avtokrany/">Условия аренды</a></p>
  <div><button type="button" id="kk-print" class="btn btn--ghost" hidden>Распечатать расчёт или сохранить в PDF</button></div>
</div>"""
