"""The monthly pay of the notice counts each element in the months that pay it.

Art. 2121 c. 1 c.c.: the year's pay over twelve.  An element of twelve months,
or an EDR paid in the 13th and not in the 14th, has no rateo of the months it
is left out of.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.compensation.element.indemnity.rules import (
    extra_months_unpaid,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2023, 1, 1)
_ACT = date(2026, 3, 10)
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_CENT = Decimal("0.01")
_REASONS = {
    "fixed_term_end_indemnity_due",
    "notice_indemnity_due",
    "notice_withheld_from_worker",
}


def _allowance(months: int | None, **flags: object) -> Allowance:
    return Allowance.model_validate({
        "code": "A",
        "description": "a",
        "monthly": {
            "periods": [
                {"valid_from": "2020-01-01", "valid_until": None, "value": "1.00"}
            ]
        },
        "months_per_year": months,
        **flags,
    })


def _chain(
    *allowances: tuple[Allowance, str], excluded: frozenset[int] = frozenset()
) -> MonthlyPayChain:
    return MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(30),
        allowances=tuple((a, Decimal(v)) for a, v in allowances),
        seniority_excluded_from=excluded,
    )


@pytest.mark.parametrize(
    ("months", "payments", "unpaid"),
    [
        (None, "14", "0"),
        (14, "14", "0"),
        (13, "14", "10"),
        (12, "14", "20"),
        (12, "13.5", "15"),
        # Never more than the payments of the CCNL.
        (14, "13", "0"),
    ],
)
def test_an_allowance_is_missing_from_the_months_that_do_not_pay_it(
    months: int | None, payments: str, unpaid: str
) -> None:
    """10 EUR a month, for each payment of the CCNL beyond its own."""
    chain = _chain((_allowance(months), "10"))

    assert extra_months_unpaid(chain, Decimal(payments)) == Decimal(unpaid)


def test_what_is_out_of_the_base_is_not_taken_off_it() -> None:
    """An element in kind or not indemnity-relevant is not in the monthly pay."""
    chain = _chain(
        (_allowance(12, in_kind=True), "10"),
        (_allowance(12, indemnity_relevant=False), "10"),
        (_allowance(12), "7"),
        (_allowance(13), "5"),
    )

    assert extra_months_unpaid(chain, Decimal(14)) == Decimal(2 * 7 + 5)


@pytest.mark.parametrize(
    ("excluded", "payments", "unpaid"),
    [
        ({14}, "14", "30"),
        ({14}, "13.5", "15"),
        ({14}, "13", "0"),
        ({14}, "12", "0"),
        ({13}, "14", "30"),
        ({13, 14}, "14", "60"),
    ],
)
def test_the_seniority_is_missing_from_the_months_it_does_not_enter(
    excluded: set[int], payments: str, unpaid: str
) -> None:
    """30 EUR of seniority for each extra month that leaves it out."""
    chain = _chain(excluded=frozenset(excluded))

    assert extra_months_unpaid(chain, Decimal(payments)) == Decimal(unpaid)


def _ended(
    ccnl: str,
    level: str,
    *,
    cause: TerminationCause = _D,
    role: str | None = None,
    contract: Permanent | FixedTerm | None = None,
    hired: date = _HIRED,
    withheld: bool | None = None,
    elements: tuple[IndividualElement, ...] = (),
) -> tuple[str, Decimal | None, Decimal]:
    """Run the last month of an employment that ended without notice.

    Returns:
        The reason, the amount and the monthly pay of the decision.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                roles=None if role is None else frozenset({role}),
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    _ACT,
                    cause,
                    just_cause=None if cause is TerminationCause.DEATH else False,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                individual_elements=elements,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(_ACT, withheld_from_worker=withheld),),
                ordinary_hours_worked=ContributableHours(Decimal(56)),
            ),
        )
    )
    (found,) = (
        d
        for d in result.decisions
        if d.reason_code in _REASONS and "monthly_pay" in d.inputs
    )
    monthly = found.inputs["monthly_pay"]
    assert isinstance(monthly, Decimal)
    return found.reason_code, found.amount, monthly.quantize(_CENT)


@pytest.mark.parametrize(
    ("ccnl", "level", "role", "monthly", "amount"),
    [
        # EDR in the 13th, not in the 14th: ((825.28 + 10.58 + 510.89) * 14
        # + 10.32 * 13) / 12 = 1582.39; 15 days, half a month.
        ("aziende-termali-federterme", "6", None, "1582.39", "791.19"),
        # Comparto on twelve months: (1724.21 * 13 + 22.68 * 12) / 12 =
        # 1890.57; two months (art. 39 c. 9 names it beside the rateo).
        ("funzioni-locali-aran", "OPERATORI", None, "1890.57", "3781.15"),
        # A role's allowance on twelve months: (2664.62 + 33.05) * 14 / 12 +
        # 250.00 = 3397.28; 60 days, two months.
        (
            "agenti-immobiliari-fiaip",
            "Q",
            "responsabile_unita",
            "3397.28",
            "6794.56",
        ),
        # The EDR of 18 May 2021 "non avrà incidenza su alcun istituto
        # contrattuale" (p. 83): (1971.61 + 24.79 + 50.00) * 14 / 12 =
        # 2387.47; 20 days.
        (
            "logistica-trasporto-confetra-viaggiante",
            "C3",
            None,
            "2387.47",
            "1591.64",
        ),
        # Every element in the 13th and the 14th: (1257.46 + 20.66 + 524.22)
        # * 14 / 12 = 2102.73; 20 days.
        ("commercio-confcommercio", "4", None, "2102.73", "1401.82"),
    ],
)
def test_a_dismissal_pays_each_element_in_its_own_months(
    ccnl: str, level: str, role: str | None, monthly: str, amount: str
) -> None:
    """Dismissed on 10 March 2026, three years of service, no notice."""
    assert _ended(ccnl, level, role=role) == (
        "notice_indemnity_due",
        Decimal(amount),
        Decimal(monthly),
    )


def test_a_yearly_premium_counts_one_twelfth_a_month() -> None:
    """Contoterzismo level 6, sixteen years: a premium of 180.00 a year.

    (1443.70 * 14 + 180.00 * 1) / 12 = 1699.32 (art. 20 bis, "un premio
    annuo").
    """
    found = _ended("contoterzismo-caiagromec", "6", hired=date(2010, 1, 1))

    assert found[2] == Decimal("1699.32")


def test_the_worker_owes_the_same_monthly_pay() -> None:
    """Termali level 6 resigns without notice: the pay of a dismissal."""
    reason, _, monthly = _ended(
        "aziende-termali-federterme", "6", cause=_R, withheld=True
    )

    assert (reason, monthly) == ("notice_withheld_from_worker", Decimal("1582.39"))


def test_the_heirs_receive_the_same_monthly_pay() -> None:
    """Art. 2122 c.c.: at a death the indemnity is that of art. 2118."""
    reason, amount, monthly = _ended(
        "aziende-termali-federterme", "6", cause=TerminationCause.DEATH
    )

    assert (reason, amount, monthly) == (
        "notice_indemnity_due",
        Decimal("791.19"),
        Decimal("1582.39"),
    )


def test_the_pay_left_to_the_term_counts_the_same_months() -> None:
    """FIPE level 4, dismissed on 10 March, term 10 April: one month left.

    An individual element of 100.00 the parties leave out of the extra
    months: 1652.69 * 14 / 12 + 100.00 = 2028.14 (art. 97 c. 1).
    """
    found = _ended(
        "pubblici-esercizi-fipe-angem",
        "4",
        contract=FixedTerm(renewals=0, term_ends_on=date(2026, 4, 10)),
        hired=date(2026, 2, 1),
        elements=(IndividualElement("ad_personam", Decimal(100), extra_months=False),),
    )

    assert found == (
        "fixed_term_end_indemnity_due",
        Decimal("2028.14"),
        Decimal("2028.14"),
    )
