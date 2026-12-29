"""The regime of the impatriati workers the employer applies on request.

D.Lgs. 209/2023 art. 5: the employment income of a worker who moves the tax
residence to Italy counts toward the reddito complessivo for 50% of its
amount, within 600,000 EUR a year, in the tax period of the move and the
four after it (c. 1 and c. 4); for 40% when the worker moves with a minor
child, or a child is born or adopted while the regime applies (c. 3).  The
withholding agent applies it on the worker's written request.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from italian_payroll_engine.validators import require_bool, require_date

__all__ = ["ImpatriatiRegime"]

_FEATURE = "impatriati_regime"


@dataclass(frozen=True)
class ImpatriatiRegime:
    """The worker's request to apply the regime of art. 5 D.Lgs. 209/2023.

    Attributes:
        started_on: A day of the tax period in which the worker moved the
            residence to Italy: the regime covers that year and four more.
        minor_child: Whether the worker moved with a minor child, or a
            child was born or adopted during the regime (c. 3, 40% taxable).
            ``None`` means not stated: the run applies 50% and has a
            ``missing_fact`` issue.

    Raises:
        InvalidInputError: When a field is not of its type.
    """

    started_on: date
    minor_child: bool | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.started_on, "ImpatriatiRegime.started_on", feature=_FEATURE)
        if self.minor_child is not None:
            require_bool(
                self.minor_child, "ImpatriatiRegime.minor_child", feature=_FEATURE
            )

    def applies_in(self, tax_year: int) -> bool:
        """Return whether the regime covers ``tax_year``.

        Returns:
            True from the year of the move to the fourth year after it.
        """
        return self.started_on.year <= tax_year <= self.started_on.year + 4
