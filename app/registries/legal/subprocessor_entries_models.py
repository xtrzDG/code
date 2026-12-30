"""
The sub-processors behind the assistant's answers and calls: the language
models, the voice agent and the record of model calls.
"""

from app.registries.legal.subprocessor_texts import (
    ORIGINAL_LIST_DATE,
    key,
    modules,
    texts,
)
from app.schemas.constants.legal import ProcessorFlow, TransferMechanism
from app.schemas.dto.legal import SubprocessorEntry
from app.schemas.typings.legal.constrained_strings import SubprocessorChangeDate

# Anthropic as the judge of a sample of real conversations is a new purpose:
# announced to owners on this day (the send_subprocessor_notices job), in
# force 30 days later. Until then the nightly sample is judged by the
# assistant's own provider (QUALITY_SAMPLING_JUDGE_SAME_PROVIDER).
ANTHROPIC_QUALITY_ANNOUNCED_ON: SubprocessorChangeDate = SubprocessorChangeDate(
    "2026-10-06"
)
ANTHROPIC_QUALITY_FROM: SubprocessorChangeDate = SubprocessorChangeDate("2026-11-05")
# The knowledge search's embeddings (EMBEDDINGS_API_KEY) are a new purpose of
# OpenAI's EU project: announced on this day, in force 30 days later. Until
# then a production deployment with the key refuses to start.
OPENAI_EMBEDDINGS_ANNOUNCED_ON: SubprocessorChangeDate = SubprocessorChangeDate(
    "2026-10-23"
)
OPENAI_EMBEDDINGS_FROM: SubprocessorChangeDate = SubprocessorChangeDate("2026-11-22")
# The purposes of the original list (the embeddings came later).
ORIGINAL_OPENAI_FLOWS: list[ProcessorFlow] = [
    ProcessorFlow.ASSISTANT_REPLIES,
    ProcessorFlow.CLAIM_VERIFIER,
    ProcessorFlow.CONVERSATION_SUMMARIES,
    ProcessorFlow.AUTOTEST_JUDGE,
    ProcessorFlow.QUALITY_SAMPLING,
    ProcessorFlow.TRANSCRIPTION,
]

MODEL_SUBPROCESSORS: tuple[SubprocessorEntry, ...] = (
    SubprocessorEntry(
        key=key("openai"),
        name=texts(
            "OpenAI",
            "OpenAI",
            "OpenAI",
        ),
        purpose=texts(
            "Language model that writes the assistant's replies, checks them "
            "against the Client's facts, summarises conversations, transcribes "
            "customers' voice notes, grades the assistant's automatic checks "
            "and a small sample of real conversations, and reads the documents "
            "an owner uploads when the Client uses Documents",
            "Языковая модель, которая пишет ответы помощника, сверяет их с "
            "фактами Клиента, кратко пересказывает разговоры, расшифровывает "
            "голосовые сообщения клиентов, оценивает автоматические проверки "
            "помощника и небольшую выборку настоящих разговоров и читает "
            "документы, которые загружает владелец, если Клиент пользуется "
            "разделом «Документы»",
            "ენობრივი მოდელი, რომელიც ასისტენტის პასუხებს წერს, ადარებს მათ "
            "კლიენტის ფაქტებს, მოკლედ აჯამებს საუბრებს, გადაჰყავს ტექსტად "
            "მომხმარებლების ხმოვანი შეტყობინებები, აფასებს ასისტენტის "
            "ავტომატურ შემოწმებებსა და რეალური საუბრების მცირე შერჩევას და "
            "კითხულობს მფლობელის ატვირთულ დოკუმენტებს, თუ კლიენტი "
            "„დოკუმენტებს“ იყენებს",
        ),
        personal_data=texts(
            "Messages and voice notes, the Client's knowledge, booking details, "
            "uploaded documents",
            "Сообщения и голосовые сообщения, знания Клиента, данные броней, "
            "загруженные документы",
            "შეტყობინებები და ხმოვანი შეტყობინებები, კლიენტის ცოდნა, "
            "ჯავშნების მონაცემები, ატვირთული დოკუმენტები",
        ),
        location=texts(
            "EU data residency where enabled for the Provider's project; "
            "otherwise the United States",
            "Хранение в ЕС, если оно включено для проекта Поставщика; иначе США",
            "ევროკავშირში შენახვა, თუ ის მომწოდებლის პროექტისთვის ჩართულია; "
            "სხვა შემთხვევაში აშშ",
        ),
        client_modules=modules("openai"),
        flows=ORIGINAL_OPENAI_FLOWS,
        transfer_mechanisms=[
            TransferMechanism.EEA_PROCESSING,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("elevenlabs"),
        name=texts(
            "ElevenLabs (EU residency)",
            "ElevenLabs (размещение в ЕС)",
            "ElevenLabs (განთავსება ევროკავშირში)",
        ),
        purpose=texts(
            "Voice agent: speech recognition, speech synthesis and the agent's "
            "language model on calls (Google Gemini by default, run by "
            "ElevenLabs as its own sub-processor)",
            "Голосовой агент: распознавание и синтез речи и языковая модель "
            "агента в звонках (по умолчанию Google Gemini, которую ElevenLabs "
            "использует как свой субобработчик)",
            "ხმოვანი აგენტი: მეტყველების ამოცნობა, სინთეზი და აგენტის ენობრივი "
            "მოდელი ზარებში (ნაგულისხმევად Google Gemini, რომელსაც ElevenLabs "
            "საკუთარ ქვედამმუშავებლად იყენებს)",
        ),
        personal_data=texts(
            "Call audio, transcripts, caller number",
            "Аудио звонков, расшифровки, номер звонящего",
            "ზარების აუდიო, ტრანსკრიპტები, აბონენტის ნომერი",
        ),
        location=texts(
            "EU residency environment; ElevenLabs' own sub-processors under its terms",
            "Среда размещения в ЕС; собственные субобработчики ElevenLabs — на "
            "её условиях",
            "ევროკავშირში განთავსების გარემო; ElevenLabs-ის საკუთარი "
            "ქვედამმუშავებლები — მისი პირობებით",
        ),
        client_modules=modules("elevenlabs"),
        transfer_mechanisms=[
            TransferMechanism.EEA_PROCESSING,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("langfuse"),
        name=texts("Langfuse", "Langfuse", "Langfuse"),
        purpose=texts(
            "Records of language model calls for quality control",
            "Журнал вызовов языковой модели для контроля качества",
            "ენობრივი მოდელის გამოძახებების ჟურნალი ხარისხის კონტროლისთვის",
        ),
        personal_data=texts(
            "Prompts and replies, which may contain personal data",
            "Запросы и ответы, которые могут содержать персональные данные",
            "მოთხოვნები და პასუხები, რომლებიც შეიძლება პერსონალურ მონაცემებს შეიცავდეს",
        ),
        location=texts("EU region", "Регион ЕС", "ევროკავშირის რეგიონი"),
        client_modules=modules("langfuse"),
        transfer_mechanisms=[TransferMechanism.EEA_PROCESSING],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("anthropic"),
        name=texts("Anthropic", "Anthropic", "Anthropic"),
        purpose=texts(
            "Grading the assistant's automatic checks (synthetic conversations "
            "built from the Client's knowledge); and only when the Provider "
            "switches the language model to Anthropic (Claude): writing, "
            "checking and summarising the assistant's replies and grading a "
            "small sample of real conversations",
            "Оценка автоматических проверок помощника (искусственных разговоров, "
            "составленных по знаниям Клиента); и только если Поставщик "
            "переключил языковую модель на Anthropic (Claude): ответы помощника, "
            "их проверка, краткие пересказы и оценка небольшой выборки "
            "настоящих разговоров",
            "ასისტენტის ავტომატური შემოწმებების შეფასება (კლიენტის ცოდნით "
            "შედგენილი ხელოვნური საუბრები); და მხოლოდ მაშინ, თუ მომწოდებელმა "
            "ენობრივი მოდელი Anthropic-ზე (Claude) გადართო: ასისტენტის "
            "პასუხები, მათი შემოწმება, მოკლე შეჯამებები და რეალური საუბრების "
            "მცირე შერჩევის შეფასება",
        ),
        personal_data=texts(
            "The Client's knowledge; messages and booking details only after "
            "the switch",
            "Знания Клиента; сообщения и данные броней — только после переключения",
            "კლიენტის ცოდნა; შეტყობინებები და ჯავშნების მონაცემები — მხოლოდ "
            "გადართვის შემდეგ",
        ),
        location=texts(
            "United States",
            "США",
            "აშშ",
        ),
        client_modules=modules("anthropic"),
        flows=[ProcessorFlow.AUTOTEST_JUDGE],
        chat_provider_flows=[
            ProcessorFlow.ASSISTANT_REPLIES,
            ProcessorFlow.CLAIM_VERIFIER,
            ProcessorFlow.CONVERSATION_SUMMARIES,
            ProcessorFlow.QUALITY_SAMPLING,
        ],
        transfer_mechanisms=[TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES],
        added_on=ORIGINAL_LIST_DATE,
    ),
    SubprocessorEntry(
        key=key("anthropic_quality_review"),
        name=texts(
            "Anthropic (quality review of conversations)",
            "Anthropic (проверка качества разговоров)",
            "Anthropic (საუბრების ხარისხის შემოწმება)",
        ),
        purpose=texts(
            "Grading a small nightly sample of real conversations for quality "
            "when the Provider chooses Anthropic as the judge; each Client can "
            "turn the sample off in Settings, Privacy",
            "Оценка качества небольшой ночной выборки настоящих разговоров, "
            "если Поставщик выбрал Anthropic оценщиком; каждый Клиент может "
            "отключить выборку в «Настройки», «Приватность»",
            "რეალური საუბრების მცირე ღამის შერჩევის ხარისხის შეფასება, თუ "
            "მომწოდებელმა შემფასებლად Anthropic აირჩია; თითოეულ კლიენტს "
            "შეუძლია შერჩევის გამორთვა: „პარამეტრები“, „კონფიდენციალურობა“",
        ),
        personal_data=texts(
            "Messages of the sampled conversations with phone numbers and "
            "e-mail addresses removed (names and free text, which may describe "
            "health, stay), the Client's knowledge",
            "Сообщения выбранных разговоров без телефонов и адресов почты (имена "
            "и свободный текст, в том числе о здоровье, остаются), знания "
            "Клиента",
            "შერჩეული საუბრების შეტყობინებები ტელეფონებისა და ელფოსტის "
            "მისამართების გარეშე (სახელები და თავისუფალი ტექსტი, მათ შორის "
            "ჯანმრთელობაზე, რჩება), კლიენტის ცოდნა",
        ),
        location=texts(
            "United States",
            "США",
            "აშშ",
        ),
        client_modules=modules("anthropic"),
        flows=[ProcessorFlow.QUALITY_SAMPLING],
        transfer_mechanisms=[TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES],
        added_on=ANTHROPIC_QUALITY_FROM,
        addition_announced_on=ANTHROPIC_QUALITY_ANNOUNCED_ON,
    ),
    SubprocessorEntry(
        key=key("openai_knowledge_search"),
        name=texts(
            "OpenAI (knowledge search)",
            "OpenAI (поиск по знаниям)",
            "OpenAI (ცოდნაში ძიება)",
        ),
        purpose=texts(
            "Embeddings that let the assistant find the Client's knowledge by "
            "meaning, across languages: the assistant's search queries and the "
            "Client's knowledge items are turned into vectors",
            "Векторные представления (эмбеддинги), с которыми помощник находит "
            "знания Клиента по смыслу и на разных языках: поисковые запросы "
            "помощника и элементы знаний Клиента превращаются в векторы",
            "ვექტორული წარმოდგენები (ემბედინგები), რომლებითაც ასისტენტი "
            "კლიენტის ცოდნას აზრით და სხვადასხვა ენაზე პოულობს: ასისტენტის "
            "საძიებო მოთხოვნები და კლიენტის ცოდნის ერთეულები ვექტორებად "
            "გარდაიქმნება",
        ),
        personal_data=texts(
            "Search queries the assistant writes from customers' messages (they "
            "may name people or describe their wishes), the Client's knowledge",
            "Поисковые запросы, которые помощник пишет по сообщениям клиентов "
            "(в них могут быть имена и пожелания), знания Клиента",
            "საძიებო მოთხოვნები, რომლებსაც ასისტენტი მომხმარებლების "
            "შეტყობინებებიდან წერს (შეიძლება შეიცავდეს სახელებს და სურვილებს), "
            "კლიენტის ცოდნა",
        ),
        location=texts(
            "EU data residency where enabled for the Provider's project; "
            "otherwise the United States",
            "Хранение в ЕС, если оно включено для проекта Поставщика; иначе США",
            "ევროკავშირში შენახვა, თუ ის მომწოდებლის პროექტისთვის ჩართულია; "
            "სხვა შემთხვევაში აშშ",
        ),
        client_modules=modules("openai"),
        flows=[ProcessorFlow.KNOWLEDGE_EMBEDDINGS],
        transfer_mechanisms=[
            TransferMechanism.EEA_PROCESSING,
            TransferMechanism.STANDARD_CONTRACTUAL_CLAUSES,
        ],
        added_on=OPENAI_EMBEDDINGS_FROM,
        addition_announced_on=OPENAI_EMBEDDINGS_ANNOUNCED_ON,
    ),
)
