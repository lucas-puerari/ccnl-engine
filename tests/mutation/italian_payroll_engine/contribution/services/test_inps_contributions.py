"""INPS contributions of a run against the 2026 circular and L. 92/2012.

The expected values come from
:mod:`tests.knowledge.italian_payroll_engine.contribution.oracles`, written from the
sources; every other fact of the runs is explicit
(:mod:`tests.knowledge.italian_payroll_engine.period.builders`).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Headcount
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.results import BlockerCode
from tests.knowledge.italian_payroll_engine.contribution.oracles import (
    AGRICULTURAL_OPERAIO_MONTHLY_FLOOR,
    FULL_TIME_MONTHLY_CONTRIBUTION_FLOOR,
    HOURLY_FLOOR_40_HOURS,
    additional_ivs,
    contribution_base,
    naspi_surcharge_rate,
)
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    FACTS,
    competence_year,
    regular_run,
)
from tests.knowledge.italian_payroll_engine.period.oracles import (
    C3_MINIMUM_FROM_JUNE_2026,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import Employment, PeriodResult

pytestmark = pytest.mark.legal_scenario

_ZERO = Decimal(0)
#: Employee IVS 9.19% and CIGS 0.30% of an industrial employer of 50.
_IVS_RATE = Decimal("0.0919")
_CIGS_RATE = Decimal("0.0030")
_CENT = Decimal("0.01")


def _cents(amount: Decimal) -> Decimal:
    return amount.quantize(_CENT, rounding=ROUND_HALF_UP)


def _account(result: PeriodResult, account: str) -> Decimal:
    return sum((e.amount for e in result.ledger_entries if e.account == account), _ZERO)


def _issue_blocked(result: PeriodResult) -> set[str | None]:
    """Return the features a calculation issue or a missing fact blocks.

    A weak rate source blocks the INPS amounts of every run and says
    nothing of the minimum base, so it is left out.

    Returns:
        The features of the calculation-issue and missing-fact blockers.
    """
    return {
        b.feature
        for b in result.blockers
        if b.code in {BlockerCode.CALCULATION_ISSUE, BlockerCode.MISSING_FACT}
    }


def _inps_base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "inps_employee")
    base = decision.inputs["base"]
    assert isinstance(base, Decimal)
    return base


def test_additional_ivs_uses_the_monthly_threshold() -> None:
    """Metalmeccanico C3 hired 1 June 2026, June pay plus a 10,000 EUR bonus.

    Gross 2,211.43 + 10,000 = 12,211.43, INPS base 12,211 (whole euro, INPS
    circ. 208/2001).  Employee INPS: IVS 9.19% = 1,122.19, CIGS 0.30% =
    36.63, plus 1% of 12,211 - 4,685 = 7,526, that is 75.26: 1,234.08.
    The year-to-date base stays far below 56,224 EUR: the monthly threshold
    alone charges the 1% (circolare 6/2026 section 5, mensilizzazione).
    """
    employment = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    bonus = BonusEvent(date(2026, 6, 15), Decimal(10_000))
    result = ENGINE.calculate_period(
        regular_run(employment=employment, events=(bonus,))
    )
    gross = C3_MINIMUM_FROM_JUNE_2026 + Decimal(10_000)
    base = contribution_base(gross)
    expected = (
        _cents(base * _IVS_RATE) + _cents(base * _CIGS_RATE) + additional_ivs(base)
    )

    assert result.period_gross == gross
    assert _account(result, "employee_contributions") == expected == Decimal("1234.08")


def test_monthly_base_reaches_the_daily_floor() -> None:
    """Autoscuole UNASCA level 3, full time, June 2026.

    The signed table pays 987.04 + 439.83 + 10.33 = 1,437.20
    (``tests/knowledge/italian_payroll_engine/period/reference_case/autoscuole-unasca_3_2026.json``),
    below 58.13 x 26 = 1,511.38.  The full month of a full-time worker
    without absences is contributed on the floor, 1,511 to the whole euro
    (INPS circ. 208/2001), and no calculation issue
    blocks the INPS amounts; the pay itself is not raised.  A weak rate
    source blocks INPS on every run and says nothing of the floor, so it
    does not count.
    """
    result = ENGINE.calculate_period(regular_run(employment=_AUTOSCUOLE_3))
    blocked = _issue_blocked(result)

    assert result.period_gross == Decimal("1437.20")
    assert _inps_base(result) == contribution_base(FULL_TIME_MONTHLY_CONTRIBUTION_FLOOR)
    assert not {"inps_employee", "inps_employer"} & blocked


_AUTOSCUOLE_3 = replace(
    CONCIA_D2, category=None, ccnl_id="autoscuole-unasca", level_code="3"
)


def test_part_time_base_reaches_the_hourly_floor() -> None:
    """Autoscuole UNASCA level 3, 20 of 40 hours, June 2026.

    Half of 1,437.20 is paid.  The hourly floor of a 40-hour week is 8.72
    (circolare 6/2026 section 4); 20 hours a week over a month of 26 days
    of a six-day week are 20 x 26 / 6 hours: 8.72 x 20 x 26 / 6 = 755.733,
    so the base is 756 to the whole euro.
    """
    employment = replace(
        _AUTOSCUOLE_3,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    result = ENGINE.calculate_period(regular_run(employment=employment))
    floor = (HOURLY_FLOOR_40_HOURS * 20 * 26 / 6).quantize(_CENT)

    assert result.period_gross < floor
    assert _inps_base(result) == contribution_base(floor)


def test_part_time_of_an_unpublished_week_blocks_the_inps_amounts() -> None:
    """Autoscuole UNASCA level 3, 20 of 38 hours, June 2026.

    The circular publishes the hourly floor of 40 and 36-hour weeks only,
    and the days of a 38-hour normal week are not stated: the floor of
    D.Lgs. 81/2015 art. 11 c. 1 can reach 58.13 x 6 / 38 x 20 x 26 / 6 =
    795.46, above the 756.42 paid, so the INPS amounts are blocked.
    """
    employment = replace(
        _AUTOSCUOLE_3,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
    )
    result = ENGINE.calculate_period(regular_run(employment=employment))
    assert {"inps_employee", "inps_employer"} <= _issue_blocked(result)


def test_what_the_end_pays_is_contributed_on_top_of_the_floor() -> None:
    """Autoscuole UNASCA level 3, employed 1 January to 30 June 2026.

    The June run pays 1,437.20, raised to 26 x 58.13 = 1,511.38, and with it
    718.61 of tredicesima, 718.61 of quattordicesima, 718.60 of ferie and
    135.27 of ex festivita: the base is 3,802.47, to the euro 3,802.  No
    source says for every employee that they do not count toward the floor
    (INPS circ. 196/1995 counts an extra month there for the Fondo Volo
    only): a notice says so.
    """
    employment = replace(
        _AUTOSCUOLE_3,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 30)),
    )
    year = ENGINE.calculate_competence_year(competence_year(employment=employment))
    (june,) = (
        r for r in year.period_results if r.run and r.run.run_id == "2026-06-regular"
    )
    (inps,) = (d for d in june.decisions if d.capability == "inps_employee")
    (notice,) = (
        issue for issue in june.issues if issue.code == "inps_minimum_base_extra_month"
    )

    assert june.period_gross == Decimal("3728.29")
    assert inps.inputs["base"] == Decimal(3802)
    assert "3728.29 instead of 3802.47" in notice.message
    assert not notice.blocks


def test_operaio_agricolo_is_contributed_on_51_70() -> None:
    """Operai agricoli florovivaisti Area 3, operaio, June 2026.

    D.L. 463/1983 art. 7 c. 5 keeps the operai agricoli from the adjustment
    to 58.13: their minimum is the 51.70 of Tabella A (INPS circ. 6/2026),
    so the pay below 1,344.20 is raised to it, not to 1,511.38.
    """
    employment = replace(
        CONCIA_D2,
        ccnl_id="operai-agricoli-florovivaisti",
        level_code="Area3",
        category=WorkerCategory.OPERAIO,
    )
    result = ENGINE.calculate_period(regular_run(employment=employment))

    assert result.period_gross < AGRICULTURAL_OPERAIO_MONTHLY_FLOOR
    assert _inps_base(result) == contribution_base(AGRICULTURAL_OPERAIO_MONTHLY_FLOOR)


#: Facts the NASpI surcharge of a fixed term may miss.
_SURCHARGE_FACTS = frozenset({"naspi_exclusion", "renewals", "category"})


def _employer(employment: Employment) -> tuple[Decimal, PeriodResult]:
    """Return the employer contributions of the January 2026 run.

    January is the first run of the employment, so the zero state opening
    it is a fact.

    Returns:
        The employer contributions and the result.
    """
    result = ENGINE.calculate_period(regular_run(1, employment=employment))
    return _inps_employer(result), result


def _inps_employer(result: PeriodResult) -> Decimal:
    """Return the employer contributions without a fund's solidarity share.

    The INPS solidarity contribution on a health or bilateral fund (EBAN of
    the operai agricoli) is posted on the same account.

    Returns:
        The employer contributions of the INPS rates.
    """
    solidarity = sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.account == "employer_contributions"
            and e.pay_item_id.endswith("_solidarity")
        ),
        _ZERO,
    )
    return _account(result, "employer_contributions") - solidarity


def _missing_facts(result: PeriodResult) -> set[str]:
    return {
        b.detail
        for b in result.blockers
        if b.code is BlockerCode.MISSING_FACT and b.detail in _SURCHARGE_FACTS
    }


def test_each_renewal_raises_the_naspi_surcharge_by_half_a_point() -> None:
    """Concia D2, January 2026, a fixed term renewed twice against a permanent.

    L. 92/2012 art. 2 c. 28 and circ. INPS 121/2019 par. 2.3: 1.4% + 2 x
    0.5% = 2.4% of the INPS base, on top of the employer contributions of a
    permanent contract; the two runs differ by that alone, within the cent
    each rounded component may move.
    """
    renewed = FixedTerm(renewals=2, naspi_exclusion=NaspiExclusion.NONE)
    permanent, _ = _employer(CONCIA_D2)
    fixed_term, result = _employer(replace(CONCIA_D2, contract_type=renewed))
    surcharge = _inps_base(result) * naspi_surcharge_rate(2)

    assert abs(fixed_term - permanent - surcharge) <= _CENT
    assert not _missing_facts(result)


def test_replacement_worker_pays_no_naspi_surcharge() -> None:
    """Concia D2, January 2026, hired on a fixed term to replace an absent worker.

    C. 29 lett. a excludes the surcharge, and with it the renewal increase
    (c. 28, third period), so the unknown renewals block nothing.
    """
    replacement = FixedTerm(naspi_exclusion=NaspiExclusion.REPLACEMENT)
    permanent, _ = _employer(CONCIA_D2)
    fixed_term, result = _employer(replace(CONCIA_D2, contract_type=replacement))

    assert fixed_term == permanent
    assert not _missing_facts(result)


@pytest.mark.parametrize(
    ("contract", "fact"),
    [
        pytest.param(FixedTerm(renewals=0), "naspi_exclusion", id="exclusion"),
        pytest.param(
            FixedTerm(naspi_exclusion=NaspiExclusion.NONE), "renewals", id="renewals"
        ),
    ],
)
def test_unknown_surcharge_fact_blocks_the_run(contract: FixedTerm, fact: str) -> None:
    """Concia D2, January 2026, a fixed term with one surcharge fact unstated.

    Whether c. 29 excludes the contract, and how many renewals raise the
    rate, change the employer contributions: left unknown, each is a
    missing fact and the employer INPS amount is not determined.
    """
    _, result = _employer(replace(CONCIA_D2, contract_type=contract))
    (employer,) = (d for d in result.decisions if d.capability == "inps_employer")

    assert _missing_facts(result) == {fact}
    assert employer.amount is None
    assert not result.is_payable


def test_agricultural_fixed_term_pays_no_naspi_surcharge() -> None:
    """Operai agricoli florovivaisti Area 3, operaio, January 2026.

    C. 3 excludes the operai agricoli a tempo determinato o indeterminato
    from the whole article, so from the surcharge of c. 28 and its renewal
    increase.  A fixed term renewed once is an OTD: INPS circ. 43/2026
    allegati 1-2 charge it 33.753% against 33.953% of an OTI, the 0.20%
    Fondo di garanzia TFR the OTD does not owe, and no surcharge: within
    the cent each rounded component may move.
    """
    agricultural = replace(
        CONCIA_D2,
        ccnl_id="operai-agricoli-florovivaisti",
        level_code="Area3",
        category=WorkerCategory.OPERAIO,
    )
    renewed = FixedTerm(renewals=1, naspi_exclusion=NaspiExclusion.NONE)
    permanent, open_ended = _employer(agricultural)
    hours = replace(FACTS, ordinary_hours_worked=ContributableHours(Decimal(169)))
    result = ENGINE.calculate_period(
        regular_run(
            1, employment=replace(agricultural, contract_type=renewed), facts=hours
        )
    )
    fixed_term = _inps_employer(result)

    def _rate(amount: Decimal, run: PeriodResult) -> Decimal:
        base = next(
            c.base
            for c in run.contribution_breakdown.components
            if c.name == "non_ivs_employer"
        )
        return amount / base

    assert abs(
        _rate(permanent, open_ended) - _rate(fixed_term, result) - Decimal("0.0020")
    ) < Decimal("0.00002")
    assert not _missing_facts(result)


def test_agricultural_fixed_term_without_category_blocks_the_run() -> None:
    """Operai agricoli florovivaisti Area 3, January 2026, no category stated.

    The level fixes no category and c. 3 exempts the operai only, so the
    surcharge depends on the category: a missing fact.
    """
    agricultural = replace(
        CONCIA_D2,
        category=None,
        ccnl_id="operai-agricoli-florovivaisti",
        level_code="Area3",
        contract_type=FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
    )
    _, result = _employer(agricultural)

    assert "category" in _missing_facts(result)


def _terziario_of_five(reduced: bool | None) -> PeriodResult:
    """Compute Terziario level 5, February 2026, at an employer of five.

    Returns:
        The result of the run.
    """
    request = regular_run(
        2,
        employment=replace(
            CONCIA_D2,
            category=None,
            ccnl_id="commercio-confcommercio",
            level_code="5",
        ),
    )
    employer = replace(request.employer, headcount=Headcount(5), fis_reduction=reduced)
    return ENGINE.calculate_period(replace(request, employer=employer))


@pytest.mark.parametrize(
    ("reduced", "employee"),
    [
        # Base 1,660: x 9.19% = 152.55; x 0.10% = 1.66.
        (True, Decimal("154.21")),
        # Base 1,660: x 9.19% = 152.55; x 0.16667% = 2.77.
        (None, Decimal("155.32")),
    ],
    ids=["cut", "unknown"],
)
def test_small_terziario_employer_pays_the_cut_fis(
    reduced: bool | None, employee: Decimal
) -> None:
    """An employer of five pays 0.10% of FIS by the worker when it is cut.

    D.Lgs. 148/2015 art. 29 c. 8: 0.50% up to five employees, one third by
    the worker (art. 33 c. 1, 0.16667%, as payrolls print it); c.
    8-bis cuts it by 40% for an employer that has not applied for the
    assegno for 24 months: 0.30%, 0.10% by the worker.  The observed
    payslip p04 (Terziario level 5, February 2026, 2,005.67 of gross)
    charges 9.19% IVS and a separate 2.01 line, 0.10% of the base.  The
    gross of level 5 is 1,136.07 + 521.94 + 2.07 = 1,660.08, contributed on
    1,660 (whole euro, INPS circ. 208/2001).  Without the
    fact the full 0.16667% applies, with a ``missing_fact`` blocker.
    """
    result = _terziario_of_five(reduced)
    blockers = {(b.code, b.detail) for b in result.blockers}

    assert result.period_gross == Decimal("1660.08")
    assert result.contribution_breakdown.employee == employee
    assert ((BlockerCode.MISSING_FACT, "fis_reduction") in blockers) is (
        reduced is None
    )


@pytest.mark.parametrize(
    ("category", "ccnl_id", "level", "gross", "employer"),
    [
        # Operai file, level 1, 173 hours: the chain 1,589.87 with the
        # riposi annui 78.18 and the Cassa Edile 292.21 (4.95% and 18.5% of
        # 1,579.49, minimo and contingenza), base 1,960 x 33.68% = 660.13.
        (
            WorkerCategory.OPERAIO,
            "edilizia-ance",
            "1",
            Decimal("1960.26"),
            Decimal("660.13"),
        ),
        # Impiegati file, level 1: base 1,591 x 28.46% = 452.80.
        (
            WorkerCategory.IMPIEGATO,
            "edilizia-ance-impiegati",
            "1",
            Decimal("1590.56"),
            Decimal("452.80"),
        ),
        # Impiegati file, level 7: a dirigente is raised to the 160.77 daily
        # minimum of industria (INPS circ. 6/2026 allegato 1, Tabella A):
        # 26 x 160.77 = 4,180.02, base 4,180 (whole euro); 4,180 x 26.96% =
        # 1,126.93.
        (
            WorkerCategory.DIRIGENTE,
            "edilizia-ance-impiegati",
            "7",
            Decimal("2678.86"),
            Decimal("1126.93"),
        ),
    ],
)
def test_edilizia_employer_rate_follows_the_category(
    category: WorkerCategory,
    ccnl_id: str,
    level: str,
    gross: Decimal,
    employer: Decimal,
) -> None:
    """Edilizia ANCE, January 2026, at an employer of ten.

    Assimpredil ANCE table 1/2026 (imprese edili industriali up to 15
    employees): employer 33.68% for operai (CIGO edile 4.70%, malattia
    2.22%), 28.46% for impiegati (CIGO 1.70%), 26.96% for dirigenti (no
    CIGO, Fondo Garanzia TFR 0.40%).  The gross of level 1, 1,590.56, is
    contributed on 1,591 (whole euro, INPS circ. 208/2001).
    """
    employment = replace(
        CONCIA_D2, category=category, ccnl_id=ccnl_id, level_code=level
    )
    request = regular_run(1, employment=employment)
    employer_profile = replace(request.employer, headcount=Headcount(10))
    facts = replace(
        request.facts, ordinary_hours_worked=ContributableHours(Decimal(173))
    )
    result = ENGINE.calculate_period(
        replace(request, employer=employer_profile, facts=facts)
    )

    assert result.period_gross == gross
    assert result.contribution_breakdown.employer == employer
