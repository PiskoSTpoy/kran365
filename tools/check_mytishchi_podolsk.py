"""Сравнение подачи в Мытищах и график въезда в Подольске на локальной сборке."""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

import check_catalog_order as catalog
from check_taldom_bronnitsy import ADDRESS, COMMENT, check, clean


def check_removed(q, saved, draft, previous):
    expect(saved).to_have_value('')
    expect(q('#order-copy-text')).to_have_value('')
    text = draft()
    assert previous not in text, text
    return text


def mytishchi(q, draft, verify):
    expect(q('#f-order-area')).to_have_value('Мытищи')
    expect(q('#podacha-mytishchi')).to_be_visible()
    q('#f-order-address').fill(ADDRESS)
    q('#f-comment').fill(COMMENT)
    kind, saved = q('#my-kind'), q('#f-my-plan')
    result, mode = q('#my-result'), q('#local-mode')
    stay, repeat = q('#my-stay'), q('#my-return')
    overnight = q('#local-overnight')
    expenses = {'single': '4000', 'parking': '1500', 'toll-one': '500', 'double': '8000', 'toll-two': '1000'}
    expect(kind).to_have_value('crane')
    assert saved.evaluate('field => field.readOnly')

    def fill():
        for name, value in expenses.items():
            q('#my-' + name).fill(value)

    def amounts(first, second):
        text = clean(result.inner_text())
        assert 'Со стоянкой — ' + first + ' ₽' in text, text
        assert 'С повторным выездом — ' + second + ' ₽' in text, text
        verify()

    def transfer(button):
        crane = kind.input_value() == 'crane'
        button.click()
        equipment = 'crane' if crane else 'lift'
        expect(mode).to_have_value(equipment)
        expect(q(f'#local-{equipment}-class')).to_have_value('25' if crane else '28')
        expect(q(f'#local-{equipment}-shifts')).to_have_value('2')
        if crane:
            expect(overnight).to_have_value('Остаётся на объекте' if button is stay else
                                            'Уезжает после смены и возвращается')
        expect(saved).to_be_visible()
        note = saved.input_value()
        assert ('Со стоянкой' if button is stay else 'С повторным выездом') in note, note
        assert 'два дня' in note and 'проезд по хорде' in note and '₽' not in note, note
        message = draft()
        assert message.count(note) == 1 and 'Мытищи' in message, message
        assert ('47 760 ₽' if crane else '42 600 ₽') in clean(message), message
        digits = ''.join(message.split())
        assert all(v not in digits for v in ('53760', '56760', '48600', '51600', '45793', '98053')), message
        return note

    fill()
    for key, value in expenses.items():
        field = q('#my-' + key)
        for invalid in ('', '-1', '1.5', '10000000'):
            field.fill(invalid)
            expect(stay).to_be_disabled()
            expect(repeat).to_be_disabled()
        field.fill('0')
        expect(stay).to_be_enabled()
        field.fill(value)
    q('#my-parking').fill('4 500')
    amounts('56 760', '56 760')
    assert 'Итоги равны' in clean(result.inner_text())
    q('#my-parking').fill(expenses['parking'])
    amounts('53 760', '56 760')
    assert 'Со стоянкой дешевле на 3 000 ₽' in clean(result.inner_text())
    note = transfer(stay)
    q('#my-parking').fill('45793')
    check_removed(q, saved, draft, note)
    amounts('98 053', '56 760')
    assert 'С повторным выездом дешевле на 41 293 ₽' in clean(result.inner_text())
    note = transfer(repeat)
    overnight.select_option(index=1)
    check_removed(q, saved, draft, note)
    fill()
    note = transfer(stay)
    q('#local-crane-class').select_option('32')
    check_removed(q, saved, draft, note)
    note = transfer(repeat)
    q('#local-crane details:has(#f-lift-mass) > summary').click()
    q('#f-lift-mass').fill('26')
    text = check_removed(q, saved, draft, note)
    assert '47 760 ₽' not in clean(text), text
    repeat.click()
    expect(saved).to_have_value('')
    expect(overnight).to_have_value('')
    q('#f-lift-mass').fill('')
    note = transfer(stay)
    kind.select_option('lift')
    check_removed(q, saved, draft, note)
    assert all(not q('#my-' + k).input_value() for k in expenses)
    expect(stay).to_be_disabled()
    fill()
    amounts('48 600', '51 600')
    note = transfer(stay)
    q('#local-lift-shifts').select_option('1')
    check_removed(q, saved, draft, note)
    note = transfer(repeat)
    q('#local-lift details:has(#f-local-height) > summary').click()
    q('#f-local-height').fill('35')
    text = check_removed(q, saved, draft, note)
    assert '42 600 ₽' not in clean(text), text
    repeat.click()
    expect(saved).to_have_value('')
    q('#f-local-height').fill('')
    note = transfer(stay)
    mode.select_option('crane')
    check_removed(q, saved, draft, note)
    note = transfer(repeat)
    q('#my-remove').click()
    check_removed(q, saved, draft, note)
    q('#my-reset').click()
    assert all(not q('#my-' + k).input_value() for k in expenses)
    expect(repeat).to_be_disabled()


def podolsk(q, draft, verify):
    town, place = q('#pg-town'), q('#f-platform-place')
    result, apply = q('#pg-result'), q('#pg-apply')
    saved = q('#f-podolsk-gates')
    height, shifts = q('#f-platform-class'), q('#f-platform-shifts')
    expect(q('#okna-ramp')).to_be_visible()
    expect(town).to_have_value('Подольск')
    expect(place).to_have_value('Подольск')
    assert saved.evaluate('field => field.readOnly')
    q('#f-platform-address').fill(ADDRESS)
    q('#f-comment').fill(COMMENT)
    height.select_option('28 м')
    shifts.fill('2')
    values = {'start-a': '08:00', 'work-a': '120', 'start-b': '14:00', 'work-b': '90', 'move': '30'}

    def transfer(*expected):
        text = clean(result.inner_text())
        assert '₽' not in text and all(token in text for token in expected), text
        apply.click()
        expect(saved).to_be_visible()
        expect(height).to_have_value('28 м')
        expect(shifts).to_have_value('2')
        value = saved.input_value()
        assert town.input_value() in value and 'две отдельные подачи' in value, value
        assert all(token in clean(value) for token in expected), value
        message = draft()
        assert message.count(value) == 1 and '42 600 ₽' in clean(message), message
        return value

    for key, value in values.items():
        q('#pg-' + key).fill(value)
    for key, value in values.items():
        field = q('#pg-' + key)
        field.fill('')
        expect(apply).to_be_disabled()
        if not key.startswith('start'):
            for bad in ('-1', '1.5', '1441'):
                field.fill(bad)
                expect(apply).to_be_disabled()
            field.fill('0')
            assert apply.is_enabled() == (key == 'move'), key
        field.fill(value)
    note = transfer('Ожидание 210 мин', 'Всего 450 мин', 'Запас 30 мин', '15:30')
    q('#pg-start-b').fill('09:00')
    check_removed(q, saved, draft, note)
    note = transfer('Ожидание 0 мин', 'Всего 240 мин', '10:30', '12:00')
    q('#pg-remove').click()
    check_removed(q, saved, draft, note)
    for invalid in ('07:59', '23:59'):
        q('#pg-start-b').fill(invalid)
        expect(apply).to_be_disabled()
    q('#pg-start-b').fill('14:30')
    transfer('Ровно 8 часов', 'Всего 480 мин', '16:00')
    q('#pg-start-b').fill('15:00')
    transfer('Ожидание 270 мин', 'Всего 510 мин', '16:30', 'Сверх 8 часов — 30 мин')
    town.select_option('Сынково')
    expect(place).to_have_value('Сынково')
    expect(saved).to_have_value('')
    expect(q('#order-copy-text')).to_have_value('')
    q('#f-platform-address').fill(ADDRESS)
    note = transfer('Всего 510 мин')
    q('#pg-clear').click()
    check_removed(q, saved, draft, note)
    expect(town).to_have_value('Сынково')
    expect(apply).to_be_disabled()
    place.fill('Климовск')
    place.press('Tab')
    expect(town).to_have_value('Климовск')
    verify()


def run(root):
    catalog.ROOT = root.resolve()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (320, 390, 1280):
            check(browser, width, 'mytishchi', mytishchi)
            check(browser, width, 'podolsk/avtovyshki', podolsk)
        browser.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=catalog.ROOT)
    run(parser.parse_args().root)
