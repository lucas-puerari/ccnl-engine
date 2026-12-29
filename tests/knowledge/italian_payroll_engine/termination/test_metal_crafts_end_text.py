"""Area Meccanica artigianato: the end of the employment and what is withheld.

EBNA print of 2026, PDF pages.

- Art. 16 (p. 46): in the probation the employment ends "in qualsiasi momento senza
  preavviso ne relativa indennita sostitutiva".
- Art. 41 (p. 173): at a death the notice and the TFR go by art. 2122 of the civil
  code.  Art. 27: the notice at the end of an apprenticeship.
- Art. 42 (p. 173) and Annex 9 (p. 341): the TFR to Fon.Te., whole for who was first
  employed after 28 April 1993.
- Art. 8 (p. 35): the union dues by a delegation, which states their amount.
- Art. 36 (p. 171): "sara tenuto al risarcimento dei danni".
- Annex 11, accord of 2 September 2022 (p. 366): FSBA, 0.60% to fifteen employees and
  0.40% more above, a quarter from the worker.

Level 4 hired in January 2020, March 2026: 1,722.14, with a twelfth 1,865.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    PensionFundEnrolment,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    METAL_CRAFTS,
    crafts_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Contract

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_HIRED = date(2020, 1, 1)


def _worker(
    category: WorkerCategory, hired: date = _HIRED, contract: Contract | None = None
) -> Leaver:
    return Leaver(
        METAL_CRAFTS, "4", hired, category, contract, subsector="metalmeccanica"
    )


@pytest.mark.parametrize(
    ("category", "owed"), [(_OPERAIO, "1865.65"), (_IMPIEGATO, "2798.48")]
)
@pytest.mark.parametrize("cause", [TerminationCause.DISMISSAL, TerminationCause.DEATH])
def test_the_notice_not_worked(
    cause: TerminationCause, category: WorkerCategory, owed: str
) -> None:
    """Six years: thirty days of an operaio, a month and a half of an impiegato."""
    result = terminate(_worker(category), date(2026, 3, 31), cause)

    assert decision(result, "notice_indemnity_due").amount == Decimal(owed)
    assert amounts(result, "tfr") > [Decimal(0)]


@pytest.mark.parametrize(
    ("category", "owed"), [(_OPERAIO, "1865.65"), (_IMPIEGATO, "2798.48")]
)
def test_the_notice_after_the_place_is_no_longer_kept(
    category: WorkerCategory, owed: str
) -> None:
    """Art. 65 (p. 200): the impiegato dismissed past the comporto has the notice.

    Art. 58 (p. 189) names the TFR alone for the operai: art. 2110 of the civil code
    sends to the notice of art. 2118.
    """
    ground = DismissalGround.INCAPACITY
    result = terminate(_worker(category), date(2026, 3, 31), ground=ground)

    assert decision(result, "notice_indemnity_due").amount == Decimal(owed)


@pytest.mark.parametrize("category", [_OPERAIO, _IMPIEGATO])
@pytest.mark.parametrize(
    "sector", ["metalmeccanica", "orafi", "odontotecnica", "restauro"]
)
def test_the_firm_that_ends_the_notice_of_a_resignation(
    sector: str, category: WorkerCategory
) -> None:
    """Pp. 202, 222, 223, 242: who receives the notice may end it and owes nothing.

    Arts. 62, 75 and 91 of the operai do not say it: the run says it has no rule.
    """
    leaver = Leaver(METAL_CRAFTS, "4", _HIRED, category, subsector=sector)
    result = terminate(
        leaver, date(2026, 3, 31), TerminationCause.RESIGNATION, early_end=True
    )
    kinds = {i.kind for i in result.pay_items}
    codes = {i.code for i in result.issues}

    assert not [k for k in kinds if "notice" in k]
    silent = category is _OPERAIO and sector != "restauro"
    assert ("notice_early_end_rule_missing" in codes) is silent


def test_no_notice_in_the_probation() -> None:
    """Hired on 2 March, dismissed on the 31st, the six weeks not over."""
    result = terminate(
        _worker(_OPERAIO, date(2026, 3, 2)),
        date(2026, 3, 31),
        probation_until=date(2026, 4, 12),
    )

    assert not [i for i in result.pay_items if "notice" in i.kind]


def test_the_notice_at_the_end_of_the_apprenticeship() -> None:
    """The act of 10 March, the training to the 20th: the notice starts the day after.

    Five years: 25 days of a level 4, from 21 March to 14 April.
    """
    end = date(2026, 3, 20)
    apprentice = Apprentice(
        months_elapsed=59,
        track="operai",
        training_ends_on=end,
        hired_on_unemployment_benefit=False,
    )
    result = terminate(
        _worker(_OPERAIO, date(2021, 3, 21), apprentice), date(2026, 3, 10), ended=end
    )
    due = decision(result, "notice_indemnity_due").inputs

    assert (due["notice_first_day"], due["notice_last_day"]) == (
        "2026-03-21",
        "2026-04-14",
    )


@pytest.mark.parametrize(("month", "withheld"), [(2, []), (3, ["17.00"])])
def test_the_dues_of_a_delegation(month: int, withheld: list[str]) -> None:
    """Seventeen euro a month from March, the amount the worker signed."""
    result = crafts_run(
        month=month,
        union_dues_from=date(2026, 3, 1),
        union_dues_amount=Decimal(17),
    )

    assert amounts(result, "union_dues") == [Decimal(w) for w in withheld]


@pytest.mark.parametrize(
    ("ended", "withheld"),
    [(None, "50"), (date(2026, 3, 31), "300")],
    ids=["a-month", "the-end"],
)
def test_the_damages_by_instalments(ended: date | None, withheld: str) -> None:
    """Fifty euro of three hundred a month, all that is left at the end."""
    cause = TerminationCause.RESIGNATION if ended else None
    loss = PersonalWithholding(
        "d",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(300),
        Decimal(50),
        whole_at_end=True,
    )
    result = crafts_run(
        employment_period=EmploymentPeriod(_HIRED, ended, cause),
        personal_withholdings=(loss,),
    )

    assert amounts(result, "personal_withholding") == [Decimal(withheld)]


@pytest.mark.parametrize(
    ("headcount", "firm", "worker"), [(15, "7.75", "2.58"), (16, "12.92", "4.31")]
)
def test_the_wage_integration_fund(headcount: int, firm: str, worker: str) -> None:
    """On the 1,722 euro of the month: 0.45% and 0.15%, 0.75% and 0.25% above."""
    result = commercio_run(
        ccnl_id=METAL_CRAFTS,
        level_code="4",
        category=_OPERAIO,
        employer=EmployerProfile(
            headcount=Headcount(headcount), subsector="metalmeccanica"
        ),
    )
    found = {c.name: c.amount for c in result.contribution_breakdown.components}

    assert found["solidarity_fund_employer"] == Decimal(firm)
    assert found["solidarity_fund_employee"] == Decimal(worker)


@pytest.mark.parametrize(
    "worker",
    [{}, {"contract_type": Apprentice(months_elapsed=20, track="operai")}],
    ids=["qualified", "apprentice"],
)
def test_the_whole_tfr_to_fonte(worker: dict[str, Any]) -> None:
    """The quota of the month goes to the fund, an apprentice's too."""
    enrolled = PensionFundEnrolment("FONTE", Decimal("0.01"), tfr_to_fund=True)
    result = crafts_run(pension_fund=enrolled, **worker)
    accounts = {
        e.account for e in result.ledger_entries if e.source_item_id.startswith("tfr")
    }

    assert amounts(result, "tfr") == amounts(crafts_run(**worker), "tfr")
    assert AccountKind.PENSION_FUND_TFR in accounts
