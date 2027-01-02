"""Pension terms selected and adjusted for the facts of a run."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pension_fund.decision.services import (
    pension_terms,
    with_run_pay,
)
from italian_payroll_engine.pension_fund.inputs import (
    PaidAbsenceCashShares,
    PensionFundEnrolment,
)
from italian_payroll_engine.run.models import PayrollRun
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def test_espero_terms_follow_confirmed_cash_suspension() -> None:
    """The elected shares stop while the notional TFR destination remains."""
    ctx = run_context(
        "istruzione-ricerca-aran",
        "DOCENTE_SECONDARIA",
        pension_fund=PensionFundEnrolment(
            "ESPERO",
            Decimal("0.01"),
            True,
            cash_suspended=True,
        ),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.cash_suspended
    assert terms.tfr_to_fund
    assert terms.tfr_notional
    assert (terms.employee_rate, terms.employer_rate, terms.enrolled_monthly) == (
        Decimal(0),
        Decimal(0),
        Decimal(0),
    )


def test_espero_carry_is_only_applied_to_the_regular_run() -> None:
    """March carries the two confirmed shares; a March extra run rejects them."""
    shares = PaidAbsenceCashShares(Decimal("10.01"), Decimal("20.02"))
    enrolment = PensionFundEnrolment(
        "ESPERO",
        Decimal("0.01"),
        True,
        paid_absence_cash_shares=shares,
    )
    ctx = run_context(
        "istruzione-ricerca-aran", "DOCENTE_SECONDARIA", pension_fund=enrolment
    )
    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.carried_shares == shares
    assert terms.tfr_to_fund
    assert terms.tfr_notional

    extra = run_context(
        "istruzione-ricerca-aran",
        "DOCENTE_SECONDARIA",
        pension_fund=enrolment,
        run=PayrollRun.thirteenth(2026, 3),
    )
    with pytest.raises(
        InvalidInputError, match="regular run and a documented fund rule"
    ):
        pension_terms(extra, Decimal(0))


def test_byblos_uses_the_erc_holder_rate() -> None:
    """Byblos sets 1.4% for a worker with a positive ERC, not the ordinary 1.9%."""
    ctx = run_context(
        "grafica-editoria-aieg",
        "C1",
        erc_amount=Decimal("412.50"),
        pension_fund=PensionFundEnrolment("BYBLOS", Decimal("0.01"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.employer_rate == Decimal("0.014")


def test_fonte_uses_the_apprentice_rate() -> None:
    """Fon.Te. sets a 1.05% employer rate for apprentices in commerce in 2026."""
    ctx = run_context(
        "commercio-confcommercio",
        "4",
        contract_type=Apprentice(2, track="livelli_2_5"),
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.0055"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.employer_rate == Decimal("0.0105")


def test_previambiente_uses_the_historical_base_of_the_requested_level() -> None:
    """Multiservizi ANIP freezes the level 2 fund base at EUR 893.30."""
    ctx = run_context(
        "multiservizi-anip",
        "2",
        pension_fund=PensionFundEnrolment("PREVIAMBIENTE", Decimal("0.01"), False),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.fixed_level_base == Decimal("893.30")


def test_priamo_adds_epa_and_superminimo_to_the_contractual_minimum() -> None:
    """Logistica art. 50: for level 3, EUR 1916.84 + 30 EPA + 50 superminimo."""
    ctx = run_context(
        "logistica-trasporto-confetra",
        "3",
        individual_elements=(IndividualElement("superminimo", Decimal(50)),),
        pension_fund=PensionFundEnrolment("PRIAMO", Decimal("0.01"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.minimum_base == Decimal("1996.84")


@pytest.fixture
def paid_month_context() -> RunContext:
    """Build a regular month with a declared Previambiente conventional base.

    Returns:
        The run context before event pay is applied.
    """
    return run_context(
        "igiene-ambientale-utilitalia",
        "Q",
        pension_fund=PensionFundEnrolment(
            "PREVIAMBIENTE",
            Decimal("0.013"),
            True,
            conventional_base=Decimal("2077.84"),
        ),
    )


def test_the_conventional_base_is_scaled_by_the_paid_share(
    paid_month_context: RunContext,
) -> None:
    """Previambiente art. 65 c. 8: half pay takes half the EUR 2077.84 base."""
    terms = pension_terms(paid_month_context, -paid_month_context.regular_gross / 2)

    assert terms is not None
    assert terms.paid_share == Decimal("0.5")
    assert terms.conventional_base == Decimal("1038.92")


def test_the_fixed_amount_is_scaled_by_the_paid_share_and_rounded(
    paid_month_context: RunContext,
) -> None:
    """Previambiente art. 65 c. 8: EUR 22 / 16 = 1.375, rounded to 1.38."""
    terms = pension_terms(
        paid_month_context, -paid_month_context.regular_gross * Decimal(15) / 16
    )

    assert terms is not None
    assert terms.enrolled_monthly == Decimal("1.38")


@pytest.mark.parametrize(
    ("employee_rate", "expected"),
    [
        pytest.param("0.0135", "21.09", id="fixed-plus-converted"),
        pytest.param("0", "9.59", id="tfr-only-keeps-converted"),
    ],
)
def test_fopen_prorates_the_fixed_amount_due_for_the_membership(
    employee_rate: str, expected: str
) -> None:
    """Elettrici arts. 15, 39, 46: half of EUR 23 + 19.18, or half of 19.18 alone."""
    hired = date(2025, 2, 1)
    ctx = run_context(
        "elettrico-elettricita-futura",
        "BS",
        weekly_hours=WeeklyHours(Decimal(19)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=PensionFundEnrolment("FOPEN", Decimal(employee_rate), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.enrolled_monthly == Decimal(expected)


def test_fonte_of_the_bakeries_is_on_the_tabellare() -> None:
    """March 2026, A2: 1,883.17 less the indennità speciale of 82.63."""
    ctx = run_context(
        "panificazione-artigianato-confartigianato",
        "A2",
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.01"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert round(terms.minimum_base, 10) == Decimal("1800.54")


def test_a_rate_that_holds_every_institute_leaves_nothing_out() -> None:
    """The hour of a relief baker is not made of the base salary of the level."""
    ctx = run_context(
        "panificazione-artigianato-confartigianato",
        "A2",
        month=5,
        roles=frozenset({"turnista_panettiere"}),
        ordinary_hours_worked=ContributableHours(Decimal(40)),
        pension_fund=PensionFundEnrolment("FONTE", Decimal("0.01"), True),
    )

    terms = pension_terms(ctx, Decimal(0))

    assert terms is not None
    assert terms.minimum_base == Decimal("583.97")


def _run_totals(lost: str, arrears: str) -> _EventTotals:
    """Return the totals of a run whose events move only the TFR base.

    Returns:
        The totals with the two amounts stated.
    """
    zero = Decimal(0)
    return _EventTotals(
        inps_base=zero,
        tfr_base=zero,
        irpef_base=zero,
        fringe_value=zero,
        fringe_inps=zero,
        fringe_irpef=zero,
        substitute_base=zero,
        tfr_lost=Decimal(lost),
        tfr_arrears=Decimal(arrears),
    )


@pytest.mark.parametrize(
    ("lost", "arrears", "base"),
    [("0", "0", "3385.54"), ("688.67", "10", "2706.87")],
    ids=["whole", "absence-and-arrears"],
)
def test_espero_follows_the_pay_of_the_last_month(
    lost: str, arrears: str, base: str
) -> None:
    """AFAM teacher leaving in March: month, three twelfths, absence and arrears.

    2,523.41 + 231.28 = 2,754.69 and 630.85 of thirteenth; the absence takes
    688.67 of the 2,754.69, arrears add 10.
    """
    ctx = run_context(
        "afam-aran",
        "DOCENTE_PRIMA_FASCIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31)),
        pension_fund=PensionFundEnrolment("ESPERO", Decimal("0.01"), True),
    )

    terms = with_run_pay(
        ctx, _run_totals(lost, arrears), pension_terms(ctx, Decimal(0)), ()
    )

    assert terms is not None
    assert money(terms.minimum_base) == Decimal(base)


def test_other_funds_keep_the_minimum_whatever_the_events() -> None:
    """Priamo does not follow the events; no fund has no terms to change."""
    ctx = run_context(
        "logistica-trasporto-confetra",
        "3",
        pension_fund=PensionFundEnrolment("PRIAMO", Decimal("0.01"), True),
    )
    terms = pension_terms(ctx, Decimal(0))
    totals = _run_totals("100", "0")

    assert with_run_pay(ctx, totals, terms, ()) is terms
    assert with_run_pay(ctx, totals, None, ()) is None


def test_espero_takes_the_chain_of_each_settled_window() -> None:
    """A window paid at its own chain: twice the March one gives 1,261.71.

    2,754.69 of the month and three twelfths of 2 x 2,523.41 = 1,261.71.
    """
    ctx = run_context(
        "afam-aran",
        "DOCENTE_PRIMA_FASCIA",
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31)),
        pension_fund=PensionFundEnrolment("ESPERO", Decimal("0.01"), True),
    )

    terms = with_run_pay(
        ctx,
        _run_totals("0", "0"),
        pension_terms(ctx, Decimal(0)),
        (ctx.ratei_chain.scaled(Decimal(2)),),
    )

    assert terms is not None
    assert money(terms.minimum_base) == Decimal("4016.40")
