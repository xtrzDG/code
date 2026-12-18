"""
What a reply says when it tells the customer that a booking is made,
confirmed, moved or cancelled, per language (AI-08): "you are booked",
"la prenotazione è confermata", "бронь отменена", "გაუქმებულია". Phrases
match whole words in order; the list keeps to statements of a done action
so that offers ("shall I book it?"), rules ("free cancellation") and
plans ("when it is confirmed") do not match. A sentence with one of the
language's condition words ("when", "if", "quando", "если") or a negation
right before the phrase is not a claim. Other languages are not checked
(the instruction's rule still applies to them).
"""

import re
from collections.abc import Mapping

# A short confirmation can omit the subject. Only match these two words
# at the start, so availability ("we are fully booked for Friday") and
# negation ("not booked for Friday") don't become confirmations.
BOOKED_OPENINGS: Mapping[str, tuple[tuple[str, str], ...]] = {
    "en": (("booked", "for"),),
    "es": (("reservado", "para"), ("reservada", "para")),
    "fr": (("réservé", "pour"), ("réservée", "pour")),
    "it": (("prenotato", "per"), ("prenotata", "per")),
}

# "Reservado para socios del club" and "réservé pour les membres" state
# who may use a facility. A weekday or a guest's name is a different case.
MEMBERSHIP_AUDIENCE = re.compile(
    r"^(?:(?:los|las|les) )?"
    r"(?:soci[oa]s|miembros|abonad[oa]s|membres|adhérente?s|abonnée?s)\b"
)

BOOKING_CLAIM_PHRASES: Mapping[str, tuple[str, ...]] = {
    "en": (
        "you are booked",
        "you're booked",
        "you are all booked",
        "you're all booked",
        "is now booked",
        "has been booked",
        "have been booked",
        "i booked",
        "i've booked",
        "i have booked",
        "booked you",
        "booked it for you",
        "booked your",
        "is confirmed",
        "are confirmed",
        "is now confirmed",
        "has been confirmed",
        "i confirmed",
        "i've confirmed",
        "i have confirmed",
        "is cancelled",
        "is canceled",
        "is now cancelled",
        "is now canceled",
        "has been cancelled",
        "has been canceled",
        "i cancelled",
        "i canceled",
        "i've cancelled",
        "i've canceled",
        "i have cancelled",
        "i have canceled",
        "is rescheduled",
        "has been rescheduled",
        "i rescheduled",
        "i've rescheduled",
        "i have rescheduled",
        "has been moved",
        "is now moved",
        "i moved your",
        "i've moved your",
        "i have moved your",
    ),
    "it": (
        "è confermata",
        "è confermato",
        "sono confermate",
        "sono confermati",
        "è stata confermata",
        "è stato confermato",
        "ho confermato",
        "ho prenotato",
        "è prenotata",
        "è prenotato",
        "è stata registrata",
        "è stato registrato",
        "ho registrato la prenotazione",
        "ho annullato",
        "ho cancellato",
        "è annullata",
        "è annullato",
        "è cancellata",
        "è cancellato",
        "è stata annullata",
        "è stato annullato",
        "è stata cancellata",
        "è stato cancellato",
        "ho spostato",
        "è stata spostata",
        "è stato spostato",
    ),
    "de": (
        "ist bestätigt",
        "ist jetzt bestätigt",
        "wurde bestätigt",
        "ist gebucht",
        "ist jetzt gebucht",
        "wurde gebucht",
        "ist reserviert",
        "ist jetzt reserviert",
        "wurde reserviert",
        "ist storniert",
        "wurde storniert",
        "ist abgesagt",
        "wurde abgesagt",
        "ist verschoben",
        "wurde verschoben",
    ),
    "fr": (
        "est confirmée",
        "est confirmé",
        "a été confirmée",
        "a été confirmé",
        "j'ai réservé",
        "est réservée",
        "est réservé",
        "a été réservée",
        "a été réservé",
        "est annulée",
        "est annulé",
        "a été annulée",
        "a été annulé",
        "j'ai annulé",
        "a été déplacée",
        "a été déplacé",
        "j'ai déplacé",
    ),
    "es": (
        "está confirmada",
        "está confirmado",
        "queda confirmada",
        "queda confirmado",
        "ha sido confirmada",
        "ha sido confirmado",
        "he reservado",
        "está reservada",
        "está reservado",
        "ha sido reservada",
        "ha sido reservado",
        "está cancelada",
        "está cancelado",
        "ha sido cancelada",
        "ha sido cancelado",
        "he cancelado",
        "he anulado",
        "he cambiado su reserva",
        "ha sido cambiada",
        "ha sido movida",
    ),
    "ru": (
        "забронировано",
        "забронирован",
        "забронирована",
        "забронировал",
        "забронировала",
        "подтверждена",
        "подтверждено",
        "подтвержден",
        "отменена",
        "отменено",
        "отменил",
        "отменила",
        "перенесена",
        "перенесено",
        "перенес",
        "перенесла",
    ),
    "uk": (
        "заброньовано",
        "заброньований",
        "заброньована",
        "забронював",
        "забронювала",
        "підтверджено",
        "підтверджена",
        "скасовано",
        "скасована",
        "скасував",
        "скасувала",
        "перенесено",
        "перенесена",
    ),
    "ka": (
        "დაჯავშნილია",
        "დაგიჯავშნეთ",
        "დაგიჯავშნე",
        "დაგიჯავშნით",
        "დავჯავშნე",
        "დადასტურებულია",
        "დავადასტურე",
        "გაუქმებულია",
        "გავაუქმე",
        "გადატანილია",
        "გადავიტანე",
        "გადაგიტანეთ",
    ),
}
# A sentence with one of these words states a plan or a condition ("when
# it is confirmed, we will text you"), not a done action.
CONDITION_WORDS: Mapping[str, tuple[str, ...]] = {
    "en": ("when", "once", "if", "after", "until", "unless", "as soon as"),
    "it": ("quando", "appena", "se", "dopo", "finché", "una volta"),
    "de": ("wenn", "sobald", "falls", "nachdem", "bis"),
    "fr": ("quand", "lorsque", "si", "dès", "après", "une fois"),
    "es": ("cuando", "si", "después", "hasta", "una vez"),
    "ru": ("когда", "если", "после", "как только", "пока"),
    "uk": ("коли", "якщо", "після", "щойно", "поки"),
    "ka": ("როცა", "როდესაც", "თუ", "როგორც კი", "შემდეგ"),
}
# A negation right before the phrase ("is not cancelled" never matches, as
# the phrase's words follow each other; "не отменена" needs this).
NEGATION_WORDS: frozenset[str] = frozenset(
    {"not", "never", "non", "nicht", "pas", "no", "не", "ни", "არ", "ვერ", "ні"}
)
