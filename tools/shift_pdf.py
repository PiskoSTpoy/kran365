"""Rebuild the public one-page rate sheet with python tools/shift_pdf.py.

Requires ReportLab, qrcode and Arial (set KRAN365_FONT_DIR if needed).
The only rates shown are the two approved eight-hour shifts.
"""
import os
from pathlib import Path

import qrcode
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor

import confirmed_shifts as rates

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://kran365.ru'
INK, SUB, GOLD, LINK = '#142538', '#405369', '#FFB932', '#12558A'


def render(dest):
    fonts = Path(os.getenv('KRAN365_FONT_DIR', 'C:/Windows/Fonts'))
    for name, fname in [('Body', 'arial.ttf'), ('Bold', 'arialbd.ttf')]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / fname)))
        assert 0x20bd in pdfmetrics.getFont(name).face.charWidths
    c = Canvas(str(dest), pagesize=A4, invariant=True)
    w, h = A4
    c.setTitle('Аренда автокрана 25 т и автовышки 28 м в Москве и области — прайс КРАН365')
    c.setAuthor('КРАН365')
    c.setSubject('Цены за смену 8 часов с оператором и топливом. Подача отдельно.')

    def box(x, y, width, height, color):
        c.setFillColor(HexColor(color))
        c.rect(x, h-y-height, width, height, fill=1, stroke=0)

    def label(x, y, value, size=12, bold=False, color=INK, right=False, url=None):
        font = 'Bold' if bold else 'Body'
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        length = c.stringWidth(value, font, size)
        start = x - length if right else x
        assert start >= 0 and start + length <= w - 24, (value, start + length)
        c.drawString(start, h-y, value)
        if url:
            c.linkURL(url, (start, h-y-4, start+length, h-y+size), relative=0)
            box(start, y+2, length, .55, color)

    def cash(value):
        return f'{value:,}'.replace(',', ' ') + ' ₽'

    def row(y, name, path):
        label(40, y, name, 14, True, LINK, url=HOST+path)
        for count, x in [(1, 342), (2, 447), (3, 552)]:
            label(x, y, cash(count * rates.PRICES[path]), 14, True, right=True)
        box(40, y+17, 512, .65, '#BFCBD4')

    box(0, 0, w, 61, INK)
    box(0, 0, 11, 61, GOLD)
    label(40, 39, 'КРАН365', 23, True, GOLD)
    label(552, 36, 'Москва и Московская область', 13, True, '#FFFFFF', right=True)
    label(40, 108, 'Аренда автокрана и автовышки', 30, True)
    label(40, 134, f'Прайс на {rates.DATE_RU} года', 12, False, SUB)
    label(40, 181, 'Смена 8 часов с оператором и топливом', 19, True)
    label(40, 204, 'Подачу рассчитываем отдельно по адресу объекта.', 13)
    box(40, 225, 512, 32, '#EAF0F4')
    label(49, 246, 'Техника', 11, True, SUB)
    for x, title in [(342, '1 смена'), (447, '2 смены'), (552, '3 смены')]:
        label(x-3, 246, title, 11, True, SUB, right=True)
    row(286, 'Дорожный автокран 25 т', rates.CRANE)
    row(333, 'Автовышка 28 м', rates.LIFT)
    label(40, 378, 'Пример для одной площадки', 16, True)
    cr, lift = rates.PRICES[rates.CRANE], rates.PRICES[rates.LIFT]
    label(40, 403, f'Кран на одну смену и вышка на две обойдутся в {cash(cr+2*lift)} без подачи и доплат.')
    label(40, 423, f'В расчёте {cash(cr)} за кран и {cash(2*lift)} за вышку. Уточните число выездов каждой машины.')
    label(40, 471, 'Что прислать для расчёта с подачей', 18, True)
    for y, title, detail in [
        (498, 'Для обеих машин', 'Адрес въезда, дату, часы работы, фото площадки и условия пропуска.'),
        (545, 'Для автокрана', 'Массу груза с оснасткой, высоту подъёма и вылет при заборе и установке.'),
        (592, 'Для автовышки', 'Высоту работы, расстояние до фасада и вес людей с инструментом.')]:
        label(40, y, title, 12, True)
        label(40, y+17, detail)
    box(40, 634, 512, 56, '#FFF3D5')
    label(52, 656, 'Ставка крана относится к дорожной машине. Вездеход 6×6 считаем отдельно.', 11.6, True)
    label(52, 676, 'Наличие на дату, обратный выезд, доплаты и условия по НДС уточняйте при заказе.', 11.6)
    label(40, 731, 'Заявки принимаем круглосуточно', 14, True)
    label(40, 763, '+7 (905) 553-58-69', 22, True, LINK, url='tel:+79055535869')
    label(40, 793, 'kran365.ru/kontakty/', 14, True, LINK, url=HOST+'/kontakty/')
    label(552, 812, 'Контакты КРАН365', 10, True, SUB, right=True)
    qr = qrcode.QRCode(border=4)
    qr.add_data(HOST+'/kontakty/')
    grid = qr.get_matrix()
    scale = 99/len(grid)
    for j, cells in enumerate(grid):
        for i, dark in enumerate(cells):
            if dark:
                box(456+i*scale, 700+j*scale, scale+.08, scale+.08, INK)
    c.save()


if __name__ == '__main__':
    render(ROOT / rates.SHEET.lstrip('/'))
