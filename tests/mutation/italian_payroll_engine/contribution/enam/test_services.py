"""Contribution of a teacher to the Gestione Assistenza Magistrale (ex ENAM).

L. 93/1957 art. 3 c. 1 lett. a: "un contributo mensile a carico degli
iscritti pari all'1 per cento dell'ammontare lordo dello stipendio", on
80% of it (INPS: "ENAM 1 -- 1"), for the permanent teachers of the scuola
dell'infanzia and primaria.

Docente infanzia e primaria, January 2026, 1945.26 (CCNL 2025-2027 Tabella
A2: 23,343.16 / 12) less the IIS conglobata of 532.01 (CCNL 24.7.2003
Tabella 2: 6,384.11 / 12) = 1413.25; base 80% = 1130.60, 1% = 11.306 ->
11.31.  The diplomato of the secondaria and a fixed term owe none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.enam.services import enam_stipendio
from italian_payroll_engine.inputs import (
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    PublicEndOfService,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.legal_scenario

_ENAM_BASE = "istruzione-ricerca-aran/enam_base"


def _january(level: str, contract: Permanent | FixedTerm | None = None) -> PeriodResult:
    employment = Employment(
        ccnl_id="istruzione-ricerca-aran",
        level_code=level,
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=contract or Permanent(),
        public_end_of_service=PublicEndOfService.TFR_INPS,
    )
    return regular_period(employment=employment, current_year=employment_only())


def _enam(result: PeriodResult) -> Decimal | None:
    return {c.name: c.amount for c in result.contribution_breakdown.components}.get(
        "enam_employee"
    )


def test_permanent_teacher_of_infanzia_and_primaria() -> None:
    """11.31 on the stipendio without the IIS conglobata, no limitation."""
    result = _january("DOCENTE_INFANZIA_PRIMARIA")
    assert _enam(result) == Decimal("11.31")
    assert _ENAM_BASE not in {lim.id for lim in result.assurance.limitations}


@pytest.mark.parametrize(
    ("level", "contract"),
    [
        ("DOCENTE_DIPLOMATO_SECONDARIA", Permanent()),
        (
            "DOCENTE_INFANZIA_PRIMARIA",
            FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE),
        ),
    ],
    ids=["diplomato_secondaria", "fixed_term"],
)
def test_others_owe_none(level: str, contract: Permanent | FixedTerm) -> None:
    """Same minimum, no ENAM, no limitation."""
    result = _january(level, contract)
    assert _enam(result) is None
    assert _ENAM_BASE not in {
        limitation.id for limitation in result.assurance.limitations
    }


def test_an_enam_level_needs_its_iis() -> None:
    """A CCNL listing an ENAM level without its IIS conglobata is rejected."""
    params = load_ccnl("istruzione-ricerca-aran").parameters
    data = params.model_dump()
    data["enam_iis_monthly"] = {}
    with pytest.raises(ValueError, match="enam_iis_monthly"):
        type(params).model_validate(data)


def _ctx(base: Decimal, full: Decimal, iis: Decimal) -> RunContext:
    """Return the facts :func:`enam_stipendio` reads, for one teacher.

    Returns:
        A context of a permanent teacher on an ENAM level.
    """
    level = SimpleNamespace(
        code="L", base_salary=SimpleNamespace(value_at=lambda _: full)
    )
    contract = SimpleNamespace(
        year_rules=SimpleNamespace(inps=SimpleNamespace(public_enam=object())),
        level=level,
        ccnl=SimpleNamespace(
            parameters=SimpleNamespace(
                enam_levels=frozenset({"L"}),
                enam_iis_monthly={"L": SimpleNamespace(value_at=lambda _: iis)},
            )
        ),
        tctx=SimpleNamespace(competence=date(2026, 1, 1)),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            contract=contract,
            request=SimpleNamespace(contract_type=Permanent()),
            chain=SimpleNamespace(base=base),
        ),
    )


def test_a_part_time_minimum_takes_out_the_iis_in_proportion() -> None:
    """Half the minimum: half the IIS out, (1945.26 - 532.01) / 2."""
    stipendio = enam_stipendio(
        _ctx(Decimal("972.63"), Decimal("1945.26"), Decimal("532.01"))
    )
    assert stipendio == Decimal("972.63") - Decimal("532.01") / 2


def test_a_level_without_a_minimum_takes_out_nothing() -> None:
    """No minimum to scale the IIS by: the stipendio is the base."""
    assert enam_stipendio(_ctx(Decimal(5), Decimal(0), Decimal(3))) == 5


def test_the_stipendio_is_never_below_zero() -> None:
    """An IIS above the base: nothing, not a negative stipendio."""
    assert enam_stipendio(_ctx(Decimal("0.5"), Decimal("0.5"), Decimal(2))) == 0
