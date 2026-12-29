"""Oracle cases of one regular period: INPS, IRPEF, TFR and period events.

Each case is verified against the computation chain; expected values are frozen
and must NOT be auto-updated from the engine.  A failing assertion means a
computation-affecting change was made without reviewing these oracle cases.

Source for values: hand-traced payroll computation chains and CCNL source data.
All monetary amounts in EUR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import FringeEvent, SickLeaveEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    NaspiExclusion,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.withholding.oracles import (
    regular_month_withholding,
)

engine = PayrollEngine.bundled()
_C3 = Employment(
    ccnl_id="metalmeccanico-federmeccanica",
    level_code="C3",
    category=WorkerCategory.IMPIEGATO,
    seniority=new_hire(),
    contract_type=Permanent(),
)


# ---------------------------------------------------------------------------
# Baseline: INPS contributions (area: INPS)
# ---------------------------------------------------------------------------


def test_inps_contributions_metalmeccanico_c3() -> None:
    """Employee and employer INPS for metalmeccanico C3, January 2026.

    An impiegato of an industrial employer of 100, on the base of 2,158 (the
    2,158.26 of gross to the whole euro, INPS circ. 208/2001): the worker
    pays 9.19% IVS 198.32 + 0.30% CIGS 6.47 = 204.79; the employer 29.36%,
    23.81% IVS = 513.82 and 5.55% (NASpI, CUAF, CIGO 2.00%, CIGS, Fondo
    Garanzia, maternita) = 119.77: 633.59.
    """
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 28),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )
    assert result.period_gross == Decimal("2158.26")
    assert result.contribution_breakdown.employee == Decimal("204.79")
    assert result.contribution_breakdown.employer == Decimal("633.59")


# ---------------------------------------------------------------------------
# IRPEF bracket tax (area: IRPEF)
# ---------------------------------------------------------------------------


def test_irpef_ordinary_tax_metalmeccanico_c3() -> None:
    """January IRPEF of metalmeccanico C3 under art. 23 c. 2 lett. a) DPR 600/1973.

    Taxable of the month 2,158.26 - 204.79 = 1,953.47, below 28,000 / 12:
    23% gives 449.30.  The deductions are measured on the projected year:
    13 slots, the twelve still to come at 2,158.26 less 9.49% INPS,
    1,953.47 + 25,899.12 - 2,457.83 = 25,394.76.  Art. 13: 1,910 + 1,190 *
    0.2004 + 65 = 2,213.48, times 31/365 = 187.99; ulteriore detrazione
    1,000 * 31/365 = 84.93.  449.30 - 187.99 - 84.93 = 176.38
    (``regular_month_withholding``).  Net: 2,158.26 - 204.79 - 176.38 =
    1,777.09.
    """
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 28),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )
    tc = result.tax_computation
    assert tc.ordinary_tax == regular_month_withholding(
        Decimal("1953.47"), Decimal("25394.76"), 31
    )
    assert tc.ordinary_tax == Decimal("176.38")
    assert result.period_net == Decimal("1777.09")


# ---------------------------------------------------------------------------
# TFR accrual (area: TFR)
# ---------------------------------------------------------------------------


def test_tfr_accrual_metalmeccanico_c3() -> None:
    """TFR accrual: art. 2120 c.c. quota less the L. 297/1982 additional IVS.

    Art. 2120 c. 1 c.c.: quota = 2,158.26 / 13.5 = 159.8711 -> 159.87.
    L. 297/1982 art. 3 cc. 15-16 (Normattiva): the employer deducts the
    0.50% additional IVS on the INPS taxable pay of the period from the
    quota: 2,158.26 x 0.50% = 10.7913 -> 10.79.  Accrued: 159.87 - 10.79
    = 149.08.
    """
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 28),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )
    tfr = next(i for i in result.pay_items if i.kind == "tfr_accrual_item")
    assert tfr.amount == Decimal("149.08")


def test_employer_cost_counts_the_additional_ivs_once() -> None:
    """The 0.50% sits in the employer INPS; the TFR is net of it.

    Employer INPS stays 633.59 (the 0.50% is inside the 23.81% IVS rate)
    and the TFR posted is 149.08, so the cost is the gross plus both, plus
    any other employer account the ledger holds.
    """
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 28),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )
    others = sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account
            in {"non_cash_benefits", "bilateral_fund_employer", "pension_fund_employer"}
            or e.entry_id.endswith("_solidarity")
        ),
        Decimal(0),
    )
    assert result.contribution_breakdown.employer == Decimal("633.59")
    assert result.period_employer_cost == (
        Decimal("2158.26") + Decimal("633.59") + Decimal("149.08") + others
    )


# ---------------------------------------------------------------------------
# Domestico flat-rate INPS (area: domestico)
# ---------------------------------------------------------------------------


def test_domestic_inps_non_convivente() -> None:
    """Flat per-hour INPS contributions for domestic non-convivente worker, level B.

    Gross: Tabella C hourly 7.01 x 25 x 52 / 12 = 759.42 (CCNL lavoro
    domestico 28/10/2025, art. 14 c. 1 lett. b and chiarimento a verbale 1:
    the 40-hour full time of the CCNL, the caller states the 25 hours only).
    25 weekly hours > 24, so INPS Circ. 9/2026 charges 0.31 and 0.93 per
    hour: 108 x 0.31 = 33.48 and 108 x 0.93 = 100.44.
    """
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=1),
            payment_date=date(2026, 1, 28),
            employment=Employment(
                ccnl_id="lavoro-domestico-non-convivente",
                level_code="B",
                seniority=new_hire(),
                weekly_hours=WeeklyHours(Decimal(25)),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(108))),
        )
    )
    assert result.period_gross == Decimal("759.42")
    assert result.contribution_breakdown.employee == Decimal("33.48")
    assert result.contribution_breakdown.employer == Decimal("100.44")


# ---------------------------------------------------------------------------
# Fringe benefits within annual threshold (area: fringe)
# ---------------------------------------------------------------------------


def test_fringe_below_threshold_no_tax() -> None:
    """Fringe benefit within the 2026 annual threshold (1,000 EUR) is not taxed."""
    result_base = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )
    result_fringe = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
            facts=PeriodFacts(
                events=(FringeEvent(event_date=date(2026, 3, 1), amount=Decimal(100)),)
            ),
        )
    )
    assert result_fringe.period_net == result_base.period_net


# ---------------------------------------------------------------------------
# Malattia with sick leave integration (area: malattia)
# ---------------------------------------------------------------------------


def test_sickness_full_integration_metalmeccanico() -> None:
    """Metalmeccanico provides 100% sick pay; net is unchanged by a 5-day illness."""
    result_base = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
        )
    )
    result_sick = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=_C3,
            employer=EmployerProfile(headcount=Headcount(100)),
            facts=PeriodFacts(
                events=(
                    SickLeaveEvent(
                        event_date=date(2026, 3, 10),
                        amount=Decimal(0),
                        sick_days=5,
                        waiting_period_days=0,
                    ),
                )
            ),
        )
    )
    assert result_sick.period_net == result_base.period_net
    assert result_sick.unpaid_absence_deduction == Decimal(0)


# ---------------------------------------------------------------------------
# NASpI addizionale on fixed-term contracts (area: regimi 2026)
# ---------------------------------------------------------------------------


def test_naspi_addizionale_fixed_term() -> None:
    """Fixed-term contract incurs NASpI addizionale; employer cost exceeds permanent."""
    result_permanent = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                seniority=new_hire(),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    result_fixed = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
                level_code="4",
                seniority=new_hire(),
                contract_type=FixedTerm(
                    renewals=0, naspi_exclusion=NaspiExclusion.NONE
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    assert result_fixed.period_employer_cost > result_permanent.period_employer_cost
