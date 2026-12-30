"""Сравнение двух вариантов подачи техники на одну площадку."""


def planner():
    fields = "".join(
        f'<div class="field"><label for="nf-{key}">{label}, мин</label>'
        f'<input class="input ym-disable-keys" id="nf-{key}" type="number" '
        f'inputmode="numeric" min="{low}" max="1440" step="1" placeholder="{example}"></div>'
        for key, label, low, example in (
            ("crane", "Разгрузка автокраном", 1, 150),
            ("gap", "Пауза до допуска к фасаду", 0, 30),
            ("lift", "Работа автовышки", 1, 330),
        )
    )
    return f"""
<section aria-labelledby="grafik">
<h2 id="grafik">Когда подать автовышку после разгрузки автокраном?</h2>
<p>Например, кран начинает в 09:00 и освобождает площадку через 150 минут, в 11:30. Ещё 30 минут нужно, чтобы открыть проезд к фасаду. Если вышка приедет вместе с краном, то за 180 минут ожидания и 330 минут работы на объекте пройдёт 510 минут. Это на полчаса больше восьмичасовой смены. При подаче к 12:00 вышка закончит в те же 17:30, с запасом 150 минут.</p>
<div id="nf-calc" class="ym-hide-content" hidden>
<p>Включите в работу каждой машины установку и сворачивание опор. Укажите целые минуты до 1 440 в каждом поле. Если после отъезда крана можно сразу начать монтаж, укажите паузу 0.</p>
<div class="field"><label for="nf-start">Начало работы крана (МСК)</label>
<input class="input ym-disable-keys" id="nf-start" type="time" step="60"></div>
{fields}
<p><output id="nf-result" for="nf-start nf-crane nf-gap nf-lift" style="white-space:pre-line" aria-live="polite"></output></p>
<button type="button" id="nf-apply" class="btn btn--primary" style="white-space:normal;max-width:100%" disabled>Добавить график в заявку</button>
<p id="nf-status" role="status"></p>
</div>
<p>Сравниваем время на площадке с 8 часами для каждой машины. Дорога до объекта в расчёт не входит. Уточните у диспетчера, как учитывают подачу, ожидание и дополнительные часы, и согласуйте время въезда второй машины.</p>
</section>"""
