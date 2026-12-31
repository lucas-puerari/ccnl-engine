"""The further daily quota of a holiday falling on a Sunday.

L. 260/1949 art. 5 pays it for 25 April, 1 May and 2 June; a CCNL clause
(Chimica art. 11) names the other holidays it pays.  25 April 2027, 4 October
2026 and 1 November 2026 fall on a Sunday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.rules import divisor as _divisor
from italian_payroll_engine.compensation.sunday_holiday.services import (
    _QUOTA_NOTICE,
    CAPABILITY,
    SundayHoliday,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    calculate_period,
)
from italian_payroll_engine.regime.models import EmploymentSector
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.results import PeriodResult

#: A CCNL whose Sunday-holiday clause the test removes, absences by 26.
_NO_CLAUSE = ("agenzie-viaggio-fiavet", "1")
_CHIMICA = ("chimica-farmaceutica-federchimica", "D1")
_CERAMICA = ("ceramica-industria-confindustria", "D1")
_CONCIA = ("concia-unic", "D2")
_ALIMENTARI = ("alimentari-federalimentare", "3")
_EDILIZIA_OPERAI = ("edilizia-ance", "1")
#: Agenzie di viaggio level 1 in April 2027: the monthly pay the quota divides.
_NO_CLAUSE_MONTHLY = Decimal("2066.27")
#: Chimica D1 from 1 July 2026: minimo and IPO.
_CHIMICA_MONTHLY = Decimal("2420.26")
_COMMERCIO = ("commercio-confcommercio", "4")
_DMO = ("dmo-federdistribuzione", "IV")


class _NoClause(BundledKnowledgeRepository):
    """The bundle with Agenzie di viaggio without its Sunday-holiday clause."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        work = ccnl.work_rules
        if ccnl_id != _NO_CLAUSE[0] or work is None:
            return ccnl
        work = work.model_copy(update={"sunday_holidays": None})
        return ccnl.model_copy(update={"work_rules": work})


class _NoHolidayHours(_NoClause):
    """The bundle with the operai edili paid by the hour without holiday hours."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = super().load_ccnl(ccnl_id)
        spec = ccnl.parameters.hourly_pay
        if spec is None:
            return ccnl
        spec = spec.model_copy(
            update={"holiday_hours": None, "holiday_provenance": None}
        )
        params = ccnl.parameters.model_copy(update={"hourly_pay": spec})
        return ccnl.model_copy(update={"parameters": params})


def _run(
    ccnl: tuple[str, str],
    year: int,
    month: int,
    *,
    sector: EmploymentSector = EmploymentSector.PRIVATE,
    employment_period: EmploymentPeriod | None = None,
    seniority: SeniorityFact | None = None,
    repo: BundledKnowledgeRepository | None = None,
) -> PeriodResult:
    slug, level = ccnl
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year, month),
            payment_date=date(year, month, 27),
            ccnl_id=slug,
            level_code=level,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(),
            sector=sector,
            employment_period=employment_period,
            seniority=seniority,
        ),
        repo=repo or _NoClause(),
        resolver=bundled_policies(),
    )


def _decisions(result: PeriodResult) -> list[tuple[str, Decimal | None]]:
    return [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == CAPABILITY
    ]


def _limited(result: PeriodResult) -> bool:
    """Check whether the run carries an unresolved holiday quota notice.

    Returns:
        Whether the notice is present.
    """
    return _QUOTA_NOTICE in result.issues


def _quota(result: PeriodResult) -> Decimal:
    return sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday")),
        Decimal(0),
    )


def test_the_statutory_holiday_pays_a_daily_quota() -> None:
    """25 April 2027 pays the monthly pay over the CCNL divisor of 26."""
    result = _run(_NO_CLAUSE, 2027, 4)
    quota = (_NO_CLAUSE_MONTHLY / 26).quantize(Decimal("0.01"))

    assert _decisions(result) == [("statutory", quota)]
    assert _quota(result) == quota
    assert not _limited(result)
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)
    assert dict(decision.inputs) == {
        "days": "2027-04-25",
        "divisor": Decimal(26),
        "monthly": _NO_CLAUSE_MONTHLY,
    }
    assert (decision.rule, decision.rule_version) == (
        "law/sunday-holiday:l260-1949-art5",
        "2027",
    )
    (item,) = (i for i in result.pay_items if i.item_id.startswith("sunday_holiday"))
    assert item.kind == "fixed_allowance_earning"
    assert item.quantity == 1
    assert item.source == "Festività cadente di domenica: L. 260/1949 art. 5"
    (entry,) = (e for e in result.ledger_entries if e.pay_item_id == item.item_id)
    assert entry.account == AccountKind.CASH_EARNINGS
    assert entry.amount == quota
    assert entry.policy_decision_id is not None


def _posted(result: PeriodResult, account: str) -> Decimal:
    return sum(
        (e.amount for e in result.ledger_entries if e.account == account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("ccnl", "monthly", "divisor", "days"),
    [
        # Art. 46 c. 1 and art. 50: the quadri function allowance (art. 46
        # lett. g) is out of the paga mensile, divided by 25; 4 November is
        # among the ex festività art. 41 replaces with rest days.
        (("concia-unic", "A"), Decimal("2973.75") - Decimal("25.82"), 25, 1),
        (_CONCIA, Decimal("2052.32"), 25, 1),
        # Art. 34: 1/26 of the retribuzione mensile fissa; 4 November takes
        # the same quota (art. 30), on the same Sunday.
        (_ALIMENTARI, Decimal("2184.22"), 26, 2),
    ],
    ids=["concia-unic-quadro", "concia-unic", "alimentari-federalimentare"],
)
def test_the_clause_names_its_divisor_and_monthly_pay(
    ccnl: tuple[str, str], monthly: Decimal, divisor: int, days: int
) -> None:
    """1 November 2026 on a Sunday, paid at the clause's quota."""
    result = _run(ccnl, 2026, 11)
    quota = (monthly / divisor * days).quantize(Decimal("0.01"))

    assert _decisions(result) == [("ccnl_clause", quota)]
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)
    assert decision.inputs["monthly"] == monthly
    assert decision.inputs["divisor"] == divisor
    assert not _limited(result)


def test_the_quota_is_paid_on_the_whole_monthly_pay() -> None:
    """Minimo, scatti and allowances, taxed as pay of the month.

    Alimentari PMI level Q with ten years of seniority: the monthly pay of
    July 2027, with no holiday on a Sunday, is the monthly pay the quota of
    15 August divides, and the quota enters the INPS and TFR bases.
    """
    seniority = SeniorityFact(120, date(2027, 1, 1), SenioritySource.PAYSLIP)
    ccnl = ("alimentari-pmi-unionalimentari", "Q")
    july = _run(ccnl, 2027, 7, seniority=seniority)
    august = _run(ccnl, 2027, 8, seniority=seniority)
    quota = (july.period_gross / 26).quantize(Decimal("0.01"))

    (decision,) = (d for d in august.decisions if d.capability == CAPABILITY)
    assert decision.inputs["monthly"] == july.period_gross == Decimal("3818.24")
    assert august.period_gross == july.period_gross + quota
    for account in ("employee_contributions", "tfr_accrual"):
        assert _posted(august, account) > _posted(july, account)


def test_the_ccnl_clause_pays_its_own_holidays() -> None:
    """Chimica pays 1 November on a Sunday at the monthly pay over 25."""
    result = _run(_CHIMICA, 2026, 11)
    quota = (_CHIMICA_MONTHLY / 25).quantize(Decimal("0.01"))

    assert _decisions(result) == [("ccnl_clause", quota)]
    assert _quota(result) == quota == Decimal("96.81")
    assert not _limited(result)
    (item,) = (i for i in result.pay_items if i.item_id.startswith("sunday_holiday"))
    assert item.source == (
        "Festività cadente di domenica: Art. 11 - Riposo settimanale - Giorni festivi"
    )


@pytest.mark.parametrize(
    ("ccnl", "year", "month", "days"),
    [
        # No clause: 1 November is not a holiday of L. 260/1949 art. 5, nor
        # 4 November, on the same first Sunday of November.
        (_NO_CLAUSE, 2026, 11, "2026-11-01,2026-11-01"),
        # 4 November alone, on the first Sunday of November 2027.
        (_NO_CLAUSE, 2027, 11, "2027-11-07"),
        # The statutory holiday of an hourly-paid worker whose CCNL sets no
        # holiday hours, without a daily divisor the engine applies.
        (_EDILIZIA_OPERAI, 2027, 4, "2027-04-25"),
    ],
    ids=["no-clause", "november-fourth", "no-divisor"],
)
def test_an_unsourced_holiday_records_a_notice(
    ccnl: tuple[str, str], year: int, month: int, days: str
) -> None:
    """Nothing is paid; the run explains that without adding a blocker."""
    result = _run(ccnl, year, month, repo=_NoHolidayHours())

    assert _decisions(result) == [("not_paid", Decimal(0))]
    assert _quota(result) == 0
    assert _limited(result)
    assert not _QUOTA_NOTICE.blocks
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)
    assert dict(decision.inputs) == {"days": days}


def test_holidays_paid_as_hours_take_no_sunday_quota() -> None:
    """Edilizia art. 17: the holiday on a Sunday is in the holiday hours.

    "Il trattamento economico per le festività di cui al punto 3) è dovuto
    anche nel caso in cui tali festività coincidano con il sabato o la
    domenica": 25 April 2027 is paid as 8 hours of the stated holidays.
    """
    result = _run(_EDILIZIA_OPERAI, 2027, 4)

    assert _decisions(result) == []
    assert _quota(result) == 0
    assert not _limited(result)


def test_a_holiday_the_clause_leaves_out_takes_the_law() -> None:
    """4 October 2026, not in Chimica art. 11: no quota, no limitation.

    L. 151/2025 art. 1 c. 2 adds 4 October to L. 260/1949 art. 2, not to
    the holidays of art. 5 that take the quota on a Sunday.
    """
    result = _run(_CHIMICA, 2026, 10)

    assert _quota(result) == 0
    assert not _limited(result)


def test_a_public_employment_is_paid_as_a_private_one() -> None:
    """Art. 5 names the "Stato, enti pubblici e datori privati" (2026-11-15)."""
    public = _run(_NO_CLAUSE, 2027, 4, sector=EmploymentSector.PUBLIC)
    private = _run(_NO_CLAUSE, 2027, 4)

    assert _decisions(public) == _decisions(private)
    assert _quota(public) == _quota(private)
    assert _limited(public) == _limited(private)


@pytest.mark.parametrize(
    "employment_period",
    [
        EmploymentPeriod(date(2027, 4, 26)),
        EmploymentPeriod(date(2026, 1, 1), date(2027, 4, 24)),
    ],
    ids=["hired-after", "ended-before"],
)
def test_a_holiday_outside_the_employment_is_ignored(
    employment_period: EmploymentPeriod,
) -> None:
    """A Sunday holiday before the hire or after the end adds nothing."""
    result = _run(_NO_CLAUSE, 2027, 4, employment_period=employment_period)

    assert _decisions(result) == []
    assert not _limited(result)


@pytest.mark.parametrize(
    "employment_period",
    [
        EmploymentPeriod(date(2027, 4, 25)),
        EmploymentPeriod(date(2026, 1, 1), date(2027, 4, 25)),
    ],
    ids=["hired-on-it", "ended-on-it"],
)
def test_a_holiday_within_the_employment_is_paid(
    employment_period: EmploymentPeriod,
) -> None:
    """An employment covering the day, starting or ending on it, is paid."""
    result = _run(_NO_CLAUSE, 2027, 4, employment_period=employment_period)

    assert [reason for reason, _ in _decisions(result)] == ["statutory"]


@pytest.mark.parametrize(
    ("taxed", "bases"),
    [
        ((True, True, True), (3, 3, 3)),
        ((True, False, True), (3, 0, 3)),
        ((False, True, False), (0, 3, 0)),
    ],
)
def test_the_quota_adds_to_the_bases_it_is_taxed_in(
    taxed: tuple[bool, bool, bool], bases: tuple[int, int, int]
) -> None:
    """The quota enters the INPS, TFR and IRPEF bases its treatment names."""
    totals = _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
        limitations=frozenset({"other"}),
    )
    added = SundayHoliday(
        amount=Decimal(3), taxed=taxed, issues=(_QUOTA_NOTICE,)
    ).added_to(totals)

    assert [added.inps_base, added.tfr_base, added.irpef_base] == [
        Decimal(10 + bases[0]),
        Decimal(20 + bases[1]),
        Decimal(30 + bases[2]),
    ]
    assert added.issues == (_QUOTA_NOTICE,)
    assert added.limitations == {"other"}


@pytest.mark.parametrize(("in_base", "tfr"), [(True, "26.75"), (False, "20")])
def test_the_part_out_of_the_tfr_of_two_quotas(*, in_base: bool, tfr: str) -> None:
    """3 + 4 less 0.10 and 0.15, in the TFR base alone, when the item is in it."""
    totals = _EventTotals(
        inps_base=Decimal(10),
        tfr_base=Decimal(20),
        irpef_base=Decimal(30),
        fringe_value=Decimal(0),
        fringe_inps=Decimal(0),
        fringe_irpef=Decimal(0),
        substitute_base=Decimal(0),
    )
    taxed = (True, in_base, True)
    one = SundayHoliday(amount=Decimal(3), taxed=taxed, outside_tfr=Decimal("0.10"))
    two = SundayHoliday(amount=Decimal(4), taxed=taxed, outside_tfr=Decimal("0.15"))
    added = one.plus(two).added_to(totals)

    assert (added.inps_base, added.irpef_base) == (Decimal(17), Decimal(37))
    assert added.tfr_base == Decimal(tfr)


def test_a_month_without_a_sunday_holiday_adds_nothing() -> None:
    """September 2026 has no holiday."""
    result = _run(_CHIMICA, 2026, 9)

    assert _decisions(result) == []
    assert not _limited(result)


@pytest.mark.parametrize(
    ("method", "divisor"),
    [
        (DailyDivisorMethod.BY_22, Decimal(22)),
        (DailyDivisorMethod.BY_25, Decimal(25)),
        (DailyDivisorMethod.BY_26, Decimal(26)),
        (DailyDivisorMethod.BY_30, Decimal(30)),
        (DailyDivisorMethod.BY_HOURLY, None),
    ],
)
def test_the_divisor_follows_the_absence_method(
    method: DailyDivisorMethod, divisor: Decimal | None
) -> None:
    """Without a clause divisor, the CCNL absence divisor applies."""
    rules = load_ccnl("anas").work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    absence = rules.absence_rules.model_copy(update={"daily_divisor_method": method})

    changed = rules.model_copy(update={"absence_rules": absence})
    assert _divisor(changed, None) == divisor


def test_the_divisor_defaults_to_26() -> None:
    """Without work rules or absence rules, the industria divisor of 26."""
    rules = load_ccnl("anas").work_rules
    assert rules is not None

    assert _divisor(None, None) == 26
    assert _divisor(rules.model_copy(update={"absence_rules": None}), None) == 26


def test_the_clause_divisor_prevails() -> None:
    """Chimica art. 16 point 2 divides by 25 despite its hourly absences."""
    rules = load_ccnl("chimica-farmaceutica-federchimica").work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    assert rules.absence_rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY

    assert _divisor(rules, rules.sunday_holidays) == 25
    clause = rules.sunday_holidays
    assert clause is not None
    without = rules.model_copy(
        update={"sunday_holidays": clause.model_copy(update={"divisor": None})}
    )
    assert _divisor(without, without.sunday_holidays) is None


def test_four_november_is_paid_on_the_first_sunday_of_november() -> None:
    """Commercio art. 154: the treatment of a holiday on a Sunday, 7 Nov 2027."""
    result = _run(_COMMERCIO, 2027, 11)
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)

    assert decision.inputs["days"] == "2027-11-07"
    monthly = Decimal(str(decision.inputs["monthly"]))
    assert decision.amount == (monthly / 26).quantize(Decimal("0.01"))
    assert not _limited(result)


def test_a_holiday_a_ccnl_adopted_by_declaration_is_paid() -> None:
    """DMO art. 137 adopts 4 October once in force: paid on Sunday 4 Oct 2026."""
    result = _run(_DMO, 2026, 10)

    assert [reason for reason, _ in _decisions(result)] == ["ccnl_clause"]
    assert not _limited(result)


@pytest.mark.parametrize(
    "ccnl", [_CERAMICA, _CONCIA], ids=["paid-in-august", "replaced-by-rest"]
)
def test_four_november_paid_apart_or_not_adds_nothing_in_november(
    ccnl: tuple[str, str],
) -> None:
    """Ceramica pays it in August, Concia with rest days (art. 41)."""
    result = _run(ccnl, 2027, 11)

    assert _decisions(result) == []
    assert not _limited(result)


def test_the_ex_holiday_of_four_november_is_paid_in_august() -> None:
    """Ceramica industria: 8/173 of the pay of fact with the August pay.

    D1 from July 2026: 1919.29 + 160.46 = 2079.75, * 8 / 173 = 96.1734.
    """
    result = _run(_CERAMICA, 2026, 8)
    monthly = Decimal("2079.75")
    quota = (monthly * 8 / 173).quantize(Decimal("0.01"))

    assert _decisions(result) == [("ex_november_fourth", quota)]
    assert quota == Decimal("96.17")
    (item,) = (
        i for i in result.pay_items if i.item_id.startswith("ex_november_fourth")
    )
    assert item.amount == quota
    assert item.source.startswith("Ex festività 4 novembre: Riposi")
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)
    assert dict(decision.inputs) == {
        "monthly": monthly,
        "hours": Decimal(8),
        "hourly_divisor": Decimal(173),
    }
    assert not _limited(result)
    assert _decisions(_run(_CERAMICA, 2026, 7)) == []


@pytest.mark.parametrize(
    "employment_period",
    [
        EmploymentPeriod(date(2026, 1, 2)),
        EmploymentPeriod(date(2025, 1, 1), date(2026, 12, 30)),
    ],
    ids=["hired-in-the-year", "ends-in-the-year"],
)
def test_a_part_year_ex_holiday_records_the_limitation(
    employment_period: EmploymentPeriod,
) -> None:
    """Paid "in ragione annua": the share of a part year is not sourced."""
    result = _run(_CERAMICA, 2026, 8, employment_period=employment_period)

    assert _decisions(result) == [("ex_november_fourth", Decimal("96.17"))]
    (notice,) = (i for i in result.issues if i.code == "ex_november_fourth_full_quota")
    assert not notice.blocks


@pytest.mark.parametrize(
    "employment_period",
    [None, EmploymentPeriod(date(2026, 1, 1), date(2026, 12, 31))],
    ids=["open-ended", "the-whole-year"],
)
def test_a_whole_year_ex_holiday_records_nothing(
    employment_period: EmploymentPeriod | None,
) -> None:
    """An employment from 1 January to 31 December is paid in full."""
    result = _run(_CERAMICA, 2026, 8, employment_period=employment_period)

    assert "ex_november_fourth_full_quota" not in {i.code for i in result.issues}


def test_a_public_employment_takes_the_ex_holiday_of_its_ccnl() -> None:
    """The clause of the CCNL applies to a public employment too."""
    public = _run(_CERAMICA, 2026, 8, sector=EmploymentSector.PUBLIC)

    assert _decisions(public) == _decisions(_run(_CERAMICA, 2026, 8))
    assert _decisions(public)


_CINEMA = ("cinema-audiovisivi-industria", "3")


def test_easter_sunday_is_paid_where_the_clause_lists_it() -> None:
    """Cinema art. 28 lists "Pasqua": Sunday 28 March 2027, at 1/26."""
    result = _run(_CINEMA, 2027, 3)
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)

    assert decision.reason_code == "ccnl_clause"
    assert decision.inputs["days"] == "2027-03-28"
    monthly = Decimal(str(decision.inputs["monthly"]))
    assert decision.amount == (monthly / 26).quantize(Decimal("0.01"))
    assert not _limited(result)


@pytest.mark.census("esercizi-cinematografici-anec")
def test_anec_pays_easter_sunday() -> None:
    """Esercizi cinematografici art. 61 lists 'il giorno di Pasqua': 28 March 2027."""
    result = _run(("esercizi-cinematografici-anec", "3"), 2027, 3)
    (decision,) = (d for d in result.decisions if d.capability == CAPABILITY)

    assert decision.inputs["days"] == "2027-03-28"
    monthly = Decimal(str(decision.inputs["monthly"]))
    assert decision.amount == (monthly / 26).quantize(Decimal("0.01"))


@pytest.mark.parametrize(
    "ccnl",
    [_CHIMICA, _NO_CLAUSE],
    ids=["clause", "none"],
)
def test_easter_sunday_is_no_holiday_elsewhere(ccnl: tuple[str, str]) -> None:
    """Without "easter" in the clause, or without a clause, nothing in March 2027."""
    result = _run(ccnl, 2027, 3)

    assert _decisions(result) == []
    assert not _limited(result)


@pytest.mark.parametrize(
    ("employment_period", "paid"),
    [
        (EmploymentPeriod(date(2027, 3, 28)), True),
        (EmploymentPeriod(date(2027, 3, 29)), False),
    ],
    ids=["hired-on-easter", "hired-after-easter"],
)
def test_easter_sunday_within_the_employment(
    employment_period: EmploymentPeriod, *, paid: bool
) -> None:
    """Easter is paid only within the employment."""
    result = _run(_CINEMA, 2027, 3, employment_period=employment_period)

    assert bool(_decisions(result)) is paid
