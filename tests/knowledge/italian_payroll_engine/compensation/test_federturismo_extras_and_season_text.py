"""Industria turistica: the extra staff and the supplement of the season.

CCNL of 14 November 2016 (PDF pages).

- Art. 54, pp. 84-85: "speciali servizi, in occasione dei quali è consentita
  l'assunzione diretta di manodopera per una durata non superiore a tre
  giorni"; "il compenso orario onnicomprensivo lordo rapportato ad un servizio
  minimo di 4 ore è fissato": C2 14,25, C3 13,58, D1 12,99, D2 12,01 in 2018;
  the table of the circular of 28 January 2025 (p. 1, image) takes its place.
  Two services of 2 and 5 hours at C2 in September 2026: (4 + 5) x 15.62 =
  140.58.
- Art. 254, p. 223: "venti per cento per ingaggio fino ad un mese; quindici per
  cento per ingaggio fino a due mesi; otto per cento per ingaggio oltre i due
  mesi fino alla fine della stagione": 1,706.59 x 20% = 341.32, 15% 255.99, 8%
  136.53; in the lower categories 1,703.23 x 8% = 136.26.
- Hotels, art. 162, pp. 153-154, and open air, art. 328, p. 252: "i contratti
  integrativi territoriali determinano le quote di maggiorazione": 10% stated,
  170.66; not stated, a missing fact.  The other special parts have none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.seasonal.rules import SEASONAL_SUPPLEMENT
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.federturismo_cases import CCNL, run

pytestmark = pytest.mark.census("industria-turistica-federturismo")

_IN_SEASON = {"seasonal_business": "seasonal"}


@pytest.mark.parametrize(
    ("day", "rates"),
    [
        (date(2024, 12, 31), "14.25 13.58 12.99 12.01"),
        (date(2025, 5, 31), "15.03 14.32 13.70 12.67"),
        (date(2026, 4, 30), "15.30 14.58 13.95 12.90"),
        (date(2026, 5, 1), "15.62 14.89 14.24 13.17"),
        (date(2027, 4, 1), "16.08 15.32 14.66 13.55"),
    ],
)
def test_the_hourly_table_of_the_extra_staff(day: date, rates: str) -> None:
    """Four levels alone, at every date of the two tables."""
    hourly = load_ccnl(CCNL).parameters.hourly_pay
    assert hourly is not None
    assert {(r.role, r.level): r.rate.value_at(day) for r in hourly.rates} == {
        ("extra", level): Decimal(rate)
        for level, rate in zip(("C2", "C3", "D1", "D2"), rates.split(), strict=True)
    }


@pytest.mark.parametrize(
    "subsector", ["strutture_alberghiere", "stabilimenti_balneari"]
)
def test_a_service_of_two_hours_is_paid_four(subsector: str) -> None:
    """All-inclusive: no TFR, no extra month and no leave accrue on it."""
    services = (Decimal(2), Decimal(5))
    result = run(
        9,
        subsector,
        hired=date(2026, 9, 1),
        employment={
            "contract_type": FixedTerm(renewals=0),
            "roles": frozenset({"extra"}),
        },
        facts={"ordinary_hours_worked": ContributableHours(Decimal(7), services)},
    )
    assert result.period_gross == Decimal("140.58")
    assert result.extra_months == ()
    assert result.leave_balances == ()
    tfr = [e for e in result.ledger_entries if e.account is AccountKind.TFR_ACCRUAL]
    assert sum((e.amount for e in tfr), Decimal(0)) == 0


def _seasonal(
    subsector: str,
    term: date = date(2026, 9, 30),
    rate: str | None = None,
    options: dict[str, str] | None = None,
) -> tuple[list[str], bool]:
    """Return the supplement of July and whether its rate is asked.

    Returns:
        The amounts paid and whether the run names the missing rate.
    """
    result = run(
        7,
        subsector,
        period=EmploymentPeriod(date(2026, 7, 1)),
        employment={
            "category": WorkerCategory.IMPIEGATO,
            "contract_type": FixedTerm(
                renewals=0, naspi_exclusion=NaspiExclusion.SEASONAL, term_ends_on=term
            ),
        },
        employer={
            "options": _IN_SEASON if options is None else options,
            "seasonal_rate": None if rate is None else Decimal(rate),
        },
    )
    paid = [
        str(i.amount)
        for i in result.pay_items
        if getattr(i, "allowance_code", None) == SEASONAL_SUPPLEMENT
    ]
    return paid, any(i.blocks and i.fact == "seasonal_rate" for i in result.issues)


@pytest.mark.parametrize(
    ("subsector", "term", "expected"),
    [
        ("pubblici_esercizi", date(2026, 7, 31), "341.32"),
        ("pubblici_esercizi", date(2026, 8, 31), "255.99"),
        ("pubblici_esercizi", date(2026, 9, 30), "136.53"),
        ("pubblici_esercizi_terza_quarta_categoria", date(2026, 9, 30), "136.26"),
    ],
)
def test_the_bands_of_the_pubblici_esercizi(
    subsector: str, term: date, expected: str
) -> None:
    """20%, 15% and 8% by the length of the hire."""
    assert _seasonal(subsector, term) == ([expected], False)


def test_a_better_territorial_rate_takes_the_place_of_the_band() -> None:
    """25% over the 8% of the season: 426.65."""
    assert _seasonal("pubblici_esercizi", rate="0.25") == (["426.65"], False)


@pytest.mark.parametrize("subsector", ["strutture_alberghiere", "aria_aperta"])
def test_the_hotels_have_the_rate_of_the_territorial_agreement(subsector: str) -> None:
    """Stated it is paid; not stated it is a missing fact."""
    assert _seasonal(subsector, rate="0.10") == (["170.66"], False)
    assert _seasonal(subsector) == ([], True)


@pytest.mark.parametrize(
    "subsector",
    [
        "stabilimenti_balneari",
        "parchi",
        "aziende_intrattenimento",
        "imprese_viaggi_turismo",
        "agenzie_viaggio_minori",
    ],
)
def test_the_other_special_parts_have_no_supplement(subsector: str) -> None:
    """Nothing is paid and nothing is asked."""
    assert _seasonal(subsector) == ([], False)


def test_a_firm_open_all_year_pays_no_band() -> None:
    """Art. 254 is of the 'aziende di stagione'."""
    paid, _ = _seasonal("pubblici_esercizi", options={"seasonal_business": "ordinary"})
    assert paid == []
