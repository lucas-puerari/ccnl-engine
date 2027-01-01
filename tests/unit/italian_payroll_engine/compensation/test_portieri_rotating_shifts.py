"""Rotating shifts of the porters with lodging (Portieri art. 44 c. 9, p. 42).

27% of the monthly salario, whatever the shift: A2 in March 2026 earns
1240.42 / 208 an hour, so 208 hours of rotation take 0.27 x 1240.42 =
334.91.  Art. 44 sits in the chapter of the porters with the lodging.
"""

from italian_payroll_engine.catalog.loaders import load_ccnl
from scripts.completeness.accepted import accepted

_CCNL = "portieri-fabbricati-confedilizia"


def test_shift_work_is_computed_from_the_ccnl() -> None:
    """The completeness report counts shift work as native."""
    assert accepted("shift_work", load_ccnl(_CCNL))
