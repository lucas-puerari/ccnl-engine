"""The conditioned provincial elements and the shares the employer states.

Milano, level 2 operaio, March 2026, 160 hours and 20 days of presence:
EVR 46.40 (0.29 an hour), mensa 200.00 (10.00 a day), trasporto 96.40.
The EVR, the mensa and the trasporto are owed on a condition of the
employer (Edilizia ANCE parameters.territorial_conditions): paid in full
with a notice, or at the share the employer states.  The mensa of a site
worker is exempt up to 5.29 a day (TUIR art. 51 c. 2 lett. c): of the
gross 2,702.89, 105.80 leaves the INPS base, 2,595.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.meal.site.rules import (
    SITE_DAYS_UNKNOWN,
    site_meal_exempt,
)
from italian_payroll_engine.employment.fact.province.validators import (
    CONDITION_UNSTATED,
    condition_issue,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.territorial.element.rules import shared
from italian_payroll_engine.variable_pay.loaders import _site_meal
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.period.context.services import RunContext


def _run(
    province: str | None = "IT-MI",
    shares: Mapping[str, Decimal] | None = None,
    *,
    category: WorkerCategory = WorkerCategory.OPERAIO,
    presence: int | None = 20,
    site: int | None = None,
) -> PeriodResult:
    impiegato = category is WorkerCategory.IMPIEGATO
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati" if impiegato else "edilizia-ance",
                level_code="2",
                category=category,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=frozenset(),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False,
                headcount=Headcount(10),
                territorial_shares=shares or {},
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=(
                    None if impiegato else ContributableHours(Decimal(160))
                ),
                work_province=province,
                presence_days=presence,
                site_presence_days=site,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _paid(result: PeriodResult, code: str) -> Decimal | None:
    found = [
        i.amount for i in result.pay_items if i.item_id.startswith(f"allowance_{code}_")
    ]
    return found[0] if found else None


def _notice(result: PeriodResult, code: str = CONDITION_UNSTATED) -> str | None:
    found = [i for i in result.issues if i.code == code]
    assert all(not i.blocks for i in found)
    return found[0].message if found else None


def _inps_base(result: PeriodResult) -> Decimal:
    return result.contribution_breakdown.components[0].base


def test_the_conditioned_elements_are_paid_in_full_and_noticed() -> None:
    """Every conditioned element of Milano is named, with its condition."""
    result = _run()
    message = _notice(result)

    assert _paid(result, "evr") == Decimal("46.40")
    assert _paid(result, "mensa") == Decimal("200.00")
    assert message is not None
    assert "elements evr, mensa, trasporto of IT-MI" in message
    assert "company indicators" in message


@pytest.mark.parametrize(
    ("shares", "evr", "mensa", "named"),
    [
        ({"evr": Decimal("0.5")}, "23.20", "200.00", "mensa, trasporto of"),
        ({"mensa": Decimal(0)}, "46.40", None, "evr, trasporto of"),
        ({"evr": Decimal(1)}, "46.40", "200.00", "mensa, trasporto of"),
    ],
    ids=["half_evr", "canteen", "full_stated"],
)
def test_a_stated_share_scales_or_drops_the_element(
    shares: Mapping[str, Decimal], evr: str, mensa: str | None, named: str
) -> None:
    """Half the EVR is 0.145 x 160 = 23.20; a share of 0 drops the mensa."""
    result = _run(shares=shares)
    message = _notice(result)

    assert _paid(result, "evr") == Decimal(evr)
    assert _paid(result, "mensa") == (None if mensa is None else Decimal(mensa))
    assert message is not None
    assert f"elements {named}" in message


def test_every_condition_stated_leaves_no_notice() -> None:
    """With the three shares stated there is nothing to notice."""
    shares = {"evr": Decimal(1), "mensa": Decimal(1), "trasporto": Decimal(0)}

    assert _notice(_run(shares=shares)) is None


def test_no_province_no_notice() -> None:
    """Without a province no table is paid, nothing is noticed."""
    assert _notice(_run(None)) is None


def test_an_element_without_value_is_not_noticed() -> None:
    """Bari 2026: mensa and trasporto have no amount, only the EVR is named."""
    message = _notice(_run("IT-BA"))

    assert message is not None
    assert "elements evr of IT-BA" in message


def _ctx(category: WorkerCategory | None, conditions: tuple[object, ...]) -> RunContext:
    ccnl = SimpleNamespace(
        meta=SimpleNamespace(territorial_family="edilizia-industria"),
        parameters=SimpleNamespace(territorial_conditions=conditions),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=SimpleNamespace(
                ccnl=ccnl, tctx=SimpleNamespace(competence=date(2026, 3, 1))
            ),
            request=SimpleNamespace(
                work_province="IT-MI",
                level_code="2",
                employer=SimpleNamespace(territorial_shares={}),
            ),
            worker_category=category,
            repo=bundled_repository(),
        ),
    )


def test_a_worker_of_no_known_category_is_told_of_every_category() -> None:
    """Unknown category: the EVR of both categories is named once."""
    condition = SimpleNamespace(code="evr", condition="the verification")
    issue = condition_issue(_ctx(None, (condition,)))

    assert issue is not None
    assert "elements evr of IT-MI" in issue.message
    assert "evr: the verification" in issue.message


def test_a_ccnl_without_conditions_is_not_noticed() -> None:
    """No condition declared, no notice."""
    assert condition_issue(_ctx(WorkerCategory.OPERAIO, ())) is None


def test_a_fund_rate_is_never_noticed() -> None:
    """A condition on a fund rate code names nothing."""
    condition = SimpleNamespace(code="ape", condition="none")

    assert condition_issue(_ctx(WorkerCategory.OPERAIO, (condition,))) is None


@pytest.mark.parametrize(
    ("shares", "site", "base"),
    [
        (None, None, "2601.00"),
        (None, 10, "2654.00"),
        ({"mensa": Decimal("0.5")}, None, "2507.00"),
        ({"mensa": Decimal(0)}, None, "2507.00"),
    ],
    ids=["presence_days", "site_days", "below_cap", "no_mensa"],
)
def test_the_site_mensa_leaves_the_bases_up_to_the_cap(
    shares: Mapping[str, Decimal] | None, site: int | None, base: str
) -> None:
    """2,702.89 less 5.29 x 20; with 10 site days less 52.90; 100 under the cap.

    At half the mensa (5.00 a day) the whole 100.00 is exempt: 2,602.89 less
    100.00 is the 2,502.89 of a run without mensa.  Each base also takes 15%
    of the 74.26 of the Cassa Edile funds less the worker's 7.14, 4.00
    (L. 153/1969 art. 12 c. 6): 2,601.09, 2,653.99 and 2,506.89, to the euro.
    """
    result = _run(shares=shares, site=site)

    assert _inps_base(result) == Decimal(base)
    assert _notice(result, SITE_DAYS_UNKNOWN) is None


def test_an_operaio_without_days_is_taxed_in_full_and_noticed() -> None:
    """No presence and no site days: no mensa is paid, nothing is exempt."""
    result = _run(presence=None)

    assert _paid(result, "mensa") is None
    assert _notice(result, SITE_DAYS_UNKNOWN) is None


def test_an_impiegato_without_site_days_is_noticed() -> None:
    """Milano pays the impiegati the mensa a day: without site days, taxed."""
    with_site = _run(category=WorkerCategory.IMPIEGATO, site=20)
    without = _run(category=WorkerCategory.IMPIEGATO)

    assert _paid(without, "mensa") == _paid(with_site, "mensa")
    assert _notice(without, SITE_DAYS_UNKNOWN) is not None
    assert _notice(with_site, SITE_DAYS_UNKNOWN) is None
    assert _inps_base(without) - _inps_base(with_site) == Decimal(106)


def test_without_the_cap_of_the_year_nothing_is_exempt() -> None:
    """A tax year without the site meal cap exempts nothing."""
    mensa = SimpleNamespace(code="mensa")
    ctx = SimpleNamespace(
        var_pay_rules=SimpleNamespace(site_meal=None),
        contract=SimpleNamespace(
            ccnl=SimpleNamespace(parameters=SimpleNamespace(site_meal_codes=("mensa",)))
        ),
        chain=SimpleNamespace(allowances=((mensa, Decimal(100)),)),
        request=SimpleNamespace(site_presence_days=10, presence_days=10),
        worker_category=WorkerCategory.OPERAIO,
    )

    assert site_meal_exempt(cast("RunContext", ctx)) == Decimal(0)


def test_a_share_keeps_the_precision_of_an_hourly_rate() -> None:
    """0.29 x 0.5 = 0.145, not rounded; a share of one or none is the series."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1), valid_until=None, value=Decimal("0.29")
            ),
        )
    )

    assert shared(series, Decimal("0.5")).value_at(date(2026, 3, 1)) == Decimal("0.145")
    assert shared(series, Decimal(1)) is series
    assert shared(series, None) is series


@pytest.mark.parametrize(
    "shares",
    [
        {"evr": Decimal("1.01")},
        {"evr": Decimal(-1)},
        {"evr": 0.5},
        {"EVR": Decimal("0.5")},
        {"evr": Decimal("NaN")},
        ["evr"],
    ],
    ids=["above_one", "negative", "float", "upper_code", "nan", "not_mapping"],
)
def test_an_invalid_share_is_rejected(shares: object) -> None:
    """Shares are Decimal from 0 to 1 by lower snake case code."""
    with pytest.raises(InvalidInputError, match="territorial_shares"):
        EmployerProfile(
            headcount=Headcount(10),
            territorial_shares=shares,  # type: ignore[arg-type]
        )


def test_a_year_without_the_site_meal_section_has_no_cap() -> None:
    """The section is optional in the yearly rules."""
    assert _site_meal(None) is None
