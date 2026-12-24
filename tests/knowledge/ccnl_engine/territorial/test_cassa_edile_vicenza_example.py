"""The worked payslip of the Cassa Edile di Vicenza, March 2026, item by item.

Source: Cassa Edile di Vicenza e Provincia, "Esempio di busta paga (azienda
con più di 15 dipendenti), operaio edile 2° livello, Provincia di Vicenza,
mese di marzo 2026"
(https://cevi.it/wp-content/uploads/2026/03/Esempio-di-busta-paga-operaio-dal-01.03.2026.pdf,
sha256 848bc922b438de3d122d0a476077672a2309c19b4868fda203209a509d75975f,
pp. 1-2), the same document as the observed record ``p66``.  176 ordinary
hours of an operaio of level 2 (Edilizia Industria ANCE) in Vicenza.

Only what the engine computes on the same footing as the example is pinned:

- p. 1, "indennità territoriale di settore 1,35", times 176 hours: 237.60;
- p. 1, "ritenuta contributo funzionamento Cassa Edile a carico dipendente
  (0,375% x 176 x 11,96) 7,89";
- p. 1, "Ritenute previdenziali a carico dipendente = (2.610,53 x 9,49%)":
  the rate, 9.19% IVS and 0.30% CIGS above 15 employees;
- p. 2, note (1), the 10% INPS solidarity on the Fondo Sanitario,
  "(11,96 x 176 x 0,60%) x 10% 1,26";
- p. 1, the rates of "riposi annui 11,96 x 176 x 4,95%", "accantonamento
  C.E. 11,96 x 176 x 18,50%" and "accantonamento netto Cassa Edile 14,20%",
  each on the four elements, the EDR in.

Every other printed total is compared in ``test_every_printed_total``, its
difference explained to the cent.  One cause moves them all: the example
rounds each hourly element to the cent (minimo 7,56, contingenza 2,99, EDR
0,06), the engine takes the monthly national amounts over 173: 1,329.98 +
525.39 + 10.51 against 1,330.56 + 526.24 + 10.56, that is 1.48 less.  The
others are:

- the INPS base: the engine rounds it to the euro.  Both add the 15% of
  L. 166/1991 on the same 6.285% of Cassa Edile rates (19.84);
- the national quota: 0,22% on four elements in the example, 0.2222% on the
  elements of Art. 24 point 3, the EDR out, in the engine;
- IRPEF: the example applies one month of the art. 11 brackets and of the
  art. 13 deduction (163.06) and no ulteriore detrazione of L. 207/2024
  art. 1 c. 6 (1,000 euro a year at this pay), which is owed; the engine
  taxes the year to date and grants it.  Its tax is not compared: the net is,
  with the tax of the example's method on the pay of the engine.

The EDR in the 4.95%, 18.5% and 14.2% ("primi 4 elementi") is the practice
of the province (``counted_allowances`` of the table): Art. 24 point 3 does
not name it, and its note keeps the "specifiche discipline in atto a livello
locale".  TFR and employer cost are not printed.

The INPS base deducts the worker's 0.375% (7.89) before adding the 15%, as
the example does: L. 153/1969 art. 12 c. 6 subjects the sums "a carico
[...] del lavoratore versate alle predette casse" at 15% only.  The quote di
adesione contrattuale of the worker (F and G, 4.63 and 13.05) stay in it.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from ccnl_engine.events import BilateralFundEvent
from ccnl_engine.inputs import ContributableHours, Permanent, WorkerCategory

_D = Decimal
_CENT = _D("0.01")
_HOURS = _D(176)


@pytest.fixture(scope="module")
def result() -> PeriodResult:
    """Run March 2026 as the example states it.

    Returns:
        The result of the run.
    """
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code="2",
                contract_type=Permanent(),
                category=WorkerCategory("operaio"),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(
                events=(
                    BilateralFundEvent(
                        date(2026, 3, 31),
                        employee_amount=_D("13.05"),
                        employer_amount=_D("10.52"),
                        in_cassa_edile_share=False,
                        fund="quota_territoriale",
                    ),
                ),
                ordinary_hours_worked=ContributableHours(_HOURS),
                work_province="IT-VI",
            ),
        )
    )


def _item(result: PeriodResult, item_id: str) -> Decimal:
    (amount,) = (i.amount for i in result.pay_items if i.item_id == item_id)
    return amount


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(_CENT, rounding=ROUND_HALF_UP)


def test_territorial_allowance_is_the_hourly_1_35(result: PeriodResult) -> None:
    """1.35 x 176 = 237.60, as the example's hourly element."""
    assert _item(result, "allowance_its_2026-03-regular") == _cents(_D("1.35") * _HOURS)


def test_worker_cassa_edile_contribution_is_the_printed_7_89(
    result: PeriodResult,
) -> None:
    """0.375% on the four hourly elements: 7.89."""
    assert _item(result, "cassa_edile_contributi_2026-03-regular_emp") == _D("7.89")


def test_fondo_sanitario_solidarity_is_the_printed_1_26(
    result: PeriodResult,
) -> None:
    """10% INPS solidarity on the 0.60% Fondo Sanitario: 1.26."""
    assert _item(result, "sanedil_2026-03-regular_solidarity") == _D("1.26")


def test_employee_inps_rate_is_the_printed_9_49(result: PeriodResult) -> None:
    """9.19% IVS and 0.30% CIGS, above 15 employees."""
    rate = sum(
        (
            c.rate
            for c in result.contribution_breakdown.components
            if c.name.endswith("_employee")
        ),
        _D(0),
    )

    assert rate == _D("0.0949")


@pytest.mark.parametrize(
    ("item_id", "rate"),
    [
        pytest.param("riposi_annui_2026-03-regular", _D("0.0495"), id="riposi"),
        pytest.param("cassa_edile_2026-03-regular", _D("0.185"), id="accantonamento"),
        pytest.param(
            "cassa_edile_accrual_2026-03-regular",
            _D("0.142"),
            id="accantonamento-netto",
        ),
    ],
)
def test_percentages_take_the_printed_rates(
    result: PeriodResult, item_id: str, rate: Decimal
) -> None:
    """4.95%, 18.5% and 14.2% of the four elements."""
    elements = _item(result, "base_salary_2026-03-regular") + sum(
        (
            _item(result, f"allowance_{code}_2026-03-regular")
            for code in ("CONTINGENZA", "EDR", "its")
        ),
        _D(0),
    )

    assert _item(result, item_id) == _cents(elements * rate)


#: Funds of the Vicenza table the Cassa counts in the 15% of L. 166/1991,
#: 6.285% in all (p. 1: "3,04% + 2,25% + 0,095% + 0,50%+0,20%+0,20%").
_FIFTEEN_PERCENT_FUNDS = (
    "ape_2026-03-regular_er",
    "cassa_edile_contributi_2026-03-regular_er",
    "cassa_edile_contributi_2026-03-regular_emp",
    "vestiario_2026-03-regular_er",
    "scuola_edile_2026-03-regular_er",
    "fondo_prepensionamenti_2026-03-regular_er",
    "fondo_qualificazione_settore_2026-03-regular_er",
)


def test_inps_base_leaves_out_the_worker_cassa_contribution(
    result: PeriodResult,
) -> None:
    """Gross less the worker's 0.375%, plus 15% of the funds, to the euro."""
    fifteen = _cents(
        sum((_item(result, i) for i in _FIFTEEN_PERCENT_FUNDS), _D(0)) * _D("0.15")
    )
    expected = (
        result.period_gross
        - _item(result, "cassa_edile_contributi_2026-03-regular_emp")
        + fifteen
    ).quantize(_D(1), rounding=ROUND_HALF_UP)
    (base,) = {
        c.base
        for c in result.contribution_breakdown.components
        if c.name == "ivs_employee"
    }

    assert base == expected


def _monthly_tax(taxable: Decimal) -> Decimal:
    """Return the tax of the example: art. 11 and 13 TUIR on twelve equal months.

    Returns:
        23% to 28,000 and 33% above, less 1,910 x (50,000 - income) / 22,000
        and the 65 euro above 25,000, over 12.
    """
    year = taxable * 12
    gross = _cents((28_000 * _D("0.23") + (year - 28_000) * _D("0.33")) / 12)
    return gross - _cents((1_910 * (50_000 - year) / 22_000 + 65) / 12)


def test_every_printed_total(result: PeriodResult) -> None:
    """Pages 1 and 2, total by total: printed, computed, and why."""
    # minimo 0.58, contingenza 0.85 and EDR 0.05 of cents in the hourly elements
    elements = _D("0.58") + _D("0.85") + _D("0.05")
    riposi = _D("104.20") - _item(result, "riposi_annui_2026-03-regular")
    cassa = _D("389.42") - _item(result, "cassa_edile_2026-03-regular")
    assert (riposi, cassa) == (_D("0.08"), _D("0.28"))
    gross = result.period_gross
    assert _D("2598.58") - gross == elements + riposi + cassa

    inps = _item(result, "inps_employee_2026-03-regular")
    # 2,596.74 - 7.89 + 19.84 = 2,608.69, to 2,609 x 9.49%; printed on 2,610.53
    assert inps == _D("247.59")
    assert _D("247.74") - inps == _cents((_D("2610.53") - 2609) * _D("0.0949"))

    accrual = _item(result, "cassa_edile_accrual_2026-03-regular")
    assert _D("298.90") - accrual == _cents(elements * _D("0.142"))

    quota = _item(result, "quota_nazionale_2026-03-regular_emp")
    # 2,092.97 x 0.22221% against 2,104.96 x 0.22%
    assert quota == _cents(_D("2092.97") * _D("0.0022221"))
    assert quota - _D("4.63") == _D("0.02")

    printed_tax = _monthly_tax(_D("2350.84"))
    assert abs(printed_tax - _D("379.38")) <= _CENT
    tax = _monthly_tax(gross - inps)
    fixed = _D("7.89") + _D("13.05")
    net = gross - inps - tax - accrual - quota - fixed
    # 1.84 of gross, less 0.15 of INPS, 0.70 of IRPEF and 0.21 withheld for the
    # Cassa, and 0.02 of the quota the other way
    assert _D("1646.99") - net == _D("0.80")
    # the net of the engine differs from it by the tax of the year to date alone
    irpef = _item(result, "irpef_2026-03-regular")
    assert result.period_net == net + tax - irpef
