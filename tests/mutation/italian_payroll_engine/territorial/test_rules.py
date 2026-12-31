"""The elements of the table of the work province, in the models of the CCNL."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.base.rules import eligible
from italian_payroll_engine.compensation.hourly.models import (
    HourlyPercentage,
    PercentageSettlement,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.territorial.rules import (
    table_for,
    with_territorial_elements,
)
from tests.mutation.italian_payroll_engine.territorial.builders import (
    FAMILY,
    element,
    its,
    series,
    table,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.territorial.rules import TerritorialOutcome

_DAY = date(2026, 3, 1)
_OPERAIO = WorkerCategory.OPERAIO


def _ccnl(family: str | None = FAMILY) -> CCNL:
    ccnl = load_ccnl("edilizia-ance")
    meta = ccnl.meta.model_copy(update={"territorial_family": family})
    return ccnl.model_copy(update={"meta": meta})


def _apply(
    *elements: dict[str, Any],
    ccnl: CCNL | None = None,
    province: str | None = "IT-MO",
    category: WorkerCategory | None = _OPERAIO,
    level: str = "1",
    day: date = _DAY,
) -> TerritorialOutcome:
    return with_territorial_elements(
        ccnl or _ccnl(), (table(*elements),), province, category, level, day
    )


def _codes(ccnl: CCNL, level: str = "1") -> list[str]:
    return [a.code for a in ccnl.level_by_code(level).fixed_allowances]


def test_a_ccnl_without_family_is_unchanged() -> None:
    """No family: no table is read, whatever the province."""
    ccnl = _ccnl(None)
    outcome = _apply(ccnl=ccnl, province=None)
    assert outcome.ccnl is ccnl
    assert (outcome.gap, outcome.table, outcome.unpriced) == (None, None, ())


def test_an_unknown_province_is_a_gap() -> None:
    """A family and no province: nothing is paid, the gap is named."""
    ccnl = _ccnl()
    outcome = _apply(ccnl=ccnl, province=None)
    assert outcome.ccnl is ccnl
    assert outcome.gap == "work_province_unknown"
    assert outcome.table is None


def test_a_province_no_table_covers_is_a_gap() -> None:
    """Ragusa has no table: nothing is guessed from Modena."""
    ccnl = _ccnl()
    outcome = _apply(ccnl=ccnl, province="IT-RG")
    assert outcome.ccnl is ccnl
    assert outcome.gap == "territorial_table_missing"


def test_table_for_picks_the_table_of_the_province() -> None:
    """The table listing the province, ``None`` for one none lists."""
    modena = table()
    milano = table(provinces=["IT-MI", "IT-LO"], description="Milano")
    assert table_for((modena, milano), "IT-LO") is milano
    assert table_for((modena, milano), "IT-MO") is modena
    assert table_for((modena, milano), "IT-RG") is None


@pytest.mark.parametrize("cap", [None, 173])
def test_the_cap_of_hours_goes_with_the_allowance(cap: int | None) -> None:
    """EVR, art. 38: "per un massimo di 173"."""
    outcome = _apply(its(month_hours_cap=cap))
    added = outcome.ccnl.level_by_code("1").fixed_allowances[-1]
    assert added.month_hours_cap == cap


def test_an_hourly_allowance_is_an_allowance_of_the_level() -> None:
    """The ITS of level 1: paid per hour, a zero monthly placeholder."""
    outcome = _apply(its())
    assert outcome.gap is None
    assert outcome.table == "Cassa Edile di Modena"
    assert outcome.unpriced == ()
    assert _codes(outcome.ccnl) == [*_codes(_ccnl()), "its"]
    assert _codes(outcome.ccnl, "2") == [*_codes(_ccnl(), "2"), "its"]
    assert _codes(outcome.ccnl, "4") == _codes(_ccnl(), "4")
    other = outcome.ccnl.level_by_code("2").fixed_allowances[-1].hourly
    assert other is not None
    assert other.value_at(_DAY) == Decimal("1.20")
    added = outcome.ccnl.level_by_code("1").fixed_allowances[-1]
    assert added.description == "ITS (Cassa Edile di Modena)"
    assert added.hourly is not None
    assert added.hourly.value_at(_DAY) == Decimal("1.00")
    (placeholder,) = added.monthly.periods
    assert (placeholder.valid_from, placeholder.valid_until) == (date(2026, 1, 1), None)
    assert placeholder.value == 0
    assert added.territorial is False
    assert added.tfr_relevant is True
    assert added.months_per_year == 12
    assert added.apprenticeship_pct_declared is False
    assert added.provenance is not None
    assert added.provenance.note == "test fixture"


def test_an_allowance_in_the_percentage_base_is_counted_as_territorial() -> None:
    """The ITS joins the base of the percentages that count territorial elements."""
    added = _apply(its(percentage_base=True)).ccnl.level_by_code("1")
    assert added.fixed_allowances[-1].territorial is True


def test_an_allowance_can_join_only_named_hourly_percentages() -> None:
    """The scoped base joins a matching clause unless that clause excludes it."""
    level = _apply(its(hourly_percentage_bases=["MATCH"])).ccnl.level_by_code("1")
    allowance = level.fixed_allowances[-1]
    assert allowance.provenance is not None
    local = HourlyPercentage(
        code="MATCH",
        description="Local base",
        rate=allowance.monthly,
        provenance=allowance.provenance,
        settlement=PercentageSettlement.CASH,
    )
    other = local.model_copy(update={"code": "OTHER", "include_territorial": True})

    assert not allowance.territorial
    assert eligible(local, allowance)
    assert not eligible(other, allowance)
    assert not eligible(local.model_copy(update={"excluded": ("its",)}), allowance)


def test_a_monthly_allowance_keeps_its_flags() -> None:
    """Extra months, TFR and the apprentice reduction as the table states them."""
    evr = element(
        "evr",
        "monthly_allowance",
        value=series("50.00"),
        extra_months=True,
        tfr_relevant=False,
        apprenticeship_pct_relevant=False,
    )
    added = _apply(evr).ccnl.level_by_code("1").fixed_allowances[-1]
    assert added.code == "evr"
    assert added.hourly is None
    assert added.monthly.value_at(_DAY) == Decimal("50.00")
    assert added.months_per_year is None
    assert added.tfr_relevant is False
    assert added.apprenticeship_pct_relevant is False
    assert added.apprenticeship_pct_declared is True


def test_a_daily_allowance_is_a_presence_allowance() -> None:
    """The mensa of the site days, a daily rate of the CCNL."""
    mensa = element(
        "mensa",
        "daily_allowance",
        value=series("5.00"),
        day_kind="site",
        tfr_relevant=False,
    )
    outcome = _apply(mensa)
    *_, added = outcome.ccnl.parameters.daily_presence_allowances
    assert (added.code, added.description, added.day_kind) == ("mensa", "MENSA", "site")
    assert added.rate.value_at(_DAY) == Decimal("5.00")
    assert added.tfr_relevant is False
    assert added.provenance is not None
    assert _codes(outcome.ccnl) == _codes(_ccnl())


def test_a_fund_rate_is_a_fund_the_ccnl_owes() -> None:
    """Employer and worker rates on the minimo and the allowances named."""
    cassa = element(
        "cassa_contributi",
        "fund_rate",
        categories=["operaio"],
        employer_rate=series("0.02"),
        employee_rate=series("0.005"),
        rate_allowances=["its", "EDR"],
        extra_months=True,
    )
    outcome = _apply(cassa)
    *_, fund = outcome.ccnl.parameters.health_funds
    assert (fund.code, fund.description) == ("cassa_contributi", "CASSA_CONTRIBUTI")
    assert fund.categories == frozenset({_OPERAIO})
    assert fund.rate_allowances == frozenset({"its", "EDR"})
    assert fund.employer is not None
    assert fund.employer.rate is not None
    assert fund.employer.rate.value_at(_DAY) == Decimal("0.02")
    assert fund.employer.monthly is None
    assert fund.employee is not None
    assert fund.employee.rate is not None
    assert fund.employee.rate.value_at(_DAY) == Decimal("0.005")
    assert fund.extra_months is True
    assert fund.alternative is None
    assert fund.group is None
    assert fund.solidarity_rate == 0


def test_a_fund_without_worker_share() -> None:
    """No employee rate: no worker share."""
    cassa = element("ape", "fund_rate", employer_rate=series("0.01"))
    *_, fund = _apply(cassa).ccnl.parameters.health_funds
    assert fund.employee is None
    assert fund.extra_months is False


def test_an_element_of_another_category_is_not_owed() -> None:
    """An impiegato is owed no ITS of the operai, and nothing is unpriced."""
    outcome = _apply(its(), category=WorkerCategory.IMPIEGATO)
    assert _codes(outcome.ccnl) == _codes(_ccnl())
    assert outcome.unpriced == ()
    assert outcome.table == "Cassa Edile di Modena"


def test_an_unknown_category_leaves_a_restricted_element_unpriced() -> None:
    """The category decides the ITS: unknown, it is named, not paid."""
    flat = element("evr", "monthly_allowance", value=series("5"))
    outcome = _apply(its(), flat, category=None)
    assert outcome.unpriced == ("its",)
    assert _codes(outcome.ccnl)[-1] == "evr"


def test_a_level_the_element_does_not_list_is_not_owed() -> None:
    """Level 4 has no ITS in the table."""
    outcome = _apply(its(), level="4")
    assert _codes(outcome.ccnl, "4") == _codes(_ccnl(), "4")
    assert outcome.unpriced == ()


def _with_periods(*periods: dict[str, Any]) -> dict[str, Any]:
    return element("evr", "monthly_allowance", value={"periods": list(periods)})


@pytest.mark.parametrize(
    "periods",
    [
        ({"valid_from": "2026-04-01", "valid_until": None, "value": "5"},),
        ({"valid_from": "2026-01-01", "valid_until": None, "gap_kind": "missing"},),
        ({"valid_from": "2026-01-01", "valid_until": None, "gap_kind": "unknown"},),
    ],
    ids=["starts_later", "missing", "unknown"],
)
def test_an_element_without_value_on_the_day_is_unpriced(
    periods: tuple[dict[str, Any], ...],
) -> None:
    """Before the series, or in a missing or unknown gap: named, not zero."""
    outcome = _apply(_with_periods(*periods))
    assert outcome.unpriced == ("evr",)
    assert _codes(outcome.ccnl) == _codes(_ccnl())


def test_a_not_applicable_period_is_not_owed() -> None:
    """A not_applicable gap: the element is not in force, nothing unpriced."""
    outcome = _apply(
        _with_periods(
            {"valid_from": "2025-01-01", "valid_until": "2026-02-01", "value": "5"},
            {
                "valid_from": "2026-02-01",
                "valid_until": None,
                "gap_kind": "not_applicable",
            },
        ),
        category=None,
    )
    assert outcome.unpriced == ()
    assert _codes(outcome.ccnl) == _codes(_ccnl())


def test_a_worker_share_without_value_leaves_the_fund_unpriced() -> None:
    """Both shares need a value on the day."""
    cassa = element(
        "cassa_contributi",
        "fund_rate",
        employer_rate=series("0.02"),
        employee_rate=series("0.005", valid_from="2026-06-01"),
    )
    outcome = _apply(cassa)
    assert outcome.unpriced == ("cassa_contributi",)
    assert outcome.ccnl.parameters.health_funds == _ccnl().parameters.health_funds


def _with_its_allowance(ccnl: CCNL) -> CCNL:
    level = ccnl.level_by_code("1")
    renamed = level.fixed_allowances[0].model_copy(update={"code": "its"})
    level = level.model_copy(
        update={"fixed_allowances": (*level.fixed_allowances, renamed)}
    )
    levels = tuple(level if lv.code == "1" else lv for lv in ccnl.levels)
    return ccnl.model_copy(update={"levels": levels})


def test_a_code_of_the_level_is_not_repeated() -> None:
    """An ITS the level already pays is a data error."""
    with pytest.raises(
        DataIntegrityError, match=r"\['its'\] repeat codes of the allow"
    ):
        _apply(its(), ccnl=_with_its_allowance(_ccnl()))


def test_a_fund_code_of_the_ccnl_is_not_repeated() -> None:
    """A fund of the table may not take the code of a fund of the CCNL."""
    first = element("ape", "fund_rate", employer_rate=series("0.01"))
    ccnl = _apply(first).ccnl
    with pytest.raises(
        DataIntegrityError, match=r"\['ape'\] repeat codes of the funds"
    ):
        _apply(first, ccnl=ccnl)


def test_a_daily_code_of_the_ccnl_is_not_repeated() -> None:
    """A daily allowance may not take the code of one of the CCNL."""
    mensa = element("mensa", "daily_allowance", value=series("5"))
    ccnl = _apply(mensa).ccnl
    with pytest.raises(
        DataIntegrityError, match=r"\['mensa'\] repeat codes of the daily"
    ):
        _apply(mensa, ccnl=ccnl)
