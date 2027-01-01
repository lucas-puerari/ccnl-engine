"""Facts of a fixed-term contract and the exclusions of its NASpI surcharge."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.fixed_term.inputs import (
    FixedTerm,
    NaspiExclusion,
)
from italian_payroll_engine.errors import InvalidInputError


def test_facts_default_to_unknown() -> None:
    """Renewals and exclusion are unknown unless stated."""
    contract = FixedTerm()

    assert (contract.renewals, contract.naspi_exclusion) == (None, None)
    assert contract.type == "fixed_term"
    assert contract.planned_months is None
    assert FixedTerm(planned_months=1).planned_months == 1


def test_exclusion_is_parsed_from_its_value() -> None:
    """The string value of an exclusion is stored as the member."""
    contract = FixedTerm(renewals=3, naspi_exclusion="replacement")  # type: ignore[arg-type]

    assert contract.naspi_exclusion is NaspiExclusion.REPLACEMENT
    assert contract.renewals == 3


@pytest.mark.parametrize(
    ("fields", "field", "feature"),
    [
        ({"renewals": -1}, "renewals", "contract_type"),
        ({"renewals": True}, "renewals", "contract_type"),
        ({"naspi_exclusion": "apprentice"}, "naspi_exclusion", "contract_type"),
        ({"planned_months": 0}, "planned_months", "sickness"),
        ({"planned_months": "9"}, "planned_months", "sickness"),
        ({"peak_period": 1}, "peak_period", "contract_type"),
        ({"entry_pay": 1}, "entry_pay", "contract_type"),
    ],
)
def test_rejects_invalid_facts(
    fields: dict[str, object], field: str, feature: str
) -> None:
    """Invalid facts identify their field and the affected capability."""
    with pytest.raises(InvalidInputError) as error:
        FixedTerm(**fields)  # type: ignore[arg-type]
    assert (error.value.field, error.value.feature) == (f"FixedTerm.{field}", feature)


@pytest.mark.parametrize(
    ("exclusion", "surcharge", "increase"),
    [
        (NaspiExclusion.NONE, False, False),
        (NaspiExclusion.RESEARCH, False, True),
        (NaspiExclusion.REPLACEMENT, True, True),
        (NaspiExclusion.SEASONAL, True, True),
        (NaspiExclusion.PUBLIC_ADMINISTRATION, True, True),
        (NaspiExclusion.SHORT_SERVICE, True, True),
    ],
)
def test_what_each_exclusion_removes(
    exclusion: NaspiExclusion, *, surcharge: bool, increase: bool
) -> None:
    """L. 92/2012 art. 2 c. 29 removes the whole surcharge, and so its increase.

    D.L. 87/2018 art. 1 c. 3 keeps the 1.4% of research contracts and
    removes only the renewal increase of its art. 3 c. 2.
    """
    assert exclusion.excludes_surcharge is surcharge
    assert exclusion.excludes_renewal_increase is increase


def test_the_term_is_a_date() -> None:
    """The agreed term is stored, and a value that is not a date is refused."""
    assert FixedTerm().term_ends_on is None
    assert FixedTerm(term_ends_on=date(2026, 9, 30)).term_ends_on == date(2026, 9, 30)
    with pytest.raises(InvalidInputError, match=r"FixedTerm\.term_ends_on") as error:
        FixedTerm(term_ends_on="2026-09-30")  # type: ignore[arg-type]
    assert (error.value.field, error.value.feature) == (
        "FixedTerm.term_ends_on",
        "termination_notice",
    )


def test_the_first_term_is_optional_and_a_date() -> None:
    """``None`` is a term never extended."""
    assert FixedTerm().first_term_ends_on is None
    first = FixedTerm(first_term_ends_on=date(2026, 2, 28))
    assert first.first_term_ends_on == date(2026, 2, 28)
    with pytest.raises(
        InvalidInputError, match=r"FixedTerm\.first_term_ends_on"
    ) as error:
        FixedTerm(first_term_ends_on="2026-02-28")  # type: ignore[arg-type]
    assert (error.value.field, error.value.feature) == (
        "FixedTerm.first_term_ends_on",
        "health_fund",
    )


def test_paid_as_permanent_is_a_bool() -> None:
    """Off unless stated; ``None`` is refused."""
    assert FixedTerm().paid_as_permanent is False
    assert FixedTerm(paid_as_permanent=True).paid_as_permanent is True
    with pytest.raises(InvalidInputError, match=r"FixedTerm\.paid_as_permanent"):
        FixedTerm(paid_as_permanent=None)  # type: ignore[arg-type]
