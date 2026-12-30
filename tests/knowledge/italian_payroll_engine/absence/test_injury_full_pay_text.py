"""The pay of a work injury in six more CCNLs, from the clause of each.

- Metalmeccanica artigianato (EBNA print of 2026, PDF a59a04ea838a), art. 58
  (pp. 189-190): the operai 100% of the net pay, "fino alla guarigione
  clinica"; art. 65 (pp. 198-200): the impiegati the whole pay for two months,
  three over five years, then half for four and five.
- Tessile-moda e chimica-ceramica artigianato (2024, PDF a42631366ff4), art.
  110 (p. 127): the operai 100% of the net pay; art. 118 (p. 132): the
  impiegati the whole pay for 6 or 10 months, in the occhialeria to the
  recovery; art. 98 (pp. 117-119): chimica and ceramica 100% of the net pay.
- Anaste (2026, PDF e02bac8a5fd3), arts. 65-67 (p. 62): 100%, INAIL's part
  "anticipate dal datore di lavoro".
- ABI (2019, PDF 84972532ec2c), art. 62 (pp. 136-137): "l'intero trattamento
  economico" for 6 to 22 months, less what INAIL owes the worker.
- Confimi (2021, PDF 53af5610412d), arts. 47-48 (pp. 170-175): the net pay in
  full for the period art. 48 pays a sickness, INAIL's part advanced.
- Legno-lapidei artigianato (2014, PDF d5b66672860a), art. 49 (pp. 48-49):
  "fino al 100% della retribuzione netta dal 1º giorno e sino a guarigione
  clinica".

Injury of Wednesday 4 March 2026, recovered on the 13th: 5, 6 and 7 March are
the waiting days, three 26ths of the pay; 8 to 13 are five 26ths and six days
of INAIL. In the metal crafts a day is 8 hours over 173, on five days a week.
The long one is of Friday 9 January. INAIL pays 60% of a sixth of the week, 75%
from the 91st day. The daily base includes x 13 / 12
for the 13th month of these CCNLs; round only the run's indemnity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import NamedTuple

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
from italian_payroll_engine.events import SicknessEpisode, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_METAL = "metalmeccanico-artigianato"
_TESSILE = "tessile-moda-artigianato-confartigianato"
_ANASTE = "istituzioni-servizi-socio-assistenziali-anaste"
_ABI = "bancari-abi"
_CONFIMI = "metalmeccanico-confimi-pmi"
_LEGNO = "legno-lapidei-artigianato-confartigianato"
_OPERAIO = WorkerCategory.OPERAIO
_IMPIEGATO = WorkerCategory.IMPIEGATO
_HIRED = date(2025, 1, 1)
_IN_PROBATION = date(2026, 2, 1)
_OPEN = "injury_top_up_open"


class _Paid(NamedTuple):
    """What a run pays for the injury.

    Attributes:
        waiting: The waiting days.
        inail: The INAIL indemnity.
        top_up: The top-up of the company.
        advanced: Whether the company advances the indemnity.
        issues: The codes of the issues on the injury.
    """

    waiting: str
    inail: str
    top_up: str
    advanced: str
    issues: tuple[str, ...]


def _injury(
    ccnl_id: str,
    level: str,
    category: WorkerCategory | None,
    last: date = date(2026, 3, 13),
    *,
    hired: date = _HIRED,
    subsector: str | None = None,
    hours: str | None = None,
) -> _Paid:
    """Run the month the injury ends in.

    Returns:
        The pay of the injury of 4 March, or of 9 January when ``last`` is
        another day.
    """
    week = None if hours is None else WeeklyHours(Decimal(hours))
    injury_on = date(2026, 3, 4) if last == date(2026, 3, 13) else date(2026, 1, 9)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, last.month),
            payment_date=date(2026, last.month, 27),
            facts=PeriodFacts(events=(WorkInjuryEvent(injury_on, last),)),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    None,
                    probation_until=(
                        date(2026, 7, 31) if hired == _IN_PROBATION else None
                    ),
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                weekly_hours=week,
                full_time_weekly_hours=week,
            ),
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        )
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    paid = {key: str(value) for key, value in decision.inputs.items()}
    return _Paid(
        paid["carenza"],
        paid["indemnity"],
        paid["integration"],
        paid["indemnity_advanced"],
        tuple(i.code for i in result.issues if i.capability == "workplace_injury"),
    )


@pytest.mark.census("metalmeccanico-artigianato")
def test_metal_crafts_operai() -> None:
    """1,656.98 x 8 / 173 = 76.624: Thursday and Friday 153.25; 5 days 383.12.

    INAIL: 1,656.98 / 173 x 40 x 0.60 x 13 / 12 = 249.03.
    FSBA worker share 0.25% (20 employees): 1 - 0.0919 - 0.0025 = 0.9056.
    Net top-up: 383.12 - 249.03 / 0.9056 = 108.13.
    """
    paid = _injury(_METAL, "4", _OPERAIO)
    assert paid == ("153.25", "249.03", "108.13", "no", ())


@pytest.mark.census("metalmeccanico-artigianato")
def test_metal_crafts_past_150_days() -> None:
    """8 June is the 150th day after 9 January, 9 June the first past them.

    To 8 June the 8 calendar days at 75% pay INAIL 415.04; against
    6 days 459.74, less 415.04 / (1 - 0.0919 - 0.0025) = 458.30: 1.44.
    To the 30th INAIL is 1,556.41; its gross equivalent exceeds
    1,656.98, so the top-up is zero, with no limit in this sector.
    """
    within = _injury(_METAL, "4", _OPERAIO, date(2026, 6, 8))
    assert (within.top_up, within.issues) == ("1.44", ())
    past = _injury(_METAL, "4", _OPERAIO, date(2026, 6, 30))
    assert (past.top_up, past.issues) == ("0.00", ())


@pytest.mark.census("metalmeccanico-artigianato")
def test_metal_crafts_impiegati() -> None:
    """Gross: 383.12 - 249.03 = 134.09.

    Two months from 10 January end on 9 March: 6 days 459.74 less 9 days of
    INAIL 373.54 = 86.20. Over five years three end on 9 April: 7 days of
    1,722.14 x 8 / 173 are 557.45, less 9 days INAIL 388.23 = 169.22.
    The half pay after them is below INAIL's 60% and 75%.
    """
    paid = _injury(_METAL, "4", _IMPIEGATO)
    assert paid == ("153.25", "249.03", "134.09", "no", ())
    two = _injury(_METAL, "4", _IMPIEGATO, date(2026, 3, 31))
    three = _injury(_METAL, "4", _IMPIEGATO, date(2026, 4, 30), hired=date(2019, 1, 1))
    assert (two.top_up, three.top_up) == ("86.20", "169.22")


def test_metal_crafts_without_the_category() -> None:
    """The operaio rule applies: 383.12 - 249.03 / 0.9056 = 108.13.

    0.9056 = 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
    """
    paid = _injury(_METAL, "4", None)
    assert (paid.top_up, paid.issues) == ("108.13", ("injury_category_unknown",))


@pytest.mark.parametrize(
    ("level", "category", "subsector", "expected"),
    [
        # Waiting 178.97; five twenty-sixths of 1,551.03, less the gross
        # equivalent of INAIL's unrounded six days (1,551.03 / 173 hours,
        # 40 hours, 60%, 13/12) at 0.9056: 40.87. The divisor comprises
        # 9.19% INPS and 0.25% FSBA.
        ("3", _OPERAIO, None, ("178.97", "233.10", "40.87", "no", ())),
        # The same 5 days gross: 298.28 - 233.10 = 65.18.
        ("3", _IMPIEGATO, None, ("178.97", "233.10", "65.18", "no", ())),
        # 1,572.09 a month: 302.33 - 236.27 = 66.05.
        ("3", _IMPIEGATO, "occhialeria", ("181.40", "236.27", "66.05", "no", ())),
        # 1,649.47 a month, net: 317.21 - 247.90 / 0.9056 = 43.47.
        ("3", _IMPIEGATO, "chimica", ("190.32", "247.90", "43.47", "no", ())),
        # 1,621.72 a month, net: 311.87 - 243.73 / 0.9056 = 42.73.
        # 0.9056 = 1 - 0.0919 INPS - 0.0025 FSBA.
        ("D", _IMPIEGATO, "ceramica", ("187.12", "243.73", "42.73", "no", ())),
    ],
)
def test_tessile_moda(
    level: str,
    category: WorkerCategory,
    subsector: str | None,
    expected: tuple[object, ...],
) -> None:
    """Net for the operai, chimica and ceramica, gross for the other impiegati."""
    assert _injury(_TESSILE, level, category, subsector=subsector) == expected


@pytest.mark.parametrize(
    ("category", "hired", "subsector", "expected"),
    [
        # Six months end on 9 July: 8 days 477.24 - 437.07 at 75%.
        (_IMPIEGATO, _HIRED, None, ("40.17", (_OPEN,))),
        # Over ten years ten months: 24 days 1,462.22 - 1,388.74.
        (_IMPIEGATO, date(2015, 1, 1), None, ("73.49", ())),
        # To the recovery: 1,451.16 - 1,378.23 = 72.93.
        (_IMPIEGATO, _HIRED, "occhialeria", ("72.93", ())),
        # 1,431.72 - 1,359.77 / 0.9081 is below zero: no top-up.
        (_OPERAIO, _HIRED, None, ("0.00", ())),
    ],
)
def test_tessile_moda_past_six_months(
    category: WorkerCategory,
    hired: date,
    subsector: str | None,
    expected: tuple[str, tuple[str, ...]],
) -> None:
    """Injury of 9 January, run of 1 to 28 July."""
    paid = _injury(
        _TESSILE, "3", category, date(2026, 7, 28), hired=hired, subsector=subsector
    )
    assert (paid.top_up, paid.issues) == expected


@pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")
def test_anaste() -> None:
    """1,637.06 / 26 = 62.964: 3 days 188.89; 5 days 314.82.

    The week is 38 hours and the divisor 164: INAIL
    1,637.06 / 164 x 38 x 60% x 13 / 12 = 246.56.
    Top-up: 314.82 - 246.56 = 68.26.
    """
    paid = _injury(_ANASTE, "5", _IMPIEGATO, hours="38")
    assert paid == ("188.89", "246.56", "68.26", "yes", ())


@pytest.mark.census("bancari-abi")
def test_abi() -> None:
    """2,890.41 x 13 / 360 = 104.376 each working day (the "criterio comune").

    Two of the three waiting days are working days: 208.75. Then five days,
    521.88, less INAIL 338.52 x 13 / 12 = 366.73: top-up 155.16.
    Six months end on 9 July: 7 days 730.63 less 9 of INAIL 687.62 = 43.02.
    Over five years eight months: the 20 days, 2,087.52, are below the
    2,175.93 of INAIL, no top-up.
    In probation the law alone pays 60% of 208.75.
    """
    paid = _injury(_ABI, "3A2", _IMPIEGATO)
    assert paid == ("208.75", "366.73", "155.16", "no", ())
    six = _injury(_ABI, "3A2", _IMPIEGATO, date(2026, 7, 28))
    assert (six.top_up, six.issues) == ("43.02", ())
    eight = _injury(_ABI, "3A2", _IMPIEGATO, date(2026, 7, 28), hired=date(2020, 1, 1))
    assert (eight.top_up, eight.issues) == ("0.00", ())
    probation = _injury(_ABI, "3A2", _IMPIEGATO, hired=_IN_PROBATION)
    assert probation[:4] == ("125.25", "366.73", "0", "no")


@pytest.mark.census("metalmeccanico-confimi-pmi")
def test_confimi() -> None:
    """2,201.35 / 26 = 84.667: 3 days 254.00; 5 days 423.34.

    INAIL: 2,201.35 / 173 x 40 x 0.60 x 13 / 12 = 330.84.
    Net top-up: 423.34 - 330.84 / 0.9051 = 57.81. The same in
    probation: art. 47 covers the "lavoratore assente per infortunio".
    """
    paid = _injury(_CONFIMI, "5", _OPERAIO)
    assert paid == ("254.00", "330.84", "57.81", "yes", ())
    assert _injury(_CONFIMI, "5", _OPERAIO, hired=_IN_PROBATION) == paid


@pytest.mark.census("metalmeccanico-confimi-pmi")
def test_confimi_after_122_days() -> None:
    """9 January: 11 May is the 122nd day, 11 July the 183rd, still in full.

    June: 2,251.35 - 2,114.71 / 0.9051 is below zero; at the 80% of
    art. 48 nothing. July to the 11th: 10 days 865.90 - 11 days INAIL
    775.39 / 0.9051 = 9.21. From three years to 10 October: 24 days
    2,132.89 - 2,025.69 / 0.9051 is below zero.
    """
    end = _injury(_CONFIMI, "5", _OPERAIO, date(2026, 5, 11))
    assert end.issues == ()
    past = _injury(_CONFIMI, "5", _OPERAIO, date(2026, 5, 12))
    assert past.issues == (_OPEN,)
    june = _injury(_CONFIMI, "5", _OPERAIO, date(2026, 6, 30))
    assert (june.top_up, june.issues) == ("0.00", (_OPEN,))
    july = _injury(_CONFIMI, "5", _OPERAIO, date(2026, 7, 28))
    assert (july.top_up, july.issues) == ("9.21", (_OPEN, _OPEN))
    longer = _injury(_CONFIMI, "5", _OPERAIO, date(2026, 7, 28), hired=date(2022, 1, 1))
    assert (longer.top_up, longer.issues) == ("0.00", (_OPEN,))


@pytest.mark.census("legno-lapidei-artigianato-confartigianato")
def test_legno_and_lapidei() -> None:
    """1,639.71 / 26 = 63.066: 189.20; 5 days 315.33.

    INAIL 1,639.71 / 174 x 40 x 0.60 x 13 / 12 = 245.01;
    net top-up 315.33 - 245.01 / 0.9056 = 44.78. The impiegati the same.
    The lapidei: 330.52 - 256.82 / 0.9056 = 46.93.
    Here 0.9056 = 1 - 0.0919 INPS - 0.0025 FSBA (20 employees).
    """
    operaio = _injury(_LEGNO, "D", _OPERAIO)
    assert operaio == ("189.20", "245.01", "44.78", "no", ())
    assert _injury(_LEGNO, "D", _IMPIEGATO) == operaio
    lapidei = _injury(_LEGNO, "5", _OPERAIO, subsector="lapidei")
    assert lapidei == ("198.31", "256.82", "46.93", "no", ())


@pytest.mark.census("bancari-abi")
def test_abi_injury_is_available_to_the_next_sickness_run() -> None:
    """Art. 66(2): ten injury days and five sickness days share the history."""
    employer = EmployerProfile(headcount=Headcount(20), sickness_window_counting=True)
    january = commercio_run(
        WorkInjuryEvent(date(2026, 1, 7), date(2026, 1, 16)),
        month=1,
        ccnl_id=_ABI,
        level_code="3A1",
        employer=employer,
    )
    february = commercio_run(
        SicknessEpisode("feb", date(2026, 2, 9), date(2026, 2, 13)),
        month=2,
        ccnl_id=_ABI,
        level_code="3A1",
        employer=employer,
        opening=january.closing_state,
    )
    history = february.closing_state.accrual.sickness_episodes
    assert [episode.days for episode in history] == [10, 5]
    (sick,) = [item for item in february.decisions if item.capability == "sickness"]
    assert sick.amount == Decimal("499.21")
