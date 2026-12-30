from app.schemas.dto.accounting import AccountingMonthRequest
from app.schemas.dto.accounting_books import BookCommand


class AccountingBookChangeRequest(AccountingMonthRequest):
    command: BookCommand
