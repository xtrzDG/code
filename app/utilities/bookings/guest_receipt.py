"""A short guest receipt from the saved booking, without customer-supplied text."""

from datetime import date

from babel.dates import format_date

from app.schemas.constants.bookings import BookingStatus
from app.schemas.dto.bookings import BookingView
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import (
    CountryCode,
    LanguageTag,
)
from app.utilities.bookings.booking_confirmation_texts import GUESTS_LINE
from app.utilities.localization.localized_text_resolver import LocalizedTextResolver
from app.utilities.localization.localized_texts import build_localized_text
from app.utilities.scheduling.localized_formatting import (
    find_locale,
    format_booking_time,
    isolate,
)

CONFIRMED = build_localized_text(
    en="Confirmed",
    es="Reserva confirmada",
    ru="Бронь подтверждена",
    fr="Réservation confirmée",
    it="Prenotazione confermata",
    ka="ჯავშანი დადასტურებულია",
    uk="Бронювання підтверджено",
    hy="Ամրագրումը հաստատված է",
    he="ההזמנה אושרה",
    ar="تم تأكيد الحجز",
    tr="Rezervasyon onaylandı",
    pl="Rezerwacja potwierdzona",
    de="Buchung bestätigt",
    pt="Reserva confirmada",
    kk="Бронь расталды",
)
REQUESTED = build_localized_text(
    en="Awaiting confirmation",
    es="Pendiente de confirmación",
    ru="Ожидает подтверждения",
    fr="En attente de confirmation",
    it="In attesa di conferma",
    ka="ველოდებით დადასტურებას",
    uk="Очікує на підтвердження",
    hy="Սպասում է հաստատման",
    he="ממתין לאישור",
    ar="بانتظار التأكيد",
    tr="Onay bekleniyor",
    pl="Oczekuje na potwierdzenie",
    de="Bestätigung ausstehend",
    pt="Aguardando confirmação",
    kk="Растауды күтіп тұр",
)
DEPOSIT = build_localized_text(
    en="Awaiting deposit",
    es="Pendiente de depósito",
    ru="Ожидает предоплаты",
    fr="En attente d’acompte",
    it="In attesa di acconto",
    ka="ველოდებით წინასწარ გადახდას",
    uk="Очікує на передоплату",
    hy="Սպասում է կանխավճարի",
    he="ממתין למקדמה",
    ar="بانتظار دفع العربون",
    tr="Ön ödeme bekleniyor",
    pl="Oczekuje na zaliczkę",
    de="Anzahlung ausstehend",
    pt="Aguardando sinal",
    kk="Алдын ала төлемді күтіп тұр",
)
ASK_AGAIN = build_localized_text(
    en="The details don’t match. I haven’t changed the calendar. What "
    "date, time and number of guests should I use?",
    es="Los datos no coinciden. No he cambiado el calendario. ¿Qué "
    "fecha, hora y número de personas prefieres?",
    ru="Детали не совпадают. Я ничего не изменил в календаре. На какую "
    "дату, время и сколько гостей нужна бронь?",
    fr="Les détails ne correspondent pas. Je n’ai rien modifié dans le "
    "calendrier. Pour quelle date, à quelle heure et pour combien de personnes ?",
    it="I dettagli non coincidono. Non ho modificato il calendario. Per "
    "quale data, a che ora e per quante persone?",
    ka="მონაცემები არ ემთხვევა. კალენდარში არაფერი შემიცვლია. რომელი "
    "თარიღი, დრო და სტუმრების რაოდენობა მივუთითო?",
    uk="Дані не збігаються. У календарі нічого не змінилося. Уточніть "
    "дату, час і кількість гостей.",
    hy="Տվյալները չեն համընկնում։ Օրացույցում ոչինչ չեմ փոխել։ Նշեք "
    "ամսաթիվը, ժամը և հյուրերի քանակը։",
    he="הפרטים אינם תואמים. לא שיניתי דבר ביומן. מה התאריך, השעה ומספר האורחים להזמנה?",
    ar="التفاصيل غير متطابقة. لم أغيّر أي شيء في التقويم. ما التاريخ "
    "والوقت وعدد الضيوف المطلوب للحجز؟",
    tr="Bilgiler eşleşmiyor. Takvimde değişiklik yapmadım. Hangi tarih ve "
    "saat için kaç kişilik rezervasyon istersiniz?",
    pl="Dane się różnią. W kalendarzu nic się nie zmieniło. Podaj datę, "
    "godzinę i liczbę gości.",
    de="Die Angaben stimmen nicht überein. Ich habe den Kalender nicht "
    "geändert. Welches Datum, welche Uhrzeit und wie viele Gäste soll "
    "ich eintragen?",
    pt="Os dados não coincidem. Não alterei o calendário. Qual é a data, o "
    "horário e o número de pessoas para a reserva?",
    kk="Мәліметтер сәйкес келмейді. Күнтізбені өзгерткен жоқпын. Қай "
    "күнге, қай уақытқа және қанша адамға орын керек?",
)


VERIFY = build_localized_text(
    en="The calendar shows different details. Is this correct?",
    es="El calendario muestra otros datos. ¿Son correctos?",
    ru="В календаре другие данные. Всё верно?",
    fr="Le calendrier indique d’autres détails. Est-ce correct ?",
    it="Il calendario riporta dati diversi. Sono corretti?",
    ka="კალენდარში სხვა მონაცემებია. სწორია?",
    uk="У календарі інші дані. Усе правильно?",
    hy="Օրացույցում այլ տվյալներ են։ Ճի՞շտ են։",
    he="ביומן מופיעים פרטים אחרים. האם הם נכונים?",
    ar="تظهر تفاصيل مختلفة في التقويم. هل هي صحيحة؟",
    tr="Takvimde farklı bilgiler var. Bunlar doğru mu?",
    pl="W kalendarzu są inne dane. Czy się zgadzają?",
    de="Im Kalender stehen andere Angaben. Stimmen sie?",
    pt="O calendário mostra outros dados. Estão corretos?",
    kk="Күнтізбеде басқа мәліметтер тұр. Олар дұрыс па?",
)


def ask_again(language: LanguageTag) -> MessageText:
    return MessageText(str(LocalizedTextResolver().resolve(ASK_AGAIN, language)))


def booking_receipt(
    booking: BookingView,
    language: LanguageTag,
    *,
    business_country: CountryCode | None = None,
    needs_check: bool = False,
) -> MessageText:
    """The booking view already holds local civil dates and times."""

    resolver = LocalizedTextResolver()
    locale = find_locale(language)
    status = {
        BookingStatus.CONFIRMED: CONFIRMED,
        BookingStatus.PENDING_DEPOSIT: DEPOSIT,
    }.get(booking.status, REQUESTED)
    day = date.fromisoformat(str(booking.date))
    parts = [
        str(resolver.resolve(VERIFY if needs_check else status, language)),
        format_date(day, "EEE", locale=locale)
        + ", "
        + format_date(day, "medium", locale=locale),
    ]
    if booking.time is not None:
        parts.append(
            format_booking_time(
                booking.time, language, business_country, fallback_locale=locale
            )
        )
    elif booking.end_date != booking.date:
        parts[-1] += " – " + format_date(
            date.fromisoformat(str(booking.end_date)), "medium", locale=locale
        )
    parts.append(
        str(resolver.resolve(GUESTS_LINE, language)).format(
            party_size=int(booking.party_size)
        )
    )
    if booking.service_title:
        # Only the published service and assigned resource. Neither the
        # guest name nor their note belongs in a shareable receipt.
        parts.extend([str(booking.service_title), str(booking.resource_name)])
    return MessageText(" · ".join(isolate(part, language) for part in parts))
