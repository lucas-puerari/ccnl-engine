"""A state stored by an earlier engine, bundle or schema reads under this one."""

from __future__ import annotations

import copy
import json
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from ccnl_engine.balance.competence.models import EmploymentAccrualState
from ccnl_engine.balance.models import PeriodState
from ccnl_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
)
from ccnl_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from ccnl_engine.balance.serializers import FIRST_SCHEMA_VERSION, STATE_MIGRATIONS
from ccnl_engine.contribution.base.models import InpsBaseYtd
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.leave.balance.models import LeaveAccount
from ccnl_engine.run.models import PayrollRunId, RunKind
from ccnl_engine.sickness.models import SicknessEpisode
from ccnl_engine.version import __version__ as engine_version

_STATES = Path(__file__).parent / "persisted_state"


def _stored(schema: int) -> str:
    return (_STATES / f"schema_{schema}.json").read_text(encoding="utf-8")


def _read(text: str) -> PeriodState:
    return stored_state_from_json(text).state


def _expected() -> PeriodState:
    accrual = EmploymentAccrualState(
        competence_runs=(PayrollRunId(2026, 1, RunKind.REGULAR),),
        inps_bases=(InpsBaseYtd(2026, Decimal("2158.26"), Decimal(0)),),
        sickness_episodes=(SicknessEpisode("A", date(2026, 1, 5), date(2026, 1, 9)),),
        sickness_known_from=date(2026, 1, 1),
        tfr_quotas_known_from=2027,
        leave=LeaveAccount(known=False, insurer_ferie=None),
        extra_month_windows_known_from=date(2026, 2, 1),
    )
    return PeriodState(
        accrual=accrual, cash=PeriodState.zero().cash, history_known=False
    )


def test_schema_23_migrates_a_recorded_episode_with_unknown_certificate() -> None:
    """The non-empty episode list receives a null certificate end."""
    payload = json.loads(_stored(23))
    tree = payload["state"]
    episodes = tree["fields"]["accrual"]["fields"]["sickness_episodes"]["$tuple"]
    assert len(episodes) == 1
    migrated = STATE_MIGRATIONS[23](tree)
    assert isinstance(migrated, dict)
    converted = migrated["fields"]["accrual"]["fields"]["sickness_episodes"]["$tuple"]
    assert converted[0]["fields"]["certified_until"] is None
    assert "certified_until" not in episodes[0]["fields"]


def test_every_stored_schema_has_a_frozen_state() -> None:
    """Each schema from the first one persisted keeps a state written by it."""
    stored = {int(p.stem.removeprefix("schema_")) for p in _STATES.glob("*.json")}

    assert stored == set(range(FIRST_SCHEMA_VERSION, PeriodState.SCHEMA_VERSION + 1))


@pytest.mark.parametrize(
    "schema", range(FIRST_SCHEMA_VERSION, PeriodState.SCHEMA_VERSION + 1)
)
def test_a_state_of_an_earlier_release_reads_under_this_one(schema: int) -> None:
    """Another engine and bundle wrote it; the migrations bring its schema here."""
    payload = json.loads(_stored(schema))

    assert (payload["engine_version"], payload["bundle_version"]) == (
        "0.5.1",
        "2025.1",
    )
    assert _read(_stored(schema)) == _expected()


@pytest.mark.parametrize("schema", [14, 15])
def test_a_state_before_schema_16_has_its_leave_unknown(schema: int) -> None:
    """Written before the leave accrued, a state carries no known leave."""
    state = _read(_stored(schema))

    assert state.accrual.leave == LeaveAccount(known=False, insurer_ferie=None)


@pytest.mark.parametrize("schema", [14, 15, 16])
def test_a_state_before_schema_17_has_withheld_nothing_for_third_parties(
    schema: int,
) -> None:
    """Written before the personal withholdings, a state carries none."""
    state = _read(_stored(schema))

    assert state.cash.obligations.personal_withholdings == ()


def test_a_migration_rejects_a_tree_that_is_not_a_state() -> None:
    """A step reads only a tagged state tree."""
    with pytest.raises(TypeError, match="tagged PeriodState"):
        STATE_MIGRATIONS[15]([])


def test_a_state_of_a_later_schema_is_rejected() -> None:
    """A state written by a newer engine is never guessed at."""
    payload = json.loads(_stored(PeriodState.SCHEMA_VERSION))
    payload["schema_version"] = PeriodState.SCHEMA_VERSION + 1

    with pytest.raises(InvalidInputError, match="newer than"):
        _read(json.dumps(payload))


@pytest.mark.parametrize("schema", [14, 15, 16, 17])
def test_a_state_before_schema_18_carries_no_730_installment(schema: int) -> None:
    """Written before the 730 settlement, a state carries no installment."""
    state = _read(_stored(schema))
    assert state.cash.obligations.form730 == ()


@pytest.mark.parametrize("schema", range(FIRST_SCHEMA_VERSION, 19))
def test_a_state_before_schema_19_records_no_entry_absence(schema: int) -> None:
    """Written before the effective service was counted, a state records none."""
    state = _read(_stored(schema))
    assert state.accrual.entry_absence_days == ()


@pytest.mark.parametrize(
    "schema", range(FIRST_SCHEMA_VERSION, PeriodState.SCHEMA_VERSION + 1)
)
def test_a_state_of_the_first_envelope_keeps_its_producer(schema: int) -> None:
    """The versions at the top of an earlier text are the producer, kept as read.

    The migration this engine applies is recorded apart from the producer,
    once: writing the state again and reading it back adds no second record.
    """
    stored = stored_state_from_json(_stored(schema))
    migrated = (
        (SchemaMigration(schema, PeriodState.SCHEMA_VERSION, engine_version),)
        if schema < PeriodState.SCHEMA_VERSION
        else ()
    )

    assert stored.producer == StateProducer(StateOrigin.ENGINE, "0.5.1", "2025.1")
    assert stored.migrations == migrated
    assert stored_state_from_json(stored_state_to_json(stored)) == stored


def test_a_state_before_schema_21_knows_its_windows_after_its_last_month() -> None:
    """No window was recorded: they are known from the next month, or always."""
    tree = json.loads(_stored(20))["state"]
    migrated: Any = STATE_MIGRATIONS[20](tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    assert accrual["extra_month_windows"] == {"$tuple": []}
    assert accrual["extra_month_windows_known_from"] == {"$date": "2026-02-01"}

    december = copy.deepcopy(tree)
    runs = december["fields"]["accrual"]["fields"]["competence_runs"]["$tuple"]
    runs[0]["fields"]["month"] = 12
    migrated = STATE_MIGRATIONS[20](december)
    assert migrated["fields"]["accrual"]["fields"][
        "extra_month_windows_known_from"
    ] == {"$date": "2027-01-01"}

    tree["fields"]["accrual"]["fields"]["competence_runs"] = {"$tuple": []}
    migrated = STATE_MIGRATIONS[20](tree)
    assert (
        migrated["fields"]["accrual"]["fields"]["extra_month_windows_known_from"]
        is None
    )


def test_a_leave_balance_before_schema_22_holds_no_fraction_days() -> None:
    """Every balance of schema 21 gains zero fraction days."""
    tree = json.loads(_stored(21))["state"]
    leave = tree["fields"]["accrual"]["fields"]["leave"]["fields"]
    leave["balances"] = {"$tuple": [{"fields": {"year": 2026}}]}

    migrated: Any = STATE_MIGRATIONS[21](tree)
    balances = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]["balances"]
    assert balances == {"$tuple": [{"fields": {"year": 2026, "fraction_days": 0}}]}
    assert "fraction_days" not in leave["balances"]["$tuple"][0]["fields"]


def test_a_window_before_schema_23_carries_no_weight() -> None:
    """Every window of schema 22 gains an unknown hours weight."""
    tree = json.loads(_stored(22))["state"]
    accrual = tree["fields"]["accrual"]["fields"]
    accrual["extra_month_windows"] = {"$tuple": [{"fields": {"matured": "6"}}]}

    migrated: Any = STATE_MIGRATIONS[22](tree)
    windows = migrated["fields"]["accrual"]["fields"]["extra_month_windows"]
    assert windows == {"$tuple": [{"fields": {"matured": "6", "weighted": None}}]}


def test_a_window_before_schema_27_does_not_know_its_insurer_ratei() -> None:
    """Every window of schema 26 gains an unknown part: nothing is made up."""
    tree = json.loads(_stored(26))["state"]
    accrual = tree["fields"]["accrual"]["fields"]
    accrual["extra_month_windows"] = {"$tuple": [{"fields": {"matured": "6"}}]}

    migrated: Any = STATE_MIGRATIONS[26](tree)
    windows = migrated["fields"]["accrual"]["fields"]["extra_month_windows"]
    assert windows == {"$tuple": [{"fields": {"matured": "6", "insurer_ratei": None}}]}
    assert accrual["extra_month_windows"] == {"$tuple": [{"fields": {"matured": "6"}}]}


def test_a_leave_account_before_schema_27_does_not_know_its_insurer_ferie() -> None:
    """The account of schema 26 gains an unknown part: nothing is made up."""
    tree = json.loads(_stored(26))["state"]
    before = tree["fields"]["accrual"]["fields"]["leave"]["fields"]

    migrated: Any = STATE_MIGRATIONS[26](tree)
    leave = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]
    assert leave == {**before, "insurer_ferie": None}
    assert "insurer_ferie" not in before


def test_a_leave_balance_before_schema_29_does_not_know_its_hours() -> None:
    """Every balance of schema 28 is worth the pay in force, as before."""
    tree = json.loads(_stored(28))["state"]
    leave = tree["fields"]["accrual"]["fields"]["leave"]["fields"]
    leave["balances"] = {"$tuple": [{"fields": {"year": 2026}}]}

    migrated: Any = STATE_MIGRATIONS[28](tree)
    balances = migrated["fields"]["accrual"]["fields"]["leave"]["fields"]["balances"]
    assert balances == {"$tuple": [{"fields": {"year": 2026, "hours_twelfths": None}}]}
    assert "hours_twelfths" not in leave["balances"]["$tuple"][0]["fields"]


def test_a_state_before_schema_30_holds_no_premium_of_the_banked_hours() -> None:
    """Balances and episodes of schema 29 gain the three fields, all unstated."""
    tree = json.loads(_stored(29))["state"]
    accrual = tree["fields"]["accrual"]["fields"]
    accrual["leave"]["fields"]["balances"] = {"$tuple": [{"fields": {"year": 2026}}]}

    migrated: Any = STATE_MIGRATIONS[29](tree)
    after = migrated["fields"]["accrual"]["fields"]
    (balance,) = after["leave"]["fields"]["balances"]["$tuple"]
    (episode,) = after["sickness_episodes"]["$tuple"]
    unstated: dict[str, Any] = {
        "premium_twelfths": None,
        "premium_lots": {"$tuple": []},
    }
    assert balance == {"fields": {"year": 2026, **unstated}}
    assert episode["fields"]["same_episode_certified_on"] is None
    (before,) = accrual["sickness_episodes"]["$tuple"]
    assert "same_episode_certified_on" not in before["fields"]


def test_a_state_before_schema_31_keeps_no_closed_month() -> None:
    """The hours of the months closed before are asked for, not read as zero."""
    tree = json.loads(_stored(30))["state"]
    migrated: Any = STATE_MIGRATIONS[30](tree)
    accrual = migrated["fields"]["accrual"]["fields"]
    assert accrual["closed_months"] == {"$tuple": []}
    assert "closed_months" not in tree["fields"]["accrual"]["fields"]
