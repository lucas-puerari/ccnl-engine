"""Saved states from every supported schema read under this engine."""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    SchemaMigration,
    StateOrigin,
    StateProducer,
)
from italian_payroll_engine.balance.persistence.serializers import (
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.balance.serializers import FIRST_SCHEMA_VERSION
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import PriorYearTaxFacts
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.run.models import PayrollRunId, RunKind
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.version import __version__ as engine_version
from tests.knowledge.italian_payroll_engine.period.builders import regular_run

_STATES = Path(__file__).parents[2] / "persisted_state"


def _stored(schema: int) -> str:
    return (_STATES / f"schema_{schema}.json").read_text(encoding="utf-8")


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


def test_every_stored_schema_has_a_frozen_state() -> None:
    """Keep a frozen sample of each supported schema."""
    stored = {
        int(p.stem.removeprefix("schema_")) for p in _STATES.glob("schema_*.json")
    }

    assert stored == set(range(FIRST_SCHEMA_VERSION, PeriodState.SCHEMA_VERSION + 1))


@pytest.mark.parametrize(
    "schema", range(FIRST_SCHEMA_VERSION, PeriodState.SCHEMA_VERSION + 1)
)
def test_a_state_of_the_first_envelope_keeps_its_producer(schema: int) -> None:
    """Migrate the state and preserve the producer from the flat envelope.

    The migration is recorded separately and is not duplicated on round trip.
    """
    stored = stored_state_from_json(_stored(schema))
    migrated = (
        (SchemaMigration(schema, PeriodState.SCHEMA_VERSION, engine_version),)
        if schema < PeriodState.SCHEMA_VERSION
        else ()
    )

    assert stored.state == _expected()
    assert stored.producer == StateProducer(StateOrigin.ENGINE, "0.5.1", "2025.1")
    assert stored.migrations == migrated
    assert stored_state_from_json(stored_state_to_json(stored)) == stored


def test_a_pre_release_state_is_rejected() -> None:
    """The unsupported schema is rejected before the state is decoded."""
    payload = json.loads(_stored(30))
    payload["schema_version"] = 29
    del payload["state"]

    with pytest.raises(
        InvalidInputError, match="schema_version 29; oldest readable version is 30"
    ):
        stored_state_from_json(json.dumps(payload))


def test_a_state_of_a_later_schema_is_rejected() -> None:
    """A state written by a newer engine is never guessed at."""
    payload = json.loads(_stored(PeriodState.SCHEMA_VERSION))
    payload["schema_version"] = PeriodState.SCHEMA_VERSION + 1

    with pytest.raises(InvalidInputError, match="newer than"):
        stored_state_from_json(json.dumps(payload))


def test_first_release_state_pays_the_next_month() -> None:
    """February matches the ledger and net from running the same request at v0.1.0."""
    text = (_STATES / "v0.1.0.json").read_text(encoding="utf-8")
    assert json.loads(text)["schema_version"] == 30
    stored = stored_state_from_json(text)
    assert stored.producer == StateProducer(
        StateOrigin.ENGINE, "0.1.0", "2026.3+94570a26348a"
    )
    assert stored.migrations == (
        SchemaMigration(30, PeriodState.SCHEMA_VERSION, engine_version),
    )

    request = replace(
        regular_run(2, opening_state=stored.state),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(40_500)),
    )
    result = PayrollEngine.bundled().calculate_period(request)

    assert result.is_payable
    assert result.period_net == Decimal("1680.61")
    assert [(entry.account, entry.amount) for entry in result.ledger_entries] == [
        (AccountKind.CASH_EARNINGS, Decimal("2041.99")),
        (AccountKind.CASH_EARNINGS, Decimal("10.33")),
        (AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal("194.73")),
        (AccountKind.EMPLOYER_CONTRIBUTIONS, Decimal("641.87")),
        (AccountKind.TFR_ACCRUAL, Decimal("141.76")),
        (AccountKind.ORDINARY_TAX, Decimal("176.98")),
    ]
