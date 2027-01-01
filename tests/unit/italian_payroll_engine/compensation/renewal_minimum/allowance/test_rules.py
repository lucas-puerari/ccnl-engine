"""The renewal increment inside the allowances a renewal created or raised.

Pay of the examples: a minimo of 1,000.00 that holds an increment of 100.00,
and 50.00 of seniority.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.renewal_minimum.allowance.rules import (
    allowance_increment,
)
from italian_payroll_engine.compensation.renewal_minimum.models import (
    RenewalAgreement,
    RenewalAllowance,
)

_D = Decimal
_SOURCE = {
    "source_document": {
        "document_id": "text",
        "title": "Text",
        "kind": "associazione",
        "url": "https://example.org/text.pdf",
    },
    "page": "1",
    "section": "Art. 1",
    "quote": "the clause",
}
_ZERO = {"periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "0"}]}


def _entry(code: str, *, created: bool = False) -> RenewalAllowance:
    return RenewalAllowance.model_validate({
        "code": code,
        "created": created,
        "source": _SOURCE,
        "reading": "covered",
    })


def _allowance(
    code: str,
    rate: str | None = None,
    base: tuple[str, ...] = (),
    *,
    seniority: bool = False,
    individual: bool = False,
) -> Allowance:
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries.model_validate(_ZERO),
        role=None if rate is None else "cashier",
        percentage_rate=None if rate is None else _D(rate),
        percentage_base_allowances=base,
        percentage_include_seniority=seniority,
        individual=individual,
    )


def _increment(
    pairs: tuple[tuple[Allowance, str], ...],
    *named: RenewalAllowance,
    base: str = "1000",
) -> Decimal:
    chain = MonthlyPayChain(
        base=_D(base),
        seniority=_D(50),
        allowances=tuple((allowance, _D(paid)) for allowance, paid in pairs),
    )
    return allowance_increment(chain, _D(100) if _D(base) else _D(0), named)


def test_an_allowance_no_renewal_names_holds_nothing() -> None:
    """Paid beside the minimo as before the renewal."""
    assert _increment(((_allowance("OLD"), "40"),)) == _D(0)
    assert _increment(((_allowance("OLD"), "40"),), _entry("OTHER")) == _D(0)


def test_the_whole_of_a_created_allowance_is_an_increment() -> None:
    """After one no renewal names, 40.00."""
    pairs = ((_allowance("OLD"), "15"), (_allowance("NEW"), "40"))
    assert _increment(pairs, _entry("NEW", created=True)) == _D(40)


def test_an_allowance_with_its_own_tables_is_on_the_minimo_alone() -> None:
    """5% of 1,000 is 50.00: a tenth of it, whatever else the month pays."""
    own = _allowance("SUPERMINIMO", individual=True)
    pairs = ((own, "200"), (_allowance("CASH"), "50"))
    assert _increment(pairs, _entry("CASH")) == _D("5.00")


def test_a_percentage_counts_the_elements_of_its_base() -> None:
    """5% of 1,000 + 40 created + 60 as before + 50 of seniority = 57.50.

    The base holds 100 + 40 = 140 of 1,150: 7.00, and with the 40 itself 47.00.
    Without the seniority 55.00 x 140 / 1,100 = 7.00, the same 5% of 140.
    """
    new, old = _allowance("NEW"), _allowance("OLD")
    named = (_entry("NEW", created=True), _entry("CASH"))
    cash = _allowance("CASH", "0.05", ("NEW", "OLD"), seniority=True)
    assert _increment(((new, "40"), (old, "60"), (cash, "57.50")), *named) == _D(47)
    plain = _allowance("CASH", "0.05", ("NEW", "OLD"))
    assert _increment(((new, "40"), (old, "60"), (plain, "55.00")), *named) == _D(47)


def test_a_rate_that_leaves_a_part_out_bears_whole_on_the_increment() -> None:
    """30% of 1,000 less 400 is 180.00; 30% of the 100 inside is 30.00.

    With 40.00 a renewal created in the base, 30% of 640 is 192.00, and 30%
    of 140 is 42.00: 82.00 with the 40 itself.
    """
    left = {"percentage_leaves_out": _D(400)}
    line = _allowance("LINE", "0.30").model_copy(update=left)
    assert _increment(((line, "180"),), _entry("LINE")) == _D("30.00")
    wide = _allowance("LINE", "0.30", ("NEW",)).model_copy(update=left)
    pairs = ((_allowance("NEW"), "40"), (wide, "192"))
    named = (_entry("NEW", created=True), _entry("LINE"))
    assert _increment(pairs, *named) == _D("82.00")
    assert _increment(((line, "0"),), _entry("LINE")) == _D(0)


def test_the_order_of_the_allowances_does_not_matter() -> None:
    """The percentage listed before the elements of its base.

    OWN is 10% of the minimo, 100.00, a tenth of it an increment: 10.00.
    5% of 1,000 + 40 + 100 = 57.00 holds 100 + 40 + 10 = 150 of 1,140: 7.50.
    40 + 10 + 7.50 = 57.50.
    """
    pairs = (
        (_allowance("CASH", "0.05", ("NEW", "OWN")), "57.00"),
        (_allowance("OWN"), "100"),
        (_allowance("NEW"), "40"),
    )
    named = (_entry("CASH"), _entry("OWN"), _entry("NEW", created=True))
    assert _increment(pairs, *named) == _D("57.50")
    assert _increment(pairs[::-1], *named) == _D("57.50")


def test_an_increment_that_is_not_named_is_not_in_the_base() -> None:
    """5% of 1,040 = 52.00: 100 of 1,040 is 5.00."""
    pairs = (
        (_allowance("NEW"), "40"),
        (_allowance("CASH", "0.05", ("NEW",)), "52"),
    )
    assert _increment(pairs, _entry("CASH")) == _D("5.00")


def test_each_increment_is_to_the_cent() -> None:
    """33.33 x 100 / 1,000 = 3.333, twice: 3.33 + 3.33."""
    pairs = ((_allowance("A"), "33.33"), (_allowance("B"), "33.33"))
    assert _increment(pairs, _entry("A"), _entry("B")) == _D("6.66")


def test_a_run_without_pay_holds_nothing() -> None:
    """No minimo, no base to share."""
    pairs = ((_allowance("CASH"), "0"),)
    assert _increment(pairs, _entry("CASH"), base="0") == _D(0)


def test_an_allowance_created_then_raised_stays_whole() -> None:
    """Two renewals of the window name it: the first created it."""
    named = (_entry("NEW", created=True), _entry("NEW"))
    assert _increment(((_allowance("NEW"), "40"),), *named) == _D(40)
    assert _increment(((_allowance("NEW"), "40"),), *reversed(named)) == _D(40)


def test_a_renewal_allowance_quotes_its_clause() -> None:
    """An entry without the words of the text is refused."""
    without = {k: v for k, v in _SOURCE.items() if k != "quote"}
    with pytest.raises(ValidationError, match="'NEW' must quote its clause"):
        RenewalAllowance.model_validate({
            "code": "NEW",
            "source": without,
            "reading": "covered",
        })


def test_a_renewal_names_an_allowance_once() -> None:
    """Twice in one renewal is refused; two allowances are not."""
    renewal = {"signed_on": "2024-12-06", "tables_from": "2025-01-01"}
    entries = (_entry("NEW"), _entry("CASH"))
    known = RenewalAgreement.model_validate(
        renewal | {"source": _SOURCE, "allowances": entries}
    )
    assert known.allowances == entries
    assert not _entry("NEW").created
    with pytest.raises(ValidationError, match="names an allowance twice"):
        RenewalAgreement.model_validate(
            renewal | {"source": _SOURCE, "allowances": (*entries, _entry("NEW"))}
        )
