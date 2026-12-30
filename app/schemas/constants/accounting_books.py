from enum import StrEnum


class BookAction(StrEnum):
    ADD = "add"
    IMPORT = "import"
    VOID = "void"
    RESTORE = "restore"
    MATCH = "match"
    UNMATCH = "unmatch"
    CLOSE = "close"
    REOPEN = "reopen"
    BALANCE = "balance"
    ERASE_LINK = "erase_link"


class BookKind(StrEnum):
    INCOME = "income"
    EXPENSE = "expense"
    REFUND = "refund"
    REIMBURSEMENT = "reimbursement"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"


class BookOrigin(StrEnum):
    MANUAL = "manual"
    DOCUMENT = "document"
    STATEMENT = "statement"
