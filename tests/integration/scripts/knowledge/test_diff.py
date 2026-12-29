"""Tests for scripts/knowledge/diff.py comparison helpers."""

from __future__ import annotations

import importlib.resources
import importlib.util
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod

if TYPE_CHECKING:
    import types

_AGREEMENTS = importlib.resources.files("italian_payroll_engine.knowledge").joinpath(
    "agreement"
)

_PROJECT_ROOT = Path(__file__).resolve().parents[4]
_SCRIPT = _PROJECT_ROOT / "scripts" / "knowledge" / "diff.py"


@pytest.fixture(scope="module")
def report_mod() -> types.ModuleType:
    """Load scripts/knowledge/diff.py as a module.

    Returns:
        The loaded module.
    """
    spec = importlib.util.spec_from_file_location("_test_rules_diff_report", _SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["_test_rules_diff_report"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def metalmeccanico_ccnl() -> CCNL:
    """Load metalmeccanico-federmeccanica as a CCNL instance.

    Returns:
        Validated CCNL object.
    """
    files_pkg = _AGREEMENTS
    raw = (files_pkg / "metalmeccanico-federmeccanica.json").read_text()
    return CCNL.model_validate(json.loads(raw))


def _ts(pairs: list[tuple[date, Decimal | None]]) -> TimeSeries:
    """Build a minimal TimeSeries from (valid_from, value) pairs.

    Returns:
        A TimeSeries with one period per pair.
    """
    periods = tuple(
        ValidityPeriod(valid_from=d, valid_until=None, value=v) for d, v in pairs
    )
    return TimeSeries(periods=periods)


# ---------------------------------------------------------------------------
# _compare_ts
# ---------------------------------------------------------------------------


class TestCompareTs:
    """_compare_ts detects value changes between two TimeSeries at ref dates."""

    def test_identical_series_no_changes(self, report_mod: types.ModuleType) -> None:
        """Two identical TimeSeries produce no change lines."""
        ts = _ts([(date(2026, 1, 1), Decimal("1000.00"))])
        lines = report_mod._compare_ts(ts, ts, {date(2026, 1, 1)}, "base salary")
        assert lines == []

    def test_value_change_detected(self, report_mod: types.ModuleType) -> None:
        """A value change between old and new TimeSeries is reported."""
        old = _ts([(date(2026, 1, 1), Decimal(168))])
        new = _ts([(date(2026, 1, 1), Decimal(999))])
        lines = report_mod._compare_ts(old, new, {date(2026, 1, 1)}, "hourly divisor")
        assert len(lines) == 1
        assert "hourly divisor" in lines[0]
        assert "168" in lines[0]
        assert "999" in lines[0]

    def test_old_none_shows_addition(self, report_mod: types.ModuleType) -> None:
        """When old_ts is None the new value appears as an addition."""
        new = _ts([(date(2026, 1, 1), Decimal("50.00"))])
        lines = report_mod._compare_ts(None, new, {date(2026, 1, 1)}, "allowance X")
        assert len(lines) == 1
        assert "(none)" in lines[0]


# ---------------------------------------------------------------------------
# _compare_ccnl_versions — hourly_divisor coverage
# ---------------------------------------------------------------------------


class TestCompareCcnlVersionsHourlyDivisor:
    """_compare_ccnl_versions detects hourly_divisor changes."""

    def test_hourly_divisor_change_detected(
        self,
        report_mod: types.ModuleType,
        metalmeccanico_ccnl: CCNL,
    ) -> None:
        """A CCNL differing only in hourly_divisor is reported under Parameters."""
        files_pkg = _AGREEMENTS
        raw = (files_pkg / "metalmeccanico-federmeccanica.json").read_text()
        data_mod = json.loads(raw)
        data_mod["parameters"]["hourly_divisor"]["periods"][0]["value"] = "999"
        new_ccnl = CCNL.model_validate(data_mod)

        lines = list(report_mod._compare_ccnl_versions(metalmeccanico_ccnl, new_ccnl))
        combined = "\n".join(lines)
        assert "hourly divisor" in combined
        assert "_No computational changes detected._" not in combined

    def test_identical_ccnl_no_changes(
        self,
        report_mod: types.ModuleType,
        metalmeccanico_ccnl: CCNL,
    ) -> None:
        """Comparing a CCNL to itself yields the no-changes sentinel."""
        lines = list(
            report_mod._compare_ccnl_versions(metalmeccanico_ccnl, metalmeccanico_ccnl)
        )
        assert "_No computational changes detected._" in lines


# ---------------------------------------------------------------------------
# _git_load_ccnl_base: provenance records without a status
# ---------------------------------------------------------------------------


def _strip_statuses(value: object) -> object:
    """Return ``value`` with the ``status`` of every provenance record removed.

    Returns:
        A copy shaped like the data before statuses were required.
    """
    if isinstance(value, list):
        return [_strip_statuses(v) for v in value]
    if not isinstance(value, dict):
        return value
    return {
        k: (
            {f: x for f, x in v.items() if f != "status"}
            if k == "provenance" and isinstance(v, dict)
            else _strip_statuses(v)
        )
        for k, v in value.items()
    }


def test_base_without_provenance_status_is_compared(
    report_mod: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A base file predating the required status still loads for the diff."""
    pkg = _AGREEMENTS
    head = json.loads(pkg.joinpath("commercio-confcommercio.json").read_text())
    base = json.dumps(_strip_statuses(head))
    monkeypatch.setattr(report_mod, "_git_show", lambda _ref, _path: base)
    ccnl = report_mod._git_load_ccnl_base("main", "x.json")
    assert isinstance(ccnl, CCNL)
    assert ccnl.levels[0].provenance is not None


def test_base_that_cannot_validate_is_treated_as_new(
    report_mod: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A base file invalid even with statuses is not compared."""
    monkeypatch.setattr(report_mod, "_git_show", lambda _ref, _path: "{}")
    assert report_mod._git_load_ccnl_base("main", "x.json") is None


def test_base_with_retired_coverage_flags_is_compared(
    report_mod: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Aggregate coverage flags of an older schema do not hide the rules."""
    pkg = _AGREEMENTS
    head = json.loads(pkg.joinpath("commercio-confcommercio.json").read_text())
    head["coverage"] = {
        "gross": "implemented",
        "net": "partial",
        "notes": [{"kind": "missing", "text": "no capability named"}],
    }
    monkeypatch.setattr(report_mod, "_git_show", lambda _ref, _path: json.dumps(head))
    ccnl = report_mod._git_load_ccnl_base("main", "x.json")
    assert isinstance(ccnl, CCNL)
    assert ccnl.coverage.notes == ()


def test_base_of_an_earlier_schema_takes_the_family_of_head(
    report_mod: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A base file without family, schema 0.5, is compared to HEAD."""
    pkg = _AGREEMENTS
    head_data = json.loads(pkg.joinpath("commercio-confcommercio.json").read_text())
    head = CCNL.model_validate(head_data)
    base = {**head_data, "schema_version": "0.5"}
    base["meta"] = {k: v for k, v in head_data["meta"].items() if k != "family"}
    monkeypatch.setattr(report_mod, "_git_show", lambda _ref, _path: json.dumps(base))

    assert report_mod._git_load_ccnl_base("main", "x.json") is None
    ccnl = report_mod._git_load_ccnl_base("main", "x.json", head)
    assert isinstance(ccnl, CCNL)
    assert ccnl.meta.family == head.meta.family


def test_the_family_catalog_is_not_a_ccnl(
    report_mod: types.ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A file below ``agreement/`` in a sub-folder is not read as a CCNL."""
    catalog = "src/italian_payroll_engine/knowledge/agreement/family/catalog.json"
    monkeypatch.setattr(report_mod, "_git_changed_files", lambda _ref: [catalog])

    assert "catalog.json" not in report_mod._report("main")
