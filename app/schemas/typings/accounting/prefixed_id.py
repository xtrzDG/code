from base_typed_id import BasePrefixedTypedId


class AccountingDocumentId(BasePrefixedTypedId):
    """One original uploaded to the accountant helper."""

    prefix = "accdoc"
