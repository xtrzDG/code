"""
The greeting's short offer of the business's other languages ("I also
speak Spanish."): a caller who does not follow the greeting's language
hears which others the assistant speaks and simply answers in one of them
(the voice agent detects the language of the answer and switches).

The sentence exists only in the languages it is written in: a greeting in
another language leaves it out rather than say it in English. The
`{languages}` placeholder takes at most MAX_OFFERED_LANGUAGES other
languages named in the greeting's language, as one list ("inglese e
spagnolo"). Where the language's grammar would need another case of the
name ("по-английски"), the sentence lists the names after a colon.
"""

from app.schemas.dto.localization import LocalizedText
from app.utilities.localization.localized_texts import build_localized_text

# A greeting stays short: it names two other languages at most.
MAX_OFFERED_LANGUAGES: int = 2

CALL_LANGUAGE_OFFER: LocalizedText = build_localized_text(
    en="I also speak {languages}.",
    it="Parlo anche {languages}.",
    de="Ich spreche auch {languages}.",
    fr="Je parle aussi {languages}.",
    es="También hablo {languages}.",
    pt="Também falo {languages}.",
    nl="Ik spreek ook {languages}.",
    pl="Mówię też w tych językach: {languages}.",
    ru="Я говорю и на других языках: {languages}.",
    uk="Я розмовляю й іншими мовами: {languages}.",
    ka="სხვა ენებზეც ვსაუბრობ: {languages}.",
    he="אני מדבר גם בשפות: {languages}.",
    ar="أتحدث أيضًا {languages}.",
    tr="Şu dillerde de konuşabilirim: {languages}.",
)

LANGUAGES_PLACEHOLDER: str = "{languages}"
