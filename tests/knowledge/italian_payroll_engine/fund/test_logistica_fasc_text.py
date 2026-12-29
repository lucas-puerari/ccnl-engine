"""Logistica art. 66, the FASC of the staff of a terziario firm (pp. 90-91).

Testo unico of 25 September 2025 (PDF 99d743d09249), read on the page image:

- c. 1: "impiegati e [...] quadri dipendenti da aziende inquadrate, agli effetti
  contributivi, nel settore terziario";
- c. 2: on the "retribuzione globale mensile di fatto", the 13th and the 14th;
- c. 5: 2.5% of the worker and 3.1% of the firm;
- "Nota a verbale della Fai": the 0.6% "a titolo di adesione associativa,
  previsto dal comma 5 [...] non è dovuto dalle imprese associate alla FAI";
- c. 6: not in the probation, then "con decorrenza dalla data di assunzione".

Art. 50 c. 2 (p. 63) gives the 1% of the firm to Priamo "per il personale
dipendente non tenuto al versamento al FASC".

The fund (fasc.it, "Trattamento Fiscale"): the worker share is in the INPS base
and out of the income; that of the firm is out of both.  Apprentices and fixed
terms up to three months are not enrolled.

Level 3 in June 2026 is 1,946.84 of minimo and EPA, the EDR of 9.70 out:
48.67 and 60.35 (48.67 for a member of the FAI); the tax falls by 142.17 - 130.60 =
11.57, the net by 37.10.
With 100.00 of superminimo, 2,046.84: 51.17 and 63.45.
Hired on 16 April with a probation to 31 May, June charges half of April and
May too: 1,946.84 x 2.5 = 4,867.10, 121.68 and 150.88.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = EmploymentPeriod(date(2025, 1, 1), None)
_JUNE = PayrollRun.regular(2026, 6)
_ARREARS = "contractual_fund_probation_arrears"


def _run(
    run: PayrollRun = _JUNE,
    *,
    sector: TaxSector = TaxSector.TERZIARIO,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    contract: Permanent | FixedTerm | Apprentice | None = None,
    period: EmploymentPeriod = _HIRED,
    legacy: bool = False,
    elements: tuple[IndividualElement, ...] = (),
    pension: PensionFundEnrolment | None = None,
    options: dict[str, str] | None = None,
) -> PeriodResult:
    """Run a level 3 of a firm of ``sector``.

    Returns:
        The result of the run.
    """
    start = period.started_on
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra",
                roles=frozenset(),
                level_code="3",
                category=category,
                contract_type=contract or Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=pension or NoPensionFund(),
                tfr_treasury_fund=False,
                individual_elements=elements,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                inps_sector=sector,
                legacy_section_applicable=legacy,
                options=options or {},
            ),
        )
    )


def _fasc(result: PeriodResult) -> tuple[Decimal | None, Decimal | None]:
    """Return the shares of the worker and of the firm.

    Returns:
        The two amounts, ``None`` where none is posted.
    """
    items = {i.item_id: i.amount for i in result.pay_items if "fasc" in i.item_id}
    ends = {key.rsplit("_", 1)[1]: amount for key, amount in items.items()}
    return ends.get("emp"), ends.get("er")


def _shares(worker: str, firm: str) -> tuple[Decimal, Decimal]:
    return Decimal(worker), Decimal(firm)


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_staff_of_a_terziario_firm() -> None:
    """48.67 and 60.35 on the month; the superminimo enters the base."""
    extra = IndividualElement("superminimo", Decimal(100), absorbable=False)

    assert _fasc(_run()) == _shares("48.67", "60.35")
    assert _fasc(_run(elements=(extra,))) == _shares("51.17", "63.45")


@pytest.mark.census("logistica-trasporto-confetra")
def test_a_member_of_the_fai_does_not_owe_the_association_share() -> None:
    """3.1 less 0.6 is 2.5%: 48.67, 11.68 less; not stated, 60.35 with a notice."""
    code, unstated = "fund_association_share", _run()
    member, other = (_run(options={code: c}) for c in ("not_due", "due"))
    notices = [
        [i.blocks for i in r.issues if i.code.endswith("association_share_unstated")]
        for r in (unstated, member, other)
    ]

    assert _fasc(member) == _shares("48.67", "48.67")
    assert _fasc(other) == _fasc(unstated) == _shares("48.67", "60.35")
    assert member.period_net == other.period_net
    assert notices == [[False], [], []]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_extra_month() -> None:
    """The thirteenth of a whole year, on the same 1,946.84."""
    assert _fasc(_run(PayrollRun.thirteenth(2026, 12))) == _shares("48.67", "60.35")


@pytest.mark.census("logistica-trasporto-confetra")
def test_who_is_out() -> None:
    """Another INPS sector, the operai, the section two, apprentices, short terms."""
    short = EmploymentPeriod(date(2026, 5, 1), date(2026, 7, 31))
    longer = EmploymentPeriod(date(2026, 5, 1), date(2026, 8, 31))
    none = (None, None)

    assert _fasc(_run(sector=TaxSector.INDUSTRIA)) == none
    assert _fasc(_run(category=WorkerCategory.OPERAIO)) == none
    assert _fasc(_run(legacy=True)) == none
    assert _fasc(_run(contract=Apprentice(12, track="standard"))) == none
    assert _fasc(_run(contract=FixedTerm(), period=short)) == none
    assert _fasc(_run(contract=FixedTerm(), period=longer)) == _shares("48.67", "60.35")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_months_of_the_probation() -> None:
    """Nothing in May; June charges the half of April and May, with a notice."""
    hired = EmploymentPeriod(date(2026, 4, 16), None, probation_until=date(2026, 5, 31))
    june = _run(period=hired)

    assert _fasc(_run(PayrollRun.regular(2026, 5), period=hired)) == (None, None)
    assert _fasc(june) == _shares("121.68", "150.88")
    assert next(i for i in june.issues if i.code == _ARREARS).blocks is False
    assert _ARREARS not in {i.code for i in _run().issues}


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_worker_share_is_deducted_from_the_income_alone() -> None:
    """The contributions stay, the income falls by 48.67 and the tax by 11.57."""
    enrolled, out = _run(), _run(legacy=True)
    income = [r.closing_state.cash.earnings.taxable for r in (enrolled, out)]

    assert enrolled.period_gross == out.period_gross
    assert enrolled.contribution_breakdown == out.contribution_breakdown
    assert income[1] - income[0] == Decimal("48.67")
    assert out.period_net - enrolled.period_net == Decimal("37.10")
    assert enrolled.period_employer_cost - out.period_employer_cost == Decimal("60.35")


@pytest.mark.census("logistica-trasporto-confetra")
def test_priamo_beside_the_fasc_has_no_share_of_the_firm() -> None:
    """The worker pays 19.47; the firm the same, but to the staff out of the FASC."""
    priamo = PensionFundEnrolment("PRIAMO", Decimal("0.01"), tfr_to_fund=True)

    def shares(result: PeriodResult) -> list[Decimal]:
        return [
            i.amount for i in result.pay_items if i.item_id.startswith("pension_fund_e")
        ]

    assert shares(_run(pension=priamo)) == [Decimal("19.47"), Decimal("0.00")]
    outside = _run(pension=priamo, sector=TaxSector.INDUSTRIA)
    assert shares(outside) == [Decimal("19.47"), Decimal("19.47")]


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_solidarity_contribution_is_a_notice() -> None:
    """10% of 60.35 is 6.04: not charged, named on the runs that owe the fund."""
    code = "contractual_fund_solidarity_disputed"
    notice = next(i for i in _run().issues if i.code == code)

    assert notice.message.endswith("would cost the firm EUR 6.04")
    assert notice.blocks is False
    assert code not in {i.code for i in _run(legacy=True).issues}
