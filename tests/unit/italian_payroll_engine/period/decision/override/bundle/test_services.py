"""Comparisons against the applicable bundle rules."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.period.decision.override.bundle.services import (
    _comparable,
    _supplement_inputs,
    bundle_value,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    TimeSupplements,
    WorkKind,
)
from italian_payroll_engine.working_time.supplement.models import (
    SupplementBand,
    SupplementWork,
)

_DAY = date(2026, 3, 10)
_CCNL = load_ccnl("metalmeccanico-federmeccanica")


def _shift_bundle(*, shift_premiums: bool = False) -> CCNL:
    """Build a bundle with a shift allowance and a percentage overtime band.

    Returns:
        The CCNL with those bands and, if requested, both shift premiums.
    """
    rate = TimeSeries.model_validate({
        "periods": [
            {"valid_from": "2020-01-01", "valid_until": "2026-01-01", "value": "4"},
            {"valid_from": "2026-01-01", "valid_until": None, "value": "7"},
        ]
    })
    allowance = OvertimeBand(
        code="SHIFT",
        description="shift allowance",
        kind=TimeSupplementKind.INDENNITA_PER_SHIFT,
        rate=rate,
        applies_to_kinds=(WorkKind.WEEKDAY,),
    )
    percentage = OvertimeBand(
        code="PERCENT",
        description="overtime premium",
        kind=TimeSupplementKind.PERCENTAGE,
        rate=rate,
        applies_to_kinds=(WorkKind.NIGHT,),
    )
    rules = _CCNL.work_rules
    assert rules is not None
    shift_bands = tuple(
        SupplementBand(
            code=code,
            description=f"{code} shift premium",
            work=work,
            hours_paid_apart=False,
            provenance=RuleProvenance(status=ProvenanceStatus.MISSING),
            rate=TimeSeries.model_validate({
                "periods": [
                    {"valid_from": "2026-01-01", "valid_until": None, "value": premium}
                ]
            }),
        )
        for code, work, premium in (
            ("DAY", SupplementWork.DAY_SHIFT, "0.10"),
            ("NIGHT", SupplementWork.NIGHT_SHIFT, "0.20"),
        )
        if shift_premiums
    )
    supplements = TimeSupplements(
        overtime_bands=(allowance, percentage), supplement_bands=shift_bands
    )
    return _CCNL.model_copy(
        update={
            "work_rules": rules.model_copy(update={"time_supplements": supplements})
        }
    )


@pytest.mark.parametrize(
    ("shift_premiums", "kind", "expected_premiums"),
    [
        (False, None, {}),
        (
            True,
            None,
            {
                "bundle_band[DAY]": Decimal("0.10"),
                "bundle_band[NIGHT]": Decimal("0.20"),
            },
        ),
        (True, ShiftKind.NIGHT, {"bundle_band[NIGHT]": Decimal("0.20")}),
    ],
)
def test_shift_compares_only_per_shift_allowance_at_event_date(
    *,
    shift_premiums: bool,
    kind: ShiftKind | None,
    expected_premiums: dict[str, Decimal],
) -> None:
    """Compare the current EUR 7 allowance and applicable shift premiums, not OT."""
    expected = {"bundle_band[SHIFT]": Decimal(7), **expected_premiums}
    event = ShiftWorkEvent(_DAY, Decimal(1), kind=kind)
    assert (
        _supplement_inputs(_shift_bundle(shift_premiums=shift_premiums), event)
        == expected
    )


@pytest.mark.parametrize(
    ("day", "expected"),
    [
        (date(2025, 12, 31), "not_in_bundle"),
        (date(2026, 1, 1), Decimal(7)),
        (date(2026, 1, 2), Decimal(7)),
    ],
)
def test_bundle_value_exists_from_the_inclusive_start(
    day: date, expected: Decimal | str
) -> None:
    """The same band has no rate the day before its first applicable date."""
    rate = TimeSeries.model_validate({
        "periods": [{"valid_from": "2026-01-01", "valid_until": None, "value": "7"}]
    })
    assert bundle_value(rate, day) == expected


def test_a_shift_event_compares_the_supplied_amount_to_the_shift_band() -> None:
    """The named shift allowance is compared, not the general hourly divisor."""
    assert _comparable(_shift_bundle(), ShiftWorkEvent(_DAY, Decimal(6))) == {
        "bundle_band[SHIFT]": Decimal(7),
    }


def test_shift_without_work_rules_has_no_band() -> None:
    """A missing set of time supplements contributes no bands."""
    expected = {"bundle_band": "not_in_bundle"}
    bare = _CCNL.model_copy(update={"work_rules": None})
    assert _supplement_inputs(bare, ShiftWorkEvent(_DAY, Decimal(1))) == expected


@pytest.mark.parametrize(
    ("has_work_rules", "band"),
    [
        (True, {"bundle_band[OT_DIURNO]": Decimal("0.25")}),
        (False, {"bundle_band": "not_in_bundle"}),
    ],
)
def test_overtime_comparison_contains_supplement_and_divisor(
    *, has_work_rules: bool, band: dict[str, Decimal | str]
) -> None:
    """A multiplier of 1.25 gives 0.25 even without a bundle rate to compare."""
    expected = {
        **band,
        "caller_supplement": Decimal("0.25"),
        "bundle_hourly_divisor": Decimal(173),
    }
    event = OvertimeEvent(_DAY, Decimal(1), Decimal(10), Decimal("1.25"))
    ccnl = _CCNL if has_work_rules else _CCNL.model_copy(update={"work_rules": None})
    actual = _comparable(ccnl, event)
    assert expected.items() <= actual.items()


def test_absence_comparison_contains_hourly_divisor() -> None:
    """An absence hourly rate compares with the contractual divisor."""
    expected = {"bundle_hourly_divisor": Decimal(173)}
    assert _comparable(_CCNL, AbsenceEvent(_DAY, Decimal(1), Decimal(10))) == expected
