"""Сравнение короткого выезда и двух смен при погрузке контейнеров."""


def enhance(doc, rate):
    heading = '<h2 id="massa-konteynera">'
    marker = '<div class="field" style="margin-top:12px"><label for="f-comment">'
    if any(doc.count(key) != 1 for key in (heading, marker, 'id="f-lift-window"', '</body>')):
        raise ValueError("Проверьте раздел о массе контейнера и форму заказа")
    fields = "".join(
        f'<div class="field" style="margin:8px 0"><label for="cd-{key}">{label}, ₽</label>'
        f'<input class="input ym-disable-keys" id="cd-{key}" inputmode="numeric" autocomplete="off" '
        f'placeholder="Уточнить" maxlength="14"></div>'
        for key, label in (
            ("short", "Короткий выезд в первый день без подачи"),
            ("delivery", "Подача за оба дня"),
            ("crew", "Стропальщики и оснастка за оба дня"),
            ("other", "Ожидание и прочие доплаты за оба дня"),
        )
    )
    one = f"{rate:,}".replace(",", " ")
    two = f"{2 * rate:,}".replace(",", " ")
    section = f"""<h2 id="pogruzka-na-dva-dnya">Погрузка морских контейнеров автокраном на два дня</h2>
<p>Например, на складе в Раменском в первый день нужно погрузить один контейнер, а на следующий кран нужен на всю смену.
Для каждого дня сообщите время въезда, число контейнеров и массу самого тяжёлого с содержимым.
Если нужны стропальщики и траверса, уточните, кто их предоставляет и входит ли доставка оснастки в смету.</p>
<p>Если для обоих дней подходит <a href="/avtokrany/25-tonn/">дорожный автокран 25 т</a>,
две смены по 8 часов с машинистом и топливом стоят <strong>{two} ₽</strong>
без подачи и дополнительных работ. Короткий выезд в первый день возможен по согласованию.
К согласованной сумме за первый день прибавьте {one} ₽ за смену во второй день. Минимальный заказ и оплату ожидания уточните до выезда.</p>
<div id="cd-calculator" hidden data-rate="{rate}" style="max-width:32rem">
<h3>Сравните два графика по своей смете</h3>
<p>Введите суммы в целых рублях. Сравнение предполагает одинаковые доплаты для обоих графиков.
Пустую строку оставим на уточнение. Введите 0, если доплата точно не нужна.</p>
{fields}
<div id="cd-result" role="status" class="ym-hide-content"></div>
<p><a href="#order" id="cd-attach">Перенести сравнение в заявку и заменить срок на два дня</a></p>
</div>
"""
    attached = """<div id="cd-attached" class="ym-hide-content" hidden>
      <input type="hidden" id="cd-quote" autocomplete="off" data-lift-detail="Погрузка морских контейнеров">
      <p id="cd-preview"></p>
      <a href="#pogruzka-na-dva-dnya">Изменить расчёт</a>
      <small>При изменении или удалении расчёта вернётся прежний срок.</small>
      <button type="button" id="cd-remove" class="btn btn--ghost">Убрать расчёт</button>
    </div>
    """
    return (doc.replace(heading, section + heading)
            .replace(marker, attached + marker)
            .replace("</body>", '<script src="/assets/container-days.js?v=1"></script>\n</body>'))
