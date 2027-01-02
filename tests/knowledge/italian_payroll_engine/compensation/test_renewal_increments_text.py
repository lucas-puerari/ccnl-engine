"""Hand oracle: the renewal increment inside the minimo, read in the texts.

Private-sector worker, 2025 employment income 25,000 EUR.  The increment is
the minimo of the month less the minimo before the first renewal signed from
1 January 2024 (L. 199/2025 art. 1 c. 7; AdE circ. 2/E/2026 par. 1), both
read in the wage tables of the agreement; its tax is 5%.

Part time, the increment and its tax follow the hours over 40.  Where the
ordinary IRPEF of the month is nil, the 5% is a cost, and the increment also
leaves the income on which the somma of L. 207/2024 art. 1 c. 4 is counted
(7.1% up to 8,500 EUR a year, 5.3% up to 15,000, 4.8% up to 20,000): the net
is lower than the net of a worker who waived the 5% in writing, by the tax
plus that share.  Lapidei C, 13 hours: 80.00 x 13/40 = 26.00; 5% = 1.30;
7.1% = 1.85; 3.15 less.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SubstituteTaxRegime,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.results import CalculationDecision

pytestmark = pytest.mark.legal_scenario

_PRIOR = PriorYearTaxFacts(employment_income=Decimal(25_000))
_WAIVED = PriorYearTaxFacts(
    employment_income=Decimal(25_000),
    waived_regimes=frozenset({SubstituteTaxRegime.RINNOVO}),
)

#: CCNL, level, category, month, minimum, before, increment, tax.
_TABLES = """
acconciatura-estetica-confartigianato 2 operaio 3 1552.68 1380.74 171.94 8.60
alimentari-federalimentare 3A operaio 3 1746.84 1561.62 185.22 9.26
alimentaristi-cooperative-e016 3A operaio 3 1746.84 1561.62 185.22 9.26
autostrade-trafori C impiegato 9 1975.70 1910.70 65.00 3.25
chimica-farmaceutica-federchimica E1 - 3 2088.28 2002.28 86.00 4.30
comunicazione-artigianato-confartigianato 4 operaio 3 1808.56 1648.56 160.00 8.00
cooperative-sociali C1 impiegato 3 1545.21 1425.21 120.00 6.00
cooperative-sociali E2Q quadro 3 1985.42 1831.71 153.71 7.69
dmo-federdistribuzione IV impiegato 3 1257.46 1122.46 135.00 6.75
edilizia-ance-impiegati 4 impiegato 2 1494.31 1382.31 112.00 5.60
edilizia-ance-impiegati 4 impiegato 3 1564.31 1382.31 182.00 9.10
edilizia-ance-impiegati 1 impiegato 3 1117.36 987.36 130.00 6.50
esercizi-cinematografici-anec 4 impiegato 3 1590.07 1448.49 141.58 7.08
farmacie-municipalizzate-assofarm 1 impiegato 10 2229.97 2109.97 120.00 6.00
gas-acqua-utilitalia 5 impiegato 3 2435.69 2347.94 87.75 4.39
gomma-plastica-federazione-gomma-plastica D operaio 3 2162.08 2097.90 64.18 3.21
informatica-pmi-unimatica Q impiegato 3 2794.24 2618.15 176.09 8.80
informatica-pmi-unimatica 3 impiegato 3 2302.32 2163.86 138.46 6.92
informatica-pmi-unimatica 4 impiegato 3 2185.72 2056.49 129.23 6.46
informatica-pmi-unimatica 5 impiegato 3 2065.18 1945.18 120.00 6.00
istituzioni-servizi-socio-assistenziali-anaste 5 impiegato 3 1637.06 1547.98 89.08 4.45
istituzioni-servizi-socio-assistenziali-anaste 1 operaio 10 1328.60 1224.94 103.66 5.18
lapidei-industria C operaio 3 1582.64 1502.64 80.00 4.00
laterizi-industria-f021 C operaio 3 1484.23 1394.23 90.00 4.50
legno-arredamento-federlegno AE4 - 9 1728.95 1633.95 95.00 4.75
metalmeccanico-artigianato 2bis operaio 3 1828.24 1717.91 110.33 5.52
occhiali-occhialeria-industria 4 operaio 3 2042.96 1992.96 50.00 2.50
ooss-unsic-confsal 4 impiegato 3 1863.44 1835.90 27.54 1.38
operai-agricoli-florovivaisti Area2 operaio 7 1398.09 1330.25 67.84 3.39
orafi-argentieri-industria-federorafi 5 operaio 10 1980.70 1928.22 52.48 2.62
panificazione-assipan IIIB operaio 3 1972.31 1766.31 206.00 10.30
pulizia-artigianato-confartigianato 5 operaio 3 1304.97 1264.97 40.00 2.00
scuole-materne-fism VI impiegato 3 1659.55 1584.55 75.00 3.75
trasporto-ferroviario-agens C1 impiegato 3 2057.30 1877.30 180.00 9.00
vigilanza-privata-federdat-gpg IV - 7 1468.88 1338.85 130.03 6.50
vigilanza-privata-federdat-sf D - 7 1281.43 1010.00 271.43 13.57
turismo-federalberghi-alberghi-minori 4 impiegato 3 1653.98 1542.89 111.09 5.55
"""

#: CCNL, level, category, month, hours, increment, tax, share, less.
_PART_TIME = """
acconciatura-estetica-confartigianato 2 operaio 3 18 77.37 3.87 7.1 9.36
alimentari-federalimentare 3A operaio 3 13 60.20 3.01 5.3 6.20
alimentaristi-cooperative-e016 3A operaio 3 13 60.20 3.01 5.3 6.20
autostrade-trafori C impiegato 9 10 16.25 0.81 7.1 1.96
chimica-farmaceutica-federchimica E1 - 3 13 27.95 1.40 7.1 3.38
dmo-federdistribuzione IV impiegato 3 15 50.63 2.53 7.1 6.12
edilizia-ance-impiegati 4 impiegato 3 15 68.25 3.41 5.3 7.03
esercizi-cinematografici-anec 4 impiegato 3 20 70.79 3.54 5.3 7.29
farmacie-municipalizzate-assofarm 1 impiegato 10 12 36.00 1.80 7.1 4.36
gas-acqua-utilitalia 5 impiegato 3 13 28.52 1.43 5.3 2.94
gomma-plastica-federazione-gomma-plastica D operaio 3 13 20.86 1.04 7.1 2.52
istituzioni-servizi-socio-assistenziali-anaste 5 impiegato 3 17 37.86 1.89 7.1 4.58
lapidei-industria C operaio 3 13 26.00 1.30 7.1 3.15
laterizi-industria-f021 C operaio 3 14 31.50 1.58 7.1 3.82
legno-arredamento-federlegno AE4 - 9 12 28.50 1.43 7.1 3.45
metalmeccanico-artigianato 2bis operaio 3 15 41.37 2.07 7.1 5.01
occhiali-occhialeria-industria 4 operaio 3 14 17.50 0.88 7.1 2.12
ooss-unsic-confsal 4 impiegato 3 26 17.90 0.90 4.8 1.76
operai-agricoli-florovivaisti Area2 operaio 7 19 32.22 1.61 7.1 3.90
orafi-argentieri-industria-federorafi 5 operaio 10 14 18.37 0.92 7.1 2.22
panificazione-assipan IIIB operaio 3 13 66.95 3.35 7.1 8.10
pulizia-artigianato-confartigianato 5 operaio 3 20 20.00 1.00 7.1 2.42
scuole-materne-fism VI impiegato 3 17 31.88 1.59 7.1 3.85
trasporto-ferroviario-agens C1 impiegato 3 14 63.00 3.15 5.3 6.49
turismo-federalberghi-alberghi-minori 4 impiegato 3 19 52.77 2.64 5.3 5.44
vigilanza-privata-federdat-gpg IV - 7 18 58.51 2.93 7.1 7.08
vigilanza-privata-federdat-sf D - 7 22 149.29 7.46 7.1 18.06
"""


def _rows(table: str) -> list[tuple[str, ...]]:
    """Return the rows of a table.

    Returns:
        One tuple per line: CCNL, level and category as one worker, then the
        rest.
    """
    rows = (line.split() for line in table.strip().splitlines())
    return [(" ".join(row[:3]), *row[3:]) for row in rows]


def _result(
    worker: str,
    month: int,
    *,
    hours: int | None = None,
    subsector: str | None = None,
    prior_year: PriorYearTaxFacts = _PRIOR,
) -> PeriodResult:
    ccnl_id, level, category = worker.split()
    return regular_period(
        month=month,
        employment=Employment(
            contract_type=Permanent(),
            ccnl_id=ccnl_id,
            level_code=level,
            category=None if category == "-" else WorkerCategory(category),
            seniority=new_hire(),
            sector=EmploymentSector.PRIVATE,
            tfr_treasury_fund=False,
            pension_fund=NoPensionFund(),
            roles=frozenset(),
            weekly_hours=None if hours is None else WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=None if hours is None else WeeklyHours(Decimal(40)),
        ),
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        prior_year=prior_year,
    )


def _decisions(result: PeriodResult) -> list[CalculationDecision]:
    return [
        d
        for d in result.decisions
        if d.capability == "rinnovo_substitute_tax"
        and d.inputs.get("paid_in") == "minimum"
    ]


@pytest.mark.parametrize(
    ("worker", "month", "minimum", "before", "increment", "tax"),
    _rows(_TABLES),
)
def test_the_increment_is_the_table_less_the_one_before_the_renewal(
    worker: str,
    month: str,
    minimum: str,
    before: str,
    increment: str,
    tax: str,
) -> None:
    """Minimo of the month less the minimo before the renewal, at 5%."""
    (decision,) = _decisions(_result(worker, int(month)))

    assert decision.reason_code == "renewal_increment_in_minimum_taxed"
    assert decision.inputs["minimum"] == Decimal(minimum)
    assert decision.inputs["pre_renewal_minimum"] == Decimal(before)
    assert decision.inputs["increment"] == Decimal(increment)
    assert decision.amount == Decimal(tax)


@pytest.mark.parametrize(
    ("worker", "month", "hours", "increment", "tax", "share", "less"),
    _rows(_PART_TIME),
)
def test_a_short_part_timer_is_worse_off_than_with_the_waiver(
    worker: str,
    month: str,
    hours: str,
    increment: str,
    tax: str,
    share: str,
    less: str,
) -> None:
    """The 5% of the increment by the hours, and its share of the somma.

    ``share`` is the percentage of the somma at the income of the hours; the
    net rounds the two amounts apart, so it may differ by one cent.
    """
    cost = Decimal(tax) + Decimal(increment) * Decimal(share) / 100
    taxed = _result(worker, int(month), hours=int(hours))
    waived = _result(worker, int(month), hours=int(hours), prior_year=_WAIVED)
    (decision,) = _decisions(taxed)

    assert decision.inputs["increment"] == Decimal(increment)
    assert decision.amount == Decimal(tax)
    assert round(cost, 2) == Decimal(less)
    gap = waived.period_net - taxed.period_net - Decimal(less)
    assert abs(gap) <= Decimal("0.01")


@pytest.mark.parametrize(
    ("worker", "month"),
    [
        ("autostrade-trafori C impiegato", 3),
        ("farmacie-municipalizzate-assofarm 1 impiegato", 3),
        ("legno-arredamento-federlegno AE4 -", 3),
        ("operai-agricoli-florovivaisti Area2 operaio", 3),
        ("orafi-argentieri-industria-federorafi 5 operaio", 3),
        ("vigilanza-privata-federdat-gpg IV -", 3),
        ("vigilanza-privata-federdat-sf D -", 3),
        ("bancari-abi 3A1 -", 3),
        ("fiori-recisi-ancef 3 impiegato", 3),
        ("multiservizi-anip 3 operaio", 3),
        ("servizi-postali-appalto-fise 3 operaio", 3),
    ],
)
def test_tables_of_a_renewal_signed_before_the_window_take_no_tax(
    worker: str, month: int
) -> None:
    """The tables of 2024-2026 in force come from an accord of 2021-2023."""
    result = _result(worker, month)

    assert _decisions(result) == []
    assert "rinnovo_minimum_increment_unquantified" not in {
        i.code for i in result.issues
    }


@pytest.mark.parametrize(
    ("level", "subsector", "before", "increment", "tax"),
    [
        ("E1", None, "2002.28", "86.00", "4.30"),
        ("D1", "fibre", "2204.26", "96.00", "4.80"),
        ("D1", "abrasivi", "2026.50", "88.00", "4.40"),
        ("D", "lubrificanti", "2324.00", "101.00", "5.05"),
        ("F", "lubrificanti", "1996.00", "80.00", "4.00"),
    ],
)
def test_the_chimica_increment_is_of_the_sub_sector(
    level: str, subsector: str | None, before: str, increment: str, tax: str
) -> None:
    """Tables of July 2024 plus the June 2025 tranche of the 2022 renewal.

    Tranches of the renewal of 13 June 2022: E1 14 + 3 (p. 31), fibre D1
    14 + 5 (p. 33), abrasivi D1 13 + 5 (p. 35), lubrificanti D 20, F 16 (p.
    37).  March 2026: E1 2,088.28 - (1,985.28 + 17), fibre 2,300.26 -
    (2,185.26 + 19), abrasivi 2,114.50 - (2,008.50 + 18), lubrificanti D
    2,425.00 - (2,304.00 + 20), F 2,076.00 - (1,980.00 + 16).
    """
    worker = f"chimica-farmaceutica-federchimica {level} -"
    (decision,) = _decisions(_result(worker, 3, subsector=subsector))

    assert decision.inputs["pre_renewal_minimum"] == Decimal(before)
    assert decision.inputs["increment"] == Decimal(increment)
    assert decision.amount == Decimal(tax)


def test_every_chimica_level_has_its_minimo_before_by_sub_sector() -> None:
    """The listed values follow the tables of the levels, none left out."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    (renewal,) = ccnl.parameters.renewals
    apart: dict[str, set[str]] = {}
    for level in ccnl.levels:
        for subsector in level.base_salary_by_subsector:
            apart.setdefault(subsector, set()).add(level.code)

    assert set(renewal.minimum_before) == {level.code for level in ccnl.levels}
    stated = renewal.minimum_before_by_subsector
    assert {code: set(values) for code, values in stated.items()} == apart
