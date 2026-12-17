"""Names of colours and photo variants as visitors read them.

A product's `colors` and `variants` hold Bulgarian names: they are also the keys that tie a swatch
to its photos, so they are never translated in the database. These markers put the names in the
translation catalogue; `label()` returns the visitor's language. A new name works at once in
Bulgarian and shows untranslated in English until it is added here and translated.
"""
from django.utils.translation import gettext
from django.utils.translation import gettext_noop

KNOWN = [
    # Colours
    gettext_noop('Сив'),
    gettext_noop('Червен'),
    gettext_noop('Черен'),
    gettext_noop('Зелен'),
    gettext_noop('Син'),
    gettext_noop('Оранжев'),
    gettext_noop('Жълт'),
    gettext_noop('Графит'),
    gettext_noop('Поцинкован'),
    gettext_noop('Кафяв капак'),
    gettext_noop('Кафяв'),
    gettext_noop('Черно-син'),
    # Colour notes
    gettext_noop('без боя'),
    gettext_noop('хартиени отпадъци'),
    gettext_noop('отпадъци от стъкло'),
    gettext_noop('пластмасови отпадъци'),
    # Options shown as swatches, and photo variants
    gettext_noop('Без колела'),
    gettext_noop('С колела'),
    gettext_noop('4 плоски капака'),
    gettext_noop('6 плоски капака'),
    gettext_noop('Стандартен капак'),
    gettext_noop('Капак с кръгъл отвор'),
    gettext_noop('Пластмасов капак'),
    gettext_noop('Поцинкован капак'),
    gettext_noop('Боядисан капак'),
    gettext_noop('Без надпис'),
    gettext_noop('С надпис'),
]


def label(name):
    return gettext(name) if name else name
