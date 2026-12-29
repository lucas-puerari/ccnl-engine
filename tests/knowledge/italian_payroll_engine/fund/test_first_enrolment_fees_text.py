"""The quota una tantum of Fontur (Terme) and of Fondo Est (four CCNLs).

Terme, CCNL of 8 October 2024 art. 77 III (PDF p. 67): "all'atto
dell'iscrizione sarà dovuta al Fondo una quota una tantum per ciascun iscritto
di euro 15 a carico dell'azienda"; regulation of Fontur art. 2 c. 5: "all'atto
della prima iscrizione".  Owed at the hiring of a worker not enrolled before.

Autoscuole, regulation of Fondo Est par. 4.1.7 (p. 6): "esclusivamente all'atto
della prima iscrizione dell'azienda al Fondo [...] 30 euro per ciascun
dipendente [...] in forza all'azienda medesima nel mese di iscrizione, ad
esclusione di quei dipendenti già iscritti in precedenza al Fondo".  A hiring
by a firm of the fund owes none.

Commercio, 2026 text art. 106 (PDF p. 103): 30 euro "esclusivamente dalle
aziende che per la prima volta iscrivano i propri lavoratori al Fondo"; the
same rule in par. 4.1.1 (p. 5) of the regulation.

Confesercenti, 2026 text art. 106 (p. 70): the same words for ASTER.  A worker
enrolled before by another firm is not named and is charged.

Pubblici esercizi FIPE and agenzie di viaggio FIAVET, regulation of Fondo Est
par. 4.1.2 and 4.1.3 (p. 5): 15 euro "per ogni nuovo dipendente assunto, ad
esclusione di quei dipendenti già iscritti in precedenza al Fondo".

The employer pays the fee and the 10% of L. 166/1991 art. 9-bis on it: 16.50
and 33.00.  The pay of the worker is the same with the fee and without.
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
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.results import AccountKind

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine import PeriodResult

_TERME = "aziende-termali-federterme"
_AUTOSCUOLE = "autoscuole-unasca"
_COMMERCIO = "commercio-confcommercio"
_FIPE, _FIAVET = "pubblici-esercizi-fipe-angem", "agenzie-viaggio-fiavet"
_EST = dict.fromkeys((_AUTOSCUOLE, _COMMERCIO, _FIPE, _FIAVET), "fondo_est")
_CONFESERCENTI = "terziario-confesercenti"
_FUND = {_TERME: "fontur_terme", _CONFESERCENTI: "aster", **_EST}
_LEVEL = {_TERME: "5", _CONFESERCENTI: "IV", **dict.fromkeys(_EST, "4")}
_HIRED = date(2026, 3, 2)
_NONE: frozenset[str] = frozenset()
_WORKER, _FIRM = "fund_first_enrolment_unknown", "fund_firm_joining_unknown"


def _run(
    ccnl: str,
    month: int = 3,
    *,
    hired: date = _HIRED,
    joined: frozenset[str] | None = _NONE,
    firm: Mapping[str, date] | None = None,
    pays: bool = True,
    unpaid: bool = False,
    ends: date | None = None,
) -> PeriodResult:
    fund = frozenset({_FUND[ccnl]})
    term = FixedTerm(term_ends_on=date(2026, 9, 30))
    absence = AbsenceEvent(
        hired,
        Decimal(176),
        end_date=date(2026, 3, 31),
        working_days=26,
        suspends_accrual=True,
        no_pay_due=True,
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVEL[ccnl],
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent() if ends is None else term,
                employment_period=EmploymentPeriod(hired, ends),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                funds_joined_before=joined,
                fund_opt_ins=fund,
            ),
            employer=EmployerProfile(
                headcount=Headcount(10),
                contractual_funds=fund if pays else _NONE,
                funds_joined_on=firm or {},
            ),
            facts=PeriodFacts(events=(absence,) if unpaid else ()),
        )
    )


def _share(result: PeriodResult, ccnl: str, account: AccountKind) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account is account and _FUND[ccnl] in e.entry_id
        ),
        Decimal(0),
    )


def _fee(result: PeriodResult, ccnl: str, monthly: str) -> Decimal:
    """Subtract the monthly share.

    Returns:
        What the employer pays the fund above it.
    """
    share = _share(result, ccnl, AccountKind.BILATERAL_FUND_EMPLOYER)
    return share - Decimal(monthly)


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues} & {_WORKER, _FIRM}


@pytest.mark.parametrize(
    ("month", "hired", "joined", "fee", "codes"),
    [
        (3, _HIRED, _NONE, "15.00", set()),
        (3, _HIRED, None, "15.00", {_WORKER}),
        (3, _HIRED, frozenset({"fontur_terme"}), "0.00", set()),
        (4, _HIRED, None, "0.00", set()),
        (3, date(2024, 5, 6), None, "0.00", set()),
    ],
    ids=["first", "unstated", "rehired-or-enrolled-before", "next-month", "in-service"],
)
@pytest.mark.census(_TERME)
def test_terme_owes_the_fee_at_the_hiring_of_a_new_member(
    month: int,
    hired: date,
    joined: frozenset[str] | None,
    fee: str,
    codes: set[str],
) -> None:
    """15.00 once for each worker; a rehired one was in the fund already."""
    result = _run(_TERME, month, hired=hired, joined=joined)

    assert _fee(result, _TERME, "10.00") == Decimal(fee)
    assert _codes(result) == codes


@pytest.mark.parametrize(
    ("hired", "joined", "firm", "fee", "codes"),
    [
        (_HIRED, _NONE, None, "0.00", {_FIRM}),
        (_HIRED, None, date(2019, 1, 1), "0.00", set()),
        (_HIRED, _NONE, date(2026, 3, 16), "30.00", set()),
        (date(2024, 5, 6), _NONE, date(2026, 3, 1), "30.00", set()),
        (date(2024, 5, 6), None, date(2026, 3, 1), "30.00", {_WORKER}),
        (_HIRED, frozenset({"fondo_est"}), date(2026, 3, 1), "0.00", set()),
        (date(2024, 5, 6), None, None, "0.00", set()),
    ],
    ids=[
        "firm-unstated",
        "firm-in-the-fund",
        "firm-joins-hiring",
        "firm-joins-in-service",
        "worker-unstated",
        "rehired-or-enrolled-before",
        "in-service",
    ],
)
@pytest.mark.census(_AUTOSCUOLE)
def test_autoscuole_owes_the_fee_when_the_firm_joins(
    hired: date,
    joined: frozenset[str] | None,
    firm: date | None,
    fee: str,
    codes: set[str],
) -> None:
    """30.00 for the staff of the month the firm joins, no later hiring."""
    days = {} if firm is None else {"fondo_est": firm}
    result = _run(_AUTOSCUOLE, hired=hired, joined=joined, firm=days)

    assert _fee(result, _AUTOSCUOLE, "15.00") == Decimal(fee)
    assert _codes(result) == codes


@pytest.mark.parametrize(("ccnl", "whole"), [(_TERME, "16.50"), (_AUTOSCUOLE, "33.00")])
def test_the_employer_pays_and_the_worker_does_not(ccnl: str, whole: str) -> None:
    """The cost grows by the fee and its 10%; the net does not move."""
    firm = {"fondo_est": _HIRED}
    new = _run(ccnl, firm=firm)
    known = _run(ccnl, firm=firm, joined=frozenset({_FUND[ccnl]}))

    assert new.period_employer_cost - known.period_employer_cost == Decimal(whole)
    assert new.period_net == known.period_net


@pytest.mark.parametrize(("ccnl", "fee"), [(_TERME, "15.00"), (_AUTOSCUOLE, "30.00")])
def test_an_unpaid_first_month_owes_the_fee_alone(ccnl: str, fee: str) -> None:
    """The leave suspends the monthly shares, not the fee of the enrolment."""
    firm = {"fondo_est": _HIRED}
    result = _run(ccnl, firm=firm, unpaid=True)

    assert _fee(result, ccnl, "0.00") == Decimal(fee)
    assert _share(result, ccnl, AccountKind.BILATERAL_FUND_EMPLOYEE) == 0
    known = _run(ccnl, firm=firm, unpaid=True, joined=frozenset({_FUND[ccnl]}))
    assert _fee(known, ccnl, "0.00") == 0


@pytest.mark.parametrize("ccnl", [_TERME, _AUTOSCUOLE])
@pytest.mark.parametrize("unpaid", [False, True])
def test_a_firm_that_does_not_pay_the_fund_owes_no_fee(
    ccnl: str, *, unpaid: bool
) -> None:
    """It owes the element of 16 euro; nothing is told of a fee."""
    result = _run(ccnl, joined=None, pays=False, unpaid=unpaid)

    assert _fee(result, ccnl, "0.00") == 0
    assert _codes(result) == set()


def test_a_fixed_term_does_not_bear_the_fee_for_the_months_left() -> None:
    """Terme art. 77 VI: from April to December, 9 x (10 + 2) = 108, and March 2.

    The fee is "a carico dell'azienda": the months left do not repeat it.
    """
    result = _run(_TERME, ends=date(2026, 3, 31))

    worker = _share(result, _TERME, AccountKind.BILATERAL_FUND_EMPLOYEE)
    assert worker == Decimal("110.00")
    assert _fee(result, _TERME, "10.00") == Decimal("15.00")


def test_an_unpaid_first_month_keeps_the_notice_of_the_firm() -> None:
    """The fee not charged is told in a month the leave suspends, too."""
    result = _run(_AUTOSCUOLE, unpaid=True)

    assert _fee(result, _AUTOSCUOLE, "0.00") == 0
    assert _codes(result) == {_FIRM}


@pytest.mark.parametrize(
    ("ccnl", "monthly"),
    [
        pytest.param(_FIPE, "12.00", marks=pytest.mark.census(_FIPE), id="fipe"),
        pytest.param(_FIAVET, "10.00", marks=pytest.mark.census(_FIAVET), id="fiavet"),
    ],
)
@pytest.mark.parametrize(
    ("joined", "fee", "codes"),
    [
        (None, "15.00", {_WORKER}),
        (_NONE, "15.00", set()),
        (frozenset({"fondo_est"}), "0.00", set()),
    ],
    ids=["unstated", "first", "enrolled-before"],
)
def test_a_worker_of_the_fund_owes_no_second_fee(
    ccnl: str, monthly: str, joined: frozenset[str] | None, fee: str, codes: set[str]
) -> None:
    """Charged unless the worker was in the fund; told when not stated."""
    result = _run(ccnl, joined=joined)

    assert _fee(result, ccnl, monthly) == Decimal(fee)
    assert _codes(result) == codes


@pytest.mark.parametrize(
    ("hired", "joined", "firm", "fee", "codes"),
    [
        (_HIRED, _NONE, None, "0.00", {_FIRM}),
        (_HIRED, None, date(2006, 1, 1), "0.00", set()),
        (_HIRED, _NONE, _HIRED, "30.00", set()),
        (date(2024, 5, 6), _NONE, _HIRED, "30.00", set()),
        (_HIRED, frozenset({"fondo_est"}), _HIRED, "0.00", set()),
        (date(2024, 5, 6), None, None, "0.00", set()),
    ],
    ids=[
        "firm-unstated",
        "firm-in-the-fund",
        "firm-joins-hiring",
        "firm-joins-in-service",
        "enrolled-before",
        "in-service",
    ],
)
@pytest.mark.census(_COMMERCIO)
def test_commercio_owes_the_fee_when_the_firm_joins(
    hired: date,
    joined: frozenset[str] | None,
    firm: date | None,
    fee: str,
    codes: set[str],
) -> None:
    """30.00 on top of the 13.00 of the month, for the staff of that month."""
    days = {} if firm is None else {"fondo_est": firm}
    result = _run(_COMMERCIO, hired=hired, joined=joined, firm=days)

    assert _fee(result, _COMMERCIO, "13.00") == Decimal(fee)
    assert _codes(result) == codes


@pytest.mark.parametrize(
    ("hired", "joined", "firm", "fee", "codes"),
    [
        (_HIRED, None, None, "0.00", {_FIRM}),
        (_HIRED, None, date(2006, 1, 1), "0.00", set()),
        (_HIRED, None, _HIRED, "30.00", set()),
        (date(2024, 5, 6), None, _HIRED, "30.00", set()),
        (_HIRED, frozenset({"aster"}), _HIRED, "30.00", set()),
    ],
    ids=[
        "firm-unstated",
        "firm-in-the-fund",
        "firm-joins-hiring",
        "firm-joins-in-service",
        "enrolled-before",
    ],
)
@pytest.mark.census("terziario-confesercenti")
def test_confesercenti_owes_the_fee_when_the_firm_joins(
    hired: date,
    joined: frozenset[str] | None,
    firm: date | None,
    fee: str,
    codes: set[str],
) -> None:
    """30.00 on top of the 13.00 of the month, for the staff of that month."""
    days = {} if firm is None else {"aster": firm}
    result = _run(_CONFESERCENTI, hired=hired, joined=joined, firm=days)

    assert _fee(result, _CONFESERCENTI, "13.00") == Decimal(fee)
    assert _codes(result) == codes
