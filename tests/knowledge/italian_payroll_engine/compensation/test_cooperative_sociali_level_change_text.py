"""Cooperative sociali: the pay when the level, the job or the firm changes.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440), PDF pages.
March 2026: C1 1,545.21 and 18.59, D1 1,637.57 and 20.66, B 1,436.79 and 16.27.

- Art. 28 L and N (pp. 59-60): 85% then 90% of the minimo of the qualification,
  in 18, 24 or 36 months; the C2 in 18 and the titled educatore D2 in 24.  I.5:
  the training "non è considerato utile" for the scatti.  B.3 (p. 56): "nelle
  posizioni economiche da A2 ad E2".
- Art. 48 (p. 87): higher duties "maggiorata della differenza di posizione
  economica"; 10 to 20 March are 10 days of 26: 1,545.21 + 92.36 x 10 / 26.
- Arts. 50 and 80 (pp. 88, 111): the new minimo, the scatti "in funzione della
  nuova posizione".
- Art. 49 (p. 87): a worker unfit for his job follows "la nuova qualifica
  funzionale con il riassorbimento del trattamento già in godimento" at the
  "futuri rinnovi contrattuali".  Declared reading: a tranche of a renewal
  already signed absorbs nothing, so the pay kept is of 1 October 2025.
- Art. 45 (p. 78): the driver put on other work has the pay of its level.
- Art. 37 B (p. 70): a new contractor keeps the pay and "gli scatti di
  anzianità maturati".
- Art. 47 (p. 84): in 2026 the educatori of D1 pass to D2 "senza conservazione
  dell'elemento temporaneo", 82.00 at the end of 2025.
- Art. 2 A (p. 23): the disadvantaged have the level of "le mansioni
  effettivamente svolte".
- Art. 10 B (p. 39): the PTR "non è utile ai fini del calcolo di alcun istituto
  [...] ivi compreso il TFR".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.errors import OutOfScopeError
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("cooperative-sociali")

_CCNL, _HIRED = "cooperative-sociali", date(2023, 9, 1)


def _run(level: str, *events: BonusEvent, **worker: object) -> PeriodResult:
    fields: dict[str, object] = {"employment_period": EmploymentPeriod(_HIRED)}
    fields |= {"ccnl_id": _CCNL, "level_code": level} | worker
    return commercio_run(*events, **fields)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("level", "track", "elapsed", "pay"),
    [
        ("A2", None, 8, "1166.65"),
        ("A2", None, 9, "1235.28"),
        ("C2", None, 9, "1431.95"),
        ("B", None, 11, "1221.27"),
        ("B", None, 12, "1293.11"),
        ("C1", None, 12, "1390.69"),
        ("D1", None, 17, "1391.93"),
        ("D1", None, 18, "1473.81"),
        ("D2", "professionalizzante_educatore_titolato_24m", 12, "1555.05"),
        ("D2", "professionalizzante_36m", 12, "1468.66"),
        ("E2", None, 18, "1786.88"),
    ],
)
def test_an_apprentice_is_paid_a_share_and_no_scatto(
    level: str, track: str | None, elapsed: int, pay: str
) -> None:
    """The month after ``elapsed``, thirty from the hiring: no scatto."""
    apprentice = Apprentice(months_elapsed=elapsed, track=track)
    result = _run(level, contract_type=apprentice)

    assert result.period_gross == Decimal(pay)
    assert amounts(result, "seniority") == []


@pytest.mark.parametrize("level", ["A1", "F1", "F2"])
def test_the_levels_without_an_apprenticeship(level: str) -> None:
    """Below A2 and above E2 the run stops."""
    with pytest.raises(OutOfScopeError, match="no apprenticeship track"):
        _run(level, contract_type=Apprentice(months_elapsed=0))


def test_the_days_of_the_higher_duties_are_paid_at_their_level() -> None:
    """D1 from the 10th to the 20th: 1,580.73, and 18.59 + 2.07 x 10 / 26."""
    period = PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id=_CCNL,
            level_code="C1",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
            roles=frozenset(),
        ),
        employer=EmployerProfile(headcount=Headcount(20)),
        facts=PeriodFacts(),
        opening_state=fresh_tax_year(2026),
    )
    split = tuple(
        MonthSegment(date(2026, 3, day), level)
        for day, level in ((1, "C1"), (10, "D1"), (21, "C1"))
    )
    result = calculate_period(
        period.calculation_request(month_segments=split),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )

    assert amounts(result, "base_salary") == [Decimal("1580.73")]
    assert amounts(result, "seniority") == [Decimal("19.39")]


@pytest.mark.parametrize(
    ("level", "pay"),
    [("D1", "1658.23"), ("B", "1453.06")],
    ids=["promotion", "driver-on-other-work"],
)
def test_a_new_level_brings_its_minimo_and_its_scatti(level: str, pay: str) -> None:
    """From C1, 1,563.80, with the service of the old level."""
    assert _run("C1").period_gross == Decimal("1563.80")
    assert _run(level).period_gross == Decimal(pay)


def test_the_pay_kept_by_an_unfit_worker_waits_for_a_new_renewal() -> None:
    """At B with the pay of C1: 1,436.79 and 108.42 make 1,545.21."""
    kept = IndividualElement(
        code="retribuzione_conservata",
        monthly=Decimal("108.42"),
        absorbable=True,
        as_of=date(2025, 10, 1),
    )
    result = _run("B", individual_elements=(kept,))

    assert amounts(result, "allowance") == [Decimal("108.42")]
    assert result.period_gross == Decimal("1545.21") + Decimal("16.27")


def test_a_new_contractor_keeps_the_scatti() -> None:
    """Hired on 1 March 2026 with the service from 2019: three scatti."""
    result = _run(
        "C1",
        employment_period=EmploymentPeriod(date(2026, 3, 1)),
        seniority=SeniorityFact.since(
            date(2019, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    assert amounts(result, "seniority") == [Decimal("55.77")]
    assert result.period_gross == Decimal("1600.98")


def test_an_educatore_of_2026_is_a_d2_without_the_element() -> None:
    """1,727.83 and 23.24; the role adds nothing at D1 any more."""
    role = frozenset({"educatore_etdr"})

    assert _run("D2").period_gross == Decimal("1751.07")
    assert amounts(_run("D1", roles=role), "allowance") == []


def test_a_disadvantaged_worker_has_the_pay_of_the_job() -> None:
    """The whole minimo of B, and no INPS (L. 381/1991 art. 4 c. 3)."""
    result = _run("B", type_b_disadvantaged=True)

    assert result.period_gross == _run("B").period_gross == Decimal("1453.06")
    assert amounts(result, "inps_employee") == [Decimal(0)]


def test_the_ptr_is_out_of_every_institute() -> None:
    """500.00 more; the TFR falls by the 0.50% of L. 297/1982 on it, 2.50."""
    premium = BonusEvent(date(2026, 3, 10), Decimal(500), kind="productivity_bonus")
    plain, paid = _run("C1"), _run("C1", premium)

    assert paid.period_gross - plain.period_gross == Decimal(500)
    assert tfr_quota(paid) - tfr_quota(plain) == Decimal("-2.50")
    assert paid.extra_months == plain.extra_months
