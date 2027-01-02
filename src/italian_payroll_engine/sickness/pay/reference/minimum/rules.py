"""Gross equivalence of a sick benefit when ordinary pay is below the INPS floor.

The worked wage attracts the daily minimum (INPS circ. 6/2026 §1). On a month
with an insurance benefit, UniEmens <RispettoMinimale> does not raise the base
of the reduced wage. The ordinary net target still reflects the minimum: the
benefit and the net of the contributory wage together replace that target.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from italian_payroll_engine.pay_item.rounding.policies import contribution_base, money

_ZERO = Decimal(0)


@dataclass(frozen=True)
class NetPayReference:
    """The contributory pay and the applicable minimum before an insured segment."""

    gross: Decimal
    minimum: Decimal
    whole_euro: bool

    def raises_base(self) -> bool:
        """Compare the bases at contribution precision.

        Returns:
            Whether the minimum raises the base of ordinary pay.
        """
        return self._base(self.minimum) > self._base(self.gross)

    def advance(self, delta: Decimal, *, insured: bool) -> NetPayReference:
        """Carry the base through a priced event or segment.

        Returns:
            The new contributory pay; the minimum drops out after a benefit.
        """
        return NetPayReference(
            self.gross + delta, _ZERO if insured else self.minimum, self.whole_euro
        )

    def _base(self, gross: Decimal) -> Decimal:
        """Round a contribution base at the precision of the sector.

        Returns:
            The non-negative contributory amount rounded as in the payslip.
        """
        return contribution_base(max(_ZERO, gross), whole_euro=self.whole_euro)

    def grossed(self, insurer: Decimal, rate: Decimal, delta: Decimal) -> Decimal:
        """Value a benefit in contributory pay, using the ordinary net target.

        ``delta`` is any difference between the segment's gross entitlement and
        its ordinary wage, before allowing for the benefit. The benefit then
        replaces the same net amount; only contributory pay bears withholding.

        Returns:
            The reduction in gross pay that leaves the target net, before income
            tax. With a zero or negative residual net, offset the whole wage.
        """
        before = self.gross + delta
        withholding = money(self._base(max(before, self.minimum)) * rate)
        net = max(_ZERO, before - withholding - insurer)
        gross = money(net / (1 - rate))
        # Reconcile the continuous estimate to the actual rounding of the base
        # and of the withholding. Each iterate moves monotonically to a fixed
        # point: the adjustment is nondecreasing and the worker rate is < 1.
        while (reconciled := net + money(self._base(gross) * rate)) != gross:
            gross = reconciled
        return before - gross
