"""The notice of a dismissal by its ground: ABI allegato 6, Federcasse art. 84.

ABI signed coordinated text, PDF p. 302-304, annex 6: art. 86(a) with
maximum improved pension pays third-area workers "2 mesi"; art. 86(b)
without improved pension pays third-area workers "3 mensilità" from five
to ten years. Art. 86(c) pays 3 monthly pays up to five years, 4 up to ten.

Federcasse 3AP2 after 17 years: 7 months for justified reason, 8 for lasting
invalidity.  Quadri: 5 months up to six years, half a month more for each
further completed year, 10 at most.  1a area invalidity: a quarter month per
completed year, at least 1 and at most 4: six years pay 1.5 months.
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
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_D = TerminationCause.DISMISSAL
_JUSTIFIED = DismissalGround.JUSTIFIED_REASON
_INCAPACITY = DismissalGround.INCAPACITY


def _notice(slug: str) -> NoticeRules:
    rules = load_ccnl(slug).work_rules
    assert rules is not None
    assert rules.notice is not None
    return rules.notice


@pytest.mark.parametrize(
    ("slug", "level", "months", "ground", "length", "pays"),
    [
        ("bancari-abi", "3A1", 60, _JUSTIFIED, (3, 0), None),
        ("bancari-abi", "3A1", 61, _JUSTIFIED, (4, 0), None),
        ("bancari-abi", "1e2A", 61, _JUSTIFIED, (2, 8), Decimal("2.25")),
        ("bcc-credito-cooperativo", "3AP2", 204, _JUSTIFIED, (7, 0), None),
        ("bcc-credito-cooperativo", "3AP2", 204, _INCAPACITY, (8, 0), None),
        ("bcc-credito-cooperativo", "3AP2", 192, _INCAPACITY, (7, 0), None),
        ("bcc-credito-cooperativo", "QD2", 83, _JUSTIFIED, (5, 0), None),
        ("bcc-credito-cooperativo", "QD2", 84, _JUSTIFIED, (5, 15), None),
        ("bcc-credito-cooperativo", "QD2", 192, _INCAPACITY, (10, 0), None),
        ("bcc-credito-cooperativo", "1AP", 66, _INCAPACITY, (1, 8), Decimal("1.25")),
        ("bcc-credito-cooperativo", "1AP", 90, _INCAPACITY, (1, 23), Decimal("1.75")),
    ],
)
def test_the_ground_selects_the_ladder(
    slug: str,
    level: str,
    months: int,
    ground: DismissalGround,
    length: tuple[int, int],
    pays: Decimal | None,
) -> None:
    """The band of the level, the service and the ground of the dismissal."""
    band = _notice(slug).band(level, _D, months, ground=ground)

    assert band is not None
    assert ((band.months, band.days), band.indemnity_months) == (length, pays)


@pytest.mark.parametrize(
    ("ground", "roles", "months", "pays"),
    [
        (_INCAPACITY, frozenset({"maximum_improved_company_pension"}), 2, Decimal(2)),
        (DismissalGround.RETIREMENT, frozenset(), 3, Decimal(3)),
    ],
)
def test_abi_annex_six_pension_conditions(
    ground: DismissalGround, roles: frozenset[str], months: int, pays: Decimal
) -> None:
    """Annex 6 pp. 302-303: 3a area, six years, 2 months for a), 3 for b)."""
    band = _notice("bancari-abi").band("3A1", _D, 61, ground=ground, roles=roles)
    assert band is not None
    assert (band.months, band.indemnity_months) == (months, pays)


def test_abi_missing_ground_has_no_band() -> None:
    """Without a stated ground annex 6 does not select a ladder."""
    assert _notice("bancari-abi").band("3A1", _D, 61) is None


def _run(ground: DismissalGround | None) -> tuple[set[str], list[Decimal | str | None]]:
    hired, ended = date(2020, 1, 1), date(2026, 1, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=ended,
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    ended,
                    ended_by=_D,
                    just_cause=False,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )
    months = [
        d.inputs.get("indemnity_months")
        for d in result.decisions
        if d.reason_code == "notice_indemnity_due"
    ]
    return {i.code for i in result.issues}, months


def test_without_the_ground_the_fact_is_missing() -> None:
    """ABI sets the notice by the ground: unstated, it is a missing fact."""
    codes, months = _run(None)

    assert "notice_dismissal_ground_unknown" in codes
    assert months == []


def test_a_justified_reason_after_six_years_pays_four_months() -> None:
    """Six years of service: the 5-10 band, 4 monthly pays."""
    codes, months = _run(_JUSTIFIED)

    assert "notice_dismissal_ground_unknown" not in codes
    assert months == [Decimal(4)]


def test_the_ground_is_read_from_its_value_and_only_on_a_dismissal() -> None:
    """A string names the member; a resignation has no dismissal ground."""
    period = EmploymentPeriod(
        date(2020, 1, 1),
        date(2026, 1, 31),
        ended_by=_D,
        just_cause=False,
        dismissal_ground="incapacity",  # type: ignore[arg-type]
    )
    assert period.dismissal_ground is _INCAPACITY
    with pytest.raises(InvalidInputError, match="applies only to a dismissal"):
        EmploymentPeriod(
            date(2020, 1, 1),
            date(2026, 1, 31),
            ended_by=TerminationCause.RESIGNATION,
            just_cause=False,
            dismissal_ground=_JUSTIFIED,
        )
