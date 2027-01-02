"""Funzioni Centrali: administration and entity allowance by body and area.

Ministries, 2024: D.P.C.M. 27 December 2024, Table 2 (Official Gazette n. 31 of
7 February 2025, PDF p. 29), annual amounts over twelve payments, thirteen for
the two departments of note 2. Fiscal agencies, CNEL and the other public
bodies: c151362 Table G, pp. 102-103. ENAC: sequence of 16 June 2025, Table 2
(Official Gazette n. 157 of 9 July 2025, PDF p. 97). AGID: c224108 Table III,
p. 11.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.events import NoticeIndemnityEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-centrali-aran")
_CCNL = "funzioni-centrali-aran"
_AREAS = ("OPERATORI", "ASSISTENTI", "FUNZIONARI")
_REVENUE = frozenset({"administration_revenue_agency"})
#: 3655.28, 3668.85 and 5143.99 over twelve.
_MINISTRY = ("304.61", "305.74", "428.67")
#: 3767.58, 3781.55 and 5302.01 over twelve: 313.965 rounds to 313.97.
_JUSTICE = ("313.97", "315.13", "441.83")


def _allowances(result: PeriodResult) -> list[Decimal]:
    """Select the fixed allowances of the payslip.

    Returns:
        The amounts of the allowances.
    """
    return [i.amount for i in result.pay_items if i.item_id.startswith("allowance_")]


@pytest.mark.parametrize(
    ("role", "amounts"),
    [
        pytest.param(f"administration_{body}", _MINISTRY, id=body)
        for body in (
            "agriculture",
            "culture",
            "defence",
            "education",
            "enterprises",
            "environment",
            "foreign_affairs",
            "health",
            "infrastructure",
            "interior",
            "labour",
            "labour_inspectorate",
            "medicines_agency",
            "tourism",
            "university",
            "youth_agency",
        )
    ]
    + [
        pytest.param(f"administration_{body}", _JUSTICE, id=body)
        for body in ("economy", "justice", "seized_assets_agency")
    ]
    + [
        pytest.param(
            "administration_justice_penitentiary_juvenile",
            ("279.87", "281.55", "381.53"),
            id="penitentiary-juvenile",
        ),
        pytest.param(
            "administration_customs_agency",
            ("421.75", "477.59", "677.38"),
            id="customs",
        ),
        pytest.param(
            "administration_revenue_agency",
            ("277.06", "317.95", "468.61"),
            id="revenue",
        ),
        pytest.param("administration_cnel", ("446.49", "513.40", "619.18"), id="cnel"),
        pytest.param(
            "entity_non_economic_public_body",
            ("87.59", "127.06", "146.06"),
            id="public-body",
        ),
        pytest.param(
            "entity_enac_ansfisa_ansv", ("158.40", "175.53", "204.96"), id="enac"
        ),
        pytest.param("qualification_agid", ("638.85", "795.27", "967.49"), id="agid"),
    ],
)
def test_each_body_pays_its_monthly_amount(role: str, amounts: tuple[str, ...]) -> None:
    """The tables of the module docstring, in the order of the three areas."""
    for area, amount in zip(_AREAS, amounts, strict=True):
        result = commercio_run(ccnl_id=_CCNL, level_code=area, roles=frozenset({role}))
        assert _allowances(result) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("role", "amounts"),
    [
        ("administration_interior", ("379.56", "415.88", "428.67")),
        ("administration_defence", ("386.50", "415.88", "428.67")),
        ("administration_infrastructure", ("390.32", "415.88", "428.67")),
        ("administration_agriculture", ("377.46", "419.35", "428.67")),
        ("administration_justice", ("424.80", "428.66", "441.83")),
    ],
)
def test_ministry_amounts_by_year(role: str, amounts: tuple[str, ...]) -> None:
    """Funzionari: ARAN survey from 1 November 2022, then Tables 1 and 2.

    Table 1, p. 28: 4990.55 / 12 = 415.88, 5032.19 / 12 = 419.35 and
    5143.86 / 12 = 428.655, rounded to 428.66.
    """
    level = bundled_repository().load_ccnl(_CCNL).level_by_code("FUNZIONARI")
    allowance = next(a for a in level.fixed_allowances if a.role == role)
    days = (date(2022, 11, 1), date(2023, 1, 1), date(2024, 1, 1))
    assert [allowance.monthly.value_at(d) for d in days] == [
        Decimal(a) for a in amounts
    ]


@pytest.mark.parametrize(
    ("role", "amounts"),
    [
        pytest.param("administration_revenue_agency", [], id="twelve-payments"),
        pytest.param(
            "administration_justice_penitentiary_juvenile",
            [Decimal("381.53")],
            id="thirteen-payments",
        ),
    ],
)
def test_only_two_departments_pay_it_with_the_thirteenth(
    role: str, amounts: list[Decimal]
) -> None:
    """D.P.C.M. Table 2 note 2, p. 29: "corrisposti per tredici mensilità"."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=_CCNL,
        level_code="FUNZIONARI",
        roles=frozenset({role}),
    )
    assert _allowances(result) == amounts


def test_unstated_body_is_named_with_its_amount() -> None:
    """Without the roles the payslip says which allowance it leaves out."""
    result = commercio_run(ccnl_id=_CCNL, level_code="FUNZIONARI", roles=None)
    assert _allowances(result) == []
    (issue,) = [i for i in result.issues if i.code == "uncommon_role_unstated"]
    assert "administration_customs_agency" in issue.message
    assert "677.38 a month" in issue.message


def _notices(level_code: str, *roles: str) -> list[str]:
    """Run a month with these roles stated.

    Returns:
        The notices of an allowance whose role is not stated.
    """
    enac = EmployerProfile(headcount=Headcount(20), subsector="enac_ansfisa_ansv")
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code=level_code,
        roles=frozenset(roles),
        employer=None if level_code == "FUNZIONARI" else enac,
    )
    return [i.message for i in result.issues if i.code == "uncommon_role_unstated"]


@pytest.mark.parametrize("roles", [(), ("bilingual_ministry_c1",)])
def test_a_role_of_something_else_does_not_hide_the_body(
    roles: tuple[str, ...],
) -> None:
    """The bilingual allowance says nothing of the body: 677.38 stays named."""
    (message,) = _notices("FUNZIONARI", *roles)
    assert "administration_customs_agency (IND_AMMINISTRAZIONE, 677.38" in message
    assert "entity_non_economic_public_body (IND_ENTE, 146.06" in message
    assert "bilingual" not in message
    assert message.endswith("state one of them in Employment.roles")


@pytest.mark.parametrize(
    ("level_code", "role"),
    [
        pytest.param("FUNZIONARI", "administration_revenue_agency", id="ministry"),
        pytest.param("FUNZIONARI", "qualification_agid", id="agid"),
        pytest.param("PII4", "bilingual_ministry_c1", id="professional"),
        pytest.param("ISPETTORE_SPECIALISTA", "bilingual_ministry_c1", id="inspector"),
    ],
)
def test_no_notice_when_the_body_is_known(level_code: str, role: str) -> None:
    """Professionals have no such allowance, inspectors 204.96 without a role."""
    assert _notices(level_code, role) == []


def test_specialist_inspectors_take_the_amount_of_the_funzionari() -> None:
    """Sequence of 16 June 2025 art. 5(5), PDF p. 96: 204.96, no role needed."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="ISPETTORE_SPECIALISTA",
        employer=EmployerProfile(
            headcount=Headcount(20), subsector="enac_ansfisa_ansv"
        ),
    )
    assert _allowances(result) == [Decimal("204.96")]


@pytest.mark.parametrize(
    ("last", "stays", "cut"),
    [
        pytest.param(date(2026, 3, 6), (), "78.10", id="five-days"),
        pytest.param(
            date(2026, 3, 6),
            ((date(2026, 3, 2), date(2026, 3, 6)),),
            "0.00",
            id="hospital",
        ),
    ],
)
def test_first_ten_sickness_days_lose_the_allowance(
    last: date, stays: tuple[tuple[date, date], ...], cut: str
) -> None:
    """c209278 art. 24(10)(a) p. 39: 468.61 / 30 x 5 = 78.10, kept in hospital."""
    result = commercio_run(
        SicknessEpisode("illness", date(2026, 3, 2), last, hospital_stays=stays),
        ccnl_id=_CCNL,
        level_code="FUNZIONARI",
        roles=_REVENUE,
    )
    lost = sum(i.amount for i in result.pay_items if i.kind == "absence_deduction")
    paid = sum(i.amount for i in result.pay_items if i.kind == "sickness_item")
    assert lost - paid == Decimal(cut)


def test_injury_keeps_the_allowance() -> None:
    """c84769 art. 39(2) p. 45: "intera retribuzione", the accessory pay included.

    Eleven thirtieths of 2227.99 + 468.61 = 988.75 are withheld for 2-12 March;
    the three waiting days come back whole: 2696.60 x 3 / 30 = 269.66.
    """
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 13)),
        ccnl_id=_CCNL,
        level_code="FUNZIONARI",
        roles=_REVENUE,
    )
    paid = {i.item_id[-4:]: i.amount for i in result.pay_items if "_evt0_" in i.item_id}
    assert paid["_abs"] == Decimal("988.75")
    assert paid["crnz"] == Decimal("269.66")


def test_notice_indemnity_counts_the_allowance() -> None:
    """c209278 art. 28(9) p. 45: (2227.99 x 13/12 + 468.61) x 4 = 11529.06."""
    end = date(2026, 9, 30)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        month=9,
        ccnl_id=_CCNL,
        level_code="FUNZIONARI",
        roles=_REVENUE,
        employment_period=EmploymentPeriod(
            date(2010, 1, 1), end, TerminationCause.DISMISSAL, False
        ),
    )
    due = next(d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.amount == Decimal("11529.06")
