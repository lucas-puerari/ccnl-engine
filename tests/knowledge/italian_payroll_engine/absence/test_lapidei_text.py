"""Lapidei signed arts. 10, 12, 66, 73, 84, 85 and 96 and 2013 renewal."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    AbsenceEvent,
    PieceworkEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_AGREEMENT = "lapidei-industria"
_MARCH = date(2026, 3, 9)
_EMPLOYMENT = EmploymentPeriod(date(2026, 1, 1), None)
pytestmark = pytest.mark.census("lapidei-industria")


def _training(end: date) -> Apprentice:
    """Set up the final months at the qualified grade C.

    Returns:
        The apprentice with the supplied training end date.
    """
    return Apprentice(
        32,
        track="professionalizzante_c_as",
        training_ends_on=end,
        hired_on_unemployment_benefit=False,
    )


@pytest.mark.parametrize(
    ("category", "roles", "contract", "top_up"),
    [
        pytest.param(
            WorkerCategory.OPERAIO, frozenset(), Permanent(), "38.98", id="operaio"
        ),
        pytest.param(
            WorkerCategory.OPERAIO,
            frozenset({"intermedio"}),
            Permanent(),
            "38.98",
            id="intermedio",
        ),
        pytest.param(
            WorkerCategory.IMPIEGATO, frozenset(), Permanent(), "38.98", id="impiegato"
        ),
        pytest.param(
            WorkerCategory.OPERAIO,
            frozenset(),
            _training(date(2026, 4, 30)),
            "41.05",
            id="apprentice",
        ),
    ],
)
def test_injury(
    category: WorkerCategory,
    roles: frozenset[str],
    contract: Apprentice | Permanent,
    top_up: str,
) -> None:
    """Arts. 73/85/96, pp. 49/53/58: 3 x 2,111.34 x 8/174 = 291.22.

    INAIL = 2,111.34/174 x 40/6 x 13/12 x 60% = 52.58, paid directly.
    Gross top-up: 97.07 - 52.58 / .9051 (or / .9386 for the apprentice).
    """
    result = commercio_run(
        WorkInjuryEvent(_MARCH, date(2026, 3, 13)),
        ccnl_id=_AGREEMENT,
        level_code="C",
        category=category,
        roles=roles,
        contract_type=contract,
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal("291.22")
    assert decision.inputs["indemnity"] == Decimal("52.58")
    assert decision.inputs["indemnity_advanced"] == "no"
    assert decision.inputs["integration"] == Decimal(top_up)


def test_inail_advance_if_declared() -> None:
    """Art. 74 p. 49: eligible employer advances EUR 52.58 through payroll.

    Employer costs remain EUR 291.22 waiting plus EUR 38.98 top-up.
    """
    result = commercio_run(
        WorkInjuryEvent(_MARCH, date(2026, 3, 13)),
        ccnl_id=_AGREEMENT,
        level_code="C",
        month=3,
        category=WorkerCategory.OPERAIO,
        roles=frozenset({"operai_inail_advance_confirmed"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal("38.98")
    assert decision.amount == Decimal("382.78")


def test_hourly_absence() -> None:
    """Arts. 10 and 12 p. 21: standard C day deducts 2,111.34 x 8/174."""
    result = commercio_run(
        AbsenceEvent(_MARCH, Decimal(8), end_date=_MARCH, working_days=1),
        ccnl_id=_AGREEMENT,
        level_code="C",
        employment_period=_EMPLOYMENT,
    )
    assert result.unpaid_absence_deduction == Decimal("97.07")


def test_piecework() -> None:
    """Art. 66 pp. 46-47: 1,582.64 table minimum x 8/174 x 15% = 10.91."""
    result = commercio_run(
        PieceworkEvent(_MARCH, Decimal(8), Decimal(0)),
        ccnl_id=_AGREEMENT,
        level_code="C",
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "piecework"]
    assert decision.amount == Decimal("10.91")


def test_confirmed_apprentice_cap() -> None:
    """2013 renewal p. 35: 2,111.34 x .9051/.9386 gives EUR 2,035.98.

    Employee deductions of EUR 125.01 leave EUR 1,910.97, the same
    as EUR 2,111.34 minus EUR 200.37 at the usual 9.49% before tax.
    """
    result = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="C",
        contract_type=_training(date(2026, 2, 28)),
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    assert result.period_gross == Decimal("2035.98")


def test_intermediate_sickness() -> None:
    """Art. 84 p. 53: 1 February to 31 July is 181 days but six months.

    Uninsured intermedio: all July EUR 2,191.34 are restored at 100%,
    including the last day; no assumed INPS deduction.
    """
    result = commercio_run(
        SicknessEpisode("s", date(2026, 2, 1), date(2026, 7, 31)),
        ccnl_id=_AGREEMENT,
        level_code="C",
        month=7,
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({"intermedio"}),
        employment_period=_EMPLOYMENT,
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]
    assert decision.inputs["band_full_pay_days"] == Decimal(181)
    assert decision.inputs["inps_indemnity"] == Decimal(0)
    assert decision.inputs["employer_integration"] == Decimal("2191.34")
