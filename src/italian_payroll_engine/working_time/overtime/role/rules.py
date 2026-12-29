"""The overtime bands of a role with a table of its own.

Chimica-farmaceutica art. 9 F (text of 19 July 2018, PDF p. 50): "Nelle
lavorazioni a ciclo continuo, le maggiorazioni spettanti in caso di prestazioni
aggiuntive alla prestazione settimanale [...] sono convenzionalmente
determinate" at 10% for the first four hours of the week, 25% for the next four
and 35% past eight, in place of the hours counted from the 41st.

``TimeSupplements.role_overtime_bands`` holds such a table.  A band of a role in
``overtime_bands`` replaces one band and blocks the event of a worker whose
roles are not stated; these replace every band of their work kinds, and a worker
who states no role has the general table.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.week.long.rules import long_week_bands

if TYPE_CHECKING:
    from collections.abc import Collection

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory

__all__ = ["with_role_overtime"]


def with_role_overtime(
    ccnl: CCNL, roles: Collection[str], category: WorkerCategory | None
) -> CCNL:
    """Return ``ccnl`` with the overtime bands of the held roles.

    Returns:
        ``ccnl`` with those bands, now those of every worker of the run, in place
        of each one that shares a work kind with them; ``ccnl`` itself when no
        held role has a table for the category of the worker.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    if rules is None or supplements is None:
        return ccnl
    own = tuple(
        band.model_copy(update={"role": None})
        for band in supplements.role_overtime_bands
        if band.role in roles and (not band.categories or category in band.categories)
    )
    if not own:
        return ccnl
    bands = long_week_bands(supplements.overtime_bands, own)
    supplements = supplements.model_copy(update={"overtime_bands": bands})
    work = rules.model_copy(update={"time_supplements": supplements})
    return ccnl.model_copy(update={"work_rules": work})
