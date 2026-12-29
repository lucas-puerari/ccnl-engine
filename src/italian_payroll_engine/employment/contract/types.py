"""Employment contract variants and role validation."""

from dataclasses import dataclass, field
from typing import Literal

from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.fact.inputs import FEATURE
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.validators import reject, require_str


@dataclass(frozen=True, slots=True)
class Permanent:
    """Open-ended contract; ``entry_pay`` takes the entry pay of the CCNL.

    Attributes:
        entry_pay: Whether the hire is on the entry pay of the CCNL.
        entry_pay_clause: The clause of a CCNL with two for one worker, by its
            name (Logistica, a driver hired by a craft firm: ``"art_11_ter"``
            or ``"craft_art_5"``); ``None`` takes the first, and a run of a
            CCNL with two gives a notice.

    Raises:
        InvalidInputError: When a clause is named without ``entry_pay``, or
            its name is blank.
    """

    type: Literal["permanent"] = field(default="permanent", init=False)
    entry_pay: bool = False
    entry_pay_clause: str | None = None

    def __post_init__(self) -> None:  # noqa: D105
        clause = self.entry_pay_clause
        if clause is None:
            return
        path = "Permanent.entry_pay_clause"
        require_str(clause, path, feature=FEATURE, non_blank=True)
        if not self.entry_pay:
            reject(path, "None without entry_pay", clause, feature=FEATURE)


#: Every supported employment contract type.
type Contract = Permanent | FixedTerm | Apprentice


def _role(value: object, path: str) -> str:
    require_str(value, path, feature=FEATURE, non_blank=True)
    return str(value)
