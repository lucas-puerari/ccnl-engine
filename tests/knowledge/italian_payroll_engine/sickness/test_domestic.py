"""Sick pay of the CCNL lavoro domestico: the employer pays, days counted in a year.

Source: CCNL sulla disciplina del rapporto di lavoro domestico of 28 October
2025 (https://lavorodomestico.assindatcolf.it/wp-content/uploads/2026/04/
CCNL.pdf), Art. 27 (pp. 37-38) and chiarimento a verbale 2 (p. 56):

- c. 4: the job is kept "per anzianità oltre i 2 anni, 180 giorni di
  calendario";
- c. 6: "I periodi di cui al comma 4 saranno aumentati del 50% in caso di
  malattia oncologica, documentata dalla competente ASL" (p. 39);
- c. 7: "decorre in caso di malattia la retribuzione globale di fatto per
  un massimo di 8, 10, 15 giorni complessivi nell'anno [...] fino al 3°
  giorno consecutivo, il 50% [...] dal 4° giorno in poi, il 100%";
- chiarimento 2: "giorni di calendario" are thirtieths of the monthly pay,
  "esempio: malattia".

INPS pays no sickness indemnity to colf and badanti (INPS, Indennità di
malattia per lavoratori dipendenti: "Non spetta a [...] collaboratori
familiari (colf e badanti)").

Convivente level CS, Tabella A 1,193.84, one seniority step of 47.75 (36
months of seniority): 1,241.59 a month, 41.386 a day.
"""

from __future__ import annotations

from datetime import date, timedelta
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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)

_ENGINE = PayrollEngine.bundled()


def _march(last: date) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="lavoro-domestico-convivente",
                level_code="CS",
                seniority=SeniorityFact(36, date(2026, 1, 1), SenioritySource.PAYSLIP),
                weekly_hours=WeeklyHours(Decimal(54)),
                full_time_weekly_hours=WeeklyHours(Decimal(54)),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2023, 1, 1)),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(234)),
                events=(SicknessEpisode("A", date(2026, 3, 2), last),),
            ),
        )
    )


def _by_kind(result: PeriodResult) -> dict[str, Decimal]:
    totals: dict[str, Decimal] = {}
    for item in result.pay_items:
        if "_evt" in item.item_id:
            totals[item.kind] = totals.get(item.kind, Decimal(0)) + item.amount
    return totals


def test_five_days_half_pay_then_full_pay() -> None:
    """2-6 March: 1,241.59 * 5 / 30 = 206.93 deducted.

    Days 1-3 at 50%: 1,241.59 * 3 / 30 * 0.5 = 62.08; days 4-5 in full:
    1,241.59 * 2 / 30 = 82.77.  INPS pays nothing.
    """
    assert _by_kind(_march(date(2026, 3, 6))) == {
        "absence_deduction": Decimal("206.93"),
        "sickness_item": Decimal("144.85"),
    }


def test_days_past_the_fifteenth_are_unpaid() -> None:
    """2-21 March: 20 days, 3 at 50% and 12 in full, the last 5 unpaid.

    Deducted by component: 1,193.84 * 20 / 30 = 795.89 and 47.75 * 20 / 30
    = 31.83, together 827.72; paid 62.08 + 1,241.59 * 12 / 30 = 496.64.
    """
    result = _march(date(2026, 3, 21))

    assert _by_kind(result) == {
        "absence_deduction": Decimal("827.72"),
        "sickness_item": Decimal("558.72"),
    }
    (decision,) = (d for d in result.decisions if d.capability == "sickness")
    assert decision.inputs["divisor_method"] == "by_30"
    assert decision.inputs["inps_cover"] == "false"
    assert decision.inputs["band_full_pay_days"] == Decimal(15)


_DOMESTIC = (
    "lavoro-domestico-convivente",
    "lavoro-domestico-convivente-orario-ridotto",
    "lavoro-domestico-non-convivente",
)
_START = date(2026, 1, 1)


def _last_kept(slug: str, months: int, *, serious: bool) -> int:
    rules = load_ccnl(slug).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    cumulation = rules.sickness_rules.cumulation
    assert cumulation is not None
    episode = SicknessEpisode("e", _START, date(2026, 12, 31), serious_illness=serious)
    worker = SicknessWorker(
        seniority=SeniorityFact(months, _START, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(
        rules.sickness_rules, cumulation, episode, (), worker
    )
    return next(
        day - 1
        for day in range(1, 366)
        if treatment.day(day, _START + timedelta(days=day - 1)).beyond_comporto
    )


@pytest.mark.parametrize("slug", _DOMESTIC)
@pytest.mark.parametrize(
    ("months", "ordinary", "oncological"),
    [(3, 10, 15), (12, 45, 68), (36, 180, 270)],
)
def test_an_oncological_illness_keeps_the_job_half_as_long_again(
    slug: str, months: int, ordinary: int, oncological: int
) -> None:
    """10, 45, 180 days; 15, 67.5 (the 68th day still in part kept), 270."""
    assert _last_kept(slug, months, serious=False) == ordinary
    assert _last_kept(slug, months, serious=True) == oncological
