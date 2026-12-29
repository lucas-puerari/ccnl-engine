"""Elements whose text keeps them out of every other institute.

- Unionalimentari, text signed on 18 March 2026 (page images): the elemento
  di garanzia retributiva (PDF p. 153) and the premio per obiettivi of the
  panificazione industriale (p. 154) are paid "per 12 mensilità e sono
  comprensivi dell'incidenza su tutti gli istituti contrattuali e di legge,
  compreso il T.F.R., in quanto le Parti ne hanno già tenuto conto nella
  quantificazione degli stessi";
- Assaeroporti art. G37 ter (pp. 47-48): the contribution for the washing of
  the DPI "non inciderà in alcun modo sul calcolo di tutti gli istituti
  indiretti e differiti, contrattuali e legali"; the EDR, art. G22 (p. 39), is
  paid "per 12 mensilità annue e senza effetti sugli altri istituti", the TFR
  apart.

Monthly pay without the element, by hand, in March 2026:

- level 4 1746.87 + 525.02 + 10.33 = 2282.22 (EGR 26.46);
- 3rd B of the panificazione 1476.40 + 522.81 + 28.04 = 2027.25 (premio
  19.84);
- Assaeroporti 5 1233.18 + 520.40 = 1753.58 (contribution 10, EDR 39.93),
  from July 2026 1289.77 + 520.40 = 1810.17.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, NamedTuple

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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode

if TYPE_CHECKING:
    from italian_payroll_engine.events import SicknessEpisode
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 6, 1)


class _Case(NamedTuple):
    ccnl_id: str
    level: str
    code: str
    subsector: str | None = None
    roles: frozenset[str] = frozenset()


_EGR = _Case("alimentari-pmi-unionalimentari", "4", "EGR")
_PREMIO = _Case(
    "alimentari-pmi-unionalimentari",
    "P3B",
    "PREMIO_OBIETTIVI_PANIFICAZIONE",
    "panificazione_industriale",
)
_DPI = _Case(
    "trasporto-aereo-assaeroporti",
    "5",
    "CONTRIBUTO_DPI",
    roles=frozenset({"lavaggio_dpi"}),
)
_IDS = ["egr", "premio", "dpi"]


def _run(
    case: _Case,
    month: int,
    *events: NoticeIndemnityEvent | SicknessEpisode,
    ended: date | None = None,
) -> PeriodResult:
    period = (
        EmploymentPeriod(_HIRED)
        if ended is None
        else EmploymentPeriod(
            _HIRED, ended, ended_by=TerminationCause.DISMISSAL, just_cause=False
        )
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 28),
            employment=Employment(
                ccnl_id=case.ccnl_id,
                level_code=case.level,
                category=WorkerCategory.IMPIEGATO,
                roles=case.roles,
                contract_type=Permanent(),
                employment_period=period,
                full_time_week_days=5,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                subsector=case.subsector,
                second_level_premium=False,
            ),
            facts=PeriodFacts(events=events),
        )
    )


def _amounts(result: PeriodResult, part: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if part in i.item_id]


@pytest.mark.parametrize(
    ("case", "amount"),
    [(_EGR, "1331.30"), (_PREMIO, "1182.56"), (_DPI, "2045.84")],
    ids=_IDS,
)
def test_the_notice_indemnity_does_not_hold_it(case: _Case, amount: str) -> None:
    """The month without the element x 14 / 12.

    2662.59 and 2365.125 for half a month (with the elements 1344.53 and
    1192.48), 2045.84 for the whole month of Assaeroporti (2102.43).
    """
    ended = date(2026, 3, 10)
    result = _run(case, 3, NoticeIndemnityEvent(ended), ended=ended)

    assert [i.amount for i in result.pay_items if "notice" in i.kind] == [
        Decimal(amount)
    ]


@pytest.mark.parametrize(
    ("case", "paid", "quota"),
    [(_EGR, "26.46", "438.90"), (_PREMIO, "19.84", "389.85"), (_DPI, "10", "337.23")],
    ids=_IDS,
)
def test_a_sickness_pays_it_whole(case: _Case, paid: str, quota: str) -> None:
    """9 to 13 March, five days of 1 / 26 of the month without the element.

    Unionalimentari 87.78 x 5 and 77.97 x 5 (with the elements 88.80 and
    78.73 a day), Assaeroporti 1753.58 x 5 / 26 (346.83 with the two).
    """
    sick = _run(case, 3, sickness_episode("s", date(2026, 3, 9), date(2026, 3, 13)))

    assert _amounts(sick, case.code) == [Decimal(paid)]
    assert _amounts(sick, "_abs") == [Decimal(quota)]


@pytest.mark.parametrize(
    ("case", "quota"),
    [(_EGR, "175.56"), (_PREMIO, "155.94"), (_DPI, "69.62")],
    ids=_IDS,
)
def test_a_holiday_on_sunday_does_not_hold_it(case: _Case, quota: str) -> None:
    """1 November 2026: a 26th of the month without the element.

    Unionalimentari pays 4 November too on the first Sunday of the month
    (art. 31): 87.78 x 2 and 77.97 x 2.  Assaeroporti 1810.17 / 26 = 69.62.
    """
    assert _amounts(_run(case, 11), "sunday_holiday") == [Decimal(quota)]


@pytest.mark.parametrize(
    ("ccnl_id", "codes", "levels"),
    [
        (_EGR.ccnl_id, {_EGR.code, _PREMIO.code}, 16),
        (_DPI.ccnl_id, {_DPI.code}, 11),
    ],
    ids=["unionalimentari", "assaeroporti"],
)
def test_every_level_carries_the_same_marks(
    ccnl_id: str, codes: set[str], levels: int
) -> None:
    """Out of the TFR, the indemnities, the quotas and the hourly base."""
    ccnl = load_ccnl(ccnl_id)
    marks = [
        (a.tfr_relevant, a.indemnity_relevant, a.absence_relevant)
        for level in ccnl.levels
        for a in level.fixed_allowances
        if a.code in codes
    ]
    assert marks == [(False, False, False)] * levels

    work = ccnl.work_rules
    assert work is not None
    assert work.time_supplements is not None
    assert codes <= set(work.time_supplements.hourly_base_excluded)
