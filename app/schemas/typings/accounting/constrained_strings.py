from base_typed_string import BaseConstrainedTypedString


class AccountingFileBase64(BaseConstrainedTypedString):
    """One original, encoded for the authenticated JSON upload (up to 5 MiB)."""

    min_length = 4
    max_length = 6_990_508


class AnswerKey(BaseConstrainedTypedString):
    pattern = r"^[a-z_]{1,24}$"


class DocumentValue(BaseConstrainedTypedString):
    min_length = 1
    max_length = 180


class TaxIdentifier(BaseConstrainedTypedString):
    min_length = 2
    max_length = 40


class AccountingMonth(BaseConstrainedTypedString):
    """Calendar month selected by the owner, YYYY-MM."""

    pattern = r"^[0-9]{4}-(?:0[1-9]|1[0-2])$"


class DocumentVendor(BaseConstrainedTypedString):
    """Vendor printed on an owner's document or entered by that owner."""

    min_length = 1
    max_length = 160
