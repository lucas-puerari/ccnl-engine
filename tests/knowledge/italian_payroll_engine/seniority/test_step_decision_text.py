"""Documented decisions moving a pay-step eligibility date."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

pytestmark = [pytest.mark.census("afam-aran"), pytest.mark.census("enti-ricerca-aran")]


def _gross(agreement: str, level: str, months: int, adjustment: int) -> Decimal:
    """Price the seniority step for comparison with the signed table.

    Returns:
        The gross before the statutory reduction.
    """
    seniority = SeniorityFact(
        months=months,
        as_of=date(2026, 3, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        step_months_adjustment=adjustment,
    )
    result = commercio_run(
        ccnl_id=agreement,
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        seniority=seniority,
    )
    return gross_before_public_tfr(result)


def test_no_seniority_fact_keeps_existing_pay() -> None:
    """Without a documented adjustment the published base pay is unchanged."""
    assert (
        commercio_run(
            ccnl_id="afam-aran",
            level_code="ASSISTENTE",
            category=WorkerCategory.IMPIEGATO,
        ).period_gross
        > 0
    )


def test_assistant_sanction_delays_first_step() -> None:
    """2024 art. 157(3), p. 189: 1 or 2 years delay after suspension.

    At 36 completed months the first 2026 assistant step adds EUR 36.96;
    at 47 months a 12-month delay loses that amount; at 59 months a
    24-month delay also loses it, but at 60 months it is payable again.
    """
    base = _gross("afam-aran", "ASSISTENTE", 35, 0)
    assert _gross("afam-aran", "ASSISTENTE", 36, 0) - base == Decimal("36.96")
    assert _gross("afam-aran", "ASSISTENTE", 47, -12) == base
    assert _gross("afam-aran", "ASSISTENTE", 59, -24) == base
    assert _gross("afam-aran", "ASSISTENTE", 60, -24) - base == Decimal("36.96")


def test_teacher_sanction_delays_step() -> None:
    """2005 art. 66, p. 53: suspension over one month delays two years.

    The 2026 first teacher band adds EUR 90.56 at 36 months; a
    documented 24-month delay moves eligibility to month 60.
    """
    base = _gross("afam-aran", "DOCENTE_PRIMA_FASCIA", 35, 0)
    assert _gross("afam-aran", "DOCENTE_PRIMA_FASCIA", 36, 0) - base == Decimal("90.56")
    assert _gross("afam-aran", "DOCENTE_PRIMA_FASCIA", 47, -12) == base
    assert _gross("afam-aran", "DOCENTE_PRIMA_FASCIA", 48, -12) - base == Decimal(
        "90.56"
    )
    assert _gross("afam-aran", "DOCENTE_PRIMA_FASCIA", 59, -24) == base
    assert _gross("afam-aran", "DOCENTE_PRIMA_FASCIA", 60, -24) - base == Decimal(
        "90.56"
    )


def test_researcher_approved_early_band() -> None:
    """2006 art. 8, collection p. 111: at most 50% shorter stay.

    The employer attests approval of an 18-month reduction of the
    36-month first band. III gains EUR 229.04 from month 18, not 17.
    """
    base = _gross("enti-ricerca-aran", "III", 17, 0)
    assert _gross("enti-ricerca-aran", "III", 17, 18) == base
    assert _gross("enti-ricerca-aran", "III", 18, 18) - base == Decimal("229.04")
