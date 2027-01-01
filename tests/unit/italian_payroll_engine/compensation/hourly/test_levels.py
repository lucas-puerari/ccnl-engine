"""The levels a CCNL pays by the hour whatever the category."""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.hourly.models import HourlyPay
from italian_payroll_engine.compensation.hourly.rate.models import PrintedHour
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

_SPEC = HourlyPay(
    levels=("B4", "D2"),
    categories=(WorkerCategory.OPERAIO,),
    provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
)


@pytest.mark.parametrize(
    ("category", "level", "paid"),
    [
        (None, "B4", True),
        (WorkerCategory.IMPIEGATO, "D2", True),
        (WorkerCategory.OPERAIO, "A3", True),
        (WorkerCategory.IMPIEGATO, "A3", False),
        (None, "A3", False),
    ],
)
def test_who_is_paid_by_the_hour(
    category: WorkerCategory | None, level: str, *, paid: bool
) -> None:
    """Either the level or the category."""
    assert _SPEC.pays_by_hour(category, level) is paid


def test_the_levels_are_those_of_the_ccnl() -> None:
    """A code the CCNL does not have stops the load."""
    _SPEC.check_names({"A3", "B4", "D2"}, set())

    with pytest.raises(
        ValueError, match=r"hourly_pay names unknown levels \['B4', 'D2'\]"
    ):
        _SPEC.check_names({"A3"}, set())


def test_the_percentages_name_the_allowances_of_the_ccnl() -> None:
    """Edilizia ANCE: its percentages count named allowances."""
    spec = load_ccnl("edilizia-ance").parameters.hourly_pay
    assert spec is not None

    with pytest.raises(ValueError, match="names unknown allowances"):
        spec.check_names(set(), set())


def test_a_percentage_is_named_in_the_error() -> None:
    """The message says which percentage names the unknown allowance."""
    spec = load_ccnl("edilizia-ance").parameters.hourly_pay
    assert spec is not None

    with pytest.raises(
        ValueError,
        match=r"hourly_pay percentage 'RIPOSI_ANNUI' names unknown allowances",
    ):
        spec.check_names(set(), {"EDR"})


def test_the_printed_hour_names_the_allowances_of_the_ccnl() -> None:
    """A code of the printed table the CCNL does not have stops the load."""
    spec = _SPEC.model_copy(
        update={
            "printed_hour": PrintedHour(
                allowances=("EDR", "OTHER"),
                provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
            )
        }
    )
    levels = {"B4", "D2"}
    spec.check_names(levels, {"EDR", "OTHER"})

    with pytest.raises(
        ValueError,
        match=r"hourly_pay printed_hour names unknown allowances \['OTHER'\]",
    ):
        spec.check_names(levels, {"EDR"})
