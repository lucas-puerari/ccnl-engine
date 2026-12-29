"""The yearly allowance in place of the premiums of the elastic clauses.

Turismo art. 76 c. 2 (2010 text, p. 99): "un'indennità annuale in ogni caso
pari ad almeno 120 euro non cumulabili, da corrispondere per quote
mensili", in place of the premiums of arts. 74-75.  120 a year is 10.00 a
month on every level; the flexible band drops to 0 and the elastic band
keeps the 30% of the hours moved.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.elastic_allowance.rules import (
    ALLOWANCE_CODE,
    with_elastic_allowance,
)
from italian_payroll_engine.errors import InvalidInputError

_DAY = date(2026, 3, 1)


def test_no_allowance_leaves_the_ccnl() -> None:
    """Without the agreed amount the premiums stay."""
    ccnl = load_ccnl("turismo-federalberghi")
    assert with_elastic_allowance(ccnl, None) is ccnl


def test_a_ccnl_without_the_clause_refuses_the_allowance() -> None:
    """Only a CCNL with the clause has the allowance."""
    with pytest.raises(InvalidInputError, match="no allowance") as caught:
        with_elastic_allowance(load_ccnl("lapidei-industria"), Decimal(120))
    assert caught.value.field == "Employment.elastic_clause_allowance"


def test_the_allowance_is_at_least_120() -> None:
    """119.99 is refused, 120 taken."""
    ccnl = load_ccnl("turismo-federalberghi")
    with pytest.raises(InvalidInputError, match="at least 120 EUR a year"):
        with_elastic_allowance(ccnl, Decimal("119.99"))
    assert with_elastic_allowance(ccnl, Decimal(120)) is not ccnl


def test_every_level_pays_a_twelfth_in_full() -> None:
    """10.00 a month on every level, not cut by the part time, in the TFR."""
    ccnl = load_ccnl("turismo-federalberghi")
    agreed = with_elastic_allowance(ccnl, Decimal(120))
    assert len(agreed.levels) == len(ccnl.levels)
    for level in agreed.levels:
        line = level.fixed_allowances[-1]
        assert line.code == ALLOWANCE_CODE
        assert line.monthly.value_at(_DAY) == Decimal(10)
        assert line.months_per_year == 12
        assert line.tfr_relevant is True
        assert line.part_time_proportionable is False
        assert line.apprenticeship_pct_relevant is False


def test_the_bands_take_the_rates_without_the_premium() -> None:
    """The flexible band 0, the elastic 30%, every other band unchanged."""
    ccnl = load_ccnl("turismo-federalberghi")
    agreed = with_elastic_allowance(ccnl, Decimal(150))
    rules, before = agreed.work_rules, ccnl.work_rules
    assert rules is not None
    assert before is not None
    supplements, old = rules.time_supplements, before.time_supplements
    assert supplements is not None
    assert old is not None
    rates = {b.code: b.rate.value_at(_DAY) for b in supplements.overtime_bands}
    assert rates["OT_CLAUSOLA_FLESSIBILE"] == 0
    assert rates["OT_CLAUSOLA_ELASTICA"] == Decimal("0.30")
    for band in old.overtime_bands:
        if band.code not in {"OT_CLAUSOLA_FLESSIBILE", "OT_CLAUSOLA_ELASTICA"}:
            assert rates[band.code] == band.rate.value_at(_DAY)
    assert supplements.hourly_base_excluded == (
        *old.hourly_base_excluded,
        ALLOWANCE_CODE,
    )
