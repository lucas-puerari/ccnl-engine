"""Rule provenance for working-time events."""

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import AbsenceRules
from italian_payroll_engine.capability.rule.time.services import (
    _absence_rules,
    _hourly_base_rule,
    _overtime_rules,
    _supplement_rules,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.inputs import HolidayWorkKind, OvertimeKind
from tests.unit.italian_payroll_engine.working_time.category.builders import (
    SUNDAY,
    TERME,
    WEEKDAY,
    context,
)

_RECORD = RuleProvenance(status=ProvenanceStatus.MISSING, note="source pending")
_CCNL = "commercio-confcommercio"
_ABSENCE = AbsenceEvent(WEEKDAY, Decimal(4))


def test_holiday_rest_reports_the_settlement_and_the_hourly_base_not_a_band() -> None:
    """The delayed cash payment does not use a holiday work supplement band."""
    event = HolidayWorkEvent(WEEKDAY, unrested_hours=Decimal(2))
    ctx = context("sanita-privata-aiop-aris", "A1", event)
    rules = _supplement_rules(ctx, HolidayWorkEvent)
    assert [name.split(":")[-1] for name, _ in rules] == [
        "work_rules.time_supplements.holiday_rest_settlement",
        "work_rules.time_supplements.hourly_base_method",
    ]
    assert all(record is not None for _, record in rules)


def test_absence_reports_the_rule_and_record() -> None:
    """An absence with a derived rate reports its CCNL clause and source."""
    ctx = context(_CCNL, "4", _ABSENCE)
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    assert ccnl.work_rules is not None
    work = ccnl.work_rules.model_copy(
        update={"absence_rules": AbsenceRules(provenance=_RECORD)}
    )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
    )
    assert _absence_rules(ctx)[0] == (
        f"{ccnl.ruleset.id}:work_rules.absence_rules",
        _RECORD,
    )


@pytest.mark.parametrize("missing_work", [True, False])
def test_absence_without_clause_has_no_record(missing_work: bool) -> None:
    """An omitted work block or absence clause still has an unrecorded path."""
    ctx = context(_CCNL, "4", _ABSENCE)
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    assert ccnl.work_rules is not None
    work = (
        None
        if missing_work
        else ccnl.work_rules.model_copy(update={"absence_rules": None})
    )
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
    )
    assert _absence_rules(ctx)[0] == (
        f"{ccnl.ruleset.id}:work_rules.absence_rules",
        None,
    )


def test_absence_with_explicit_rate_has_no_rules() -> None:
    """A caller's rate does not use either CCNL rule."""
    event = AbsenceEvent(WEEKDAY, Decimal(4), hourly_rate=Decimal(10))
    assert _absence_rules(context(_CCNL, "4", event)) == ()


def test_hourly_base_reports_its_provenance() -> None:
    """The base method's own provenance accompanies its path."""
    ctx = context(_CCNL, "4")
    ccnl = ctx.contract.ccnl
    assert ccnl.ruleset is not None
    assert ccnl.work_rules is not None
    table = ccnl.work_rules.time_supplements
    assert table is not None
    table = table.model_copy(update={"hourly_base_provenance": _RECORD})
    work = ccnl.work_rules.model_copy(update={"time_supplements": table})
    ctx = replace(
        ctx,
        contract=replace(
            ctx.contract, ccnl=ccnl.model_copy(update={"work_rules": work})
        ),
    )
    name = f"{ccnl.ruleset.id}:work_rules.time_supplements.hourly_base_method"
    assert _hourly_base_rule(ctx) == (name, (name, _RECORD))


def test_overtime_distinct_bands_are_reported() -> None:
    """Different weekday and night bands are both reported."""
    ctx = context(
        _CCNL,
        "4",
        OvertimeEvent(WEEKDAY, Decimal(1)),
        OvertimeEvent(WEEKDAY, Decimal(1), kind=OvertimeKind.NIGHT),
    )
    bands = [name for name, _ in _overtime_rules(ctx) if "overtime_bands[" in name]
    assert len(bands) == 2
    assert bands[0] != bands[1]


def test_night_overtime_on_rest_day_counts_ordinary_hours() -> None:
    """Cinema's night holiday tier starts after eight worked hours."""
    ctx = context(
        "esercizi-cinematografici-anec",
        "4",
        HolidayWorkEvent(SUNDAY, supplement_amount=Decimal(1), hours=Decimal(8)),
        OvertimeEvent(SUNDAY, Decimal(1), kind=OvertimeKind.NIGHT_HOLIDAY),
    )
    assert any(
        name.endswith("[OT_NOTTURNO_FESTIVO_OLTRE_8]")
        for name, _ in _overtime_rules(ctx)
    )


def test_overtime_explicit_rate_omits_hourly_base() -> None:
    """An explicit hourly rate does not use the base method."""
    ctx = context(
        _CCNL, "4", OvertimeEvent(WEEKDAY, Decimal(1), hourly_rate=Decimal(10))
    )
    assert not any(
        name.endswith("hourly_base_method") for name, _ in _overtime_rules(ctx)
    )


def test_overtime_derived_rate_includes_hourly_base() -> None:
    """A derived hourly rate uses the base method."""
    ctx = context(_CCNL, "4", OvertimeEvent(WEEKDAY, Decimal(1)))
    assert any(name.endswith("hourly_base_method") for name, _ in _overtime_rules(ctx))


def test_distinct_night_bands_are_both_reported() -> None:
    """Confapi names separate night bands before and after 22:00."""
    ctx = context(
        "metalmeccanico-confapi",
        "4",
        NightShiftEvent(WEEKDAY, hours=Decimal(1), before_22=True),
        NightShiftEvent(WEEKDAY, hours=Decimal(1)),
    )
    names = [name for name, _ in _supplement_rules(ctx, NightShiftEvent)]
    assert any(name.endswith("[CONFAPI_NOTTURNO_FINO_22]") for name in names)
    assert any(name.endswith("[CONFAPI_NOTTURNO]") for name in names)


def test_ambiguous_supplement_does_not_hide_later_event() -> None:
    """An unknown category for one event does not stop processing the next."""
    ctx = context(
        TERME,
        "4",
        NightShiftEvent(WEEKDAY, hours=Decimal(1)),
        HolidayWorkEvent(SUNDAY, hours=Decimal(1), kind=HolidayWorkKind.SUNDAY),
    )
    assert any(
        name.endswith("[U_SUNDAY_4]") for name, _ in _supplement_rules(ctx, object)
    )


def test_night_supplement_reports_base_and_band() -> None:
    """A derived night supplement reports both its band and hourly base."""
    ctx = context(_CCNL, "4", NightShiftEvent(WEEKDAY, hours=Decimal(1)))
    rules = _supplement_rules(ctx, NightShiftEvent)
    assert len(rules) == 2
    assert "supplement_bands[" in rules[0][0]
    assert rules[1][0].endswith("hourly_base_method")


def test_stated_supplement_amount_reads_no_band_nor_hourly_base() -> None:
    """A night shift paid at the caller's 5 euro used no CCNL rule."""
    event = NightShiftEvent(WEEKDAY, hours=Decimal(1), supplement_amount=Decimal(5))
    assert _supplement_rules(context(_CCNL, "4", event), NightShiftEvent) == ()
