from base_typed_int import BaseConstrainedTypedInt, BaseTypedInt


class CropPage(BaseConstrainedTypedInt):
    ge = 1
    le = 100


class CropCoordinate(BaseConstrainedTypedInt):
    ge = 0
    le = 1000


class DocumentPriority(BaseConstrainedTypedInt):
    ge = 0
    le = 2


class AccountingDocumentCount(BaseTypedInt):
    """How many source documents contribute to a monthly view."""
