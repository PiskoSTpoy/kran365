"""План работы автовышки с двух сторон одного дома в Лобне."""


def section(rate):
    def field(key, label):
        return f"""<div class="field" style="min-width:0">
<label for="lf-{key}">{label}, мин</label>
<input id="lf-{key}" type="text" inputmode="numeric" autocomplete="off"
 class="input ym-disable-keys" aria-describedby="lf-help" style="min-width:0"></div>"""

    return f"""<h2 id="dva-fasada">Хватит ли одной смены автовышки для двух фасадов в Лобне?</h2>
<p>Для ремонта межпанельных швов отметьте на фото участки со двора и с улицы.
Укажите для каждой стороны высоту верхнего шва, расстояние от стоянки до стены и выступ козырька.
Уточните, когда освободят оба места для машины.</p>
<p>Если для обеих сторон подходит <a href="/avtovyshki/28-metrov/">автовышка 28 м</a>,
сравните одну смену с перестановкой и два выезда по полной смене. В каждой смене 8 часов
(480 минут). Оператор и топливо включены. Подачу на каждый выезд и возможные доплаты
нужно согласовать отдельно.</p>
<div id="lobnya-facade" class="price-terms ym-hide-content" data-rate="{rate}" hidden>
<p id="lf-help">Укажите целые минуты работы на каждом фасаде. В третье поле внесите
только дополнительное время на объекте за оба фасада вместе. Если его нет, укажите 0.</p>
<div class="price-terms__cols">
{field("yard", "Работа со двора")}
{field("street", "Работа с улицы")}
{field("extra", "Установка, перестановка, ожидание и сборка")}
</div>
<p id="lf-result" aria-live="polite" aria-atomic="true"></p>
<div style="display:flex;gap:8px;flex-wrap:wrap">
<button type="button" class="btn btn--primary" id="lf-apply" disabled>Внести план в заявку</button>
<button type="button" class="btn btn--ghost" id="lf-clear">Очистить план</button>
</div>
<p id="lf-status" role="status"></p>
<a href="#order">Перейти к заявке</a>
</div>"""
