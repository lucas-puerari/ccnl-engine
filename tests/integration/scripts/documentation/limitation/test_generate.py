"""Contract pages distinguish current limits from the record of closed work."""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.limitation.scope.models import LimitationScope
from scripts.documentation.limitation.generate import _scope_text, limitation_lines


def test_closed_entries_have_their_own_section() -> None:
    """Keep the old entry without describing it as a current limit."""
    slug = "autostrade-trafori"
    current, closed = "\n".join(limitation_lines(load_ccnl(slug))).split(
        "### Voci chiuse"
    )
    assert f"{slug}/sections_two_to_five_paid_as_section_one ·" in current
    assert "sezione: sezione_2, sezione_3, sezione_4, sezione_5" in current
    entry = f"{slug}/apprenticeship_full_pay_passthrough ·"
    assert entry not in current
    assert entry in closed
    assert "chiuso con una fonte" in closed
    assert "**Nota di chiusura:**" in closed


def test_a_decision_is_distinguished_in_the_register() -> None:
    """The register does not present an agreement-specific reading as a source."""
    rendered = "\n".join(limitation_lines(load_ccnl("bancari-abi")))
    assert "chiuso con una nostra scelta" in rendered
    assert "chiuso con una fonte" not in rendered


def test_informational_trigger_makes_no_claim_about_request_fields() -> None:
    """The building reduction is stated by a public field despite the trigger."""
    rendered = "\n".join(limitation_lines(load_ccnl("edilizia-ance")))
    assert "voce informativa, non associata ai calcoli; categoria: operaio" in rendered
    assert "un fatto che la richiesta non può esprimere" not in rendered


def test_scope_names_every_restriction() -> None:
    """A scope shows both the worker restrictions and the dates."""
    scope = LimitationScope(
        contract_types=frozenset({"permanent"}),
        levels=frozenset({"C"}),
        worker_categories=frozenset({"operaio"}),
        run_kinds=frozenset({"regular"}),
        seniority_months_from=24,
        headcount_from=15,
        subsectors=frozenset({"sezione_2"}),
        roles=frozenset({"custode"}),
        hired_by=date(1987, 2, 5),
        effective_from=date(2026, 1, 1),
        effective_until=date(2027, 1, 1),
    )
    assert _scope_text("base_salary", scope) == (
        "si applica `base_salary`; tipo di rapporto: permanent; livello: C; "
        "categoria: operaio; tipo di calcolo: regular; sezione: sezione_2; "
        "ruolo: custode; almeno 24 mesi di anzianità; almeno 15 dipendenti; "
        "assunzione entro il 1987-02-05; dal 2026-01-01; prima del 2027-01-01"
    )


def test_a_contract_without_limits_says_so() -> None:
    """The empty section does not imply the contract is complete."""
    ccnl = load_ccnl("autostrade-trafori")
    empty = ccnl.model_copy(
        update={"coverage": ccnl.coverage.model_copy(update={"notes": ()})}
    )
    rendered = "\n".join(limitation_lines(empty))
    assert "Nessun limite ancora valido registrato per questo contratto." in rendered
    assert "### Voci chiuse" not in rendered
