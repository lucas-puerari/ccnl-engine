"""Unknown roles block a run only when a role-gated allowance can be paid.

FISM art. 46 (PDF pp. 35-36): from 1 September 2025, 15 EUR a month for the
levels I-IV and 20 EUR for the levels V-VIII held on that day, to the staff
hired by 1 September 2023 (``in_service_on``).  The level of the run decides,
but for the worker of an uncommon role, who held the other group on that day.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _resolve_chain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.roles.validators import (
    fixed_term_appointment_issue,
    roles_issue,
    uncommon_role_issue,
)
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.pay_item.rounding.policies import money
from tests.unit.italian_payroll_engine.compensation.element.builders import (
    CHAIN_SENIORITY,
    CHAIN_WORKER,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.models import CCNL
    from italian_payroll_engine.period.context.services import RunContext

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


def _of_a_role(hired: date | None) -> RunContext:
    """Return level VI with its uncommon allowances asked as common ones.

    Returns:
        The context of a run whose worker states no roles.
    """
    level = _FISM.level_by_code("VI")
    asked = tuple(
        a.model_copy(update={"uncommon_role": False})
        for a in level.fixed_allowances
        if a.in_service_on is not None
    )
    ctx = _context(_FISM, "VI", hired)
    ctx.contract.level = level.model_copy(  # type: ignore[misc]
        update={"fixed_allowances": asked}
    )
    return ctx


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
    """Hired by 1 September 2023 the role may count; after it, it cannot.

    As the file has it, uncommon, the role gives a notice and no block.
    """
    issue = roles_issue(_of_a_role(hired))
    notice = uncommon_role_issue(_context(_FISM, "VI", hired))

    assert (issue is not None) is blocked
    assert roles_issue(_context(_FISM, "VI", hired)) is None
    assert notice is not None
    assert "coordinatore_1_sezioni" in notice.message
    assert ("SALARIO_ANZIANITA_2025_LIVELLI_I_IV" in notice.message) is blocked
    if issue is not None:
        assert (issue.code, issue.fact) == ("roles_unknown", "roles")
        assert "SALARIO_ANZIANITA_2025_LIVELLI_I_IV" in issue.message


def test_an_allowance_of_no_in_service_day_needs_the_roles_of_any_hire() -> None:
    """Confesercenti IND_CASSA has no in_service_on: a 2026 hire is still gated."""
    ccnl = load_ccnl("terziario-confesercenti")

    issue = roles_issue(_context(ccnl, "IV", date(2026, 1, 1)))

    assert issue is not None
    assert issue.code == "roles_unknown"


@pytest.mark.parametrize(
    ("level", "role", "expected"),
    [
        ("VI", "salario_anzianita_2025_i_iv", "15.00"),
        ("VI", None, "20.00"),
        ("IV", "salario_anzianita_2025_v_viii", "20.00"),
        ("IV", None, "15.00"),
    ],
)
def test_the_amount_follows_the_group_held_not_the_level_of_the_run(
    level: str, role: str | None, expected: str
) -> None:
    """The level of the run in 2026, unless the other group was held on the day."""
    chain, _ = _resolve_chain(
        _FISM,
        _FISM.level_by_code(level),
        Permanent(),
        _AS_OF,
        worker=replace(
            CHAIN_WORKER,
            roles=frozenset() if role is None else frozenset({role}),
            hired_on=date(2020, 1, 1),
        ),
        service=CHAIN_SENIORITY,
    )
    sums = [v for a, v in chain.allowances if "_2025" in a.code]

    assert sum(sums, Decimal(0)) == Decimal(expected)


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


def test_fixed_term_appointment_missing_start_and_known_start() -> None:
    """AFAM 2005 art. 69, pp. 54-55: no date withholds the appointment allowance."""
    ccnl = load_ccnl("afam-aran")
    ctx = _context(ccnl, "ASSISTENTE", None)
    ctx.request.contract_type = FixedTerm()  # type: ignore[misc]
    ctx.request.roles = frozenset({"didactic_term_appointment"})  # type: ignore[misc]
    issue = fixed_term_appointment_issue(ctx)
    assert issue is not None
    assert (issue.code, issue.fact, issue.status.value) == (
        "fixed_term_allowance_start_unknown",
        None,
        "provisional",
    )
    assert "EmploymentPeriod.started_on" in issue.message
    ctx.request.employment_period = EmploymentPeriod(date(2026, 1, 1))  # type: ignore[misc]
    assert fixed_term_appointment_issue(ctx) is None


def test_an_allowance_of_the_quadri_alone_is_not_among_those_asked() -> None:
    """ANCE 7: the function allowance is settled, that of the direttivi is not."""
    ccnl = load_ccnl("edilizia-ance-impiegati")
    issue = roles_issue(_context(ccnl, "7", None, WorkerCategory.QUADRO))

    assert issue is not None
    assert "DIRETTIVO" in issue.message
    assert "QUADRI_FUNZIONE" not in issue.message
