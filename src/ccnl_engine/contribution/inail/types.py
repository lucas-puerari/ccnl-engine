"""What the employer states about the INAIL insurance of the worker."""

from __future__ import annotations

from enum import StrEnum

__all__ = ["INAIL_IN_DOMESTIC_CONTRIBUTION", "INAIL_NOT_APPLICABLE", "InailCoverage"]


class InailCoverage(StrEnum):
    """An INAIL position that has no rate for the run to apply.

    Stated in ``EmployerProfile.inail_rate`` in place of a rate.

    Attributes:
        NOT_APPLICABLE: The employer owes no INAIL premium on the worker's
            pay: the worker is outside the compulsory insurance (artt. 1
            and 4 DPR 1124/1965, e.g. a dirigente not exposed to the risks
            it covers), or the premium is settled outside the payroll (a
            State administration under the gestione per conto dello
            Stato).  The run accrues no premium and the employer cost is
            complete without it.
    """

    NOT_APPLICABLE = "not_applicable"


#: Reason of the decision of a run whose employer owes no INAIL premium.
INAIL_NOT_APPLICABLE = "inail_not_applicable"

#: Reason of the decision of a domestic run: the INPS hourly contribution
#: holds the INAIL share (INPS circ. 9/2026 par. 3, 1,3100%), so the employer
#: owes no premium of its own.
INAIL_IN_DOMESTIC_CONTRIBUTION = "inail_in_domestic_contribution"
