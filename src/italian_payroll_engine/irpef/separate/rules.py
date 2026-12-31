"""Rule of the separate taxation of arrears, per tax year.

Art. 17 c. 1 lett. b D.P.R. 917/1986 (TUIR) taxes separately the arrears of
employment income of earlier years, at the rate of art. 21 c. 1, until 31
December 2026.  From 1 January 2027 the testo unico of D.Lgs. 19 giugno
2026 n. 117 applies; it carries the same rules renumbered: its art. 19
("Tassazione separata", from art. 17 TUIR) c. 1 lett. b taxes separately
the "emolumenti arretrati per prestazioni di lavoro dipendente riferibili
ad anni precedenti", and its art. 23 c. 1 (from art. 21 TUIR) sets the
rate, for the arrears of art. 19 c. 1 lett. b, on half the income of the
two years before the year "in cui sono percepiti".
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.irpef.rules import _exact_marginal_tax
from italian_payroll_engine.provenance.statute.citations import income_tax_citation
from italian_payroll_engine.provenance.statute.rules import INCOME_TAX_CODE_FROM

if TYPE_CHECKING:
    from collections.abc import Sequence

    from italian_payroll_engine.types import Bracket

__all__ = ["SeparateTaxRule", "separate_rate", "separate_tax_rule"]

_TWO = Decimal(2)


@dataclass(frozen=True)
class SeparateTaxRule:
    """The separate taxation rule of arrears in force for one tax year.

    Attributes:
        rule: Rule id, e.g. ``"tuir-art17-c1-b"``.
        citation: Short citation of the rule, e.g.
            ``"art. 17 c. 1 lett. b TUIR"``.
        rate_citation: Short citation of the rule of the rate.
    """

    rule: str
    citation: str
    rate_citation: str


def separate_tax_rule(tax_year: int) -> SeparateTaxRule:
    """Return the separate taxation rule of arrears in force for ``tax_year``.

    Returns:
        Art. 19 c. 1 lett. b of the testo unico of D.Lgs. 117/2026 from
        2027, art. 17 c. 1 lett. b TUIR before.
    """
    return SeparateTaxRule(
        rule=(
            "dlgs117-2026-art19-c1-b"
            if tax_year >= INCOME_TAX_CODE_FROM
            else "tuir-art17-c1-b"
        ),
        citation=income_tax_citation("art. 17 c. 1 lett. b TUIR", tax_year),
        rate_citation=income_tax_citation("art. 21 c. 1 TUIR", tax_year),
    )


def separate_rate(
    biennio: tuple[Decimal, Decimal], brackets: Sequence[Bracket]
) -> Decimal:
    """Return the rate of the separate taxation of arrears (art. 21 TUIR).

    The rate "corrispondente alla metà del reddito complessivo netto del
    contribuente nel biennio anteriore" (c. 1): the average rate of the
    brackets on half the income of the two years; a year without income
    leaves half the other's (c. 3, "la metà del reddito complessivo netto
    dell'altro anno"), and two years without income the rate of the first
    bracket.

    Returns:
        The rate, not rounded.
    """
    half = sum(biennio, Decimal(0)) / _TWO
    if half <= 0:
        return Decimal(brackets[0].rate)
    return _exact_marginal_tax(half, brackets) / half
