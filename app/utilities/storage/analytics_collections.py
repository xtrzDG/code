"""
The catalog entries of the founder's growth analytics: the owners'
product events and the cabinet's Web Vitals (1074), and the public site's
campaign visits with the paid invoices the outreach page lists (1268).
Part of DOCUMENT_COLLECTIONS (document_collection_catalog.py) and
DOCUMENT_LOOKUP_FIELDS (through platform_lookup_catalog.py).

- product_events: owners' steps by name within a time range;
- web_vital_samples: counted per vital within a time range, grouped by
  route and device and bucketed by value, and purged by age;
- campaign_visits (platform collection): counted per `ref` code (and
  country) within a time range, the newest listed, purged by age;
- invoices (a business collection, catalogued with billing): the paid
  ones of every business within a time range (`paid_at`), newest first.
"""

from collections.abc import Mapping

from app.schemas.domain.campaign_visits import CampaignVisitDocument
from app.schemas.domain.product_events import ProductEventDocument
from app.schemas.domain.web_vitals import WebVitalSampleDocument
from app.schemas.dto.storage_queries import DocumentLookupField
from app.schemas.typings.storage.constrained_strings import DocumentCollectionName
from app.utilities.storage.document_collection_definition import (
    DocumentCollectionDefinition,
)
from app.utilities.storage.lookup_field_builders import (
    filter_field,
    integer_field,
    text_field,
)

PRODUCT_EVENTS: DocumentCollectionName = DocumentCollectionName("product_events")
WEB_VITAL_SAMPLES: DocumentCollectionName = DocumentCollectionName("web_vital_samples")
CAMPAIGN_VISITS: DocumentCollectionName = DocumentCollectionName("campaign_visits")

ANALYTICS_COLLECTIONS: tuple[DocumentCollectionDefinition, ...] = (
    DocumentCollectionDefinition(PRODUCT_EVENTS, ProductEventDocument),
    DocumentCollectionDefinition(WEB_VITAL_SAMPLES, WebVitalSampleDocument),
    DocumentCollectionDefinition(CAMPAIGN_VISITS, CampaignVisitDocument),
)

ANALYTICS_LOOKUP_FIELDS: Mapping[
    DocumentCollectionName, tuple[DocumentLookupField, ...]
] = {
    PRODUCT_EVENTS: (text_field("name"), integer_field("occurred_at")),
    WEB_VITAL_SAMPLES: (
        text_field("metric"),
        filter_field("route"),
        filter_field("device_class"),
        integer_field("value"),
        integer_field("created_at"),
    ),
    CAMPAIGN_VISITS: (
        filter_field("referral_code"),
        filter_field("country_code"),
        integer_field("created_at"),
    ),
    DocumentCollectionName("invoices"): (integer_field("paid_at"),),
}
