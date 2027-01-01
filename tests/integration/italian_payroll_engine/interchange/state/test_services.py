"""A stored balance keeps the engine and repository that produced it.

Two engine releases are simulated by patching the running engine version,
two knowledge repositories by injecting one that declares its own version.
Reading a stored state and writing it again under another engine, or
opening the next run on it with another repository, never rewrites the
producer of the stored text; a schema migration is recorded apart.
"""

from __future__ import annotations

import json
from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine, TaxYearPlan
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.persistence.models import (
    StateOrigin,
    StateProducer,
    StoredState,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import (
    InpsBaseYtd,
    OpeningBalances,
    stored_closing_state,
    stored_imported_state,
    stored_state_from_json,
    stored_state_to_json,
)
from italian_payroll_engine.repository.ports import BundledKnowledgeRepository
from tests.knowledge.italian_payroll_engine.period.builders import (
    competence_year,
    regular_run,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from italian_payroll_engine.inputs import PeriodState
    from italian_payroll_engine.year.results import PaymentsResult

_PRODUCING = "italian_payroll_engine.interchange.state.services.engine_version"
_READING = "italian_payroll_engine.balance.persistence.serializers.engine_version"
_ENGINE_A = "0.5.0"
_ENGINE_B = "9.9.0"
_REPO_A = "audit-synthetic-a"
_REPO_B = "audit-synthetic-b"


class _VersionedRepository(BundledKnowledgeRepository):
    """The bundled rules under a version of their own."""

    def __init__(self, version: str) -> None:
        """Declare ``version`` as the repository version."""
        self._version = version

    @property
    def bundle_version(self) -> str:
        """Version of this repository, not of the package bundle."""
        return self._version


def _engine(version: str) -> PayrollEngine:
    return PayrollEngine(repository=_VersionedRepository(version))


def _stored_under(
    monkeypatch: pytest.MonkeyPatch, engine: str, stored: StoredState
) -> str:
    monkeypatch.setattr(_READING, engine)
    return stored_state_to_json(stored)


def test_a_closing_state_names_the_injected_repository(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The text names the repository the run read, not the installed bundle."""
    monkeypatch.setattr(_PRODUCING, _ENGINE_A)
    result = _engine(_REPO_A).calculate_period(regular_run(1))

    payload = json.loads(stored_state_to_json(stored_closing_state(result)))

    assert result.bundle_version == _REPO_A
    assert payload["producer"] == {
        "origin": "engine",
        "engine_version": _ENGINE_A,
        "bundle_version": _REPO_A,
    }
    assert payload["migrations"] == []


def test_a_later_engine_reads_and_writes_the_state_unchanged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Engine B re-exports the text engine A and repository A wrote, byte for byte."""
    monkeypatch.setattr(_PRODUCING, _ENGINE_A)
    result = _engine(_REPO_A).calculate_period(regular_run(1))
    written = _stored_under(monkeypatch, _ENGINE_A, stored_closing_state(result))

    monkeypatch.setattr(_READING, _ENGINE_B)
    read = stored_state_from_json(written)

    assert read.producer == StateProducer(StateOrigin.ENGINE, _ENGINE_A, _REPO_A)
    assert read.migrations == ()
    assert read.state == result.closing_state
    assert stored_state_to_json(read) == written


def test_each_run_of_a_chain_names_its_own_engine_and_repository(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """January on engine A and repository A, February on engine B and repository B.

    February opens on January's state read back from JSON; its closing
    state names engine B and repository B, and January's text still names
    engine A and repository A when read again under engine B.
    """
    monkeypatch.setattr(_PRODUCING, _ENGINE_A)
    january = _engine(_REPO_A).calculate_period(regular_run(1))
    january_text = stored_state_to_json(stored_closing_state(january))

    monkeypatch.setattr(_PRODUCING, _ENGINE_B)
    monkeypatch.setattr(_READING, _ENGINE_B)
    opening = stored_state_from_json(january_text)
    february = _engine(_REPO_B).calculate_period(
        regular_run(2, opening_state=opening.state)
    )
    february_text = stored_state_to_json(stored_closing_state(february))

    assert stored_state_from_json(february_text).producer == StateProducer(
        StateOrigin.ENGINE, _ENGINE_B, _REPO_B
    )
    assert stored_state_from_json(january_text).producer == StateProducer(
        StateOrigin.ENGINE, _ENGINE_A, _REPO_A
    )
    assert stored_state_to_json(opening) == january_text


def test_balances_imported_from_another_provider_keep_their_origin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An import names engine A and no repository, under engine B and after it.

    The run opened on the imported state is the engine's: its closing state
    names engine B and repository B.
    """
    monkeypatch.setattr(_PRODUCING, _ENGINE_A)
    imported = PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            surtax_obligations=(),
            recoveries=(),
        )
    )
    text = stored_state_to_json(stored_imported_state(imported))

    monkeypatch.setattr(_PRODUCING, _ENGINE_B)
    monkeypatch.setattr(_READING, _ENGINE_B)
    read = stored_state_from_json(text)
    january = _engine(_REPO_B).calculate_period(
        regular_run(1, opening_state=read.state)
    )

    assert read.producer == StateProducer(StateOrigin.OPENING_BALANCES, _ENGINE_A, None)
    assert json.loads(text)["producer"]["bundle_version"] is None
    assert stored_state_to_json(read) == text
    assert stored_closing_state(january).producer == StateProducer(
        StateOrigin.ENGINE, _ENGINE_B, _REPO_B
    )


def test_a_year_result_stores_the_state_of_its_last_run() -> None:
    """A year stores the closing state of its last run, under its repository."""
    year = _engine(_REPO_A).calculate_competence_year(competence_year())

    stored = stored_closing_state(year)

    assert stored.state == year.closing_state
    assert stored.producer.bundle_version == _REPO_A


def test_a_result_that_names_no_repository_is_not_stored() -> None:
    """A result built outside the engine has no producer to bind."""
    result = _engine(_REPO_A).calculate_period(regular_run(1))

    with pytest.raises(InvalidInputError, match="no knowledge repository") as exc:
        stored_closing_state(replace(result, bundle_version=None))
    assert exc.value.field == "result.bundle_version"


@pytest.mark.parametrize(
    ("store", "field"),
    [
        pytest.param(stored_closing_state, "result", id="closing"),
        pytest.param(stored_imported_state, "state", id="imported"),
    ],
)
def test_a_value_of_another_type_is_not_stored(
    store: Callable[[Any], StoredState], field: str
) -> None:
    """Only a result, or a state, is bound to a producer."""
    with pytest.raises(InvalidInputError, match="must be") as exc:
        store(object())
    assert exc.value.field == field


def _tax_year(plan: CompetenceYearPlan, state: PeriodState | None) -> TaxYearPlan:
    return TaxYearPlan(2026, (plan,), opening_state=state)


@pytest.mark.parametrize("api", ["competence", "tax"])
def test_a_repeat_with_no_payment_keeps_the_stored_producer(api: str) -> None:
    """A plan run again on its own closing state under B ran nothing.

    B never becomes the producer of the state A computed.
    """
    plan = competence_year()
    first: PaymentsResult
    again: PaymentsResult
    if api == "competence":
        first = _engine(_REPO_A).calculate_competence_year(plan)
        again = _engine(_REPO_B).calculate_competence_year(
            replace(plan, opening_state=first.closing_state)
        )
    else:
        first = _engine(_REPO_A).calculate_tax_year(_tax_year(plan, None))
        again = _engine(_REPO_B).calculate_tax_year(
            _tax_year(plan, first.closing_state)
        )

    assert again.period_results == ()
    assert again.closing_state == first.closing_state
    assert stored_closing_state(first).producer.bundle_version == _REPO_A
    with pytest.raises(InvalidInputError, match="ran no payment") as exc:
        stored_closing_state(again)
    assert exc.value.field == "result.period_results"


def test_a_resume_with_a_new_payment_stores_a_new_state() -> None:
    """Resumed after May under repository B: the runs it pays name B."""
    plan = competence_year()
    first = _engine(_REPO_A).calculate_competence_year(plan)
    may = first.period_results[4].closing_state
    resumed = _engine(_REPO_B).calculate_competence_year(
        replace(plan, opening_state=may)
    )

    assert resumed.period_results
    assert stored_closing_state(resumed).producer.bundle_version == _REPO_B
    assert resumed.closing_state == first.closing_state


def test_a_year_opened_on_imported_balances_stores_its_own_state() -> None:
    """Balances of another provider, then a year of payments under B."""
    imported = PayrollEngine.import_opening_balances(
        OpeningBalances(
            tax_year=2026,
            inps_bases=(InpsBaseYtd(2026, Decimal(0), Decimal(0)),),
            surtax_obligations=(),
            recoveries=(),
        )
    )
    year = _engine(_REPO_B).calculate_competence_year(
        replace(competence_year(), opening_state=imported)
    )

    assert year.period_results
    assert stored_closing_state(year).producer == StateProducer(
        StateOrigin.ENGINE, stored_closing_state(year).producer.engine_version, _REPO_B
    )


def test_year_with_payments_stores_its_last_closing_state() -> None:
    """A year that ran payments produces a state that can be stored."""
    year = PayrollEngine().calculate_competence_year(competence_year())
    assert year.period_results

    stored = stored_closing_state(year)

    assert stored.state == year.period_results[-1].closing_state
    assert stored.producer.bundle_version == year.bundle_version


@pytest.mark.parametrize(
    ("change", "field", "message"),
    [
        (
            {"bundle_version": None},
            "result.bundle_version",
            (
                "the result names no knowledge repository: store the closing state "
                "of a result computed by PayrollEngine"
            ),
        ),
        (
            {"period_results": ()},
            "result.period_results",
            (
                "the result ran no payment, so it produced no state: keep the "
                "stored state the plan was opened from, with its producer"
            ),
        ),
    ],
    ids=["no-repository", "no-payment"],
)
def test_a_result_without_a_producible_state_is_refused(
    change: dict[str, object], field: str, message: str
) -> None:
    """A state is never stored under a version the run did not read."""
    year = PayrollEngine().calculate_competence_year(competence_year())

    with pytest.raises(InvalidInputError) as raised:
        stored_closing_state(replace(year, **change))  # type: ignore[arg-type]

    assert (raised.value.field, raised.value.feature) == (field, "period_state")
    assert message in str(raised.value)
