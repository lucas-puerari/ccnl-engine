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
_NO_ALLOWANCE = "turismo-federalberghi has no allowance in place of the clause premiums"


def test_no_allowance_leaves_the_ccnl() -> None:
    """Without the agreed amount the premiums stay."""
    ccnl = load_ccnl("turismo-federalberghi")
    assert with_elastic_allowance(ccnl, None) is ccnl


@pytest.mark.parametrize(
    ("missing", "yearly", "message"),
    [
        pytest.param("work", "120", _NO_ALLOWANCE, id="no-work-rules"),
        pytest.param("supplements", "120", _NO_ALLOWANCE, id="no-time-supplements"),
        pytest.param("allowance", "120", _NO_ALLOWANCE, id="no-allowance-rule"),
        pytest.param(
            None,
            "119.99",
            "the allowance is at least 120 EUR a year",
            id="below-minimum",
        ),
    ],
)
def test_an_allowance_requires_a_contract_rule_and_its_minimum(
    missing: str | None, yearly: str, message: str
) -> None:
    """The error identifies the field and explains why the allowance is rejected."""
    ccnl = load_ccnl("turismo-federalberghi")
    work = ccnl.work_rules
    assert work is not None
    supplements = work.time_supplements
    assert supplements is not None
    if missing == "work":
        ccnl = ccnl.model_copy(update={"work_rules": None})
    elif missing is not None:
        value = (
            None
            if missing == "supplements"
            else supplements.model_copy(update={"elastic_allowance": None})
        )
        ccnl = ccnl.model_copy(
            update={"work_rules": work.model_copy(update={"time_supplements": value})}
        )
    with pytest.raises(InvalidInputError) as caught:
        with_elastic_allowance(ccnl, Decimal(yearly))
    assert (caught.value.field, caught.value.feature) == (
        "Employment.elastic_clause_allowance",
        "overtime",
    )
    assert str(caught.value) == message


@pytest.mark.parametrize("tfr", [False, True])
def test_every_level_pays_a_twelfth_in_full(*, tfr: bool) -> None:
    """10.00 a month on every level, with the classification of the rule."""
    ccnl = load_ccnl("turismo-federalberghi")
    work = ccnl.work_rules
    assert work is not None
    supplements = work.time_supplements
    assert supplements is not None
    rule = supplements.elastic_allowance
    assert rule is not None
    supplements = supplements.model_copy(
        update={"elastic_allowance": rule.model_copy(update={"tfr_relevant": tfr})}
    )
    ccnl = ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"time_supplements": supplements})}
    )
    agreed = with_elastic_allowance(ccnl, Decimal(120))
    assert agreed is not ccnl
    assert len(agreed.levels) == len(ccnl.levels)
    for level in agreed.levels:
        line = level.fixed_allowances[-1]
        assert line.code == ALLOWANCE_CODE
        assert line.monthly.value_at(_DAY) == Decimal(10)
        assert line.months_per_year == 12
        assert line.tfr_relevant is tfr
        assert line.provenance is rule.provenance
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
