"""One sample payslip of each tax sector, January 2026, by contract type.

For each of the eight sectors a CCNL of the sector is run as a permanent,
part-time, fixed-term and apprentice employment where the sector has them,
for an employer of 50 (5 for the apprentice of a small firm).  The expected
employee and employer contributions are computed here from the rates of
``knowledge/contribution/2026/<sector>.json`` and from the statutes, not
from the engine:

- the fixed-term surcharge of L. 92/2012 art. 2 c. 28, 1.4% of the employer,
  except the public administrations (c. 29 lett. d) and the operai agricoli
  (c. 3), whose fixed-term rate is the OTD column of INPS circ. 43/2026;
- the apprentice rates of L. 296/2006 art. 1 c. 773 and L. 92/2012 art. 2
  c. 36, cut by 8.5 points in the first year up to nine employees, plus
  the wage-integration shares of the employer they owe since 2022 (INPS
  circ. 76/2022), by headcount;
- the solidarity fund of the credito CCNL on a permanent contract (INPS
  circ. 90/2015: "tutti i lavoratori dipendenti con contratto a tempo
  indeterminato");
- the part-time pay scaled on the weekly hours (D.Lgs. 81/2015 art. 7);
- the domestic hourly contributions of INPS circ. 9/2026 on the band of
  the effective hourly pay.

Each side is the IVS share plus the rest, each taken to cents, on the base
of the run: the gross to the whole euro (INPS circ. 208/2001), to the cent
in the public administrations.  In the sectors of the UniEmens
<DenunciaIndividuale> the employee share is taken at its whole rate and
the employer pays the whole contribution less it, each to cents once.
"""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from operator import itemgetter
from typing import Any

import pytest

from italian_payroll_engine import Employment, Headcount, PeriodResult
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    FixedTerm,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from scripts.provenance.rules import KNOWLEDGE_DIR
from tests.knowledge.italian_payroll_engine.contribution.oracles import (
    AGRICULTURAL_OPERAIO_MONTHLY_FLOOR,
    contribution_base,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

pytestmark = pytest.mark.legal_scenario

_CENT = Decimal("0.01")
_SURCHARGE = Decimal("0.014")
_HEADCOUNT = 50
_SMALL_FIRM = 5


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(_CENT, rounding=ROUND_HALF_UP)


def _inps(sector: str) -> dict[str, Any]:
    path = KNOWLEDGE_DIR / "contribution" / "2026" / f"{sector}.json"
    data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    return data


def _tier(tiers: list[dict[str, Any]], headcount: int) -> dict[str, Any]:
    return next(
        t
        for t in tiers
        if t["max_employees"] is None or headcount <= t["max_employees"]
    )


def _side(base: Decimal, rate: Decimal, ivs: Decimal) -> Decimal:
    return _cents(base * ivs) + _cents(base * (rate - ivs))


def _base(result: PeriodResult, sector: str) -> Decimal:
    whole = _inps(sector)["inps"].get("base_whole_euro", True)
    gross = result.period_gross - sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "public_tfr_reduction"
        ),
        Decimal(0),
    )
    return gross.quantize(Decimal(1), rounding=ROUND_HALF_UP) if whole else gross


#: Sectors declared in the <DenunciaIndividuale> of the UniEmens flow.
_DENUNCIA_INDIVIDUALE = frozenset({
    "industria",
    "terziario",
    "edilizia",
    "credito",
    "artigianato",
})


def _expected(
    sector: str,
    base: Decimal,
    category: str,
    *,
    fixed_term: bool = False,
    headcount: int = _HEADCOUNT,
) -> tuple[Decimal, Decimal]:
    inps = _inps(sector)["inps"]
    employee = _tier(inps["employee_tiers"], headcount)
    employer = _tier(inps["employer_tiers"], headcount)
    rate = Decimal(employer.get("rate_by_category", {}).get(category, employer["rate"]))
    if fixed_term:
        by_category = employer.get("fixed_term_rate_by_category", {})
        exempt = sector == "pubblica-amministrazione" or category in by_category
        rate = Decimal(by_category[category]) if category in by_category else rate
        rate += Decimal(0) if exempt else _SURCHARGE
    credit = Decimal(inps.get("public_credit", {}).get("employee_rate", "0"))
    employee_core = _side(
        base, Decimal(employee["rate"]), Decimal(employee["ivs_rate"])
    )
    employee_side = employee_core + _cents(base * credit)
    if sector in _DENUNCIA_INDIVIDUALE:
        # The employee share at the whole employee rate, to cents once
        # (FILCTEM CGIL 2024 guide p. 21); one contribution at the whole
        # rate (Documento tecnico UniEmens, <Contributo>), less that share.
        employee_core = _cents(base * Decimal(employee["rate"]))
        employee_side = employee_core + _cents(base * credit)
        whole = _cents(base * (Decimal(employee["rate"]) + rate))
        return employee_side, whole - employee_core
    employer_side = _side(base, rate, Decimal(employer["ivs_rate"]))
    if fixed_term and sector == "pubblica-amministrazione":
        employer_side += _cents(base * Decimal("0.0161"))
        employer_side += _cents(base * Decimal("0.80") * Decimal("0.096"))
    return employee_side, employer_side


def _solidarity(
    slug: str, base: Decimal, *, fixed_term: bool
) -> tuple[Decimal, Decimal]:
    """Return the worker and employer shares of the CCNL fund on top.

    A CCNL that lists its funds has the one of its own sector.
    A flat fund charges the permanent workers; a fund by headcount
    (``top_up_tiers``, FSBA) the tier of ``_HEADCOUNT``, fixed terms too when
    ``covers_fixed_term``.

    Returns:
        The worker and the employer share, zero without a fund owed.
    """
    path = KNOWLEDGE_DIR / "agreement" / f"{slug}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    fund = data["parameters"].get("solidarity_fund")
    for listed in data["parameters"].get("solidarity_funds", ()):
        if data["meta"]["tax_sector"] in (listed.get("sectors") or ()):
            fund = listed
    if fund is None or (fixed_term and not fund.get("covers_fixed_term", False)):
        return Decimal(0), Decimal(0)
    tiers = fund.get("top_up_tiers") or []
    if tiers:
        bounded = sorted(
            (t for t in tiers if t["max_employees"] is not None),
            key=itemgetter("max_employees"),
        )
        fund = next(
            (t for t in bounded if t["max_employees"] >= _HEADCOUNT),
            next(t for t in tiers if t["max_employees"] is None),
        )
    return (
        _cents(base * Decimal(fund["employee_rate"])),
        _cents(base * Decimal(fund["employer_rate"])),
    )


def _run(
    slug: str,
    level: str,
    category: WorkerCategory | None,
    contract_type: Permanent | FixedTerm | Apprentice,
    headcount: int = _HEADCOUNT,
    **employment: object,
) -> PeriodResult:
    return regular_period(
        employment=Employment(
            ccnl_id=slug,
            level_code=level,
            category=category,
            seniority=new_hire(),
            contract_type=contract_type,
            **employment,  # type: ignore[arg-type]
        ),
        employer=replace(EMPLOYER, headcount=Headcount(headcount)),
    )


def _actual(result: PeriodResult) -> tuple[Decimal, Decimal]:
    breakdown = result.contribution_breakdown
    return breakdown.employee, breakdown.employer


#: Sector, CCNL, level and the category of the level.
_SAMPLES = (
    ("industria", "metalmeccanico-federmeccanica", "C3", "operaio"),
    ("terziario", "commercio-confcommercio", "4", "impiegato"),
    ("edilizia", "edilizia-ance-impiegati", "4", "impiegato"),
    ("artigianato", "metalmeccanico-artigianato", "2bis", "operaio"),
    ("credito", "bancari-abi", "3A4", "impiegato"),
    ("agricoltura", "operai-agricoli-florovivaisti", "Area2", "operaio"),
    (
        "pubblica-amministrazione",
        "funzioni-centrali-aran",
        "FUNZIONARI",
        "impiegato",
    ),
)


@pytest.mark.parametrize(("sector", "slug", "level", "category"), _SAMPLES)
@pytest.mark.parametrize("fixed_term", [False, True], ids=["permanent", "fixed_term"])
def test_permanent_and_fixed_term_contributions(
    sector: str, slug: str, level: str, category: str, fixed_term: bool
) -> None:
    """The sector rates, plus the surcharge where the statute charges it.

    Fixed-term public pay is 2,227.99. Employee: 196.06 IVS + 7.80 credit
    = 203.86. Employer: 539.17 IVS + 35.87 ordinary NASpI (1.61%, no
    surcharge) + 171.11 TFR (80% x 9.60%) = 746.15.
    """
    contract = FixedTerm() if fixed_term else Permanent()
    result = _run(slug, level, WorkerCategory(category), contract)
    base = _base(result, sector)
    if (sector, category, fixed_term) == ("agricoltura", "operaio", False):
        # Tabella A of circ. 6/2026: a full month of an OTI is at least
        # 26 x 51.70; an OTD paid by the day stated no day in the month.
        base = max(base, contribution_base(AGRICULTURAL_OPERAIO_MONTHLY_FLOOR))
    employee, employer = _expected(sector, base, category, fixed_term=fixed_term)
    fund = _solidarity(slug, base, fixed_term=fixed_term)

    assert _actual(result) == (employee + fund[0], employer + fund[1])


def test_part_time_scales_the_pay_and_keeps_the_rates() -> None:
    """20 of 40 hours: half the pay, the same rates on it."""
    full = _run(
        "metalmeccanico-federmeccanica", "C3", WorkerCategory.OPERAIO, Permanent()
    )
    half = _run(
        "metalmeccanico-federmeccanica",
        "C3",
        WorkerCategory.OPERAIO,
        Permanent(),
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert half.period_gross == _cents(full.period_gross / 2)
    assert _actual(half) == _expected("industria", _base(half, "industria"), "operaio")


@pytest.mark.parametrize(
    ("headcount", "employer_rate", "employer_ivs"),
    [
        (_HEADCOUNT, "employer_rate", "employer_ivs_rate"),
        (
            _SMALL_FIRM,
            "small_firm_employer_rate_months_0_11",
            "small_firm_employer_ivs_rate_months_0_11",
        ),
    ],
    ids=["firm_of_50", "firm_of_5"],
)
def test_apprentice_rates(
    headcount: int, employer_rate: str, employer_ivs: str
) -> None:
    """11.61% of the employer, 3.11% in the first year up to nine employees.

    Both plus the FIS and CIGS shares of the employer's headcount.
    """
    result = _run(
        "commercio-confcommercio",
        "4",
        WorkerCategory.IMPIEGATO,
        Apprentice(months_elapsed=6, track="livelli_2_5"),
        headcount,
    )
    rates = _inps("terziario")["apprentice"]
    share = _tier(rates["headcount_shares"], headcount)
    base = _base(result, "terziario")
    employee = Decimal(rates["employee_rate"]) + Decimal(share["employee_rate"])
    employer = Decimal(rates[employer_rate]) + Decimal(share["employer_rate"])

    assert _actual(result) == (
        _side(base, employee, Decimal(rates["employee_ivs_rate"])),
        _side(base, employer, Decimal(rates[employer_ivs])),
    )


def test_domestic_hourly_contributions() -> None:
    """B at 20 of 40 hours: 7.01 x 13 / 12 = 7.59 an hour, the first band.

    The pay is that of the 20 hours (the full time of art. 14 c. 1 lett. b
    is the CCNL's), so the effective hourly pay is the table rate with the
    13th, under 9.61: 0.43 and 1.27 an hour.
    """
    hours = Decimal(86)
    result = regular_period(
        employment=Employment(
            ccnl_id="lavoro-domestico-non-convivente",
            level_code="B",
            seniority=new_hire(),
            contract_type=Permanent(),
            weekly_hours=WeeklyHours(Decimal(20)),
        ),
        contributable_hours=ContributableHours(hours),
    )
    bands = _inps("lavoro-domestico")["domestic_contributions"]["wage_brackets"]
    first = min(
        (b for b in bands if b["hourly_rate_up_to"] is not None),
        key=lambda b: Decimal(b["hourly_rate_up_to"]),
    )

    assert _actual(result) == (
        _cents(hours * Decimal(first["employee_per_hour"])),
        _cents(hours * Decimal(first["employer_per_hour"])),
    )
