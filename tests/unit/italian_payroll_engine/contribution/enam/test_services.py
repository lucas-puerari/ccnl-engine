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

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.contribution.enam.services import enam_stipendio
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    EmploymentSector,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.integration.italian_payroll_engine.period.builders import period_request

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

pytestmark = pytest.mark.legal_scenario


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
    """Half of January 2026's minimum less half of the IIS in force that month."""
    # CCNL table A2 and IIS table 2: (1,945.26 - 532.01) * 18/36.
    expected = (Decimal("1945.26") - Decimal("532.01")) / 2
    hired = date(2025, 1, 1)
    request = replace(
        period_request(
            ccnl="istruzione-ricerca-aran",
            level="DOCENTE_INFANZIA_PRIMARIA",
            weekly_hours=18,
        ),
        sector=EmploymentSector.PUBLIC,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    ctx = build_context(request, bundled_repository(), bundled_policies())

    assert enam_stipendio(ctx) == expected


def test_a_level_without_a_minimum_takes_out_nothing() -> None:
    """No minimum to scale the IIS by: the stipendio is the base."""
    assert enam_stipendio(_ctx(Decimal(5), Decimal(0), Decimal(3))) == 5


def test_the_stipendio_is_never_below_zero() -> None:
    """An IIS above the base: nothing, not a negative stipendio."""
    assert enam_stipendio(_ctx(Decimal("0.5"), Decimal("0.5"), Decimal(2))) == 0
