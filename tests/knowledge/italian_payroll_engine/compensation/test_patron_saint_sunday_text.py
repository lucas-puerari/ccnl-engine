"""The patron saint day and 4 October on a Sunday, as each CCNL pays them.

The agreements below list "il giorno del Santo Patrono" among the holidays
and pay a holiday that falls on a Sunday one day more; those whose signed text
also lists 4 October (San Francesco, a holiday again from 2026 by L. 151/2025)
pay it in October 2026, since the 4th is a Sunday.  20 September 2026, a
Sunday, stands for the patron saint day.  The fixed monthly pay of an
impiegato, over the divisor of the clause:

- Telecomunicazioni, C1: 1,988.73 / 26 = 76.49.
- Gas e acqua art. 29, level 5: (2,494.19 + 10.33) / 21.9737 = 113.98, the
  divisor of the five-day week, 167 x 5 / 38 (art. 35 c. 5).
- Edilizia ANCE impiegati, level 4: (1,564.31 + 521.25 + 10.33) / 25 = 83.84.
- Edilizia cooperative, level 4: (1,553.74 + 521.70 + 10.33) / 25 = 83.43.
- Terziario Confesercenti, level V: 1,658.01 / 26 = 63.77.
- DMO, level II: (1,701.04 + 532.54) / 26 = 85.91.
- Alimentari Federalimentare art. 34, level 3: (1,566.16 + 522.32 + 10.33) /
  26 = 80.72; the IAR of 85.41 is out (art. 51 lett. D).
- Alimentari PMI art. 31, level 4: (1,746.87 + 525.02 + 10.33) / 26 = 87.78.
- Alimentaristi cooperative, level 4: (1,445.65 + 519.99 + 10.33 + 78.84) /
  26 = 79.03.
- Chimica, D2: 2,311.77 / 25 = 92.47, the elemento perequativo out.
- Concia, D1: (2,041.99 + 10.33 + 123.67) / 25 = 87.04.
- Informatica PMI, level 5: 2,065.18 / 26 = 79.43.
- Lapidei, level C: (1,662.64 + 518.37 + 10.33) / 25 = 87.65.
- Metalmeccanici Federmeccanica art. 9, C1: 2,022.12 / 26 = 77.77.
- Metalmeccanici Confapi, level 5: (2,245.87 + 10.33) / 26 = 86.78.
- Tabacco, 3B: (1,367.52 + 511.87 + 10.33) / 26 = 72.68.
- Ceramica industria, D1: (1,919.29 + 160.46) / 26 = 79.99.
- Ceramica sanitaria, D1: (1,732.44 + 310.06) / 26 = 78.56.
- Cineaudiovisivo art. 28, level 5: 1,968.10 / 26 = 75.70, 16 August (San
  Rocco), a Sunday in 2026, too.
- Turismo Confesercenti, level 4: 1,695.69 / 26 = 65.22.
- Industria turistica Federturismo, C1: 1,808.30 / 26 = 69.55.
- Pubblici esercizi FIPE, both files, level 4: 1,692.69 / 26 = 65.10.
- Farmacie municipalizzate art. 13 cc. 5-6, level 1: the January 2026 step is
  12/24 x 25.31 = 12.66. (2,109.97 + 12.66) / 26 = 81.64, and
  (2,229.97 + 12.66) / 26 = 86.26 from October; the holidays are
  "quelli stabiliti dalla legge", 4 October among them.
- Consorzi agrari art. 24, level 3: (1,574.42 + 530.19) / 26 = 80.95; the
  clause sends to art. 2 of L. 260/1949, where L. 151/2025 puts 4 October.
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
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2025, 1, 1)
#: The level and the daily quota the docstring derives.
_QUOTAS = {
    "telecomunicazioni-asstel": ("C1", "76.49"),
    "gas-acqua-utilitalia": ("5", "113.98"),
    "edilizia-ance-impiegati": ("4", "83.84"),
    "edilizia-cooperative-ancpl": ("4", "83.43"),
    "terziario-confesercenti": ("V", "63.77"),
    "dmo-federdistribuzione": ("II", "85.91"),
    "alimentari-federalimentare": ("3", "80.72"),
    "alimentari-pmi-unionalimentari": ("4", "87.78"),
    "alimentaristi-cooperative-e016": ("4", "79.03"),
    "chimica-farmaceutica-federchimica": ("D2", "92.47"),
    "concia-unic": ("D1", "87.04"),
    "informatica-pmi-unimatica": ("5", "79.43"),
    "lapidei-industria": ("C", "87.65"),
    "metalmeccanico-federmeccanica": ("C1", "77.77"),
    "metalmeccanico-confapi": ("5", "86.78"),
    "tabacco-apti": ("3B", "72.68"),
    "ceramica-industria-confindustria": ("D1", "79.99"),
    "ceramica-sanitaria-stoviglieria-confindustria": ("D1", "78.56"),
    "cinema-audiovisivi-industria": ("5", "75.70"),
    "turismo-confesercenti": ("4", "65.22"),
    "industria-turistica-federturismo": ("C1", "69.55"),
    "pubblici-esercizi-fipe-angem": ("4", "65.10"),
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva": ("4", "65.10"),
    "farmacie-municipalizzate-assofarm": ("1", "81.64"),
    "consorzi-agrari-assocap": ("3", "80.95"),
}
_PATRON = [pytest.param(s, marks=pytest.mark.census(s), id=s) for s in _QUOTAS]
#: The agreements whose signed text lists 4 October, or sends to the law.
_OCTOBER = [
    pytest.param(s, marks=pytest.mark.census(s), id=s)
    for s in (
        "telecomunicazioni-asstel",
        "gas-acqua-utilitalia",
        "edilizia-ance-impiegati",
        "edilizia-cooperative-ancpl",
        "dmo-federdistribuzione",
        "metalmeccanico-confapi",
        "alimentari-pmi-unionalimentari",
        "cinema-audiovisivi-industria",
        "turismo-confesercenti",
        "terziario-confesercenti",
        "farmacie-municipalizzate-assofarm",
        "consorzi-agrari-assocap",
    )
]

#: The quota of October where a tranche starts that month.
_FROM_OCTOBER = {"farmacie-municipalizzate-assofarm": "86.26"}


def _run(ccnl_id: str, month: int, patron: str | None) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=_QUOTAS[ccnl_id][0],
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                full_time_week_days=5,
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(60), patron_saint_day=patron),
        )
    )


def _paid(result: PeriodResult) -> list[Decimal]:
    return [
        i.amount for i in result.pay_items if i.item_id.startswith("sunday_holiday_")
    ]


@pytest.mark.parametrize("ccnl_id", _PATRON)
def test_a_patron_saint_day_on_a_sunday_pays_a_day_more(ccnl_id: str) -> None:
    """20 September 2026 pays the quota, Monday 21 September none."""
    assert _paid(_run(ccnl_id, 9, "09-20")) == [Decimal(_QUOTAS[ccnl_id][1])]
    assert _paid(_run(ccnl_id, 9, "09-21")) == []


@pytest.mark.parametrize("ccnl_id", _PATRON)
def test_a_patron_saint_day_not_stated_is_a_notice(ccnl_id: str) -> None:
    """Nothing is paid for a day nobody stated, and the run says so."""
    result = _run(ccnl_id, 9, None)
    assert _paid(result) == []
    assert "patron_saint_day_unknown" in {i.code for i in result.issues}


@pytest.mark.parametrize("ccnl_id", _OCTOBER)
def test_the_fourth_of_october_on_a_sunday_pays_a_day_more(ccnl_id: str) -> None:
    """4 October 2026 pays one quota."""
    quota = _FROM_OCTOBER.get(ccnl_id, _QUOTAS[ccnl_id][1])
    assert _paid(_run(ccnl_id, 10, "06-24")) == [Decimal(quota)]


@pytest.mark.census("cinema-audiovisivi-industria")
def test_san_rocco_on_a_sunday_pays_a_day_more() -> None:
    """16 August 2026 is a Sunday; the Assumption, the 15th, a Saturday."""
    result = _run("cinema-audiovisivi-industria", 8, "06-24")
    assert _paid(result) == [Decimal("75.70")]


@pytest.mark.census("edilizia-ance")
def test_the_operai_of_ance_have_the_fourth_of_october_from_2026() -> None:
    """Art. 17: a day of the list, paid as hours and not as a quota."""
    rules = load_ccnl("edilizia-ance").work_rules
    assert rules is not None
    assert rules.sunday_holidays is not None
    holidays_on = rules.sunday_holidays.holidays_on
    assert "10-04" in holidays_on(date(2026, 10, 4))
    assert "10-04" not in holidays_on(date(2025, 10, 4))
