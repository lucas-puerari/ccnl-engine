"""The cap of a fine in hours of pay (Terme art. 62 II b, PDF p. 61).

"multa fino a tre ore di normale retribuzione", below the four of the law.
Level 5 in March 2026: 1,464.11 / 173.33 = 8.4470 an hour, three are 25.34 and
four 33.79.  A part-time worker has the same hour.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.personal_withholding.fine.models import FineCap
from italian_payroll_engine.personal_withholding.fine.rules import cap_name

pytestmark = pytest.mark.census("aziende-termali-federterme")


def test_the_measure_is_one() -> None:
    """A cap states a share of a day or some hours, not both nor neither."""
    work = load_ccnl("aziende-termali-federterme").work_rules
    assert work is not None
    (cap,) = work.fine_caps
    stated = cap.model_dump()

    assert cap_name(cap) == "3 hours of pay"
    assert cap_name(
        FineCap.model_validate({**stated, "hours": None, "daily_share": "0.5"})
    ) == ("50% of a day of pay")
    assert cap_name(cap.model_copy(update={"of_minimum": True})) == (
        "3 hours of the minimo"
    )
    share = {"hours": None, "daily_share": "0.5"}
    with pytest.raises(ValidationError, match="of_minimum is of a fine cap in hours"):
        FineCap.model_validate({**stated, **share, "of_minimum": True})
    for wrong in ({"daily_share": "0.5"}, {"hours": None}):
        with pytest.raises(ValidationError, match="exactly one measure"):
            FineCap.model_validate({**stated, **wrong})


def test_an_amount_is_a_measure_with_a_minimum_under_it() -> None:
    """A range in euro: 500 at most, and a minimum below that."""
    work = load_ccnl("aziende-termali-federterme").work_rules
    assert work is not None
    stated = work.fine_caps[0].model_dump()
    amount = {**stated, "hours": None, "amount": "500"}

    FineCap.model_validate(amount)
    FineCap.model_validate({**amount, "minimum_amount": "499.99"})
    with pytest.raises(ValidationError, match="hours, thirtieths or amount"):
        FineCap.model_validate({**stated, "amount": "500"})
    for wrong in ({**amount, "minimum_amount": "500"}, {**stated, "minimum_amount": 1}):
        with pytest.raises(ValidationError, match="is under its maximum amount"):
            FineCap.model_validate(wrong)
