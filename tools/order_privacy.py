"""Скрываем ввод и подготовленную заявку в записи Вебвизора ещё в статическом HTML."""
import re

FIELDS = re.compile(r'<(?:input|textarea)\b[^>]*>', re.I)
CLASS = re.compile(r'(\sclass\s*=\s*)(["\'])(.*?)\2', re.I)
APP = re.compile(r'(\bsrc="(?:/)?assets/app\.js\?v=)(\d+)')


def protect(doc):
    if 'id="orderForm"' not in doc:
        return doc

    def mask(match):
        tag = match.group()
        if re.search(r'\stype="(?:checkbox|radio|button|submit)"', tag, re.I):
            return tag
        classes = CLASS.search(tag)
        if classes:
            if "ym-disable-keys" in classes[3].split():
                return tag
            return tag[:classes.end(3)] + ' ym-disable-keys' + tag[classes.end(3):]
        return tag.replace(' ', ' class="ym-disable-keys" ', 1)

    return APP.sub(lambda m: m[1] + str(max(24, int(m[2]))), FIELDS.sub(mask, doc))
