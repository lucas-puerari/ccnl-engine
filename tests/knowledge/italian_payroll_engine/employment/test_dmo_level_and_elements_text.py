"""DMO: the promotion, the pay above the table and the support contract.

Testo Unico of 29 September 2025 (PDF pages):

- art. 102 (p. 36): "Il lavoratore promosso a livello superiore ha diritto alla
  retribuzione contrattuale del nuovo livello [...] tale eccedenza non potrà essere
  assorbita dagli scatti di anzianità e dall'indennità di contingenza"; c. 2: a
  worker who becomes impiegato "conserva l'anzianità maturata";
- art. 191 (p. 57): the retribuzione di fatto holds "tutti gli altri elementi
  retributivi aventi carattere continuativo";
- art. 200 (p. 59): "gli aumenti di merito concessi dalle aziende, nonché gli
  aumenti derivanti da scatti di anzianità, non possono essere assorbiti".

Art. 155 (p. 48): in the leave for training the worker "non ha diritto alla
retribuzione" and the period "non è computabile nell'anzianità di servizio": a whole
month of it leaves no pay, for the TFR either.

Art. 70 (p. 28), the contratto di sostegno all'occupazione: the level is "per i
primi sei mesi, di due livelli inferiori e per il restante periodo di un livello
inferiore": the employer states the lowered level, VI and then V for a job of level
IV, and VII for a job of level VI.

Level IV earns 1,257.46 + 524.22 = 1,781.68 and 1,823.00 with two scatti of 20.66;
level III 1,453.94 + 527.90 = 1,981.84, and 2.07 of terzo elemento in the year
plans.  A raise for merit of 260 makes the day (1,823.00 + 260) / 26 = 80.12.  The
table of November 2026 (35.00 more at level IV) leaves it whole.  A former pay of
2,100.00 on the promotion to III leaves 2,100.00 - 1,981.84 = 118.16 of assegno ad
personam, whole after the raise of 40.47 of November.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import CompetenceYearPlan, PayrollEngine, PeriodResult
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentChange,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_CCNL = "dmo-federdistribuzione"
_MERIT = (IndividualElement("aumento_di_merito", Decimal(260), absorbable=False),)


def _month(plan: CompetenceYearPlan, month: int) -> PeriodResult:
    result = PayrollEngine.bundled().calculate_competence_year(plan)
    (found,) = (
        r
        for r in result.period_results
        if r.run is not None and r.run.run_id == f"2026-{month:02}-regular"
    )
    return found


def _plan(change: EmploymentChange, **worker: object) -> CompetenceYearPlan:
    worker = {"ccnl_id": _CCNL, "level_code": "IV", **worker}
    employment = replace(commercio_l4(), **worker)  # type: ignore[arg-type]
    return year(employment, changes=(change,))


@pytest.mark.parametrize(
    ("month", "gross"), [(2, "1783.75"), (3, "1983.91")], ids=["before", "after"]
)
def test_a_promotion_pays_the_table_of_the_new_level(month: int, gross: str) -> None:
    """The fourth level in February, the third from 1 March."""
    plan = _plan(EmploymentChange(date(2026, 3, 1), level_code="III"))

    assert _month(plan, month).period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("month", "gross"),
    [(6, "1541.77"), (7, "1660.08")],
    ids=["sixth-month", "seventh-month"],
)
def test_the_support_contract_of_art_70(month: int, gross: str) -> None:
    """1,019.94 + 519.76 + 2.07, then 1,136.07 + 521.94 + 2.07."""
    plan = _plan(EmploymentChange(date(2026, 7, 1), level_code="V"), level_code="VI")

    assert _month(plan, month).period_gross == Decimal(gross)


def test_an_operaio_who_becomes_impiegato_keeps_the_seniority() -> None:
    """Two scatti before and after the passage of 1 March."""
    plan = _plan(
        EmploymentChange(date(2026, 3, 1), category=WorkerCategory.IMPIEGATO),
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact.since(
            date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )

    paid = [amounts(_month(plan, m), "seniority_") for m in (2, 3)]

    assert paid == [[Decimal("41.32")], [Decimal("41.32")]]


def test_the_raise_for_merit_is_in_the_day_of_the_retribuzione_di_fatto() -> None:
    """One day not worked, unpaid, at the 26th of the whole pay."""
    absence = AbsenceEvent(
        date(2026, 3, 3),
        Decimal(8),
        working_days=1,
        suspends_accrual=False,
        no_pay_due=False,
    )
    result = commercio_run(
        absence, ccnl_id=_CCNL, level_code="IV", individual_elements=_MERIT
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("80.12")]


@pytest.mark.parametrize(
    ("month", "table"), [(10, "1257.46"), (11, "1292.46")], ids=["october", "november"]
)
def test_the_raise_of_the_table_absorbs_neither_merit_nor_scatti(
    month: int, table: str
) -> None:
    """The table of November is added to the raise and to the two scatti."""
    result = commercio_run(
        month=month, ccnl_id=_CCNL, level_code="IV", individual_elements=_MERIT
    )

    assert amounts(result, "base_salary") == [Decimal(table)]
    assert amounts(result, "allowance_aumento_di_merito") == [Decimal(260)]
    assert amounts(result, "seniority_") == [Decimal("41.32")]


def test_a_month_of_training_leave_is_unpaid() -> None:
    """The whole 1,823.00 goes, and the TFR has no pay to stand on."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(176),
        end_date=date(2026, 3, 31),
        suspends_accrual=True,
        no_pay_due=True,
    )
    result = commercio_run(leave, ccnl_id=_CCNL, level_code="IV")
    (decision,) = (d for d in result.decisions if d.capability == "tfr")

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("1823.00")]
    assert decision.inputs["base"] == 0


@pytest.mark.parametrize(
    ("month", "table"), [(10, "1453.94"), (11, "1494.41")], ids=["october", "november"]
)
def test_the_excess_of_a_promotion_is_kept(month: int, table: str) -> None:
    """118.16 of assegno ad personam, next to the scatti and the new table."""
    excess = IndividualElement(
        "assegno_ad_personam", Decimal("118.16"), absorbable=False
    )
    result = commercio_run(
        month=month, ccnl_id=_CCNL, level_code="III", individual_elements=(excess,)
    )

    assert amounts(result, "base_salary") == [Decimal(table)]
    assert amounts(result, "allowance_assegno_ad_personam") == [Decimal("118.16")]
    assert amounts(result, "seniority_") == [Decimal("43.90")]
