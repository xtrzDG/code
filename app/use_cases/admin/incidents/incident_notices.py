"""
The breach notice an owner gets (DPA section 12.1), in the owner's cabinet
language (English, Spanish, Russian, French or Italian; others read
English). The frame is the platform's; the five texts are what the team
wrote for the incident in that language, else in English. Times are in
the business's time zone.
"""

from dataclasses import dataclass
from datetime import datetime

from typed_time_provider import Microseconds

from app.schemas.domain.businesses import BusinessDocument
from app.schemas.domain.incidents import IncidentDocument, IncidentNoticeText
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.scheduling.zoned_time import load_time_zone

MICROSECONDS_PER_SECOND: int = 1_000_000
FALLBACK_LANGUAGE: str = "en"


@dataclass(frozen=True)
class NoticeFrame:
    """The platform's own lines of the notice in one language."""

    subject: str
    intro: str
    incident: str
    timeline: str
    nature: str
    subjects: str
    records: str
    consequences: str
    measures: str
    closing: str


ENGLISH_FRAME: NoticeFrame = NoticeFrame(
    subject="Personal data breach notice: {business}",
    intro=(
        "Under section 12.1 of the data processing agreement we inform you "
        "of a personal data breach affecting your business's data in "
        "Assistant Workshop."
    ),
    incident="Incident: {title} (reference {reference})",
    timeline="It began {started}; we became aware of it {detected}.",
    nature="What happened: {text}",
    subjects="People concerned: {text}, about {count}",
    records="Records concerned: {text}, about {count}",
    consequences="Likely consequences: {text}",
    measures="Measures taken or proposed: {text}",
    closing=(
        "We will keep you informed and, where required, help you notify "
        "the supervisory authority and the people concerned (section 12.2)."
    ),
)

NOTICE_FRAMES: dict[str, NoticeFrame] = {
    "en": ENGLISH_FRAME,
    "es": NoticeFrame(
        subject="Aviso de violación de datos personales: {business}",
        intro=(
            "Conforme a la sección 12.1 del acuerdo de tratamiento de datos (DPA) "
            "te informamos de una violación de datos personales que afecta a los "
            "datos de tu negocio en Assistant Workshop."
        ),
        incident="Incidente: {title} (referencia {reference})",
        timeline="Comenzó el {started}; tuvimos conocimiento de él el {detected}.",
        nature="Qué ocurrió: {text}",
        subjects="Personas afectadas: {text}, aproximadamente {count}",
        records="Registros afectados: {text}, aproximadamente {count}",
        consequences="Consecuencias probables: {text}",
        measures="Medidas adoptadas o propuestas: {text}",
        closing=(
            "Te mantendremos informado y, cuando sea necesario, te ayudaremos a "
            "notificar a la autoridad de control y a las personas afectadas "
            "(sección 12.2)."
        ),
    ),
    "ru": NoticeFrame(
        subject="Уведомление об утечке персональных данных: {business}",
        intro=(
            "В соответствии с пунктом 12.1 соглашения об обработке данных (DPA) "
            "сообщаем вам об утечке персональных данных, затронувшей данные "
            "вашего заведения в Assistant Workshop."
        ),
        incident="Инцидент: {title} (номер {reference})",
        timeline="Инцидент начался {started}; нам стало о нём известно {detected}.",
        nature="Что произошло: {text}",
        subjects="Затронутые лица: {text}, около {count}",
        records="Затронутые записи: {text}, около {count}",
        consequences="Вероятные последствия: {text}",
        measures="Принятые или предлагаемые меры: {text}",
        closing=(
            "Мы будем держать вас в курсе и при необходимости поможем уведомить "
            "надзорный орган и затронутых лиц (пункт 12.2)."
        ),
    ),
    "fr": NoticeFrame(
        subject="Notification de violation de données personnelles\u00a0: {business}",
        intro=(
            "Conformément à la section 12.1 de l'accord de traitement des données "
            "(DPA), nous vous informons d'une violation de données personnelles "
            "concernant les données de votre établissement dans Assistant Workshop."
        ),
        incident="Incident\u00a0: {title} (référence {reference})",
        timeline=(
            "L'incident a commencé le {started}\u00a0; nous en avons eu "
            "connaissance le {detected}."
        ),
        nature="Ce qui s'est passé\u00a0: {text}",
        subjects="Personnes concernées\u00a0: {text}, environ {count}",
        records="Enregistrements concernés\u00a0: {text}, environ {count}",
        consequences="Conséquences probables\u00a0: {text}",
        measures="Mesures prises ou envisagées\u00a0: {text}",
        closing=(
            "Nous vous tiendrons informé et, si nécessaire, nous vous aiderons à "
            "notifier l'autorité de contrôle et les personnes concernées "
            "(section 12.2)."
        ),
    ),
    "it": NoticeFrame(
        subject="Avviso di violazione dei dati personali: {business}",
        intro=(
            "Ai sensi del punto 12.1 dell'accordo sul trattamento dei dati (DPA) "
            "ti informiamo di una violazione dei dati personali che riguarda i "
            "dati della tua attività in Assistant Workshop."
        ),
        incident="Incidente: {title} (riferimento {reference})",
        timeline="È iniziato {started}; ne siamo venuti a conoscenza {detected}.",
        nature="Cosa è successo: {text}",
        subjects="Persone interessate: {text}, circa {count}",
        records="Record interessati: {text}, circa {count}",
        consequences="Probabili conseguenze: {text}",
        measures="Misure adottate o proposte: {text}",
        closing=(
            "Ti terremo informato e, dove richiesto, ti aiuteremo a notificare "
            "l'autorità di controllo e le persone interessate (punto 12.2)."
        ),
    ),
}


def notice_language(language: LanguageTag) -> str:
    """The frame language for a cabinet language: its base, if there is a frame."""

    base: str = str(language).split("-")[0]
    return base if base in NOTICE_FRAMES else FALLBACK_LANGUAGE


def pick_notice_text(
    incident: IncidentDocument, language: LanguageTag
) -> IncidentNoticeText:
    """The incident's texts in the owner's language, else the English ones."""

    by_language: dict[str, IncidentNoticeText] = {
        str(text.language).split("-")[0]: text for text in incident.notice_texts
    }
    return by_language.get(notice_language(language), by_language[FALLBACK_LANGUAGE])


def compose_breach_notice(
    incident: IncidentDocument,
    business: BusinessDocument,
    language: LanguageTag,
) -> MessageText:
    """The whole notice; its first line is the e-mail subject."""

    frame: NoticeFrame = NOTICE_FRAMES[notice_language(language)]
    texts: IncidentNoticeText = pick_notice_text(incident, language)
    lines: list[str] = [
        frame.subject.format(business=business.name),
        frame.intro,
        frame.incident.format(title=incident.title, reference=incident.id),
        frame.timeline.format(
            started=local_time(incident.started_at, business),
            detected=local_time(incident.detected_at, business),
        ),
        frame.nature.format(text=texts.nature),
        frame.subjects.format(
            text=texts.subject_categories,
            count=int(incident.approximate_subject_count or 0),
        ),
        frame.records.format(
            text=texts.record_categories,
            count=int(incident.approximate_record_count or 0),
        ),
        frame.consequences.format(text=texts.likely_consequences),
        frame.measures.format(text=texts.measures),
        frame.closing,
    ]
    return MessageText("\n\n".join(lines))


def local_time(moment: Microseconds, business: BusinessDocument) -> str:
    """A moment in the business's time zone, to the minute, with the zone."""

    zone = load_time_zone(business.timezone)
    local: datetime = datetime.fromtimestamp(
        int(moment) / MICROSECONDS_PER_SECOND, tz=zone
    )
    return f"{local.strftime('%Y-%m-%d %H:%M')} ({business.timezone})"
