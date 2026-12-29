"""Commercio, agenzie di scommesse: protocol 2, art. 6 (2026 text, PDF p. 514).

"Per il personale assunto dal 1.1.2000 valgono le disposizioni di cui
all'art. 192"; for those hired before, art. 21 of the CCNL Agenzie Ippiche
of 1996: "un massimo di sei aumenti biennali", those matured after 1
October 1998 "in cifra fissa": 1° livello 30.99, 2° 33.57, 3° 35.12, 4°
38.73, 5° 43.90.  The protocol keeps an acquired treatment and has no
clause lowering it below the general CCNL: each month the worker takes the
better of the table and art. 209 (maintainer decision of 2026-12-19,
worker-favourable reading).

January 2026, 312 months of service from a hire of 31 December 1999 or of
1 January 2000.  Hired on 31 December 1999, the six biennial increments
are all matured: level 5 6 x 43.90 = 263.40 against 8 x 20.30 = 162.40
under art. 209, the protocol pays more; level 1 6 x 30.99 = 185.94 against
8 x 24.84 = 198.72, art. 209 pays more and applies.
Hired on 1 January 2000, art. 209: 312 / 36 = 8 triennial increments,
level 5 8 x 20.30 = 162.40, level 1 8 x 24.84 = 198.72.  Level 6, which
the table of art. 21 does not price, keeps art. 209 in the cohort too:
8 x 19.73 = 157.84.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.inputs import NoPensionFund, Permanent
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period


def _increments(hired: date, level_code: str) -> Decimal:
    """Return the seniority increments of a January 2026 run.

    Returns:
        The amount of the ``seniority`` decision of a betting agency worker.
    """
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code=level_code,
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        employment_period=EmploymentPeriod(hired, None),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(
        employment=employment,
        employer=replace(EMPLOYER, subsector="agenzie_scommesse"),
    )
    (decision,) = (d for d in result.decisions if d.capability == "seniority")
    assert decision.amount is not None
    return decision.amount


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("hired", "level_code", "amount"),
    [
        (date(1999, 12, 31), "5", "263.40"),
        (date(1999, 12, 31), "1", "198.72"),
        (date(2000, 1, 1), "5", "162.40"),
        (date(2000, 1, 1), "1", "198.72"),
        (date(1999, 12, 31), "6", "157.84"),
    ],
    ids=[
        "cohort-level-5",
        "cohort-level-1",
        "from-2000-level-5",
        "from-2000-level-1",
        "cohort-level-6",
    ],
)
def test_the_increments_of_art_6(hired: date, level_code: str, amount: str) -> None:
    """Six biennial increments before 2000 unless art. 209 pays more."""
    assert _increments(hired, level_code) == Decimal(amount)
