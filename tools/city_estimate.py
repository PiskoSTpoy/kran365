"""Расчёт смен для городов области. Данные о ставках берём из общего каталога."""
from html import escape
import re

ENTRIES = {
    "himki": ("ворот склада или КПП", "Окно разгрузки и график фур", "Две фуры, с 10 до 12 и с 15 до 16"),
    "mytishchi": ("сервисного въезда", "Время доступа и место для крана", "До открытия ТЦ, у служебного входа"),
    "pushkino": ("ворот склада или участка", "Условия подъезда", "Последние 200 м по грунту"),
}


def lead(slug, prep, rate):
    return (f"Автокран 25 т в {prep} — {rate} за смену с крановщиком и топливом. "
            f"Подачу до {ENTRIES[slug][0]} рассчитываем отдельно.")


def add_controls(doc, slug, prep, rate):
    intro = escape(lead(slug, prep, rate)).replace(escape(rate), f"<strong>{escape(rate)}</strong>", 1)
    jump = '<p class="small"><a href="#tehnika-i-tseny" data-shift-link>Стоимость смены и подача</a></p>'
    doc, count = re.subn(r'<p class="lead">.*?</p>', f'<p class="lead">{intro}</p>' + jump, doc)
    if count != 1:
        raise ValueError(f"Проверьте заголовок для {slug}")
    label, example = ENTRIES[slug][1:]
    marker = '<label for="f-rental-plan">'
    if doc.count(marker) != 1:
        raise ValueError(f"Не найдено поле смен в {slug}")
    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/city-estimate.css?v=1">\n'
                      '<link rel="stylesheet" href="/assets/shift-sheet.css?v=1">\n</head>')
    doc = doc.replace('</body>', '<script src="/assets/shift-sheet.js?v=1"></script>\n</body>')
    pos = doc.index('</div></div>', doc.index(marker)) + len('</div></div>')
    field = (f'\n    <div class="field" style="margin-top:12px"><label for="f-lift-window">{escape(label)}</label>'
             f'<input class="input" id="f-lift-window" type="text" maxlength="140" placeholder="{escape(example)}" '
             f'data-lift-detail="{escape(label)}"></div>')
    return doc[:pos] + field + doc[pos:]


def calculator(rates):
    options = ''.join(
        f'<option{" selected" if t == 25 else ""} value="/avtokrany/{t}-tonn/" data-rate="{price or ""}">Автокран {t} т</option>'
        for t, price in rates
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
  <p role="status" aria-atomic="true">Ориентир за смены: <strong id="kk-price">—</strong>. <span id="kk-note">Выберите технику</span></p>
  <p class="small">Подачу, возврат и ожидание согласуем отдельно.</p>
  <p class="city-links"><a href="#order" id="kk-request">Перенести в заявку</a><a id="kk-details" href="/avtokrany/">Условия аренды</a></p>
  <div><button type="button" id="kk-print" class="btn btn--ghost" hidden>Распечатать расчёт или сохранить в PDF</button></div>
</div>"""
