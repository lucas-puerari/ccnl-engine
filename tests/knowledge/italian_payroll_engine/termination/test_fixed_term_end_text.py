"""The pay left to the term of a fixed-term contract ended early.

CCNL Turismo of 20 February 2010, art. 211 c. 1 (p. 180; art. 262 c. 1, p.
199, for the open-air complexes): "Nel contratto a tempo determinato o di
stagione, ove il dipendente venga licenziato senza giustificato motivo [...]
avrà diritto ad un indennizzo pari all'ammontare della retribuzione che gli
sarebbe spettata dal giorno del licenziamento al termine del periodo di
ingaggio, meno le somme già percepite."

CCNL Pubblici esercizi of 8 February 2018 (PDF pp. 87-88), art. 97 c. 1: "Nel
caso di ingiustificata risoluzione anticipata del contratto a termine, il
personale avrà diritto ad una indennità pari all'ammontare della retribuzione
che avrebbe percepito dalla data di risoluzione fino al termine stabilito";
art. 96 c. 1: when the employer of a seasonal business (art. 89 c. 1: "uno o
più periodi di chiusura al pubblico") "per giusta causa, sia costretto a
chiudere anticipatamente l'esercizio o a ridurre il personale", "un
indennizzo pari alla metà della retribuzione".

A level 4 hired on 1 June 2026 for the season to 30 September is dismissed
with the last day on 15 August.  The pay left runs from 16 August to 30
September: one month (16 August - 15 September) and 15 days, 1 + 15/30 =
1.5 monthly pays, each with the rateo of the 13th and 14th (14/12).

- Turismo: minimum of level 4 from May 2026 EUR 1,695.69 (renewal of 5 July
  2024, art. 152, p. 42); 1,695.69 x 14 / 12 = 1,978.305; x 1.5 =
  2,967.4575, EUR 2,967.46.
- Pubblici esercizi: paga base of level 4 from June 2026 EUR 1,692.69
  (accordo integrativo of 26 June 2024, art. 161); 1,692.69 x 14 / 12 =
  1,974.805; x 1.5 = 2,962.2075, EUR 2,962.21.  The seasonal business of
  art. 96 also raises the pay of a contract of four months by 8% (art. 95):
  1,692.69 x 8% = 135.4152, EUR 135.42; (1,692.69 + 135.42) x 14 / 12 =
  2,132.795; x 1.5 = 3,199.1925; the half of art. 96, 1,599.59625, EUR
  1,599.60.
- Collective catering, arts. 96-97 of the same text: level 4 stays at EUR
  1,652.69 to August 2026; 1,652.69 x 14 / 12 x 1.5 = 2,892.2075, EUR 2,892.21;
  a seasonal business adds the 8% of art. 95 (declared reading), 1,652.69 x 8%
  = 132.2152, EUR 132.22: (1,652.69 + 132.22) x 14 / 12 x 1.5 = 3,123.5925,
  EUR 3,123.59; the half of art. 96, 1,561.79625, EUR 1,561.80.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NaspiExclusion,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_ENDED = date(2026, 8, 15)
_TERM = date(2026, 9, 30)
_TURISMO = "turismo-federalberghi"
_FIPE = "pubblici-esercizi-fipe-angem"
_CATERING = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"


def _run(
    ccnl_id: str,
    *,
    just_cause: bool,
    ground: DismissalGround | None = None,
    options: dict[str, str] | None = None,
    term: date | None = _TERM,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 8),
            payment_date=date(2026, 8, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(
                    renewals=0,
                    naspi_exclusion=NaspiExclusion.SEASONAL,
                    term_ends_on=term,
                ),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    _ENDED,
                    TerminationCause.DISMISSAL,
                    just_cause,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), options=options or {}),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ENDED),)),
        )
    )


def _end(result: PeriodResult) -> tuple[str, Decimal | None]:
    (decision,) = (
        d for d in result.decisions if d.reason_code.startswith("fixed_term_end")
    )
    return decision.reason_code, decision.amount


@pytest.mark.census("turismo-federalberghi")
def test_turismo_pays_the_season_left_on_an_unjustified_dismissal() -> None:
    """Art. 211 c. 1: 1.5 monthly pays of level 4 to 30 September."""
    result = _run(_TURISMO, just_cause=False)

    assert _end(result) == ("fixed_term_end_indemnity_due", Decimal("2967.46"))
    (item,) = (i for i in result.pay_items if i.kind == "fixed_term_indemnity_item")
    assert item.amount == Decimal("2967.46")


@pytest.mark.census("turismo-federalberghi")
def test_turismo_owes_nothing_on_a_dismissal_for_just_cause() -> None:
    """Art. 211 c. 1 pays the unjustified dismissal only."""
    result = _run(
        _TURISMO,
        just_cause=True,
        ground=DismissalGround.CLOSURE,
        options={"seasonal_business": "seasonal"},
    )

    assert _end(result) == ("fixed_term_end_not_owed", Decimal(0))


@pytest.mark.census("turismo-federalberghi")
def test_an_unstated_term_is_a_missing_fact() -> None:
    """The pay left runs to the agreed term, which the caller states."""
    result = _run(_TURISMO, just_cause=False, term=None)

    (issue,) = (i for i in result.issues if i.code == "fixed_term_end_term_unknown")
    assert issue.fact == "term_ends_on"


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_fipe_pays_the_term_left_on_an_unjustified_early_end() -> None:
    """Art. 97 c. 1: 1.5 monthly pays of level 4 to the agreed term."""
    result = _run(_FIPE, just_cause=False)

    assert _end(result) == ("fixed_term_end_indemnity_due", Decimal("2962.21"))


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("ground", "business", "expected"),
    [
        (
            DismissalGround.CLOSURE,
            "seasonal",
            ("fixed_term_end_indemnity_due", "1599.60"),
        ),
        (
            DismissalGround.JUSTIFIED_REASON,
            "seasonal",
            ("fixed_term_end_indemnity_due", "1599.60"),
        ),
        (DismissalGround.CLOSURE, "ordinary", ("fixed_term_end_not_owed", "0")),
        (None, "seasonal", ("fixed_term_end_not_owed", "0")),
    ],
    ids=["closure", "staff-reduction", "not-seasonal", "worker-fault"],
)
def test_fipe_pays_half_on_a_seasonal_closure_for_just_cause(
    ground: DismissalGround | None, business: str, expected: tuple[str, str]
) -> None:
    """Art. 96 c. 1: half the pay left, only in a seasonal business."""
    result = _run(
        _FIPE,
        just_cause=True,
        ground=ground,
        options={"seasonal_business": business},
    )

    assert _end(result) == (expected[0], Decimal(expected[1]))


@pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")
def test_collective_catering_pays_the_term_left() -> None:
    """Art. 97 c. 1, in a business that does not say it is seasonal."""
    result = _run(_CATERING, just_cause=False)

    assert _end(result) == ("fixed_term_end_indemnity_due", Decimal("2892.21"))


@pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")
def test_collective_catering_pays_the_season_left_with_its_supplement() -> None:
    """Arts. 95 and 97 c. 1: the pay the worker would have had, 8% included."""
    result = _run(
        _CATERING, just_cause=False, options={"seasonal_business": "seasonal"}
    )

    assert _end(result) == ("fixed_term_end_indemnity_due", Decimal("3123.59"))


@pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")
@pytest.mark.parametrize(
    ("business", "expected"),
    [
        ("seasonal", ("fixed_term_end_indemnity_due", "1561.80")),
        ("ordinary", ("fixed_term_end_not_owed", "0")),
    ],
    ids=["seasonal", "ordinary"],
)
def test_collective_catering_pays_half_on_a_seasonal_closure(
    business: str, expected: tuple[str, str]
) -> None:
    """Art. 96 c. 1: half the pay left, only in a seasonal business."""
    result = _run(
        _CATERING,
        just_cause=True,
        ground=DismissalGround.CLOSURE,
        options={"seasonal_business": business},
    )

    assert _end(result) == (expected[0], Decimal(expected[1]))
