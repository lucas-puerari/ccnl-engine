"""Whether INPS pays a seasonal worker the indemnities itself.

D.L. 663/1979 art. 1 c. 6 (conv. L. 33/1980): INPS "provvede direttamente al
pagamento agli aventi diritto delle prestazioni di malattia e maternità [...]
per i lavoratori assunti a tempo determinato per i lavori stagionali [...]. Si
applicano comunque le modalità disciplinate dai primi cinque commi del presente
articolo, nei casi in cui esse siano previste dai contratti collettivi": the
employer advances them only where the CCNL says so.  INPS circ. 136/2003 point 1
counts as seasonal the activities of DPR 1525/1963 and, in the terziario and the
tourism, the contracts for an intensification in periods of the year.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Apprentice, Permanent

__all__ = ["SEASONAL_PAYER_UNKNOWN", "paid_by_inps", "payer_notice"]

#: The run does not know whether INPS or the employer pays the indemnity.
SEASONAL_PAYER_UNKNOWN = "inps_seasonal_payer_unknown"


def paid_by_inps(
    contract: Permanent | Apprentice | FixedTerm, advanced: bool | None
) -> bool | None:
    """Return whether INPS pays the indemnities to the worker directly.

    Args:
        contract: The contract of the worker.
        advanced: Whether the CCNL has the employer advance them to its
            seasonal workers too; ``None`` when its clause has not been read.

    Returns:
        ``True`` for a contract stated seasonal, or for a peak of the year,
        of a CCNL that leaves the payment to INPS; ``None`` when the clause
        has not been read, or the contract of such a CCNL is not stated;
        ``False`` otherwise.
    """
    if not isinstance(contract, FixedTerm) or advanced is True:
        return False
    seasonal = contract.seasonal_or_peak
    if seasonal is None and advanced is None:
        return False
    if seasonal is False:
        return False
    return None if seasonal is None or advanced is None else True


def payer_notice(
    direct: bool | None, advanced: bool | None, capability: str
) -> tuple[CalculationIssue, ...]:
    """Return the notice of an indemnity advanced without knowing the payer.

    Returns:
        A provisional, non-blocking notice when :func:`paid_by_inps` answered
        ``None``, naming the contract when the CCNL clause is known.
    """
    if direct is not None:
        return ()
    message = (
        "INPS pays the seasonal workers directly unless the CCNL has the employer "
        "advance the indemnity (D.L. 663/1979 art. 1 c. 6); "
    )
    message += (
        "the clause of this CCNL has not been read"
        if advanced is None
        else "state FixedTerm.naspi_exclusion and peak_period"
    )
    return (
        CalculationIssue(
            code=SEASONAL_PAYER_UNKNOWN,
            message=f"{message}: the employer advances it meanwhile",
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE if advanced is None else IssueCause.FACT,
            fact=None if advanced is None else "peak_period",
            capability=capability,
            blocks=False,
        ),
    )
