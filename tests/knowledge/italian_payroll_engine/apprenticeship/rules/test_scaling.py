"""Percentage apprentices: only the components the CCNL lists are reduced.

Each scenario is a regular run of March 2026 for an apprentice at month 0 of
a percentage track.  The expected gross is computed by hand: the percentage
of the track times the minimo and each allowance flagged
``apprenticeship_pct_relevant``, each rounded to the cent (ROUND_HALF_UP),
plus the other allowances at full value.  No seniority is declared.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.support import COMMERCIO, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.results import CalculationDecision

pytestmark = pytest.mark.legal_scenario

_D = Decimal
_RUN_TAG = "_2026-03-regular"


def _apprentice_run(slug: str, level: str, track: str | None = None) -> PeriodResult:
    return regular_period(
        month=3,
        employment=Employment(
            ccnl_id=slug,
            level_code=level,
            contract_type=Apprentice(months_elapsed=0, track=track),
        ),
    )


def _allowances(result: PeriodResult) -> dict[str, Decimal]:
    """Return the fixed allowance lines by code, read from their item ids.

    Returns:
        Mapping of allowance code to the amount paid in the run.
    """
    return {
        item.item_id.removeprefix("allowance_").removesuffix(_RUN_TAG): item.amount
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
    }


def _base_salary(result: PeriodResult) -> Decimal:
    (item,) = (i for i in result.pay_items if i.kind == "base_salary_earning")
    return item.amount


def _scaling(result: PeriodResult) -> CalculationDecision:
    (decision,) = (
        d for d in result.decisions if d.capability == "apprenticeship_scaling"
    )
    return decision


def test_trasporto_aereo_pays_edr_in_full() -> None:
    """Trasporto Aereo (Gestori Aeroportuali) level 4, 36-month track, month 0.

    Source: CCNL Parte Specifica Gestori Aeroportuali of 4 June 2025.
    Art. G14 c. 16 applies the percentage to "minimi tabellari in vigore,
    indennità di contingenza"; the EDR is not listed and Art. G22 c. 1
    grants it to apprentices, so it is paid in full.

    Steps (level 4, March 2026):

    1. Percentage, 36-month column, 1st semester: 75%.
    2. Minimo from 1 July 2025 (Art. G20 c. 5): 1307.47 x 0.75 = 980.6025,
       rounded 980.60.
    3. Contingenza (Art. G21 c. 2): 522.19 x 0.75 = 391.6425, rounded 391.64.
    4. EDR (Art. G22 c. 2): 41.85, not reduced.
    5. Gross: 980.60 + 391.64 + 41.85 = 1414.09.
    """
    result = _apprentice_run(
        "trasporto-aereo-assaeroporti", "4", "professionalizzante_36m"
    )

    assert _base_salary(result) == _D("980.60")
    assert _allowances(result) == {"CONTINGENZA": _D("391.64"), "EDR": _D("41.85")}
    assert result.period_gross == _D("1414.09")
    decision = _scaling(result)
    assert decision.inputs["percentage"] == _D("0.75")
    assert decision.inputs["scaled"] == "base_salary,CONTINGENZA"
    assert decision.inputs["unscaled"] == "EDR"


def test_energia_petrolio_scales_the_crea_and_pays_the_edr_in_full() -> None:
    """Energia e Petrolio level 4-2, track ``livello_4``, month 0.

    The bundled CCNL applies the percentage to "minimo tabellare e relativo
    CREA"; the EDR IPCA is paid in full.

    Steps (level 4-2, March 2026, bundled salary table):

    1. Percentage, first 12 months: 90%.
    2. Minimo from 1 January 2026: 2596.61 x 0.90 = 2336.949, rounded
       2336.95.
    3. C.R.E.A. step 2 of group 4: 106.79 x 0.90 = 96.111, rounded 96.11.
    4. EDR IPCA from 1 January 2026: 51.00, not reduced.
    5. Gross: 2336.95 + 96.11 + 51.00 = 2484.06.
    """
    result = _apprentice_run("energia-petrolio-confindustria", "4-2")

    assert _base_salary(result) == _D("2336.95")
    assert _allowances(result) == {"EDR_IPCA": _D("51.00"), "CREA": _D("96.11")}
    assert result.period_gross == _D("2484.06")
    decision = _scaling(result)
    assert decision.inputs["unscaled"] == "EDR_IPCA"


def test_igiene_ambientale_pays_edr_and_integrativa_in_full() -> None:
    """Igiene Ambientale (Utilitalia) level D1, track ``30m-80-90``, month 0.

    The bundled CCNL records Art. 14 punto 8: the indennità integrativa of
    Art. 32 is paid in full from the first training period.  Art. 14 does
    not cite the EDR: its full value rests on the bundled flag, not on a
    text checked here.

    Steps (level D1, March 2026, bundled salary table):

    1. Percentage, first 15 months: 80%.
    2. Minimo from 1 February 2026: 1807.21 x 0.80 = 1445.768, rounded
       1445.77.
    3. EDR: 10.33, not reduced.
    4. Indennità integrativa: 50.00, not reduced.
    5. Gross: 1445.77 + 10.33 + 50.00 = 1506.10.
    """
    result = _apprentice_run("igiene-ambientale-utilitalia", "D1")

    assert _base_salary(result) == _D("1445.77")
    assert _allowances(result) == {"EDR": _D("10.33"), "INDEMN_INT": _D("50.00")}
    assert result.period_gross == _D("1506.10")
    assert _scaling(result).inputs["unscaled"] == "EDR,INDEMN_INT"


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize(
    ("level", "base", "steps"),
    [
        ("D2", "1439.36", ((0, 80), (14, 80), (15, 90), (29, 90))),
        ("D1", "1807.21", ((0, 80), (14, 80), (15, 90), (29, 90))),
        ("C2", "2007.10", ((0, 75), (11, 75), (12, 85), (23, 85), (24, 90), (29, 90))),
        ("C1", "2148.77", ((0, 85), (11, 85), (12, 90), (23, 90), (24, 95), (35, 95))),
        ("B2", "2316.73", ((0, 85), (12, 90), (24, 95))),
        ("B1", "2545.29", ((0, 85), (12, 90), (24, 95))),
        ("A2", "2804.50", ((0, 85), (12, 90), (24, 95))),
        ("A1", "3198.56", ((0, 85), (12, 90), (24, 95))),
        ("Q", "3518.41", ((0, 85), (12, 90), (24, 95))),
    ],
    ids=["D2", "D1", "C2", "C1", "B2", "B1", "A2", "A1", "Q"],
)
def test_igiene_pay_within_each_training_period(
    level: str, base: str, steps: tuple[tuple[int, int], ...]
) -> None:
    """Art. 14 c. 5, 2022 pp. 50-51 and consolidated p. 41.

    Use the March 2026 minimum of the destination level (p. 96), not the
    pay of a lower grade. E.g. C2 at month 12: 2007.10 x 0.85 = 1706.04.
    """
    for elapsed, percent in steps:
        result = regular_period(
            month=3,
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code=level,
                contract_type=Apprentice(months_elapsed=elapsed),
            ),
        )
        assert _base_salary(result) == (_D(base) * percent / 100).quantize(
            _D("0.01"), rounding=ROUND_HALF_UP
        ), elapsed


@pytest.mark.census("igiene-ambientale-utilitalia")
@pytest.mark.parametrize(
    ("level", "duration", "hired", "last_training_base", "qualified_base"),
    [
        ("D2", 30, date(2023, 9, 1), "1295.42", "1439.36"),
        ("D1", 30, date(2023, 9, 1), "1626.49", "1807.21"),
        ("C2", 30, date(2023, 9, 1), "1806.39", "2007.10"),
        ("C1", 36, date(2023, 3, 1), "2041.33", "2148.77"),
    ],
    ids=["D2", "D1", "C2", "C1"],
)
def test_igiene_qualified_pay_at_the_end(
    level: str, duration: int, hired: date, last_training_base: str, qualified_base: str
) -> None:
    """Art. 14 c. 5 p. 41: 30/36 total months; minima at p. 96.

    In February the last band pays 90% (D2, D1, C2) or 95% (C1) of the
    minimum. In March the normal term is over and it pays 100%.
    """
    for month, elapsed, base in (
        (2, duration - 1, last_training_base),
        (3, duration, qualified_base),
    ):
        result = regular_period(
            month=month,
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code=level,
                employment_period=EmploymentPeriod(hired),
                contract_type=Apprentice(months_elapsed=elapsed),
            ),
        )
        assert _base_salary(result) == _D(base)


def test_under_classification_track_records_no_scaling() -> None:
    """Commercio level 4 apprentice: under-classification, no percentage.

    The apprentice is paid at a lower level, so no percentage is applied
    and no scaling decision is recorded.
    """
    result = _apprentice_run(COMMERCIO, "4", "livelli_2_5")

    assert not [d for d in result.decisions if d.capability == "apprenticeship_scaling"]


def test_turismo_net_cap_leaves_the_ccnl_percentage_alone() -> None:
    """Turismo Confesercenti level 4, first year: 80% stays under the net cap.

    Art. 66 c. 4 caps the apprentice's net on the lower contributions: 80%
    of the qualified pay less 5.84% is well under 100% less 9.19%, so the
    scaling records no reduction.
    """
    result = _apprentice_run("turismo-confesercenti", "4")

    decision = _scaling(result)
    assert decision.inputs["percentage"] == _D("0.80")
    assert "net_cap_reduction" not in decision.inputs
