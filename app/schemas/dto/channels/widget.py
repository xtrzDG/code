"""The website chat widget: its configuration, messages, replies and snippet."""

from base_pydantic_schemas import ImmutableDTO
from pydantic import Field
from typed_time_provider import Microseconds

from app.schemas.constants.channels import WidgetPosition
from app.schemas.constants.conversations import MessageAuthor
from app.schemas.constants.localization import TextDirection
from app.schemas.constants.sharing import ShareLinkKind
from app.schemas.dto.channels.widget_uploads import WidgetAttachmentRulesView
from app.schemas.typings.businesses.constrained_strings import WebLink
from app.schemas.typings.businesses.prefixed_id import BusinessId
from app.schemas.typings.businesses.strings import BusinessName
from app.schemas.typings.channels.booleans import (
    HasMoreWidgetMessages,
    InvitesRating,
    IsWebChatEnabled,
)
from app.schemas.typings.channels.constrained_strings import (
    WidgetAccentColor,
    WidgetDemoUrl,
    WidgetMessageText,
    WidgetScriptUrl,
    WidgetSessionKey,
    WidgetSourceInput,
    WidgetStreamTicket,
)
from app.schemas.typings.channels.strings import (
    WidgetContactNameInput,
    WidgetEmbedSnippet,
    WidgetGreetingText,
    WidgetStarterQuestionText,
)
from app.schemas.typings.compliance.strings import ClientIpAddress
from app.schemas.typings.conversations.booleans import IsConversationHandedOff
from app.schemas.typings.conversations.constrained_strings import ChoiceLabel
from app.schemas.typings.conversations.prefixed_id import MessageId
from app.schemas.typings.conversations.strings import MessageText
from app.schemas.typings.localization.constrained_strings import (
    E164PhoneNumber,
    LanguageTag,
)
from app.schemas.typings.localization.strings import LanguageDisplayName
from app.schemas.typings.media.prefixed_id import WidgetUploadId
from app.schemas.typings.referrals.constrained_strings import ReferralLink
from app.schemas.typings.sharing.constrained_strings import ShareLinkUrl
from app.schemas.typings.spend.constrained_strings import WidgetPageOrigin
from app.schemas.typings.users.prefixed_id import UserId
from app.schemas.typings.widget_embedding.constrained_strings import (
    WidgetLoaderIntegrity,
    WidgetLoaderUrl,
)

# The photos and voice notes one widget message may carry.
MAX_MESSAGE_ATTACHMENTS: int = 4


class WidgetLanguageView(ImmutableDTO):
    """A customer language of the widget with its writing direction."""

    tag: LanguageTag
    native_name: LanguageDisplayName
    direction: TextDirection


class WidgetGreetingView(ImmutableDTO):
    """The widget's first message in one customer language."""

    language: LanguageTag
    text: WidgetGreetingText
    direction: TextDirection
    disclosure: WidgetGreetingText | None = None


class WidgetStarterQuestionView(ImmutableDTO):
    """A question the visitor can send with one tap, in its language."""

    language: LanguageTag
    text: WidgetStarterQuestionText


class WidgetContactLinkView(ImmutableDTO):
    """Another way to reach the business (WhatsApp, Telegram, a call...)."""

    kind: ShareLinkKind
    url: ShareLinkUrl


class WidgetConfigView(ImmutableDTO):
    """
    Public configuration the widget script loads before it shows itself.

    `business_name` is the name visitors see in the widget header.
    `greetings` holds the first message in the languages the live assistant
    answers in (the business languages before anything is published) where
    a text exists; the widget uses its own text for the others. `accent_color`
    and `position` are the owner's choices (None: the widget's defaults); the
    embed tag's data-color and data-position still win.

    `starter_questions` are up to three of the business's FAQ questions per
    language, shown as one-tap chips before the visitor writes;
    `privacy_url` is the business's privacy notice (or the platform's
    default one for it; None without CABINET_BASE_URL), linked from the
    footer; `contact_links` are the other channels, offered on the hosted
    chat page. `powered_by_url` is the footer's "Powered by" link with the
    business's referral code (None when a Plus owner switched it off).
    `attachments` says which photos and voice notes the visitor may send
    and how large or long they may be. `business_phone_number` is the
    business's public phone (its profile), offered when the chat cannot
    answer (the assistant or the API is down); None when not given.
    """

    business_id: BusinessId
    business_name: BusinessName
    is_enabled: IsWebChatEnabled
    default_language: LanguageTag
    languages: list[WidgetLanguageView]
    greetings: list[WidgetGreetingView]
    accent_color: WidgetAccentColor | None = None
    position: WidgetPosition | None = None
    starter_questions: list[WidgetStarterQuestionView] = Field(
        default_factory=list[WidgetStarterQuestionView]
    )
    privacy_url: WebLink | None = None
    powered_by_url: ReferralLink | None = None
    contact_links: list[WidgetContactLinkView] = Field(
        default_factory=list[WidgetContactLinkView]
    )
    attachments: WidgetAttachmentRulesView | None = None
    business_phone_number: E164PhoneNumber | None = None


class WidgetMessageRequest(ImmutableDTO):
    """
    HTTP body of a visitor message typed into the widget. `source` is where
    the visitor came from as the widget read it (data-source, `?src=` or
    `?utm_source=` of the page); a conversation the message starts keeps it.
    `attachment_ids` name the photos and voice notes the visitor uploaded
    for this message (POST .../attachments, at most four); a message with
    attachments may have no text. An upload that is gone (not this
    visitor's, over a day old) is refused with 422 `attachment_unavailable`,
    one that already went with a message with 422 `attachment_already_sent`
    (a retry whose first answer was lost: that message is being answered).
    """

    session_key: WidgetSessionKey
    text: WidgetMessageText | None = None
    contact_name: WidgetContactNameInput | None = None
    source: WidgetSourceInput | None = None
    attachment_ids: list[WidgetUploadId] = Field(
        default_factory=list[WidgetUploadId], max_length=MAX_MESSAGE_ATTACHMENTS
    )


class WidgetMessageCommand(ImmutableDTO):
    """A visitor message for one business's widget, and where it came from."""

    business_id: BusinessId
    request: WidgetMessageRequest
    client_ip_address: ClientIpAddress | None = None


class WidgetMessagesQuery(ImmutableDTO):
    """
    A widget polls for new answers of its visitor's conversations: the
    assistant's and staff's messages after the message `after`. Without
    `after` nothing is returned but the current position (a widget that has
    shown everything starts from there). `page_origin`: the page the poll
    came from (Origin, else Referer; None when it names neither), checked
    against the business's allowed websites.
    """

    business_id: BusinessId
    session_key: WidgetSessionKey
    after: MessageId | None = None
    client_ip_address: ClientIpAddress | None = None
    page_origin: WidgetPageOrigin | None = None


class WidgetMessageView(ImmutableDTO):
    """
    An assistant or staff message as the widget shows it; `choices` are the
    options an assistant reply offers, shown as chips under it until the
    visitor writes (a tap sends the label). `invites_rating`: the answer of
    a turn that booked or took a lead, under which the widget asks for a
    thumbs up or down at once.
    """

    id: MessageId
    author: MessageAuthor
    text: MessageText
    language: LanguageTag | None = None
    direction: TextDirection
    created_at: Microseconds
    choices: list[ChoiceLabel] = Field(default_factory=list[ChoiceLabel])
    invites_rating: InvitesRating = False


class WidgetMessagesView(ImmutableDTO):
    """
    New assistant and staff messages, oldest first (at most a page; poll
    again with `cursor` while `has_more`). `cursor` is the position to poll
    after next time (None while the visitor has no conversation);
    `is_handed_off` tells whether staff currently handle the conversation;
    `stream_ticket` opens the visitor's live stream (see
    `WidgetMessageAcceptedView`).
    """

    items: list[WidgetMessageView]
    cursor: MessageId | None = None
    has_more: HasMoreWidgetMessages = False
    is_handed_off: IsConversationHandedOff = False
    stream_ticket: WidgetStreamTicket | None = None


class WidgetSnippetQuery(ImmutableDTO):
    """Ask for the embed code of a business's widget."""

    user_id: UserId
    business_id: BusinessId


class WidgetSnippetView(ImmutableDTO):
    """
    Embed code the owner pastes into the website: a tag naming the
    loader (`loader_url`, an address that never changes) with its
    integrity hash (`loader_integrity`), which loads the current widget
    (`script_url`; an older embed code names that one directly).

    `demo_url` is deprecated: the API's widget demo page is served in
    development and tests only (404 in production); owners preview the
    widget on the hosted chat page (the share links' `hosted_chat_url`).
    """

    business_id: BusinessId
    script_url: WidgetScriptUrl
    loader_url: WidgetLoaderUrl
    loader_integrity: WidgetLoaderIntegrity
    snippet: WidgetEmbedSnippet
    demo_url: WidgetDemoUrl = Field(deprecated=True)
