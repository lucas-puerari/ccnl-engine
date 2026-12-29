"""Worker category resolution for one employment on one CCNL level."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.category.models import parse_worker_category
from italian_payroll_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory

_FEATURE = "worker_category"


def resolve_worker_category(
    ccnl: CCNL,
    level: Level,
    declared: WorkerCategory | str | None,
) -> WorkerCategory | None:
    """Return the worker category used for pay and contributions.

    Args:
        ccnl: The applicable CCNL.
        level: The worker's level within ``ccnl``.
        declared: Category declared on the employment, or ``None``.

    Returns:
        The declared category, or the level's category when the level fixes
        it; ``None`` when neither gives one: what goes by the category is
        then left out of the run, with an issue that names it.

    Raises:
        InvalidInputError: When the declared category is unknown or differs
            from the one the level fixes.
    """
    category = parse_worker_category(declared)
    if level.category is not None:
        if category is not None and category != level.category:
            fixed = level.category.value
            others = ", ".join(
                lv.code for lv in ccnl.levels if lv.category in {None, category}
            )
            other = f", or a level of {category.value!r} ({others})" if others else ""
            msg = (
                f"category {category.value!r} is not admitted by level "
                f"{level.code!r} of {ccnl.meta.ccnl_id}, which is reserved to "
                f"category {fixed!r}: state {fixed!r}{other}"
            )
            raise InvalidInputError(msg, feature=_FEATURE)
        # The level admits a single category, so it fixes the category
        # unambiguously even when the employment does not declare it.
        return level.category
    return category
