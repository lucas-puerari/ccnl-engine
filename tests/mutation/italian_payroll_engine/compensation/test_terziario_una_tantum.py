"""The una tantum of the Terziario Confesercenti renewal of 22 March 2024 (p. 50).

"suddivisibile in 15 quote mensili [...] nel periodo che va dal 1° gennaio
2022 al 31 marzo 2023", paid "la prima rata [...] con la retribuzione di
luglio 2024, la seconda rata [...] con la retribuzione di luglio 2025";
per installment level IV 175,00, VI 141,95, VII 121,53, V 158,11, the
operatori di vendita "I categoria € 165,20" and "II categoria € 138,69".
The apprentices take it "riproporzionata in base al trattamento economico"
(art. 53 of the Testo Unico: two levels below the destination in the first
half, one in the second, VII in the first half of a level VI programme);
it is "ridotto proporzionalmente per i casi di assenze o aspettative non
retribuite, part-time, sospensioni e/o riduzioni dell'orario" of the
period, which the caller states as full-time months lost.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.apprenticeship.rules import apprentice_pay_level
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.decisions import _status
from italian_payroll_engine.compensation.una_tantum.rules import (
    reductions_missing,
    una_tantum_events,
)
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_TERZIARIO = load_ccnl("terziario-confesercenti")
_ALWAYS = date(2020, 1, 1)


def _request(
    hired: date = _ALWAYS,
    year: int = 2024,
    level: str = "IV",
    reduced: Decimal | None = Decimal(0),
    contract: Permanent | Apprentice | None = None,
    hours: int | None = None,
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=year, month=7),
            payment_date=date(year, 7, 27),
            level_code=level,
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            employment_period=EmploymentPeriod(hired),
            weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=contract or Permanent(),
            category=None,
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=reduced,
        ),
    )


def _paid(request: PeriodCalculationRequest, ccnl: CCNL = _TERZIARIO) -> Decimal:
    events, _ = una_tantum_events(request, ccnl, RunKind.REGULAR)
    return sum((e.amount for e in events), Decimal(0))


def test_a_worker_of_the_whole_period_takes_both_installments() -> None:
    """175.00 in July 2024 and July 2025."""
    assert (_paid(_request()), _paid(_request(year=2025))) == (
        Decimal("175.00"),
        Decimal("175.00"),
    )


def test_a_hire_of_january_2023_takes_three_fifteenths() -> None:
    """January to March 2023: 3 of 15 months, 175 x 3 / 15 = 35.00."""
    assert _paid(_request(date(2023, 1, 1))) == Decimal("35.00")


def test_a_hire_after_signature_takes_nothing() -> None:
    """Not in force on 22 March 2024."""
    assert _paid(_request(date(2024, 4, 1))) == 0


@pytest.mark.parametrize(
    ("level", "amount"), [("OV1", Decimal("165.20")), ("OV2", Decimal("138.69"))]
)
def test_the_operatori_di_vendita_take_their_rows(level: str, amount: Decimal) -> None:
    """I categoria 165.20 and II categoria 138.69, not the ordinary I and II."""
    assert _paid(_request(level=level)) == amount


def test_the_months_lost_come_off_the_fifteen() -> None:
    """Six months at half time lose 3: 175 x (15 - 3) / 15 = 140.00."""
    assert _paid(_request(reduced=Decimal(3))) == Decimal("140.00")


def test_a_fraction_of_a_month_lost_is_a_fraction_of_a_quota() -> None:
    """Half a month of unpaid leave: 175 x 14.5 / 15 = 169.1666... = 169.17."""
    assert _paid(_request(reduced=Decimal("0.5"))) == Decimal("169.17")


def test_the_hours_of_the_run_do_not_reduce_it() -> None:
    """Half time in July 2024, full time over the period: 175.00, not 87.50."""
    assert _paid(_request(hours=20)) == Decimal("175.00")


def test_more_months_lost_than_served_pay_nothing() -> None:
    """Hired January 2023, 3 months served, 4 lost: max(0, 3 - 4) = 0."""
    request = _request(date(2023, 1, 1), reduced=Decimal(4))
    assert una_tantum_events(request, _TERZIARIO, RunKind.REGULAR)[0] == ()


def test_without_the_months_lost_it_pays_none_and_is_incomplete() -> None:
    """Unknown reductions: no amount, an incomplete decision."""
    request = _request(reduced=None)
    events, met = una_tantum_events(request, _TERZIARIO, RunKind.REGULAR)

    assert events == ()
    assert reductions_missing(request, met)
    assert _status(request, met) == (
        CalculationStatus.INCOMPLETE,
        "una_tantum_reduced_months_missing",
    )
    assert _status(_request(), met) == (CalculationStatus.FINAL, None)


def test_an_una_tantum_without_reductions_needs_no_months() -> None:
    """The flag off: the hours of the run reduce it, no input needed."""
    una = _TERZIARIO.parameters.una_tantum[0].model_copy(
        update={"period_reductions": False}
    )
    request = _request(reduced=None, hours=20)
    ccnl = _TERZIARIO.model_copy(
        update={
            "parameters": _TERZIARIO.parameters.model_copy(
                update={"una_tantum": (una,)}
            )
        }
    )

    assert _paid(request, ccnl) == Decimal("87.50")
    assert not reductions_missing(request, (una,))


@pytest.mark.parametrize(
    ("apprentice", "level", "amount"),
    [
        (Apprentice(months_elapsed=10, track="standard"), "IV", Decimal("141.95")),
        (Apprentice(months_elapsed=20, track="standard"), "IV", Decimal("158.11")),
        (Apprentice(months_elapsed=5, track="sesto-livello"), "VI", Decimal("121.53")),
    ],
)
def test_an_apprentice_takes_the_amount_of_the_level_paid(
    apprentice: Apprentice, level: str, amount: Decimal
) -> None:
    """The installment of the level art. 53 pays in the run.

    Destination IV: month 10 paid at VI (141.95), month 20 at V (158.11);
    destination VI, month 5, at VII (121.53).
    """
    assert _paid(_request(level=level, contract=apprentice)) == amount


def test_an_apprentice_takes_the_destination_without_the_flag() -> None:
    """Flag off: the amount of the destination IV, 175.00."""
    una = _TERZIARIO.parameters.una_tantum[0].model_copy(
        update={"apprentice_pay_level": False}
    )
    ccnl = _TERZIARIO.model_copy(
        update={
            "parameters": _TERZIARIO.parameters.model_copy(
                update={"una_tantum": (una,)}
            )
        }
    )
    request = _request(contract=Apprentice(months_elapsed=10))
    assert _paid(request, ccnl) == Decimal("175.00")


def test_a_dual_apprentice_is_not_read_on_a_track() -> None:
    """A first-level dual programme has no level below: the destination row."""
    request = _request(
        contract=Apprentice(
            months_elapsed=10, programme=ApprenticeshipProgramme.FIRST_LEVEL
        )
    )
    assert _paid(request) == Decimal("175.00")


def test_a_percentage_track_pays_at_the_destination_level() -> None:
    """A percentage track lowers the pay, not the level."""
    ccnl = load_ccnl("agenzie-viaggio-fiavet")
    track = next(t for t in ccnl.apprenticeship if t.name == "standard")
    level = track.destination_levels[0]
    assert apprentice_pay_level(ccnl, level, Apprentice(months_elapsed=1)) == level


def _input(reduced: Decimal | None) -> PeriodInput:
    return PeriodInput(
        run=PayrollRun.regular(year=2026, month=7),
        payment_date=date(2026, 7, 27),
        employment=Employment(
            ccnl_id="terziario-confesercenti",
            level_code="IV",
            seniority=new_hire(2020),
            contract_type=Permanent(),
            una_tantum_reduced_months=reduced,
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(regione="IT-25", comune_belfiore="A005"),
    )


def test_the_employment_states_the_months_lost_to_the_run() -> None:
    """Employment.una_tantum_reduced_months reaches the request; negative is refused."""
    request = _input(Decimal("2.5")).calculation_request()
    assert request.una_tantum_reduced_months == Decimal("2.5")
    with pytest.raises(InvalidInputError):
        _input(Decimal(-1))
