"""A provincial table: provinces, elements by kind, one code per category."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.territorial.models import (
    TerritorialElement,
    TerritorialTable,
)
from tests.mutation.italian_payroll_engine.territorial.builders import (
    FAMILY,
    document,
    element,
    its,
    series,
    table,
)


def _element(**fields: object) -> TerritorialElement:
    return TerritorialElement.model_validate(fields)


def test_a_table_holds_its_provinces_and_elements() -> None:
    """The fields of the file are kept as stated."""
    loaded = table(provinces=["IT-MI", "IT-LO", "IT-MB"])
    assert loaded.family == FAMILY
    assert loaded.provinces == frozenset({"IT-MI", "IT-LO", "IT-MB"})
    assert loaded.checked_on == date(2026, 12, 5)
    (its_element,) = loaded.elements
    assert its_element.code == "its"
    assert its_element.kind == "hourly_allowance"
    assert its_element.categories == frozenset({WorkerCategory.OPERAIO})


def test_defaults_of_an_element() -> None:
    """TFR relevant, no extra months, apprentice reduction not stated, work days."""
    (loaded,) = table().elements
    assert loaded.tfr_relevant is True
    assert loaded.percentage_base is False
    assert loaded.extra_months is False
    assert loaded.apprenticeship_pct_relevant is None
    assert loaded.day_kind == "work"
    assert loaded.rate_allowances == frozenset()
    assert loaded.employer_rate is None
    assert loaded.employee_rate is None


@pytest.mark.parametrize(
    "fields",
    [
        {"provinces": []},
        {"provinces": ["MO"]},
        {"provinces": ["IT-mo"]},
        {"provinces": ["IT-MOD"]},
        {"family": "Edilizia"},
        {"description": ""},
        {"sources": []},
        {"elements": []},
        {"extra": 1},
    ],
)
def test_a_malformed_table_is_rejected(fields: dict[str, object]) -> None:
    """Provinces are ISO codes, the family a slug, sources and elements stated."""
    with pytest.raises(ValidationError):
        TerritorialTable.model_validate(document(**fields))


def test_one_code_may_repeat_for_disjoint_categories() -> None:
    """The EVR of the operai and of the impiegati share a code."""
    operai = element("evr", "monthly_allowance", value=series("10"))
    operai["categories"] = ["operaio"]
    impiegati = element("evr", "monthly_allowance", value=series("20"))
    impiegati["categories"] = ["impiegato"]
    assert [e.code for e in table(operai, impiegati).elements] == ["evr", "evr"]


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (["operaio"], ["operaio", "impiegato"]),
        (None, ["impiegato"]),
        (["operaio"], None),
    ],
)
def test_a_code_repeated_for_a_category_is_rejected(
    first: list[str] | None, second: list[str] | None
) -> None:
    """Two elements of one code may not both reach a category."""
    one = element("evr", "monthly_allowance", value=series("10"), categories=first)
    two = element("evr", "monthly_allowance", value=series("20"), categories=second)
    with pytest.raises(ValidationError, match="evr is repeated for a category"):
        table(one, two)


@pytest.mark.parametrize("kind", ["hourly_allowance", "monthly_allowance"])
def test_an_allowance_states_one_amount(kind: str) -> None:
    """Neither or both of value and amount_by_level is rejected."""
    with pytest.raises(ValidationError, match="amount_by_level or value"):
        _element(**element("x", kind))
    with pytest.raises(ValidationError, match="amount_by_level or value"):
        _element(
            **element("x", kind, value=series("1"), amount_by_level={"1": series("1")})
        )


@pytest.mark.parametrize(
    "rate",
    [
        {"employer_rate": series("0.01")},
        {"employee_rate": series("0.01")},
        {"rate_allowances": ["EDR"]},
    ],
)
def test_an_allowance_states_no_fund_rate(rate: dict[str, object]) -> None:
    """A rate on an allowance is a data error."""
    with pytest.raises(ValidationError, match="states no fund rate"):
        _element(**element("x", "monthly_allowance", value=series("1"), **rate))


@pytest.mark.parametrize(
    "fields",
    [
        {},
        {"employee_rate": series("0.01")},
        {"employer_rate": series("0.01"), "value": series("1")},
        {"employer_rate": series("0.01"), "amount_by_level": {"1": series("1")}},
    ],
)
def test_a_fund_rate_states_its_employer_rate_and_no_amount(
    fields: dict[str, object],
) -> None:
    """A fund rate needs the employer share and takes no allowance amount."""
    with pytest.raises(ValidationError, match="states employer_rate and no amount"):
        _element(**element("x", "fund_rate", **fields))


def test_a_fund_rate_with_both_shares_is_accepted() -> None:
    """Employer and worker shares and the allowances the rate reads."""
    fund = _element(
        **element(
            "cassa",
            "fund_rate",
            employer_rate=series("0.02"),
            employee_rate=series("0.005"),
            rate_allowances=["EDR", "its"],
        )
    )
    assert fund.employer_rate is not None
    assert fund.employer_rate.value_at(date(2026, 3, 1)) == Decimal("0.02")
    assert fund.rate_allowances == frozenset({"EDR", "its"})


def test_a_daily_allowance_is_not_paid_on_extra_months() -> None:
    """Extra months on a daily allowance are rejected, a monthly one takes them."""
    with pytest.raises(ValidationError, match="not paid on extra months"):
        _element(
            **element("mensa", "daily_allowance", value=series("5"), extra_months=True)
        )
    monthly = _element(
        **element("evr", "monthly_allowance", value=series("5"), extra_months=True)
    )
    assert monthly.extra_months is True


@pytest.mark.parametrize(
    "settings", [{"percentage_base": True}, {"hourly_percentage_bases": ["MATCH"]}]
)
def test_only_a_pay_allowance_joins_the_percentage_base(
    settings: dict[str, object],
) -> None:
    """A daily allowance or a fund rate is rejected, an hourly or monthly one taken."""
    for kind, fields in (
        ("daily_allowance", {"value": series("5")}),
        ("fund_rate", {"employer_rate": series("0.01")}),
    ):
        with pytest.raises(ValidationError, match="joins the percentage base"):
            _element(**element("x", kind, **settings, **fields))
    for kind in ("hourly_allowance", "monthly_allowance"):
        taken = _element(**element("x", kind, value=series("5"), **settings))
        assert taken.percentage_base or taken.hourly_percentage_bases == ("MATCH",)


@pytest.mark.parametrize(
    "fields",
    [
        {"code": "ITS"},
        {"code": "1its"},
        {"description": ""},
        {"kind": "yearly_allowance"},
        {"categories": []},
        {"amount_by_level": {}},
        {"day_kind": "night"},
    ],
)
def test_a_malformed_element_is_rejected(fields: dict[str, object]) -> None:
    """Lower snake codes, a known kind, non-empty categories and levels."""
    with pytest.raises(ValidationError):
        _element(**{**its(), **fields})


def test_the_amount_of_a_level() -> None:
    """A level listed reads its series, one not listed none; a value fits all."""
    by_level = _element(**its())
    level_one = by_level.amount_for("1")
    assert level_one is not None
    assert level_one.value_at(date(2026, 1, 1)) == Decimal("1.00")
    assert by_level.amount_for("3") is None
    flat = _element(**element("evr", "monthly_allowance", value=series("7")))
    assert flat.amount_for("9") == flat.value


@pytest.mark.parametrize(
    ("category", "expected"),
    [
        (WorkerCategory.OPERAIO, True),
        (WorkerCategory.IMPIEGATO, False),
        (None, None),
    ],
)
def test_a_restricted_element_applies_to_its_categories(
    category: WorkerCategory | None, expected: bool | None
) -> None:
    """An unknown category leaves a restricted element open."""
    assert _element(**its()).applies_to(category) is expected


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, None])
def test_an_unrestricted_element_applies_to_every_category(
    category: WorkerCategory | None,
) -> None:
    """No categories: every worker, the unknown category too."""
    flat = _element(**element("evr", "monthly_allowance", value=series("7")))
    assert flat.applies_to(category) is True
