"""Banked overtime hours credited to a permit bucket.

Unionmeccanica-Confapi art. 29 (CCNL 3 July 2017, p. 102): the overtime the
worker elects to bank is paid half its premium now
(``time_supplements.overtime_bank_share``) and its hours are rests used and
paid like the permits of art. 22: "I riposi accantonati dovranno essere
fruiti dal singolo lavoratore secondo le modalità ed alle condizioni già
previste per l'utilizzo dei permessi annui retribuiti di cui all'art. 22. Al
termine del periodo, le eventuali ore ancora accantonate sono liquidate con
la retribuzione in atto."  The hours accrue to the bucket the leave rules
name, in the year of the overtime, so the conto ore carries and pays them
with that year's permits.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.working_time.inputs import OvertimeEvent

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.leave.balance.models import LeaveAccount
    from ccnl_engine.leave.models import LeaveRules

__all__ = ["accrue_banked"]

_TWELVE = Decimal(12)


def accrue_banked(
    account: LeaveAccount, rules: LeaveRules, events: Iterable[object]
) -> LeaveAccount:
    """Return ``account`` with the banked overtime hours of ``events`` credited.

    Returns:
        The account with the hours of each banked overtime event accrued on
        ``rules.banked_overtime`` in the year of the event; unchanged when the
        rules name no bucket.
    """
    bucket = rules.banked_overtime
    if bucket is None:
        return account
    for event in events:
        if isinstance(event, OvertimeEvent) and event.banked:
            account = account.credited(
                bucket, event.event_date.year, event.hours * _TWELVE, exact=True
            )
    return account
