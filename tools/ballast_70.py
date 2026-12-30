"""Сопоставление дорожных комплектаций Liebherr LTM 1070-4.2 с полным противовесом."""

FILE = "avtokrany/70-tonn/index.html"
PDF = "https://assets-cdn.liebherr.com/versions/01a216c0-87fd-7bec-bf10-6a29216cae3a/original/"


def apply(rel_path, doc):
    if rel_path != FILE or 'id="ballast-70"' in doc:
        return doc
    heading = '<h2 id="chto-nuzhno-na-ploschadke">'
    contents = '<li><a href="#chto-nuzhno-na-ploschadke">'
    for marker in (heading, contents, 'id="f-ballast-delivery"', 'id="f-unloading"'):
        if doc.count(marker) != 1:
            raise ValueError(f"Автокран 70 т. Проверьте разметку {marker}")
    link = '<li><a href="#ballast-70">Доставка противовеса Liebherr</a></li>'
    section = f"""<h2 id="ballast-70" style="scroll-margin-top:100px">Сколько противовеса нужно довезти для Liebherr LTM 1070-4.2</h2>
<p>Если для подъёма нужен полный комплект 14,5 т, вычтите из него массу балласта, которую кран привезёт на себе. В одной дорожной комплектации Liebherr отдельно нужно доставить 10,7 т, в другой — 3,8 т.</p>
<div class="ptable-wrap"><table class="ptable" aria-labelledby="ballast-70">
<thead><tr><th scope="col">Нагрузка на ось по схеме</th><th scope="col">Балласт на кране</th><th scope="col">Довезти до 14,5 т</th></tr></thead>
<tbody>
<tr><th scope="row">До 10 т</th><td>3,8 т</td><td>14,5 − 3,8 = <strong>10,7 т</strong></td></tr>
<tr><th scope="row">До 12 т</th><td>10,7 т</td><td>14,5 − 10,7 = <strong>3,8 т</strong></td></tr>
</tbody></table></div>
<p>У Liebherr показаны <a href="{PDF}#page=8">состав противовеса на стр. 8</a> и <a href="{PDF}#page=10">дорожные комплектации на стр. 10</a>. Нужный комплект сверяют по грузовой таблице для конкретного подъёма. Допустимость проезда по маршруту и число рейсов для доставки проверяют отдельно.</p>
<p>В заявке в поле <a href="#f-ballast-delivery">«Доставка противовеса»</a> выберите «Выделить доставку и вывоз в смете». В <a href="#f-unloading">условиях разгрузки</a> укажите, где и когда примут машину с балластом и можно ли ей заехать одновременно с краном.</p>
"""
    return doc.replace(contents, link + contents).replace(heading, section + heading)
