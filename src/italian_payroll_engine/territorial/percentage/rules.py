"""Add the allowances a province counts to the hourly percentages of a CCNL."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
    from italian_payroll_engine.territorial.models import TerritorialTable

__all__ = ["with_counted_allowances"]


def with_counted_allowances(ccnl: CCNL, table: TerritorialTable) -> CCNL:
    """Return ``ccnl`` with the percentages on the base ``table`` states.

    Returns:
        A copy whose hourly percentages count the allowances of the table;
        ``ccnl`` itself when it pays none by the hour or the table adds none.
    """
    hourly = ccnl.parameters.hourly_pay
    if hourly is None or not table.counted_allowances:
        return ccnl

    def counted(percentage: HourlyPercentage) -> HourlyPercentage:
        added = tuple(
            a.code
            for a in table.counted_allowances
            if percentage.code in a.percentages
            and a.code not in percentage.base_allowances
        )
        return percentage.model_copy(
            update={"base_allowances": (*percentage.base_allowances, *added)}
        )

    paid = hourly.model_copy(
        update={"percentages": tuple(counted(p) for p in hourly.percentages)}
    )
    parameters = ccnl.parameters.model_copy(update={"hourly_pay": paid})
    return ccnl.model_copy(update={"parameters": parameters})
