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
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.meal.site.rules import (
    SITE_DAYS_UNKNOWN,
)
from italian_payroll_engine.employment.fact.province.validators import (
    CONDITION_UNSTATED,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine import PeriodResult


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
