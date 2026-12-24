"""Unknown roles block a run only when a role-gated allowance can be paid.

FISM art. 46 (PDF pp. 35-36): from 1 September 2025, 15 EUR a month for
the levels I-IV and 20 EUR for the levels V-VIII held on that day, to the
staff with two years of uninterrupted service with the same Ente.  Each
level carries both allowances, each restricted to the role that states the
group held on 1 September 2025, and to the workers hired by 1 September
2023 (``in_service_on``).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.services import _resolve_chain
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.fact.roles import roles_issue, uncommon_role_issue
from ccnl_engine.employment.inputs import Permanent
from ccnl_engine.employment.period.inputs import EmploymentPeriod
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.agreement.models import CCNL
    from ccnl_engine.period.context.services import RunContext

_FISM = load_ccnl("scuole-materne-fism")
_AS_OF = date(2026, 1, 1)


def _context(
    ccnl: CCNL,
    level: str,
    hired: date | None,
    category: WorkerCategory | None = None,
) -> RunContext:
    period = None if hired is None else EmploymentPeriod(hired)
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                roles=None, category=category, employment_period=period, seniority=None
            ),
            contract=SimpleNamespace(
                ccnl=ccnl,
                level=ccnl.level_by_code(level),
                tctx=SimpleNamespace(competence=_AS_OF),
            ),
            chain=SimpleNamespace(seniority=Decimal(0)),
        ),
    )


@pytest.mark.parametrize(
    ("hired", "blocked"),
    [
        (date(2023, 9, 1), True),
        (date(2023, 9, 2), False),
        (None, True),
    ],
    ids=["hired-on-the-day", "hired-the-day-after", "hire-unknown"],
)
def test_a_hire_after_the_in_service_day_needs_no_roles(
    hired: date | None, *, blocked: bool
) -> None:
    """Hired by 1 September 2023 the roles decide 15 or 20 EUR; after it, 0."""
    issue = roles_issue(_context(_FISM, "VI", hired))

    assert (issue is not None) is blocked
    if issue is not None:
        assert (issue.code, issue.fact) == ("roles_unknown", "roles")
        assert "SALARIO_ANZIANITA_2025_I_IV, SALARIO_ANZIANITA_2025_V_VIII" in (
            issue.message
        )


def test_an_allowance_of_no_in_service_day_needs_the_roles_of_any_hire() -> None:
    """Confesercenti IND_CASSA has no in_service_on: a 2026 hire is still gated."""
    ccnl = load_ccnl("terziario-confesercenti")
    level = next(
        lv.code
        for lv in ccnl.levels
        if any(a.role == "cassiere" for a in lv.fixed_allowances)
    )

    issue = roles_issue(_context(ccnl, level, date(2026, 1, 1)))

    assert issue is not None
    assert issue.code == "roles_unknown"


@pytest.mark.parametrize(
    ("roles", "expected"),
    [
        (frozenset({"salario_anzianita_2025_i_iv"}), Decimal("15.00")),
        (frozenset({"salario_anzianita_2025_v_viii"}), Decimal("20.00")),
        (frozenset(), Decimal("0.00")),
    ],
    ids=["held-i-iv", "held-v-viii", "not-qualified"],
)
def test_the_amount_follows_the_group_held_not_the_level_of_the_run(
    roles: frozenset[str], expected: Decimal
) -> None:
    """Level VI in 2026: 15 EUR if level I-IV was held on the day, else 20 or 0."""
    chain, _ = _resolve_chain(
        _FISM,
        _FISM.level_by_code("VI"),
        Permanent(),
        _AS_OF,
        roles=roles,
        hired_on=date(2020, 1, 1),
    )

    assert sum((v for _, v in chain.allowances), Decimal("0.00")) == expected


def _uncommon(roles: frozenset[str] | None, *, uncommon: bool = True) -> RunContext:
    """Return level 1 of FISM with 6% of the minimo for the role of a cashier.

    Returns:
        The context of a run whose worker states ``roles``.
    """
    cash = Allowance(
        code="CASH",
        description="6% of the minimo of who handles cash",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(0)
                ),
            )
        ),
        role="cashier",
        uncommon_role=uncommon,
        percentage_rate=Decimal("0.06"),
    )
    level = _FISM.level_by_code("VI").model_copy(update={"fixed_allowances": (cash,)})
    ctx = _context(_FISM, "VI", None)
    ctx.contract.level = level  # type: ignore[misc]
    ctx.request.roles = roles  # type: ignore[misc]
    return ctx


def test_an_uncommon_role_has_a_notice_and_no_block() -> None:
    """The notice names the role and 6% of the minimo; nothing is blocked."""
    ctx = _uncommon(None)
    minimo = _FISM.level_by_code("VI").base_salary.value_at(_AS_OF)
    issue = uncommon_role_issue(ctx)
    assert roles_issue(ctx) is None
    assert issue is not None
    assert (issue.code, issue.fact) == ("uncommon_role_unstated", "roles")
    assert not issue.blocks
    assert f"cashier (CASH, {money(minimo * Decimal('0.06'))} a month)" in issue.message


@pytest.mark.parametrize(
    ("roles", "uncommon"),
    [(frozenset(), True), (frozenset({"cashier"}), True), (None, False)],
    ids=["no-role", "the-role", "a-common-role"],
)
def test_no_notice(roles: frozenset[str] | None, *, uncommon: bool) -> None:
    """Stated roles answer the question; a common role blocks the run instead."""
    ctx = _uncommon(roles, uncommon=uncommon)
    assert uncommon_role_issue(ctx) is None
    assert (roles_issue(ctx) is not None) is (not uncommon)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "blocked"),
    [
        ("funivie-anef", "1S", None, True),
        ("funivie-anef", "1S", WorkerCategory.QUADRO, False),
        ("funivie-anef", "1S", WorkerCategory.IMPIEGATO, False),
        ("metalmeccanico-confapi", "8", WorkerCategory.QUADRO, True),
        ("edilizia-ance-impiegati", "7", WorkerCategory.QUADRO, True),
    ],
)
def test_a_stated_category_settles_the_role_of_the_quadri_alone(
    ccnl_id: str, level: str, category: WorkerCategory | None, *, blocked: bool
) -> None:
    """Confapi 8 also asks of the oreficeria, ANCE 7 of the cassiere."""
    issue = roles_issue(_context(load_ccnl(ccnl_id), level, None, category))

    assert (issue is not None) is blocked


def test_an_allowance_of_the_quadri_alone_is_not_among_those_asked() -> None:
    """ANCE 7: the function allowance is settled, the cash one is not."""
    ccnl = load_ccnl("edilizia-ance-impiegati")
    issue = roles_issue(_context(ccnl, "7", None, WorkerCategory.QUADRO))

    assert issue is not None
    assert "CASH_HANDLING" in issue.message
    assert "QUADRI_FUNZIONE" not in issue.message
