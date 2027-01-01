"""The indemnity of the notice not given, Metalmeccanico Federmeccanica C3.

C3, 2158.26 EUR a month plus five seniority increments of 29.64 (hired 1
January 2016): monthly pay of art. 2121 c.c. 2306.46.  On 10 March 2026,
122 months of service: the band over ten years, 2 months and 15 days of
notice, 2.5 monthly pays (CCNL 2021 Sez. Quarta Tit. VIII Art. 1).

- Dismissed on 10 March, last day 10 March: the notice runs 11 March to 25
  May (76 days), all unworked: 2.5 * 2306.46 * 13 / 12 = 6246.66, the
  rateo of the 13th in (art. 2121 c. 1 c.c.).
- Its employee INPS, 9.19% IVS and 0.30% non-IVS: 6246.66 * 0.0949 =
  592.81; separate taxable 5653.85, at the TFR rate the caller states,
  23%: 1300.39 (art. 19 c. 2 TUIR).
- Dismissed on 31 January, last day 31 January, the TFR computed by the
  engine (fund 20000.00): 120 months, the band up to ten years, 2 monthly
  pays with the 13th: 4997.33; the TFR rate the engine computes, 23%, on
  4997.33 less 474.25 of INPS: 1040.31.
- Dismissed on 1 March, last day 31 March: notice 2 March to 16 May (76
  days), 46 unworked: 6246.66 * 46 / 76 = 3780.87.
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    TerminationTFREvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TfrFundBalance,
    WorkPattern,
)
from italian_payroll_engine.pay_item.facade import NoticeIndemnityItem
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import decision

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2016, 1, 1)
_ACT = date(2026, 3, 10)
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_IN_SEASON = {"seasonal_business": "seasonal"}
_TFR = TerminationTFREvent(
    date(2026, 3, 10), amount=Decimal("20000.00"), separate_tax_rate=Decimal("0.23")
)


def _run(
    *events: WorkEvent,
    ended: date | None = date(2026, 3, 10),
    ccnl: str = "metalmeccanico-federmeccanica",
    seniority: bool = True,
    fixed_term: bool = False,
    month: int = 3,
    fund: TfrFundBalance | None = None,
    cause: TerminationCause | None = _D,
    just: bool | None = False,
    level: str | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level
                or ("C3" if ccnl == "metalmeccanico-federmeccanica" else "4"),
                category=WorkerCategory.IMPIEGATO,
                contract_type=(FixedTerm() if fixed_term else Permanent()),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    ended,
                    cause if ended else None,
                    just if ended and cause in {_D, _R} else None,
                ),
                seniority=(
                    SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS)
                    if seniority
                    else None
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                tfr_fund=fund,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _notice(received: date) -> NoticeIndemnityEvent:
    return NoticeIndemnityEvent(received)


def _indemnity(result: PeriodResult) -> Decimal | None:
    items = [i.amount for i in result.pay_items if isinstance(i, NoticeIndemnityItem)]
    return items[0] if items else None


def _notice_decisions(result: PeriodResult) -> list[tuple[str, str, Decimal | None]]:
    return [
        (d.status, d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == "termination_notice"
    ]


def test_a_notice_not_given_is_paid_and_taxed_at_the_tfr_rate() -> None:
    """The whole notice, its INPS, its separate tax; the ordinary IRPEF holds."""
    result = _run(_notice(date(2026, 3, 10)), _TFR)
    without = _run(_TFR)

    assert _indemnity(result) == Decimal("6246.66")
    assert _notice_decisions(result) == [
        ("final", "notice_indemnity_due", Decimal("6246.66")),
        ("final", "taxed_at_tfr_rate", Decimal("1300.39")),
    ]
    due, tax = (d for d in result.decisions if d.capability == "termination_notice")
    assert due.inputs == {
        "cause": "dismissal",
        "just_cause": "false",
        "received_on": "2026-03-10",
        "ended_on": "2026-03-10",
        "months_of_service": "122",
        "notice_first_day": "2026-03-11",
        "notice_last_day": "2026-05-25",
        "notice_days": "76",
        "unworked_days": "76",
        "indemnity_months": Decimal("2.5"),
        "monthly_pay": Decimal("2498.665"),
    }
    assert due.source is not None
    assert tax.inputs == {
        "indemnity": Decimal("6246.66"),
        "employee_inps": Decimal("592.81"),
        "taxable": Decimal("5653.85"),
        "rate": Decimal("0.23"),
    }
    assert (tax.rule, tax.rule_version) == ("tax/separate:art19c2", "2026")
    (item,) = (i for i in result.pay_items if isinstance(i, NoticeIndemnityItem))
    assert item.quantity == 1
    separate = {
        e.pay_item_id: e.amount
        for e in result.ledger_entries
        if e.account.value == "separate_tax"
    }
    assert separate[item.item_id] == Decimal("1300.39")
    assert sorted(separate.values()) == [Decimal("1300.39"), Decimal("4600.00")]
    # The TFR base leaves the indemnity out (Cass. 1581/2023): the quota
    # loses only the 0.50% IVS of L. 297/1982 on its INPS base, 31.23 (one
    # cent of rounding on the whole run).
    quota = [
        sum(i.amount for i in r.pay_items if i.item_id.startswith("tfr_2026"))
        for r in (result, without)
    ]
    assert abs(quota[0] - quota[1] + Decimal("31.23")) <= Decimal("0.01")
    # The ordinary taxable moves only by the cents of the whole-euro INPS base.
    ordinary = (
        result.closing_state.cash.earnings.taxable,
        without.closing_state.cash.earnings.taxable,
    )
    assert abs(ordinary[0] - ordinary[1]) <= Decimal("0.05")
    limitations = {lim.id for lim in result.limitations}
    assert "notice_indemnity_extra_months" not in limitations
    assert "notice_indemnity_tfr" not in limitations
    assert "notice_indemnity_day_measure" not in {lim.id for lim in result.limitations}


def test_the_tfr_rate_the_engine_computes_taxes_the_indemnity() -> None:
    """Art. 19 c. 2 TUIR: the rate of the computed TFR settlement.

    Ten years and thirty days of service on 31 January are "oltre 10 anni":
    two months and a half of notice.
    """
    end = date(2026, 1, 31)
    result = _run(
        _notice(end),
        TerminationTFREvent(end),
        ended=end,
        month=1,
        fund=TfrFundBalance(2025, Decimal("20000.00"), Decimal(0), Decimal(0)),
    )

    assert _notice_decisions(result) == [
        ("final", "notice_indemnity_due", Decimal("6246.66")),
        ("final", "taxed_at_tfr_rate", Decimal("1300.39")),
    ]


def test_a_notice_partly_worked_pays_its_days_left() -> None:
    """46 of 76 days unworked: 3780.87, under the partial-notice limitation."""
    result = _run(_notice(date(2026, 3, 1)), ended=date(2026, 3, 31))

    assert _indemnity(result) == Decimal("3780.87")
    assert "notice_indemnity_day_measure" not in {lim.id for lim in result.limitations}
    # No TFR settlement in the run: no rate, no tax, the run says so.
    assert ("incomplete", "notice_indemnity_tax_rate_unknown", None) in (
        _notice_decisions(result)
    )
    (issue,) = (
        i for i in result.issues if i.code == "notice_indemnity_tax_rate_unknown"
    )
    assert (issue.status, issue.capability, issue.cause) == (
        "incomplete",
        "termination_notice",
        "condition",
    )


@pytest.mark.census("commercio-confcommercio")
def test_commercio_pays_the_days_with_the_extra_months_out_of_the_tfr() -> None:
    """Terziario Confcommercio level 4, over ten years, dismissed on 10 March.

    Art. 247: 45 calendar days from the next 1st or 16th, 16 March to 29
    April.  Art. 248: the pay of those days with the ratei of the 13th and
    14th: (1257.46 + 524.22 + 3 * 20.66) * 14 / 12 * 45 / 30 = 3226.41 (the
    terzo elemento waits for the provincial element, not stated).  Art. 249:
    out of the TFR base, which only loses the 0.50% IVS on it: 16.13.
    """
    result = _run(_notice(date(2026, 3, 10)), ccnl="commercio-confcommercio")
    without = _run(ccnl="commercio-confcommercio")

    assert _indemnity(result) == Decimal("3226.41")
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-16",
        "2026-04-29",
    )
    notice = {lim.id for lim in result.limitations if lim.id.startswith("notice")}
    assert notice == set()
    quota = [
        sum(i.amount for i in r.pay_items if i.item_id.startswith("tfr_2026"))
        for r in (result, without)
    ]
    assert quota[1] - quota[0] == Decimal("16.13")


def test_studi_pays_forty_calendar_days_with_the_extra_months() -> None:
    """Studi professionali level 4, over ten years, dismissed on 10 March.

    Art. 146 (Testo 2024, p. 75): 40 calendar days from the next 1st or
    16th, 16 March to 24 April.  Art. 147: the retribuzione globale di
    fatto of those days with the ratei of the 13th and 14th: (1595.42 + 3
    scatti of 20.00) * 14 / 12 * 40 / 30 = 2575.10.
    """
    result = _run(
        _notice(date(2026, 3, 10)), ccnl="studi-professionali-confprofessioni"
    )

    assert _indemnity(result) == Decimal("2575.10")
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-16",
        "2026-04-24",
    )
    notice = {lim.id for lim in result.limitations if lim.id.startswith("notice")}
    assert notice == set()


def test_fipe_pays_the_normale_retribuzione_of_its_days() -> None:
    """FIPE ristorazione collettiva level 4, over ten years, dismissed on 10 March.

    Art. 208 (CCNL 8 February 2018, PDF p. 144): levels 4 and 5, over ten
    years, 45 days, from the day after: 11 March to 24 April.  Art. 209: the
    normale retribuzione of those days, with the 13th and 14th ratei (art.
    2121 c. 1 c.c.), the scatti out of the 14th: (1652.69 * 14 + 2 scatti of
    33.05 * 13) / 12 * 45 / 30 = 2999.62.
    """
    result = _run(
        _notice(date(2026, 3, 10)),
        ccnl="pubblici-esercizi-fipe-angem-ristorazione-collettiva",
    )

    assert _indemnity(result) == Decimal("2999.62")
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-11",
        "2026-04-24",
    )


@pytest.mark.census("edilizia-ance")
def test_an_edilizia_operaio_has_ten_working_days() -> None:
    """Edilizia ANCE operaio level 2, over three years, dismissed on 10 March.

    Art. 32 (coordinated text of the CCNL of 21 February 2025, p. 35): "giorni
    dieci lavorativi", from any day. With no weekly schedule stated the week
    has six working days: 11 to 21 March (Sunday 15 out); the pay of those
    days: (1307.31 + 516.43 + 10.33) * 10 / 26 = 705.41. The CCNL of 2010
    counted ten calendar days (p. 55).
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(56)),
                events=(_notice(_ACT),),
            ),
        )
    )

    assert _indemnity(result) == Decimal("705.41")
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-11",
        "2026-03-21",
    )


def test_dmo_pays_the_days_with_the_extra_months_out_of_the_tfr() -> None:
    """DMO level IV, over ten years, dismissed on 10 March.

    Art. 231 (Testo Unico, PDF p. 64): 45 calendar days from the next 1st or
    16th, 16 March to 29 April.  Art. 232: the retribuzione di fatto of those
    days with the 13th and 14th ratei: (1257.46 + 524.22 + 3 scatti of
    20.66) * 14 / 12 * 45 / 30 = 3226.41; Art. 233 c. 3 keeps it out of the
    TFR base.
    """
    result = _run(_notice(date(2026, 3, 10)), ccnl="dmo-federdistribuzione", level="IV")

    assert _indemnity(result) == Decimal("3226.41")
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-16",
        "2026-04-29",
    )


_ALIMENTARI_YEARLY = (
    Decimal("1445.65") + Decimal("519.99") + Decimal("78.84") + 5 * Decimal("26.83")
) * 14 + Decimal("10.33") * 13


@pytest.mark.parametrize(
    ("category", "first", "last", "days"),
    [
        # Impiegato over 7 years: 50 days from the middle or end of month.
        (WorkerCategory.IMPIEGATO, "2026-03-16", "2026-05-04", 50),
        # Operaio over 4 years: 20 days from any day.
        (WorkerCategory.OPERAIO, "2026-03-11", "2026-03-30", 20),
    ],
)
def test_alimentari_sets_the_notice_by_category(
    category: WorkerCategory, first: str, last: str, days: int
) -> None:
    """Alimentari level 4, hired 2016, dismissed on 10 March (Art. 72, pp. 149-150).

    The retribuzione of the period, the 13th and 14th ratei in (art. 2121 c.
    1 c.c.), the EDR of 10.33 paid in the 13th only: ((1445.65 + 519.99 +
    78.84 + 5 scatti of 26.83) * 14 + 10.33 * 13) / 12 / 30 per day: 4254.88
    for 50 days, 1701.95 for 20.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="alimentari-federalimentare",
                level_code="4",
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector="dolciari"),
            facts=PeriodFacts(events=(_notice(_ACT),)),
        )
    )

    expected = (_ALIMENTARI_YEARLY / 12 * days / 30).quantize(Decimal("0.01"))
    assert _indemnity(result) == expected
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        first,
        last,
    )


def test_a_notice_fully_worked_owes_nothing() -> None:
    """Notice from 2 January to 16 March, last day 31 March."""
    result = _run(_notice(date(2026, 1, 1)), ended=date(2026, 3, 31))

    assert _indemnity(result) is None
    assert _notice_decisions(result) == [("final", "notice_worked", Decimal(0))]


@pytest.mark.parametrize(
    ("cause", "just", "paid"),
    [
        (_D, True, False),
        (_R, True, True),
        (TerminationCause.DEATH, False, True),
        (TerminationCause.MUTUAL_AGREEMENT, False, False),
    ],
)
def test_the_cause_decides_who_owes(
    cause: TerminationCause, just: bool, paid: bool
) -> None:
    """Art. 2119: just cause; art. 2118 c. 3: death; mutual agreement: none."""
    result = _run(_notice(date(2026, 3, 10)), cause=cause, just=just)

    assert (_indemnity(result) is not None) is paid
    if not paid:
        assert _notice_decisions(result) == [("final", "notice_not_owed", Decimal(0))]


@pytest.mark.parametrize(
    ("kwargs", "event", "code", "cause"),
    [
        ({"cause": _R}, _notice(date(2026, 3, 10)), "notice_owed_by_worker", "fact"),
        ({"cause": None}, _notice(date(2026, 3, 10)), "notice_cause_unknown", "fact"),
        (
            {"just": None},
            _notice(date(2026, 3, 10)),
            "notice_just_cause_unknown",
            "fact",
        ),
        (
            {"ccnl": "autoferrotranvieri-internavigatori", "level": "100"},
            _notice(date(2026, 3, 10)),
            "notice_rule_missing",
            "rule",
        ),
        (
            {"seniority": False},
            _notice(date(2026, 3, 10)),
            "notice_seniority_unknown",
            "fact",
        ),
    ],
)
def test_what_the_engine_cannot_pay_it_reports(
    kwargs: dict[str, object], event: NoticeIndemnityEvent, code: str, cause: str
) -> None:
    """A worker's debt, an unknown cause, a CCNL without notice, no service."""
    result = _run(event, **kwargs)  # type: ignore[arg-type]

    assert _indemnity(result) is None
    (issue,) = (i for i in result.issues if i.capability == "termination_notice")
    assert (issue.code, issue.cause, issue.status) == (code, cause, "incomplete")


@pytest.mark.parametrize(
    ("kwargs", "field", "message"),
    [
        (
            {"ended": None},
            "Employment.employment_period",
            "NoticeIndemnityEvent needs Employment.employment_period.ended_on",
        ),
        (
            {"fixed_term": True},
            "Employment.contract_type",
            "the notice of art. 2118 c.c. ends an open-ended contract only",
        ),
        (
            {"ended": date(2026, 4, 30)},
            "NoticeIndemnityEvent",
            (
                "NoticeIndemnityEvent must be passed to the run of the month of "
                "the last day of the employment, April 2026"
            ),
        ),
        (
            {"ended": date(2026, 3, 9)},
            "NoticeIndemnityEvent.received_on",
            "NoticeIndemnityEvent.received_on must not follow the last day",
        ),
    ],
)
def test_a_misplaced_notice_is_rejected(
    kwargs: dict[str, object], field: str, message: str
) -> None:
    """Open-ended only, on the run of the last month, an act before the end."""
    with pytest.raises(InvalidInputError) as error:
        _run(_notice(date(2026, 3, 10)), **kwargs)  # type: ignore[arg-type]

    assert (str(error.value), error.value.field, error.value.feature) == (
        message,
        field,
        "termination_notice",
    )


@pytest.mark.census("organizzazioni-allevatori-aia")
@pytest.mark.parametrize(
    ("level", "months", "last_day"),
    [("1/2", 8, "2026-11-15"), ("2/3", 6, "2026-09-15"), ("3/1", 3, "2026-06-15")],
)
def test_aia_notice_by_area_from_the_middle_of_the_month(
    level: str, months: int, last_day: str
) -> None:
    """Organizzazioni allevatori, art. 36: over ten years of service.

    Dismissed on 10 March 2026 after 122 months: Area 1 eight months, Area 2
    six, Area 3 three ("Oltre 10 anni e fino a 15", PDF p. 40), from the
    middle of the month, 16 March. Hired in 2016, before the reduced terms
    of the hires from 22 November 2021.
    """
    result = _run(
        _notice(_ACT), ccnl="organizzazioni-allevatori-aia", level=level, cause=_D
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(months)
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-16",
        last_day,
    )


@pytest.mark.parametrize(
    ("level", "months", "days", "last_day"),
    [
        ("1", 4, 0, "2026-07-15"),
        ("2", 2, 0, "2026-05-15"),
        ("4", 0, 45, "2026-04-29"),
    ],
)
def test_fiavet_notice_over_ten_years_from_the_sixteenth(
    level: str, months: int, days: int, last_day: str
) -> None:
    """Agenzie di viaggio, art. 189: "oltre i 10 anni di servizio compiuti".

    Dismissed on 10 March 2026 after 122 months: level 1 four months, 2 and 3
    two months, 4 and 5 45 days, from the next 16th (PDF pp. 73-74).
    """
    result = _run(_notice(_ACT), ccnl="agenzie-viaggio-fiavet", level=level, cause=_D)
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(months) + Decimal(days) / 30
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-16",
        last_day,
    )


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    ("level", "months", "days", "last_day"),
    [
        ("B1", 4, 0, "2026-07-10"),
        ("C1", 2, 0, "2026-05-10"),
        ("C3", 0, 45, "2026-04-24"),
    ],
)
def test_federturismo_notice_over_ten_years_from_the_day_after(
    level: str, months: int, days: int, last_day: str
) -> None:
    """Industria turistica, art. 138: "oltre i dieci anni di servizio compiuti".

    Dismissed on 10 March 2026 after 122 months: B1 four months, B2 and C1
    two, C2 and C3 45 days (PDF pp. 103-104); no start day is fixed, so the
    notice runs from the day after the act.
    """
    result = _run(
        _notice(_ACT), ccnl="industria-turistica-federturismo", level=level, cause=_D
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(months) + Decimal(days) / 30
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-11",
        last_day,
    )


@pytest.mark.census("industria-turistica-federturismo")
@pytest.mark.parametrize(
    ("subsector", "options", "months", "days", "last_day"),
    [
        (None, {}, 2, 0, "2026-05-10"),
        (None, {"seasonal_business": "ordinary"}, 2, 0, "2026-05-10"),
        ("strutture_alberghiere", _IN_SEASON, 0, 15, "2026-03-25"),
        ("porti_turistici", _IN_SEASON, 0, 15, "2026-03-25"),
        ("aria_aperta_minori", _IN_SEASON, 0, 15, "2026-03-25"),
        ("pubblici_esercizi", _IN_SEASON, 2, 0, "2026-05-10"),
        ("stabilimenti_balneari", _IN_SEASON, 2, 0, "2026-05-10"),
        ("parchi", _IN_SEASON, 2, 0, "2026-05-10"),
        ("aziende_intrattenimento", _IN_SEASON, 2, 0, "2026-05-10"),
        ("imprese_viaggi_turismo", _IN_SEASON, 2, 0, "2026-05-10"),
    ],
)
def test_a_seasonal_federturismo_business_gives_fifteen_days(
    subsector: str | None,
    options: dict[str, str],
    months: int,
    days: int,
    last_day: str,
) -> None:
    """Industria turistica: fifteen days in the seasonal hotels and campsites.

    "Il periodo di preavviso per il personale a tempo indeterminato nelle
    Aziende stagionali è di 15 giorni" (hotels, art. 158, PDF p. 153; open air,
    art. 331, p. 253; the ports take the hotel rules).  A C1 over ten years
    takes the two months of art. 138 in every other firm, in season or not.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="industria-turistica-federturismo",
                level_code="C1",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), options=options, subsector=subsector
            ),
            facts=PeriodFacts(events=(_notice(_ACT),)),
        )
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(months) + Decimal(days) / 30
    assert due.inputs["notice_last_day"] == last_day


@pytest.mark.parametrize(
    ("ccnl", "level", "months", "days", "first", "last"),
    [
        ("autorimesse-ic35", "C1", 2, 0, "2026-03-10", "2026-05-09"),
        (
            "gomma-plastica-federazione-gomma-plastica",
            "E",
            2,
            0,
            "2026-03-16",
            "2026-05-15",
        ),
        ("autostrade-trafori", "B", 2, 15, "2026-03-16", "2026-05-30"),
    ],
)
def test_notice_of_autorimesse_gomma_and_autostrade_over_ten_years(
    ccnl: str, level: str, months: int, days: int, first: str, last: str
) -> None:
    """Dismissed on 10 March 2026 after 122 months.

    Autorimesse art. 53: B2-C1 two months from the day of the act; Gomma
    plastica art. 56: E-F two months beyond ten years, from the 16th;
    Autostrade art. 45: B two months and 15 days beyond the tenth year, from
    the 16th.
    """
    result = _run(_notice(_ACT), ccnl=ccnl, level=level, cause=_D)
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(months) + Decimal(days) / 30
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        first,
        last,
    )


def _alimentari_band(
    level: str,
    cause: TerminationCause,
    months: int,
    subsector: str | None = None,
    roles: frozenset[str] = frozenset(),
    category: WorkerCategory | None = WorkerCategory.IMPIEGATO,
) -> tuple[int, int]:
    work = load_ccnl("alimentari-federalimentare").work_rules
    assert work is not None
    rules = work.notice if subsector is None else work.subsector_rules[subsector].notice
    assert rules is not None
    band = rules.band(level, cause, months, category, roles=roles)
    assert band is not None
    return band.months, band.days


@pytest.mark.parametrize(
    ("level", "cause", "months", "subsector", "roles", "term"),
    [
        # Art. 72: a resignation half the dismissal, 22.5 days rounded down.
        ("3", _R, 50, None, frozenset(), (0, 22)),
        ("2", _R, 90, None, frozenset(), (0, 45)),
        # The intermedi of level 2: 55 days from 4 to 7 years, either cause.
        ("2", _D, 50, None, frozenset({"intermedio"}), (0, 55)),
        ("2", _R, 50, None, frozenset({"intermedio"}), (0, 55)),
        # Birra e malto: level 2 dismissal 75 days, intermedi 70 beyond 6 years.
        ("2", _D, 50, "birra_malto", frozenset(), (0, 75)),
        ("2", _D, 80, "birra_malto", frozenset({"intermedio"}), (0, 70)),
        # Avicoli: 1 month and a half beyond 4 years, half of it on resignation.
        ("2", _D, 60, "avicoli", frozenset(), (1, 15)),
        ("2", _R, 60, "avicoli", frozenset(), (0, 22)),
    ],
)
def test_the_alimentari_notice_tables(
    level: str,
    cause: TerminationCause,
    months: int,
    subsector: str | None,
    roles: frozenset[str],
    term: tuple[int, int],
) -> None:
    """Art. 72 and its notes for the birra e malto and the avicoli (pp. 149-151)."""
    assert _alimentari_band(level, cause, months, subsector, roles) == term


def test_an_alimentari_level_two_needs_the_role() -> None:
    """Level 2 is impiegato or intermedio: unstated roles leave the indemnity out."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="alimentari-federalimentare",
                level_code="2",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector="dolciari"),
            facts=PeriodFacts(events=(_notice(_ACT),)),
        )
    )

    assert _indemnity(result) is None
    assert ("notice_roles_unknown", "roles") in {
        (i.code, i.fact) for i in result.issues
    }


def test_a_fiavet_dismissal_notice_starts_after_the_sickness() -> None:
    """Art. 190 c. 4: a dismissal notice does not start during sickness.

    Act of 10 March, sick from 12 to 20 March, employment ended on 31 March:
    the notice of level 4 (45 days over ten years) starts on the 1st after
    the illness, 1 April, not on 16 March.
    """
    sick = SicknessEpisode("s", date(2026, 3, 12), date(2026, 3, 20))
    result = _run(
        _notice(_ACT),
        sick,
        ended=date(2026, 3, 31),
        ccnl="agenzie-viaggio-fiavet",
        level="4",
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-04-01",
        "2026-05-15",
    )


@pytest.mark.parametrize(
    ("ended", "amount"),
    [
        (date(2026, 3, 10), Decimal("833.67")),
        (date(2026, 3, 13), Decimal("583.57")),
        (date(2026, 3, 15), Decimal("583.57")),
        (date(2026, 3, 23), Decimal("83.37")),
        (date(2026, 3, 24), None),
    ],
    ids=["none-worked", "friday", "sunday", "one-left", "all-worked"],
)
def test_a_notice_in_working_days_pays_its_working_days_left(
    ended: date, amount: Decimal | None
) -> None:
    """Edilizia ANCE operaio, five-day week: ten working days, 11 to 24 March.

    Full: (1307.31 + 516.43 + 10.33) * 10 / 22 = 833.67.  Leaving on Friday
    13 or Sunday 15 leaves the same seven working days (16-20, 23, 24):
    833.67 * 7 / 10 on the unrounded value, 583.57; on Monday 23, one day,
    83.37.  The days left are counted in the unit of the band, not in
    calendar days (11/14 and 9/14 before).
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                full_time_week_days=5,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(56)),
                events=(_notice(_ACT),),
            ),
        )
    )

    assert _indemnity(result) == amount


@pytest.mark.parametrize(("week", "assumed"), [(None, True), (5, False), (6, False)])
def test_an_unstated_week_is_noticed_for_working_days(
    week: int | None, assumed: bool
) -> None:
    """ANCE art. 5 admits a week of five or six days: the run says which it took.

    Unstated, the six-day week stands (705.41) with a provisional notice
    naming ``Employment.full_time_week_days``; a stated week raises none.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                full_time_week_days=week,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(56)),
                events=(_notice(_ACT),),
            ),
        )
    )

    found = [i for i in result.issues if i.code == "notice_week_days_assumed"]
    assert bool(found) is assumed
    if assumed:
        (issue,) = found
        assert issue.status.value == "provisional"
        assert "Employment.full_time_week_days" in issue.message


@pytest.mark.parametrize(
    ("ccnl", "level", "months", "days", "first", "last"),
    [
        ("federcasa", "B1", 3, 0, "2026-03-16", "2026-06-15"),
        ("noleggio-autobus-conducente-anav", "A2", 3, 0, "2026-03-10", "2026-06-09"),
        ("occhiali-occhialeria-industria", "5S", 2, 15, "2026-03-16", "2026-05-30"),
        ("universita-tecnologi-aran", "TECNOLOGO", 4, 0, "2026-03-16", "2026-07-15"),
        ("turismo-confesercenti", "2", 2, 0, "2026-03-11", "2026-05-10"),
    ],
)
def test_notice_of_five_ccnls_over_ten_years(
    ccnl: str, level: str, months: int, days: int, first: str, last: str
) -> None:
    """An impiegato dismissed on 10 March 2026 after 122 months.

    Federcasa art. 68: area B three months from the 16th; ANAV art. 40: A2
    three months from the day of the act; Occhiali art. 99: 5S two months
    and a half from the 16th; University art. 43: four months from the 16th;
    Turismo Confesercenti art. 193: 2nd level two months from the day after.
    """
    result = _run(_notice(_ACT), ccnl=ccnl, level=level, cause=_D)
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["indemnity_months"] == Decimal(months) + Decimal(days) / 30
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        first,
        last,
    )


@pytest.mark.parametrize(
    ("options", "last_day"),
    [({}, "2026-05-10"), ({"seasonal_business": "seasonal"}, "2026-03-25")],
)
def test_a_seasonal_turismo_confesercenti_hotel_gives_fifteen_days(
    options: dict[str, str], last_day: str
) -> None:
    """Turismo Confesercenti arts. 217 and 263: fifteen days when seasonal."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="turismo-confesercenti",
                level_code="2",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), options=options),
            facts=PeriodFacts(events=(_notice(_ACT),)),
        )
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == last_day


@pytest.mark.parametrize(
    ("ccnl", "level", "roles", "code", "last_day"),
    [
        ("gas-acqua-utilitalia", "5", None, "notice_roles_unknown", None),
        (
            "gas-acqua-utilitalia",
            "5",
            frozenset(),
            "notice_indemnity_due",
            "2026-06-15",
        ),
        (
            "gas-acqua-utilitalia",
            "5",
            frozenset({"old_age_pension_eligible"}),
            "notice_indemnity_due",
            "2026-03-23",
        ),
        (
            "elettrico-elettricita-futura",
            "B1",
            frozenset(),
            "notice_indemnity_due",
            "2026-07-15",
        ),
        (
            "elettrico-elettricita-futura",
            "B1",
            frozenset({"old_age_pension_eligible"}),
            "notice_indemnity_due",
            "2026-03-23",
        ),
    ],
)
def test_a_worker_with_the_old_age_pension_requirements_gets_eight_days(
    ccnl: str,
    level: str,
    roles: frozenset[str] | None,
    code: str,
    last_day: str | None,
) -> None:
    """Gas-acqua art. 43 c. 2, Elettrico art. 26 c. 2: eight calendar days.

    Dismissed on 10 March 2026 after 122 months: from the 16th, three months
    (Gas-acqua, up to 15 years) or four (Elettrico, over 10 years), or eight
    days for a worker meeting the old-age pension requirements; unstated
    roles leave the indemnity out.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, _ACT, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=roles,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(_notice(_ACT),)),
        )
    )
    codes = {d.reason_code for d in result.decisions} | {i.code for i in result.issues}
    assert code in codes
    if last_day is not None:
        (due,) = (
            d for d in result.decisions if d.reason_code == "notice_indemnity_due"
        )
        assert due.inputs["notice_last_day"] == last_day


def _march(
    ccnl: str,
    level: str,
    category: WorkerCategory,
    cause: TerminationCause,
    received: date,
    ended: date,
    **employment: object,
) -> tuple[list[tuple[str, Decimal | None]], list[str]]:
    """Return the notice decisions and issue codes of a March run.

    Returns:
        The decisions as reason and amount, and the issue codes.
    """
    hired = date(2025, 1, 1)
    owes = cause in {TerminationCause.DISMISSAL, TerminationCause.RESIGNATION}
    just = False if owes else None
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended, cause, just),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                **employment,  # type: ignore[arg-type]
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(received),),
                ordinary_hours_worked=ContributableHours(Decimal(40)),
            ),
        )
    )
    decisions = [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == "termination_notice"
    ]
    issues = [i.code for i in result.issues if i.capability == "termination_notice"]
    return decisions, issues


@pytest.mark.parametrize("cause", [_D, _R])
@pytest.mark.parametrize(
    ("week", "assumed", "owed"),
    [(None, True, False), (6, False, False), (5, False, True)],
)
def test_the_assumed_week_is_flagged_on_every_outcome(
    cause: TerminationCause, week: int | None, assumed: bool, owed: bool
) -> None:
    """M26: ANCE operaio 1, act on 2 March, end on the 10th.

    Six working days end on the 9th on a six-day week, the 10th on a
    five-day one: one day is left on five days, none on six.  An unstated
    week counts six, and says so even when nothing is left to pay.
    """
    decisions, issues = _march(
        "edilizia-ance",
        "1",
        WorkerCategory.OPERAIO,
        cause,
        date(2026, 3, 2),
        date(2026, 3, 10),
        full_time_week_days=week,
    )

    assert ("notice_week_days_assumed" in issues) is assumed
    if not owed:
        assert decisions[0] == ("notice_worked", Decimal(0))
    elif cause is _D:
        assert decisions[0] == ("notice_indemnity_due", Decimal("74.57"))
    else:
        assert issues == ["notice_owed_by_worker"]


@pytest.mark.parametrize(
    ("roles", "decisions", "issues"),
    [
        (None, [], ["notice_roles_unknown"]),
        (frozenset(), [], ["notice_owed_by_worker"]),
        (frozenset({"qualifica_speciale"}), [("notice_worked", Decimal(0))], []),
    ],
)
def test_a_resignation_asks_the_role_its_band_depends_on(
    roles: frozenset[str] | None,
    decisions: list[tuple[str, Decimal]],
    issues: list[str],
) -> None:
    """M27: Ceramica sanitaria C1 resigns on 27 February, leaves on 16 March.

    The qualifica speciale gives a shorter notice than the impiegato: an
    unstated role is asked, not read as no role.
    """
    found = _march(
        "ceramica-sanitaria-stoviglieria-confindustria",
        "C1",
        WorkerCategory.IMPIEGATO,
        _R,
        date(2026, 2, 27),
        date(2026, 3, 16),
        roles=roles,
    )

    assert found == (decisions, issues)


def test_a_resignation_without_a_service_owes_nothing_known() -> None:
    """No seniority: the band is unknown, so no debt of the worker is stated."""
    result = _run(_notice(date(2026, 3, 10)), cause=_R, seniority=False)

    codes = [i.code for i in result.issues if i.capability == "termination_notice"]
    assert codes == ["notice_seniority_unknown"]


@pytest.mark.parametrize(
    ("roles", "decisions", "issues"),
    [
        (None, [], ["notice_roles_unknown"]),
        (frozenset({"old_age_pension_eligible"}), [("notice_worked", Decimal(0))], []),
    ],
)
def test_a_gas_acqua_resignation_asks_the_pension_role(
    roles: frozenset[str] | None,
    decisions: list[tuple[str, Decimal]],
    issues: list[str],
) -> None:
    """Gas-acqua art. 43 c. 2: four days for a worker with the pension requirements.

    Level 5 resigns on 2 March and leaves on the 20th: the four days from the
    16th are worked; an unstated role is asked, not read as no role.
    """
    found = _march(
        "gas-acqua-utilitalia",
        "5",
        WorkerCategory.IMPIEGATO,
        _R,
        date(2026, 3, 2),
        date(2026, 3, 20),
        roles=roles,
    )

    assert found == (decisions, issues)


@pytest.mark.parametrize(
    ("agreement", "level", "cause", "expected"),
    [
        (
            "anas",
            "C",
            TerminationCause.RESIGNATION,
            ([], ["notice_band_missing"]),
        ),
        (
            "funzioni-locali-aran",
            "ISTRUTTORI",
            TerminationCause.RESIGNATION,
            ([], ["notice_owed_by_worker"]),
        ),
        (
            "funzioni-locali-aran",
            "ISTRUTTORI",
            TerminationCause.MUTUAL_AGREEMENT,
            ([("notice_not_owed", Decimal(0))], []),
        ),
    ],
)
def test_an_exit_with_or_without_a_resignation_band(
    agreement: str,
    level: str,
    cause: TerminationCause,
    expected: tuple[list[object], list[str]],
) -> None:
    """A stated resignation band prices the debt; mutual agreement owes none."""
    found = _march(
        agreement,
        level,
        WorkerCategory.IMPIEGATO,
        cause,
        date(2026, 3, 2),
        date(2026, 3, 20),
    )
    assert found == expected


def test_a_notice_counted_in_scheduled_hours_states_them() -> None:
    """Footwear: two weeks of 40 hours, less the four of Monday 9 March."""
    hours = tuple(map(Decimal, (4, 10, 8, 10, 8, 0, 0)))
    result = commercio_run(
        NoticeIndemnityEvent(date(2026, 3, 8)),
        ccnl_id="calzaturiero-assocalzaturifici",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2025, 9, 1), date(2026, 3, 9), _D, False
        ),
        full_time_week_days=5,
        work_pattern=WorkPattern(weekday_hours=hours),
    )

    assert decision(result, "notice_indemnity_due").inputs["unworked_hours"] == 76


def test_a_resignation_for_just_cause_adds_its_award() -> None:
    """ABI art. 88 c. 4: ten years, four months of 2,841.42 besides the notice."""
    ended = date(2026, 3, 15)
    result = commercio_run(
        NoticeIndemnityEvent(ended),
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(date(2016, 3, 15), ended, _R, True),
    )

    awards = [
        i.amount for i in result.pay_items if i.kind == "resignation_indemnity_item"
    ]
    assert awards == [Decimal("11365.68")]
    assert "resignation_retirement_conditions_unknown" in {
        issue.code for issue in result.issues
    }
