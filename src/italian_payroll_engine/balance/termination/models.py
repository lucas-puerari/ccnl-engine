"""The settlements of the end of an employment that a closed run paid.

An employment ends once: its TFR is settled once (art. 2120 c.c.) and the
indemnity of a notice not given is owed once (art. 2118 c.c.).  A plan
states each in one run
(:mod:`~italian_payroll_engine.period.request.events.validators`);
across separate calls the state keeps the run that paid each, so a later
run that states it again is refused instead of paying it twice.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import final

from italian_payroll_engine.run.models import PayrollRunId
from italian_payroll_engine.validators import require_instance

__all__ = ["TerminationState"]

_FEATURE = "period_state"


@final
@dataclass(frozen=True)
class TerminationState:
    """The runs that settled the TFR, notice and survivor balance.

    Attributes:
        tfr_settled_by: The closed run that posted the TFR settlement,
            computed or stated (``TerminationTFREvent``); ``None`` when no
            closed run did.
        notice_paid_by: The closed run that posted the indemnity of a notice
            not given (``NoticeIndemnityEvent``); ``None`` when no closed run
            did.
        death_month_balance_paid_by: The closed run that posted the separate
            survivor payment, or ``None`` if not posted.

    Raises:
        InvalidInputError: When a field is neither a run id nor ``None``.
    """

    tfr_settled_by: PayrollRunId | None = None
    notice_paid_by: PayrollRunId | None = None
    death_month_balance_paid_by: PayrollRunId | None = None

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("tfr_settled_by", "notice_paid_by", "death_month_balance_paid_by"):
            require_instance(
                getattr(self, name),
                PayrollRunId,
                f"TerminationState.{name}",
                feature=_FEATURE,
                optional=True,
            )

    def after(
        self,
        run_id: PayrollRunId,
        *,
        settles_tfr: bool,
        pays_notice: bool,
        pays_death_month_balance: bool = False,
    ) -> TerminationState:
        """Return the state after ``run_id`` closed.

        Returns:
            The state with ``run_id`` as the run that settled the TFR or
            paid the notice indemnity or survivor balance, for what it posted;
            the others kept.
        """
        return replace(
            self,
            tfr_settled_by=run_id if settles_tfr else self.tfr_settled_by,
            notice_paid_by=run_id if pays_notice else self.notice_paid_by,
            death_month_balance_paid_by=(
                run_id if pays_death_month_balance else self.death_month_balance_paid_by
            ),
        )
