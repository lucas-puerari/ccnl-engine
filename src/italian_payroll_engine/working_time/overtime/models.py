"""CCNL overtime bands and the rule identity by which they are cited."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.seasonal.rules import seasonal_worker
from italian_payroll_engine.employment.full_time.rules import (
    is_vertical,
    part_time_ratio,
)
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.working_time.overtime.day.rules import DayEvents
from italian_payroll_engine.working_time.overtime.exclusion.rules import role_exclusions

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.rest_day.inputs import Weekday
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.overtime.limit.models import AnnualLimits
    from italian_payroll_engine.working_time.overtime.multiweek.rules import (
        MultiweekExcess,
    )
    from italian_payroll_engine.working_time.overtime.quota.rules import (
        OvertimeExemptQuota,
    )
    from italian_payroll_engine.working_time.overtime.supplementary.rules import (
        SupplementaryExcess,
    )


def _vertical_workdays(request: PeriodCalculationRequest) -> frozenset[int] | None:
    """Select the stated working days of a vertical part-time pattern.

    Returns:
        The weekday indices, or none for full-time or unstated assignments.
    """
    pattern = request.work_pattern
    if pattern is None or pattern.weekday_hours is None:
        return None
    if not is_vertical(pattern, request.full_time_week_days):
        return None
    if pattern.months is None and part_time_ratio(request) is None:
        return None
    return frozenset(i for i, hours in enumerate(pattern.weekday_hours) if hours)


@dataclass(frozen=True)
class CCNLOvertimeBands:
    """The overtime bands of a CCNL and the rule identity they are cited by.

    Attributes:
        bands: Time-supplement bands of the CCNL that apply to the worker's
            level, empty when it has none. They identify the full premium
            before a worker's rest election changes its immediate cash value.
        bank_share: Fraction of the applicable overtime premium paid now
            when the worker banks the base hour for later rest. Absent when
            the CCNL does not define such a rule. This is not a bank balance
            and carries neither a rest date nor a payout date.
        bank_source: Provenance of that fraction, separate from the source
            of each ordinary overtime band. It is cited in the decision
            for the cash premium on banked hours.
        ruleset: Ruleset identifier of the CCNL.
        version: Ruleset version.
        exempt_quota: Extra premium past the yearly exempt quota, if any.
        headcount: Employer headcount, which chooses that quota.
        ccnl_id: Identifier of the CCNL, which scopes its limitations.
        supplementary_excess: Rate of the supplementary hours past a yearly
            share of the agreed hours, if any.
        multiweek_excess: Points added to the multi-week premiums past a
            threshold of hours, if any.
        unstated_role_kinds: Work kinds a band of a role pays apart, when the
            worker's roles are not stated: an event of them is blocked.
        unstated_exclusions: Bands that do not pay the hour to a role, when the
            worker's roles are not stated: an event of their kinds is paid
            as that of a worker without the role, with a notice.
        annual_limits: Yearly limits of the overtime and elastic hours.
        patterned: Whether the worker has a vertical or mixed part time.
        day: The work of the run, which places each overtime event among
            the hours of its day; empty for an event taken alone.
        role_bands: The bands of a role at the level of the run, which name
            the role to state when the roles are not.
    """

    bands: tuple[OvertimeBand, ...] = ()
    bank_share: Decimal | None = None
    bank_source: RuleProvenance | None = None
    ruleset: str = "ccnl"
    version: str = "none"
    exempt_quota: OvertimeExemptQuota | None = None
    headcount: int | None = None
    ccnl_id: str = "ccnl"
    supplementary_excess: SupplementaryExcess | None = None
    multiweek_excess: MultiweekExcess | None = None
    unstated_role_kinds: frozenset[str] = frozenset()
    annual_limits: AnnualLimits | None = None
    patterned: bool = False
    day: DayEvents = field(default_factory=DayEvents)
    role_bands: tuple[OvertimeBand, ...] = ()
    unstated_exclusions: tuple[OvertimeBand, ...] = ()
    bank_fixed_premium: Decimal | None = None
    flex_hours: Decimal | None = None
    cash_after_hours: Decimal | None = None
    vertical_workdays: frozenset[int] | None = None
    agreed_weekly: Decimal | None = None

    @classmethod
    def of(
        cls,
        ccnl: CCNL,
        year: int,
        level_code: str | None = None,
        headcount: int | None = None,
        roles: frozenset[str] | None = frozenset(),
    ) -> CCNLOvertimeBands:
        """Return the bands of ``ccnl`` that apply to ``level_code``.

        A band naming no level applies to every level; without a level only
        those bands are kept.  A band of a role replaces, for a worker of
        that role, the band of the same kinds and thresholds
        (:func:`for_roles`).

        Returns:
            The bands with the CCNL ruleset, or its slug and ``year``.
        """
        rules = ccnl.work_rules
        supplements = None if rules is None else rules.time_supplements
        every = () if supplements is None else supplements.overtime_bands
        own = _within_subsector(
            tuple(b for b in every if not b.levels or level_code in b.levels)
        )
        bands, unstated = for_roles(own, roles)
        share = None if supplements is None else supplements.overtime_bank_share
        source = None if supplements is None else supplements.overtime_bank_provenance
        quota = None if supplements is None else supplements.overtime_exempt_quota
        excess = None if supplements is None else supplements.supplementary_excess
        multiweek = None if supplements is None else supplements.multiweek_excess
        limits = None if supplements is None else supplements.annual_limits
        if ccnl.ruleset is not None:
            ruleset, version = ccnl.ruleset.id, ccnl.ruleset.version
        else:
            ruleset, version = f"ccnl/{ccnl.meta.ccnl_id}", str(year)
        return cls(
            bands,
            share,
            source,
            ruleset,
            version,
            quota,
            headcount,
            ccnl.meta.ccnl_id,
            excess,
            multiweek,
            unstated,
            limits,
            unstated_exclusions=role_exclusions(own) if roles is None else (),
            bank_fixed_premium=(
                None if supplements is None else supplements.overtime_bank_fixed_premium
            ),
            flex_hours=None if supplements is None else supplements.overtime_flex_hours,
            cash_after_hours=(
                None if supplements is None else supplements.overtime_cash_after_hours
            ),
        )

    @classmethod
    def of_run(cls, ctx: RunContext) -> CCNLOvertimeBands:
        """Return the bands of the run's CCNL, level and employer.

        Returns:
            :meth:`of` with the competence year, the level and the headcount,
            :meth:`placing` the events of the run in their day;
            without the bank rule for a worker outside the seasonal workers
            the CCNL keeps the bank to.
        """
        bands = cls.of(
            ctx.contract.ccnl,
            ctx.contract.tctx.competence.year,
            ctx.request.level_code,
            ctx.request.employer.headcount.value,
            ctx.request.roles,
        ).placing(
            ctx.request.events, ctx.request.weekly_rest_day, _week_left(ctx.request)
        )
        request = ctx.request
        vertical = is_vertical(request.work_pattern, request.full_time_week_days)
        bands = replace(
            bands,
            patterned=vertical,
            vertical_workdays=_vertical_workdays(request),
            agreed_weekly=None
            if request.weekly_hours is None
            else request.weekly_hours.value,
        )
        rules = ctx.contract.ccnl.work_rules
        supplements = None if rules is None else rules.time_supplements
        if supplements is None:
            return bands
        level = ctx.request.level_code
        named = tuple(
            b
            for b in supplements.overtime_bands
            if b.role is not None and (not b.levels or level in b.levels)
        )
        bands = replace(bands, role_bands=named)
        if supplements.overtime_bank_seasonal_only and not seasonal_worker(
            ctx.contract.ccnl,
            ctx.request.contract_type,
            ctx.request.employer.options,
        ):
            return replace(bands, bank_share=None, bank_source=None)
        return bands

    def placing(
        self,
        events: tuple[WorkEvent, ...],
        rest_day: Weekday,
        supplementary_week: Decimal | None = None,
    ) -> CCNLOvertimeBands:
        """Return the bands with the work of a run and its weekly rest day.

        Returns:
            A copy that places each overtime event of ``events`` in its day.
        """
        day = DayEvents(
            tuple(e for e in events if isinstance(e, OvertimeEvent)),
            tuple(e for e in events if isinstance(e, HolidayWorkEvent)),
            rest_day,
            tuple(e for e in events if isinstance(e, ShiftWorkEvent)),
            supplementary_week,
        )
        return replace(self, day=day)

    def require_roles(self, event: OvertimeEvent) -> None:
        """Block an event without a multiplier a band of a role pays apart.

        Raises:
            MissingRequiredFactError: When the worker's roles are not stated.
        """
        kind = event.kind.value
        if event.multiplier is None and kind in self.unstated_role_kinds:
            found = {str(b.role) for b in self.role_bands if kind in b.applies_to_kinds}
            names = ", ".join(sorted(found)) or "a role"
            msg = (
                f"the CCNL ({self.ccnl_id}) pays {kind} overtime apart for "
                f"{names} and Employment.roles is not stated"
            )
            raise MissingRequiredFactError(
                msg,
                feature="overtime",
                ruleset=self.ccnl_id,
                remediation=f"State Employment.roles: {names}, or an empty set.",
            )

    def rule_of(self, band: OvertimeBand) -> str:
        """Return the rule identifier of ``band``.

        Returns:
            ``<ruleset>:work_rules.time_supplements.overtime_bands[<code>]``.
        """
        return f"{self.ruleset}:work_rules.time_supplements.overtime_bands[{band.code}]"


def _week_left(request: PeriodCalculationRequest) -> Decimal | None:
    """Return the weekly hours a part time leaves up to the full time.

    Returns:
        ``None`` when either is not known or the worker is not part time.
    """
    weekly, full = request.weekly_hours, request.full_time_weekly_hours
    if weekly is None or full is None or weekly.value >= full.value:
        return None
    return full.value - weekly.value


def _key(band: OvertimeBand) -> tuple[object, ...]:
    return (
        frozenset(band.applies_to_kinds),
        band.hour_threshold_per_day,
        band.daily_count,
        band.hour_threshold_per_week,
        band.hour_threshold_per_year,
        band.after_night_shift,
    )


def _within_subsector(bands: tuple[OvertimeBand, ...]) -> tuple[OvertimeBand, ...]:
    """Return ``bands`` less those of a role a band of the sub-sector replaces.

    Commercio, FIMAA agreement art. 8: the estate agents have overtime rates of
    their own, with no exception for the managers art. 149 leaves out.

    Returns:
        The bands without each one of a role that names no sub-sector, when a
        band of the run's sub-sector has its kinds and thresholds.
    """
    apart = {_key(b) for b in bands if b.subsectors}
    return tuple(
        b for b in bands if b.role is None or b.subsectors or _key(b) not in apart
    )


def for_roles(
    bands: tuple[OvertimeBand, ...], roles: frozenset[str] | None
) -> tuple[tuple[OvertimeBand, ...], frozenset[str]]:
    """Return the bands of a worker holding ``roles``.

    Returns:
        The bands of no role, less those a band of a held role replaces (the
        same kinds and thresholds), with the bands of the held roles; and,
        when ``roles`` is not stated, the work kinds the bands of a role pay,
        whose events are then blocked.  A band that does not pay the role
        the hour blocks none (:func:`role_exclusions`), nor does a band only
        used for a certified special assignment alongside ordinary work.
    """
    named = [b for b in bands if b.role is not None]
    general = tuple(b for b in bands if b.role is None)
    if not named:
        return bands, frozenset()
    if roles is None:
        excluded = role_exclusions(bands)
        paid = [b for b in named if not b.certified_role_only and b not in excluded]
        return general, frozenset(k.value for b in paid for k in b.applies_to_kinds)
    held = tuple(b for b in named if b.role in roles)
    replaced = {_key(b) for b in held}
    return tuple(b for b in general if _key(b) not in replaced) + held, frozenset()
