from app.schemas.constants.accounting import ExpenseCategory
from app.schemas.constants.compliance import AuditAction
from app.schemas.dto.accounting import (
    AccountingMonthRequest,
    AccountingMonthView,
    AccountingSpend,
)
from app.schemas.typings.accounting.integers import AccountingDocumentCount
from app.schemas.typings.billing.constrained_integers import MoneyAmountMinor
from app.schemas.typings.localization.constrained_strings import CurrencyCode
from app.use_cases.accounting.document_access import DocumentAccess


class MonthlySpendUseCase:
    def __init__(self, access: DocumentAccess) -> None:
        self._access = access

    def run(self, input_data: AccountingMonthRequest) -> AccountingMonthView:
        business = self._access.owner(input_data)
        totals: list[AccountingSpend] = []
        included = excluded = 0
        for group in self._access.repo.spend(business.id, input_data.month):
            currency, category = group.values
            if currency is None:
                excluded += int(group.count)
            else:
                included += int(group.count)
                totals.append(
                    AccountingSpend(
                        currency=CurrencyCode(str(currency)),
                        category=ExpenseCategory(str(category))
                        if category is not None
                        else None,
                        amount_minor=MoneyAmountMinor(int(group.totals[0])),
                    )
                )
        self._access.record(business.id, AuditAction.VIEW, input_data.user_id)
        return AccountingMonthView(
            month=input_data.month,
            spend=sorted(
                totals, key=lambda item: (str(item.currency), str(item.category or ""))
            ),
            included=AccountingDocumentCount(included),
            excluded=AccountingDocumentCount(excluded),
        )
