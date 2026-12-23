"""
The sub-processors the platform runs on: hosting, storage, monitoring, the
bot check, payments (Flitt, and Stripe in the EU, the US and Israel) and the
calendar a Client may connect.
"""

from app.registries.legal.subprocessor_texts import (
    ORIGINAL_LIST_DATE,
    key,
    modules,
    texts,
)
from app.schemas.constants.legal import TransferMechanism
from app.schemas.dto.legal import SubprocessorEntry
from app.schemas.typings.legal.constrained_strings import SubprocessorChangeDate

# Stripe charging owners in the EU, the US and Israel is a new
# sub-processor: announced to owners on this day (the
# send_subprocessor_notices job), in force 30 days later. The
# `stripe_payments` release gate is open from the release after
# launch-2026-11-05, so that release is deployed only from STRIPE_FROM on,
# once the Stripe account can charge (docs/LAUNCH.md 4.7.2); until then
# those owners are routed to Flitt.
STRIPE_ANNOUNCED_ON: SubprocessorChangeDate = SubprocessorChangeDate("2026-10-23")
STRIPE_FROM: SubprocessorChangeDate = SubprocessorChangeDate("2026-11-22")

PLATFORM_SUBPROCESSORS: tuple[SubprocessorEntry, ...] = (
    SubprocessorEntry(
        key=key("flitt"),
        name=texts("Flitt", "Flitt", "Flitt"),
        purpose=texts(
            "Payment of the Client's subscription",
            "Оплата подписки Клиента",
            "კლიენტის გამოწერის გადახდა",
        ),
        personal_data=texts(
            "Billing data of the Client (not of its customers)",
            "Платёжные данные Клиента (не его клиентов)",
            "კლიენტის (და არა მისი მომხმარებლების) გადახდის მონაცემები",
        ),
        location=texts(
            "Georgia",
            "Грузия",
            "საქართველო",
        ),
        client_modules=modules("flitt"),
        transfer_mechanisms=[TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("stripe"),
        name=texts("Stripe", "Stripe", "Stripe"),
        purpose=texts(
            "Payment of the Client's subscription in the EU, the US and Israel",
            "Оплата подписки Клиента в ЕС, США и Израиле",
            "კლიენტის გამოწერის გადახდა ევროკავშირში, აშშ-სა და ისრაელში",
        ),
        personal_data=texts(
            "Billing data of the Client (not of its customers)",
            "Платёжные данные Клиента (не его клиентов)",
            "კლიენტის (და არა მისი მომხმარებლების) გადახდის მონაცემები",
        ),
        location=texts(
            "Stripe Payments Europe, Limited, Ireland (EU); onward transfers "
            "under Stripe's terms",
            "Stripe Payments Europe, Limited, Ирландия (ЕС); дальнейшая передача "
            "на условиях Stripe",
            "Stripe Payments Europe, Limited, ირლანდია (ევროკავშირი); შემდგომი "
            "გადაცემა Stripe-ის პირობებით",
        ),
        client_modules=modules("stripe"),
        transfer_mechanisms=[
            TransferMechanism.DATA_PRIVACY_FRAMEWORK,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=STRIPE_FROM,
        addition_announced_on=STRIPE_ANNOUNCED_ON,
    ),
    SubprocessorEntry(
        key=key("sentry"),
        name=texts("Sentry", "Sentry", "Sentry"),
        purpose=texts(
            "Monitoring of application errors",
            "Мониторинг ошибок приложения",
            "აპლიკაციის შეცდომების მონიტორინგი",
        ),
        personal_data=texts(
            "Technical error data, which may contain identifiers",
            "Технические данные ошибок, которые могут содержать идентификаторы",
            "შეცდომების ტექნიკური მონაცემები, რომლებიც შეიძლება იდენტიფიკატორებს "
            "შეიცავდეს",
        ),
        location=texts("EU region", "Регион ЕС", "ევროკავშირის რეგიონი"),
        transfer_mechanisms=[
            TransferMechanism.EEA_PROCESSING,
            TransferMechanism.DATA_PRIVACY_FRAMEWORK,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("render"),
        name=texts("Render", "Render", "Render"),
        purpose=texts(
            "Hosting of the application, the database and the background worker",
            "Хостинг приложения, базы данных и фонового обработчика",
            "აპლიკაციის, მონაცემთა ბაზისა და ფონური დამმუშავებლის ჰოსტინგი",
        ),
        personal_data=texts(
            "All data of the service",
            "Все данные сервиса",
            "სერვისის ყველა მონაცემი",
        ),
        location=texts(
            "Frankfurt, Germany (EU)",
            "Франкфурт, Германия (ЕС)",
            "ფრანკფურტი, გერმანია (ევროკავშირი)",
        ),
        client_modules=modules("postgres"),
        transfer_mechanisms=[
            TransferMechanism.EEA_PROCESSING,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("google_calendar"),
        name=texts(
            "Google (Google Calendar)",
            "Google (Google Calendar)",
            "Google (Google Calendar)",
        ),
        purpose=texts(
            "Only when the Client connects a calendar: copying bookings into it",
            "Только если Клиент подключил календарь: перенос броней в него",
            "მხოლოდ მაშინ, თუ კლიენტმა კალენდარი დააკავშირა: ჯავშნების გადატანა მასში",
        ),
        personal_data=texts(
            "Booking times, customer names and notes",
            "Время броней, имена клиентов и комментарии",
            "ჯავშნების დრო, მომხმარებლების სახელები და კომენტარები",
        ),
        location=texts(
            "Google Ireland Limited (EU); onward transfers under Google's terms",
            "Google Ireland Limited (ЕС); дальнейшая передача на условиях Google",
            "Google Ireland Limited (ევროკავშირი); შემდგომი გადაცემა Google-ის "
            "პირობებით",
        ),
        client_modules=modules("google"),
        transfer_mechanisms=[
            TransferMechanism.DATA_PRIVACY_FRAMEWORK,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("cloudflare_turnstile"),
        name=texts(
            "Cloudflare (Turnstile)", "Cloudflare (Turnstile)", "Cloudflare (Turnstile)"
        ),
        purpose=texts(
            "Bot check when a sign-in code is requested for a new or busy destination",
            "Проверка на бота, когда код входа запрашивают на новый или слишком "
            "часто используемый адрес",
            "ბოტის შემოწმება, როცა შესვლის კოდს ახალ ან ზედმეტად ხშირად "
            "გამოყენებულ მისამართზე ითხოვენ",
        ),
        personal_data=texts(
            "IP address and browser signals of the cabinet user",
            "IP-адрес и признаки браузера пользователя кабинета",
            "კაბინეტის მომხმარებლის IP მისამართი და ბრაუზერის ნიშნები",
        ),
        location=texts(
            "Global network",
            "Глобальная сеть",
            "გლობალური ქსელი",
        ),
        client_modules=modules("turnstile"),
        transfer_mechanisms=[
            TransferMechanism.DATA_PRIVACY_FRAMEWORK,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("object_storage"),
        name=texts(
            "S3-compatible object storage (Cloudflare R2; a separate provider "
            "for backups)",
            "Объектное хранилище, совместимое с S3 (Cloudflare R2; для резервных "
            "копий — отдельный поставщик)",
            "S3-თან თავსებადი ობიექტური საცავი (Cloudflare R2; სარეზერვო "
            "ასლებისთვის — ცალკე მომწოდებელი)",
        ),
        purpose=texts(
            "Call recordings, uploaded documents and data exports, each "
            "encrypted with a key of its business; encrypted database backups "
            "(another provider)",
            "Записи звонков, загруженные документы и выгрузки данных, каждая "
            "запись зашифрована ключом своего бизнеса; зашифрованные резервные "
            "копии базы данных (у другого поставщика)",
            "ზარების ჩანაწერები, ატვირთული დოკუმენტები და მონაცემთა ექსპორტები, "
            "თითოეული დაშიფრულია თავისი ბიზნესის გასაღებით; მონაცემთა ბაზის "
            "დაშიფრული სარეზერვო ასლები (სხვა მომწოდებელთან)",
        ),
        personal_data=texts(
            "Call audio, documents and exports, encrypted; in backups, all data "
            "of the service, encrypted",
            "Аудио звонков, документы и выгрузки в зашифрованном виде; в "
            "резервных копиях — все данные сервиса в зашифрованном виде",
            "ზარების აუდიო, დოკუმენტები და ექსპორტები დაშიფრული სახით; "
            "სარეზერვო ასლებში — სერვისის ყველა მონაცემი დაშიფრული სახით",
        ),
        location=texts(
            "EU jurisdiction where the provider offers it; otherwise under the "
            "standard contractual clauses",
            "Юрисдикция ЕС, где поставщик её предлагает; иначе на стандартных "
            "договорных условиях",
            "ევროკავშირის იურისდიქცია, სადაც მომწოდებელი მას გვთავაზობს; სხვა "
            "შემთხვევაში სტანდარტული სახელშეკრულებო პირობებით",
        ),
        client_modules=modules("object_storage"),
        transfer_mechanisms=[
            TransferMechanism.EEA_PROCESSING,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
)
