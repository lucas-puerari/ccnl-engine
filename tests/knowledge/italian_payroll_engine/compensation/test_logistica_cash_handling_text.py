"""Logistica, art. 15: the cash indemnity, by the section of the employer.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 15 c. 1 (p. 40): the impiegato "con qualifica di cassiere" takes "5%
  della retribuzione mensile composta da minimo tabellare, eventuali aumenti
  periodici di anzianità e eventuali altri aumenti comunque denominati"; c. 2:
  "agli altri lavoratori, che hanno normalmente maneggio di denaro", 4%;
- art. 61 c. 2 (p. 86, Sezione prima): "Non fanno parte della retribuzione le
  indennità di cui agli artt. 15, 28 e 62";
- art. 74 (p. 94, Sezione seconda): the retribuzione globale holds the
  "indennità maneggio denaro", the retribuzione di fatto does not.

The worker hired in 2015 has 5 increments of 24.79.  At 3rd Super 1970.37 +
30.00 (EPA) + 123.95 = 2124.32: 5% is 106.22 and 4% 84.97.  At C3 1971.61 +
50.00 + 123.95 = 2145.56: 4% is 85.82.  With the EDR of 2021 the month is
2134.32 and 2155.60.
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
    PeriodResult,
)
from italian_payroll_engine.events import OvertimeEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"
_BOTH = pytest.mark.parametrize("ccnl", [_STAFF, _TRAVEL], ids=[_STAFF, _TRAVEL])
_LEVEL = {_STAFF: "3S", _TRAVEL: "C3"}
_MONTH = {_STAFF: Decimal("2134.32"), _TRAVEL: Decimal("2155.60")}
_BASE = {_STAFF: Decimal("2124.32"), _TRAVEL: Decimal("2145.56")}
_FOUR = {_STAFF: Decimal("84.97"), _TRAVEL: Decimal("85.82")}
_CASHIER = frozenset({"cassiere"})
_HANDLER = frozenset({"maneggio_denaro"})
_NONE: frozenset[str] = frozenset()
_HOURLY = "ccnl_hourly_rate_derived"
_HIRED = date(2015, 1, 1)
_JUNE = PayrollRun.regular(2026, 6)
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_FOURTEENTH = PayrollRun.fourteenth(2026, 6)


def _run(
    ccnl: str,
    roles: frozenset[str] | None,
    *,
    legacy: bool | None = False,
    level: str | None = None,
    hired: date = _HIRED,
    run: PayrollRun = _JUNE,
    elements: tuple[IndividualElement, ...] = (),
    contract: Permanent | Apprentice | None = None,
    options: dict[str, str] | None = None,
    events: tuple[OvertimeEvent | SicknessEpisode, ...] = (),
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level or _LEVEL[ccnl],
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=roles,
                individual_elements=elements,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                legacy_section_applicable=legacy,
                options=options or {},
            ),
            facts=PeriodFacts(events=events),
        )
    )


def _cash(result: PeriodResult) -> Decimal:
    return sum(
        (
            i.amount
            for i in result.pay_items
            if i.item_id.startswith((
                "allowance_INDENNITA_CASSA",
                "allowance_MANEGGIO_DENARO",
            ))
        ),
        Decimal(0),
    )


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize("legacy", [False, True], ids=["section-one", "section-two"])
def test_the_cashier_takes_five_per_cent(legacy: bool) -> None:
    """2124.32 x 5% = 106.22; a cashier who handles money is not paid twice."""
    cashier = _run(_STAFF, _CASHIER, legacy=legacy)

    assert _cash(cashier) == Decimal("106.22")
    assert cashier.period_gross == Decimal("2240.54")
    assert _cash(_run(_STAFF, _CASHIER | _HANDLER, legacy=legacy)) == Decimal("106.22")


@_BOTH
@pytest.mark.parametrize("legacy", [False, True], ids=["section-one", "section-two"])
def test_the_others_take_four_per_cent(ccnl: str, legacy: bool) -> None:
    """84.97 at 3rd Super and 85.82 at C3; nothing without the role."""
    assert _cash(_run(ccnl, _HANDLER, legacy=legacy)) == _FOUR[ccnl]
    assert _run(ccnl, _NONE, legacy=legacy).period_gross == _MONTH[ccnl]


@_BOTH
@pytest.mark.parametrize("run", [_THIRTEENTH, _FOURTEENTH], ids=["13th", "14th"])
def test_only_section_two_pays_it_in_the_extra_months(
    ccnl: str, run: PayrollRun
) -> None:
    """Art. 61 c. 2 against art. 74: the month, and the month with the 4%.

    The EDR of 2021 is paid 13 times: 2124.32 and 2145.56 on the 14th.
    """
    month = _BASE[ccnl] if run is _FOURTEENTH else _MONTH[ccnl]
    first = _run(ccnl, _HANDLER, run=run)
    second = _run(ccnl, _HANDLER, run=run, legacy=True)

    assert first.period_gross == month
    assert second.period_gross == month + _FOUR[ccnl]


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("level", "roles", "expected"),
    [
        ("4J", _CASHIER, "0"),
        ("4J", _HANDLER, "76.58"),
        ("Q", _CASHIER, "139.08"),
    ],
    ids=["operaio-cashier", "operaio", "quadro"],
)
def test_the_levels(level: str, roles: frozenset[str], expected: str) -> None:
    """4J holds operai only: 4%, not 5%.  The quadro with the 51.65.

    4J: (1776.16 + 26.67 + 5 x 22.34) x 4% = 1914.53 x 4% = 76.58.  Quadro:
    (2528.31 + 46.67 + 51.65 + 5 x 30.99) x 5% = 2781.58 x 5% = 139.08.
    """
    assert _cash(_run(_STAFF, roles, level=level)) == Decimal(expected)


@pytest.mark.parametrize(
    ("legacy", "expected"),
    [(False, "106.72"), (True, "106.47")],
    ids=["section-one", "section-two"],
)
def test_the_base_counts_the_edr_of_the_section(legacy: bool, expected: str) -> None:
    """In service in 2011: 2134.32 and 2129.32 x 5%; not for one hired later."""
    result = _run(_STAFF, _CASHIER, legacy=legacy, hired=date(2005, 1, 1))

    assert _cash(result) == Decimal(expected)


def test_the_base_counts_a_superminimo() -> None:
    """'eventuali altri aumenti comunque denominati': 2224.32 x 5% = 111.22."""
    raised = (IndividualElement(code="superminimo", monthly=Decimal(100)),)

    assert _cash(_run(_STAFF, _CASHIER, elements=raised)) == Decimal("111.22")


@_BOTH
def test_the_base_counts_the_elemento_perequativo(ccnl: str) -> None:
    """Paid without a territorial agreement: 1.5% of the minimo and EPA is in the base.

    The text leaves it open ('altri aumenti comunque denominati').  At 3rd
    Super (2124.32 + 30.01) x 4% = 86.17; at C3 (2145.56 + 30.32) x 4% = 87.04.
    """
    paid = _run(ccnl, _HANDLER, options={"equalisation_element": "no_agreement"})

    expected = {_STAFF: Decimal("86.17"), _TRAVEL: Decimal("87.04")}
    assert _cash(paid) == expected[ccnl]


@_BOTH
def test_the_base_counts_the_allowance_of_the_special_transports(ccnl: str) -> None:
    """Art. 45 c. 2: 9.80% of the minimo is in the base too, as the 1.5%.

    At 3rd Super (2124.32 + 193.10) x 4% = 92.70; at C3 (2145.56 + 193.22)
    x 4% = 93.55.
    """
    paid = _run(ccnl, _HANDLER, options={"equalisation_element": "special_transport"})

    expected = {_STAFF: Decimal("92.70"), _TRAVEL: Decimal("93.55")}
    assert _cash(paid) == expected[ccnl]


def test_the_hourly_base_and_the_holiday_quota() -> None:
    """The overtime hour counts it in section two; the quota of a Sunday never.

    1 November 2026 is a Sunday: 2124.32 / 22 = 96.56 and / 26 = 81.70.
    """
    hour = (OvertimeEvent(date(2026, 6, 10), Decimal(1)),)
    november = PayrollRun.regular(2026, 11)
    for legacy, base, quota in (
        (False, "2124.32", "96.56"),
        (True, "2230.54", "81.70"),
    ):
        overtime = _run(_STAFF, _CASHIER, legacy=legacy, events=hour)
        (decision,) = [d for d in overtime.decisions if d.reason_code == _HOURLY]
        assert decision.inputs["hourly_base_monthly"] == Decimal(base)
        sunday = _run(_STAFF, _CASHIER, legacy=legacy, run=november)
        (paid,) = [d for d in sunday.decisions if d.capability == "sunday_holiday"]
        assert paid.amount == Decimal(quota)


@pytest.mark.parametrize("legacy", [False, True], ids=["section-one", "section-two"])
def test_it_stays_out_of_the_tfr(legacy: bool) -> None:
    """Art. 37 c. 2 is a closed list: only the 0.50% of 106.22 moves, 0.53.

    158.10 (2134.32 / 13.5) less 10.67 or 11.20, a cent of rounding apart.
    """

    def tfr(roles: frozenset[str]) -> Decimal:
        items = _run(_STAFF, roles, legacy=legacy).pay_items
        return sum((i.amount for i in items if i.item_id.startswith("tfr")), Decimal(0))

    assert tfr(_NONE) - tfr(_CASHIER) in {Decimal("0.53"), Decimal("0.54")}


@pytest.mark.parametrize(
    ("ccnl", "level"), [(_STAFF, "2"), (_TRAVEL, "C3")], ids=[_STAFF, _TRAVEL]
)
def test_unstated_roles_block_the_run(ccnl: str, level: str) -> None:
    """The run leaves the indemnity out and names the fact; an empty set clears it.

    Level 2 names the "cassieri con responsabilità e oneri per errore" (p. 19).
    """
    unstated, stated = (_run(ccnl, roles, level=level) for roles in (None, _NONE))
    (issue,) = [i for i in unstated.issues if i.code == "roles_unknown"]

    assert issue.blocks
    assert issue.fact == "roles"
    assert "MANEGGIO_DENARO" in issue.message
    assert unstated.period_gross == stated.period_gross
    assert not [i for i in stated.issues if i.code == "roles_unknown"]


def test_an_unstated_section_names_the_indemnity() -> None:
    """The run pays the one of the section in force and names the fact."""
    result = _run(_STAFF, _CASHIER, legacy=None)
    messages = [
        i.message
        for i in result.issues
        if i.blocks and i.fact == "legacy_section_applicable"
    ]

    assert _cash(result) == Decimal("106.22")
    assert len(messages) == 1
    assert "INDENNITA_CASSA" in messages[0]


def test_an_apprentice_takes_it_on_the_own_pay() -> None:
    """Hired in 2026, 75%: (1477.78 + 30.00) x 5% = 1507.78 x 5% = 75.39.

    Art. 57 c. 8 reduces the minimo, 1970.37 x 75%, and not the EPA.
    """
    result = _run(
        _STAFF,
        _CASHIER,
        hired=date(2026, 1, 1),
        contract=Apprentice(months_elapsed=5, track="standard"),
    )

    assert _cash(result) == Decimal("75.39")


@pytest.mark.parametrize("legacy", [False, True], ids=["section-one", "section-two"])
def test_a_month_of_sickness_takes_it_off_with_the_pay(legacy: bool) -> None:
    """The whole month is deducted: 2124.32, and 2230.54 with the indemnity."""
    sick = (SicknessEpisode("june", date(2026, 6, 1), date(2026, 6, 30)),)

    def deducted(roles: frozenset[str]) -> Decimal:
        items = _run(_STAFF, roles, legacy=legacy, events=sick).pay_items
        (found,) = [i.amount for i in items if i.item_id.endswith("_abs")]
        return found

    assert deducted(_NONE) == Decimal("2124.32")
    assert deducted(_CASHIER) == Decimal("2230.54")


@pytest.mark.parametrize(
    ("legacy", "extra"),
    [(False, "100.02"), (True, "116.69")],
    ids=["section-one", "section-two"],
)
def test_the_notice_indemnity_counts_it(legacy: bool, extra: str) -> None:
    """Art. 2121 c.c.: one month of notice for a cashier hired in 2025.

    (1970.37 + 30.00) x 5% = 100.02, with the ratei of the 13th and the 14th
    in section two alone: 100.02 x 14 / 12 = 116.69.
    """

    def due(roles: frozenset[str]) -> Decimal:
        worker = Leaver(
            _STAFF,
            "3S",
            date(2025, 6, 1),
            WorkerCategory.IMPIEGATO,
            roles=roles,
            legacy_section=legacy,
        )
        result = terminate(worker, date(2026, 3, 10))
        amount = decision(result, "notice_indemnity_due").amount
        assert amount is not None
        return amount

    assert due(_CASHIER) - due(_NONE) == Decimal(extra)
