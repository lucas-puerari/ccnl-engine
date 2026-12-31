"""The comporto of a fixed term a CCNL places below its level."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.contract.types import Permanent
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["with_permanent_comporto", "with_term_comporto"]


def with_permanent_comporto(
    ccnl: CCNL,
    contract: object,
    hired_on: date | None,
    period: date,
    level_code: str | None = None,
) -> CCNL:
    """Keep the job for the sum of calendar sick days since this hire.

    The 2018 wood and stone reinsertion clause sets no lookback. The window
    spans the entire contract through this period, including earlier episodes.

    Returns:
        The agreement with the clause's limit, or the unchanged agreement
        when this permanent worker does not use that clause.

    Raises:
        MissingRequiredFactError: When the hire date needed to count all
            episodes of a selected reinsertion contract is missing.
    """
    rule, work = ccnl.entry_pay, ccnl.work_rules
    if not isinstance(contract, Permanent) or not contract.entry_pay or rule is None:
        return ccnl
    selected = rule.named(contract.entry_pay_clause)
    if (
        selected is None
        or selected.comporto is None
        or level_code in selected.excluded_levels
        or work is None
    ):
        return ccnl
    rules = work.sickness_rules
    if rules is None:
        return ccnl
    if hired_on is None:
        msg = "permanent reinsertion comporto needs EmploymentPeriod.started_on"
        raise MissingRequiredFactError(msg, feature="sickness")
    months = (period.year - hired_on.year) * 12 + period.month - hired_on.month + 2
    held = _by_window(rules, selected.comporto, months)
    held = held.model_copy(
        update={
            "comporto_windows": tuple(
                window.model_copy(update={"serious_window_months": months})
                if window.serious_window_months is not None
                else window
                for window in held.comporto_windows
            )
        }
    )
    return ccnl.model_copy(
        update={"work_rules": work.model_copy(update={"sickness_rules": held})}
    )


def _over_episodes(
    rules: SicknessRules, cumulation: SicknessCumulation, days: int
) -> SicknessRules:
    """Return the cumulated ``rules`` with a comporto of ``days``.

    Returns:
        A copy that adds to them the days the rules add for a disabled worker.
    """
    share = cumulation.disabled_comporto_increase
    if share is not None:
        share *= cumulation.bands[0].comporto_days
        share /= days
    held = cumulation.model_copy(
        update={"fixed_term_comporto_days": days, "disabled_comporto_increase": share}
    )
    return rules.model_copy(update={"cumulation": held})


def _by_window(rules: SicknessRules, days: int, months: int) -> SicknessRules:
    """Return the per-episode ``rules`` with a comporto of ``days`` in ``months``.

    Returns:
        A copy that adds to them the days the rules add for a disabled worker.
    """
    disabled = rules.disabled_comporto_days
    windows = tuple(
        window.model_copy(update={"comporto_days": days, "window_months": months})
        for window in rules.comporto_windows
    )
    if disabled is not None:
        disabled += days - rules.max_duration_days
    return rules.model_copy(
        update={
            "comporto_windows": windows,
            "max_duration_days": days,
            "disabled_comporto_days": disabled,
        }
    )


def with_term_comporto(ccnl: CCNL, contract: object) -> CCNL:
    """Return ``ccnl`` with the job kept for the sick days of the clause.

    The days hold for the sum of the episodes of the whole contract
    (Comunicazione artigianato art. 38 bis: "da computarsi per sommatoria nel
    caso di più periodi di malattia, fino a 120 giorni nel caso di rapporto di
    lavoro fino a 12 mesi e fino a 150 giorni nel caso di rapporto di lavoro di
    durata fino a 24 mesi").

    Returns:
        ``ccnl`` itself for any other contract, or when the clause or the
        CCNL sets no such days.
    """
    rule, work = ccnl.fixed_term_entry_pay, ccnl.work_rules
    rules = None if work is None else work.sickness_rules
    if (
        not isinstance(contract, FixedTerm)
        or not contract.entry_pay
        or rule is None
        or rules is None
        or work is None
    ):
        return ccnl
    months = contract.planned_months or rule.max_months
    days = next((b.days for b in rule.comporto if months <= b.months_until), None)
    if days is None:
        return ccnl
    held = (
        _by_window(rules, days, rule.max_months)
        if rules.cumulation is None
        else _over_episodes(rules, rules.cumulation, days)
    )
    work = work.model_copy(update={"sickness_rules": held})
    return ccnl.model_copy(update={"work_rules": work})
