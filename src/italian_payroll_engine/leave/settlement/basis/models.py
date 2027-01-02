"""The basis of the indemnity for the leave left at the end of the employment."""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["LeaveTermination"]

_ZERO = Decimal(0)


class LeaveTermination(BaseModel):
    """Basis of the indemnity for the leave left at the end of the employment.

    Attributes:
        ferie_divisor: Divisor of the monthly pay that gives the indemnity
            of one day of ferie (Commercio Art. 159: twenty-six); ``None``
            when the text read gives none: the ferie left are not paid.
        ferie_divisor_by_role: The divisor of the holder of a role
            (``Employment.roles``) whose day of ferie is of another week
            (Unionchimica art. 21: "un quinto dell'orario medio settimanale",
            40 hours for the shifts 3x7 and 2x7 of art. 12 A3).
        permit_day_divisor: The divisor of a permit counted in days, where it
            is not that of the ferie (Servizi ambientali art. 21 c. 2: "una
            quota giornaliera", a twenty-sixth for a week of five days too);
            ``None`` takes ``ferie_divisor``.
        permits_hourly: Whether the hours of the permit buckets left are
            paid at the hourly quota of the monthly pay (the monthly pay
            over the hourly divisor of the CCNL).  ``False`` when the text
            read gives no basis for them: they are not paid.
        reduction_cashout: Source of the rule paying unused reduction hours
            at the ordinary hourly quota on exit, separate from overtime.
        ferie_in_tfr: Whether the indemnity of the ferie enters the TFR base
            by the CCNL (Commercio art. 253 leaves it out, not the permits);
            ``None`` follows the policy of the pay item.
        permits_in_tfr: The same for the permits left, past a deadline too (ANCE
            impiegati art. 72); a bank of hours follows its own ``in_tfr``.
        provenance: Source of the basis.
        excess_recovery: The clause that lets the employer withhold the ferie
            taken beyond the accrual at the end (Autoscuole art. 22 c. 7:
            "avrà diritto di trattenere"); ``None`` when the text has none.
        excluded: Codes of the allowances and individual elements the monthly
            pay of the indemnity leaves out (Funzioni locali art. 28 c. 18, on
            the pay of art. 74 c. 2 c: no indennità di comparto).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ferie_divisor: Decimal | None = Field(default=None, gt=_ZERO)
    ferie_divisor_by_role: dict[str, Annotated[Decimal, Field(gt=_ZERO)]] = {}
    permit_day_divisor: Decimal | None = Field(default=None, gt=_ZERO)
    permits_hourly: bool
    reduction_cashout: RuleProvenance | None = None
    ferie_in_tfr: bool | None = None
    permits_in_tfr: bool | None = None
    provenance: RuleProvenance | None = None
    excess_recovery: RuleProvenance | None = None
    requires_cashout_eligibility: bool = False
    excluded: tuple[str, ...] = ()

    def of_roles(self, roles: frozenset[str] | None) -> LeaveTermination:
        """Return the basis of a worker with ``roles``.

        Returns:
            The basis with the lowest divisor of the roles held, the one that
            pays most; itself when none of them has one.
        """
        held = [d for r, d in self.ferie_divisor_by_role.items() if r in (roles or ())]
        if not held:
            return self
        return self.model_copy(update={"ferie_divisor": min(held)})
