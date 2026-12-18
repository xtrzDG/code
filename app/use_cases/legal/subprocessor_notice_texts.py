"""
The notice an owner gets about a change of the sub-processor list (DPA
section 8.3), in the owner's cabinet language (English, Spanish, Russian,
French or Italian; others read English). The first line is the e-mail's
subject.
"""

from dataclasses import dataclass

from app.contracts.localization_utilities import LocalizedTextResolverContract
from app.schemas.constants.legal import SubprocessorChangeKind
from app.schemas.domain.businesses import BusinessDocument
from app.schemas.dto.legal import SubprocessorChange, SubprocessorEntry
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import LanguageTag
from app.utilities.legal.subprocessor_table import table_language


@dataclass(frozen=True)
class NoticeFrame:
    """The platform's lines of a sub-processor notice in one language."""

    added_subject: str
    removed_subject: str
    added_intro: str
    added_late_intro: str
    removed_intro: str
    details: str
    objection: str
    closing: str


ENGLISH_FRAME: NoticeFrame = NoticeFrame(
    added_subject="New sub-processor from {day}: {name}",
    removed_subject="Sub-processor leaving on {day}: {name}",
    added_intro=(
        "Under section 8.3 of the data processing agreement we let you know "
        "in advance: from {day} Assistant Workshop will also use this "
        "sub-processor for the data of {business}."
    ),
    added_late_intro=(
        "Under section 8.3 of the data processing agreement we should have "
        "told you earlier: since {day} Assistant Workshop also uses this "
        "sub-processor for the data of {business}."
    ),
    removed_intro=(
        "From {day} Assistant Workshop no longer uses this sub-processor for "
        "the data of {business}. Nothing is needed from you."
    ),
    details=("{name}\nPurpose: {purpose}\nPersonal data: {data}\nLocation: {location}"),
    objection=(
        "You may object on reasonable data protection grounds through "
        "platform support (Help in the cabinet) before {day}. If we cannot "
        "agree, you may end the subscription before the change takes effect."
    ),
    closing=(
        "The full list is in section 8 of the agreement: Settings, Data protection."
    ),
)

NOTICE_FRAMES: dict[str, NoticeFrame] = {
    "en": ENGLISH_FRAME,
    "es": NoticeFrame(
        added_subject="Nuevo subencargado desde el {day}: {name}",
        removed_subject="Subencargado que deja de usarse el {day}: {name}",
        added_intro=(
            "Conforme a la sección 8.3 del acuerdo de tratamiento de datos, te "
            "avisamos con antelación: a partir del {day}, Assistant Workshop "
            "también utilizará este subencargado del tratamiento para los datos "
            "de {business}."
        ),
        added_late_intro=(
            "Conforme a la sección 8.3 del acuerdo de tratamiento de datos, "
            "debimos avisarte antes: desde el {day}, Assistant Workshop también "
            "utiliza este subencargado del tratamiento para los datos de "
            "{business}."
        ),
        removed_intro=(
            "A partir del {day}, Assistant Workshop deja de utilizar este "
            "subencargado del tratamiento para los datos de {business}. No "
            "tienes que hacer nada."
        ),
        details=(
            "{name}\nFinalidad: {purpose}\nDatos personales: {data}\n"
            "Ubicación: {location}"
        ),
        objection=(
            "Puedes oponerte por motivos razonables de protección de datos a "
            "través del soporte de la plataforma (Ayuda en el panel) antes del "
            "{day}. Si no llegamos a un acuerdo, puedes cancelar la suscripción "
            "antes de que el cambio entre en vigor."
        ),
        closing=(
            "La lista completa está en la sección 8 del acuerdo: Configuración, "
            "Protección de datos."
        ),
    ),
    "ru": NoticeFrame(
        added_subject="Новый субобработчик с {day}: {name}",
        removed_subject="Субобработчик перестаёт использоваться с {day}: {name}",
        added_intro=(
            "В соответствии с разделом 8.3 соглашения об обработке данных "
            "сообщаем заранее: с {day} Assistant Workshop будет также "
            "использовать этого субобработчика для данных заведения «{business}»."
        ),
        added_late_intro=(
            "В соответствии с разделом 8.3 соглашения об обработке данных нам "
            "следовало сообщить вам раньше: с {day} Assistant Workshop также "
            "использует этого субобработчика для данных заведения «{business}»."
        ),
        removed_intro=(
            "С {day} Assistant Workshop больше не использует этого "
            "субобработчика для данных заведения «{business}». От вас ничего "
            "не требуется."
        ),
        details=(
            "{name}\nЦель: {purpose}\nПерсональные данные: {data}\n"
            "Местонахождение: {location}"
        ),
        objection=(
            "Вы можете возразить по обоснованным причинам, связанным с защитой "
            "данных, через поддержку платформы («Помощь» в кабинете) до {day}. "
            "Если мы не придём к согласию, вы можете прекратить подписку до "
            "вступления изменения в силу."
        ),
        closing=(
            "Полный список приведён в разделе 8 соглашения и в кабинете: "
            "«Настройки → Конфиденциальность»."
        ),
    ),
    "fr": NoticeFrame(
        added_subject="Nouveau sous-traitant ultérieur à partir du {day} : {name}",
        removed_subject="Fin du recours à un sous-traitant ultérieur le {day} : {name}",
        added_intro=(
            "Conformément à la section 8.3 de l'accord de traitement des données, "
            "nous vous informons à l'avance : à partir du {day}, Assistant "
            "Workshop fera également appel à ce sous-traitant ultérieur pour les "
            "données de {business}."
        ),
        added_late_intro=(
            "Conformément à la section 8.3 de l'accord de traitement des données, "
            "nous aurions dû vous en informer plus tôt : depuis le {day}, "
            "Assistant Workshop fait également appel à ce sous-traitant ultérieur "
            "pour les données de {business}."
        ),
        removed_intro=(
            "À partir du {day}, Assistant Workshop ne fait plus appel à ce "
            "sous-traitant ultérieur pour les données de {business}. Vous n'avez "
            "rien à faire."
        ),
        details=(
            "{name}\nFinalité : {purpose}\nDonnées personnelles : {data}\n"
            "Localisation : {location}"
        ),
        objection=(
            "Vous pouvez vous y opposer pour des motifs raisonnables liés à la "
            "protection des données via le support de la plateforme (Aide dans "
            "votre espace) avant le {day}. À défaut d'accord, vous pouvez mettre "
            "fin à l'abonnement avant que le changement ne prenne effet."
        ),
        closing=(
            "La liste complète figure à la section 8 de l'accord : Paramètres, "
            "Protection des données."
        ),
    ),
    "it": NoticeFrame(
        added_subject="Nuovo sub-responsabile dal {day}: {name}",
        removed_subject="Sub-responsabile in uscita il {day}: {name}",
        added_intro=(
            "Ai sensi del punto 8.3 dell'accordo sul trattamento dei dati (DPA) "
            "ti avvisiamo in anticipo: dal {day} Assistant Workshop utilizzerà "
            "anche questo sub-responsabile del trattamento per i dati di "
            "{business}."
        ),
        added_late_intro=(
            "Ai sensi del punto 8.3 dell'accordo sul trattamento dei dati (DPA) "
            "avremmo dovuto avvisarti prima: dal {day} Assistant Workshop "
            "utilizza anche questo sub-responsabile del trattamento per i dati "
            "di {business}."
        ),
        removed_intro=(
            "Dal {day} Assistant Workshop non utilizza più questo sub-responsabile "
            "del trattamento per i dati di {business}. Non devi fare nulla."
        ),
        details=(
            "{name}\nFinalità: {purpose}\nDati personali: {data}\nLuogo: {location}"
        ),
        objection=(
            "Puoi opporti per motivi fondati di protezione dei dati tramite "
            "l'assistenza della piattaforma (Aiuto nel pannello) prima del {day}. "
            "Se non troviamo un accordo, puoi terminare l'abbonamento prima che "
            "la modifica entri in vigore."
        ),
        closing=(
            "L'elenco completo è nella sezione 8 dell'accordo: Impostazioni, "
            "Protezione dei dati."
        ),
    ),
}


def compose_subprocessor_notice(
    change: SubprocessorChange,
    entry: SubprocessorEntry,
    business: BusinessDocument,
    language: LanguageTag,
    is_late: bool,
    resolver: LocalizedTextResolverContract,
) -> MessageText:
    """The whole notice in the owner's language; its first line is the subject."""

    written_in: LanguageTag = table_language(language)
    frame: NoticeFrame = NOTICE_FRAMES[str(written_in)]
    day: str = str(change.effective_on)
    name: str = str(resolver.resolve(entry.name, written_in))
    details: str = frame.details.format(
        name=name,
        purpose=resolver.resolve(entry.purpose, written_in),
        data=resolver.resolve(entry.personal_data, written_in),
        location=resolver.resolve(entry.location, written_in),
    )
    if change.kind is SubprocessorChangeKind.REMOVED:
        lines: list[str] = [
            frame.removed_subject.format(day=day, name=name),
            frame.removed_intro.format(day=day, business=business.name),
            details,
            frame.closing,
        ]
    else:
        intro: str = frame.added_late_intro if is_late else frame.added_intro
        lines = [
            frame.added_subject.format(day=day, name=name),
            intro.format(day=day, business=business.name),
            details,
            *([] if is_late else [frame.objection.format(day=day)]),
            frame.closing,
        ]

    return MessageText("\n\n".join(lines))
