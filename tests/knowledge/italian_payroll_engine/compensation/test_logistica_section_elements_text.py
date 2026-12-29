"""Logistica: the pay elements by section and without a territorial agreement.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 71 c. 6 (pp. 93-94, Sezione seconda): "ai lavoratori in servizio alla
  data del 26 gennaio 2011 è riconosciuto un elemento distinto della
  retribuzione non riassorbibile pari a 5 euro mensili al 3° Super da
  riparametrare"; art. 60 c. 8 (p. 85) gives the other firms 10 euro;
- art. 17, norme transitorie (p. 41), "Ex CCNL autotrasporto, spedizione
  merci e logistica": "Per i lavoratori assunti prima dell'1 giugno 2000 il
  numero di scatti è pari a 8", where c. 1 stops at 5;
- art. 38 c. 5 (p. 56): without a territorial agreement within the terms "un
  elemento perequativo [...] pari al 1,5% del minimo conglobato".

The runs are of June 2026, whose 2 June is a Tuesday: no holiday on a day off
adds to the pay.  At 3rd Super the minimo is 1970.37, the EPA 30.00, the EDR
of 2021 10.00 and an increment 24.79, and at C3 1971.61, 50.00, 10.00 and
24.79.  1.5% of 1970.37 + 30.00 is 30.01 and of 1971.61 + 50.00 is 30.32: the text
does not settle whether the 'minimo conglobato' holds the EPA, and the reading
better for the worker is taken.  The minimo alone gives 29.56 and 29.57.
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
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
_LEVEL = {_STAFF: "3S", _TRAVEL: "C3"}
_NEW = date(2026, 1, 1)
_IN_2011 = date(2005, 1, 1)
_JUNE = PayrollRun.regular(2026, 6)
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)

_SECTION_TWO = {
    _STAFF: {
        "Q": "6.45",
        "1": "6.03",
        "2": "5.54",
        "3S": "5.00",
        "3": "4.88",
        "4": "4.63",
        "5": "4.42",
        "6": "4.13",
    },
    _TRAVEL: {
        "C3": "5.00",
        "B3": "5.00",
        "A3": "5.00",
        "F2": "4.88",
        "E2": "4.88",
        "D2": "4.88",
        "H1": "4.63",
        "G1": "4.63",
    },
}


def _run(
    ccnl: str,
    hired: date,
    *,
    legacy: bool | None = False,
    run: PayrollRun = _JUNE,
    option: str | None = "not_due",
    contract: Permanent | Apprentice | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 16),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=_LEVEL[ccnl],
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=legacy,
                options={} if option is None else {"equalisation_element": option},
            ),
        )
    )


def _gross(result: PeriodResult) -> Decimal:
    return result.period_gross


def _section_blockers(result: PeriodResult) -> list[str]:
    return [
        i.message
        for i in result.issues
        if i.blocks and i.fact == "legacy_section_applicable"
    ]


@_BOTH
def test_the_edr_2011_table_of_section_two(ccnl: str) -> None:
    """Art. 71 c. 6: the amounts of pp. 93-94, none for 4J, 6J and the riders."""
    amounts = {
        level.code: str(a.monthly.value_at(date(2026, 6, 1)))
        for level in load_ccnl(ccnl).levels
        for a in level.fixed_allowances
        if a.code == "EDR_2011_SEZIONE_SECONDA"
    }

    assert amounts == _SECTION_TWO[ccnl]


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@_BOTH
def test_the_edr_2011_follows_the_section(ccnl: str) -> None:
    """In service in 2011: 10.00, 5.00 in section two, 10.00 when not stated."""
    one = _run(ccnl, _IN_2011)
    two = _run(ccnl, _IN_2011, legacy=True)
    unstated = _run(ccnl, _IN_2011, legacy=None)

    assert _gross(one) - _gross(two) == Decimal("5.00")
    assert _gross(unstated) == _gross(one)
    assert _section_blockers(one) == _section_blockers(two) == []
    (message,) = _section_blockers(unstated)
    assert message.startswith("the CCNL sets EDR_2011 by the section")


@_BOTH
def test_the_section_two_edr_is_in_the_thirteenth_month(ccnl: str) -> None:
    """'incide su tutti gli istituti': 5.00 less than section one there too."""
    one = _run(ccnl, _IN_2011, run=_THIRTEENTH)
    two = _run(ccnl, _IN_2011, run=_THIRTEENTH, legacy=True)

    assert _gross(one) - _gross(two) == Decimal("5.00")


@_BOTH
def test_a_worker_hired_after_2011_does_not_need_the_section(ccnl: str) -> None:
    """No EDR, five increments at most: the same pay and no missing fact."""
    results = [_run(ccnl, _NEW, legacy=s) for s in (False, True, None)]

    assert len({_gross(r) for r in results}) == 1
    assert [_section_blockers(r) for r in results] == [[], [], []]


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@_BOTH
def test_the_staff_hired_before_june_2000_has_eight_increments(ccnl: str) -> None:
    """31 May 2000 against 1 June 2000: 8 x 24.79 against 5 x 24.79, 74.37 more."""
    before = _run(ccnl, date(2000, 5, 31))
    after = _run(ccnl, date(2000, 6, 1))

    assert _gross(before) - _gross(after) == Decimal("74.37")


@_BOTH
def test_section_two_keeps_five_increments(ccnl: str) -> None:
    """The norma is of the 'Ex CCNL autotrasporto': 74.37 and 5.00 less."""
    one = _run(ccnl, date(1999, 1, 1))
    two = _run(ccnl, date(1999, 1, 1), legacy=True)
    unstated = _run(ccnl, date(1999, 1, 1), legacy=None)

    assert _gross(one) - _gross(two) == Decimal("79.37")
    assert _gross(unstated) == _gross(one)
    (message,) = _section_blockers(unstated)
    assert "EDR_2011, the maximum of the seniority increments by" in message


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@_BOTH
def test_no_territorial_agreement_owes_the_equalisation_element(ccnl: str) -> None:
    """1.5% of the minimo and the EPA, 30.01 and 30.32, in June and in the 13th."""
    due = Decimal("30.01") if ccnl == _STAFF else Decimal("30.32")

    for run in (_JUNE, _THIRTEENTH):
        owed = _run(ccnl, _NEW, run=run, option="no_agreement")
        assert _gross(owed) - _gross(_run(ccnl, _NEW, run=run)) == due


@_BOTH
def test_the_equalisation_element_leaves_the_increments_out(ccnl: str) -> None:
    """In service since 2005, five increments and the EDR: the same amount."""
    due = Decimal("30.01") if ccnl == _STAFF else Decimal("30.32")
    owed = _run(ccnl, _IN_2011, option="no_agreement")

    assert _gross(owed) - _gross(_run(ccnl, _IN_2011)) == due


@_BOTH
def test_an_unstated_agreement_pays_none_with_a_notice(ccnl: str) -> None:
    """The run pays as with an agreement and names the option, not blocking."""
    unstated = _run(ccnl, _NEW, option=None)
    (notice,) = [
        i for i in unstated.issues if i.code == "option_equalisation_element_unstated"
    ]

    assert _gross(unstated) == _gross(_run(ccnl, _NEW))
    assert not notice.blocks
    assert notice.message.startswith(
        "the elements ELEMENTO_PEREQUATIVO, INDENNITA_TRASPORTI_SPECIALI of the level"
    )


def test_an_apprentice_is_paid_the_element_whole() -> None:
    """Art. 57 c. 8 reduces 'il minimo contrattuale' alone, as for the EPA: 30.01."""
    apprentice = Apprentice(months_elapsed=5, track="standard")
    owed = _run(_STAFF, _NEW, option="no_agreement", contract=apprentice)
    other = _run(_STAFF, _NEW, contract=apprentice)

    assert _gross(owed) - _gross(other) == Decimal("30.01")
