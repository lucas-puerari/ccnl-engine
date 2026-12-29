(
    """Defaults of the fields of"""
    """ :class:`~italian_payroll_engine.events.DisciplinaryFineEvent`."""
)

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import FactEnforcement, requires_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["FINE_DEFAULTS"]

#: Classification of each defaulted field of a disciplinary fine.
FINE_DEFAULTS: Mapping[str, FieldDefault] = {
    "DisciplinaryFineEvent.unjustified_absence": requires_fact(
        "disciplinary_fine",
        "event.unjustified_absence",
        FactEnforcement.REPORTED,
        "unknown reason of the fine: a CCNL that caps the fine for an "
        "unjustified absence apart (Commercio, operatori di vendita) applies "
        "the cap of the other fines, with a provisional unjustified_absence "
        "notice that does not block when the fine is above the lower one; "
        "other CCNLs do not read it",
    ),
    "DisciplinaryFineEvent.absence_days": requires_fact(
        "disciplinary_fine",
        "event.absence_days",
        FactEnforcement.REPORTED,
        "unknown days of the absence: a CCNL that caps the fine at a share of the "
        "pay they lose (Turismo art. 139 c. 2) applies the cap of the other "
        "fines, with a provisional absence_days notice that does not block when "
        "the fine is above the cap of one day; other CCNLs do not read it",
    ),
}
