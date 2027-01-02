"""Chimica affini PMI: the notice of an apprentice, of a fixed term, of a probation.

Text of 2009: art. 62 (PDF p. 261), "Per i lavoratori assunti con contratti di
apprendistato, per i quali il rapporto di lavoro si risolva prima dell'eventuale
trasformazione a tempo indeterminato, il termine di preavviso è di un mese"; art. 10
(p. 45), an end in the probation "non fa ricorrere il reciproco obbligo del
preavviso" and pays "il solo periodo di servizio prestato".  Art. 3 (26 July 2016, p.
6): who resigns before the term owes the notice of the others "entro il limite
massimo di durata del rapporto".

Acts of 30 April 2026, the pay of the year over twelve:

- apprentice to D paid as B, 1,830.43 x 13 / 12 = 1,982.97 for one month; in the last
  period paid as C, 2,033.35 x 13 / 12 = 2,202.80;
- kept on at D with a scatto, (2,267.00 + 13.94) x 13 / 12 = 2,471.02 a month, 15
  working days of 22: 1,684.79;
- impiegato of F, two months from 1 May to 30 June, 61 days: 2,703.06 x 13 / 12 x 2 =
  5,856.63; with a term of 31 May 31 days of them, 2,976.32;
- in probation, dismissed on 15 April: half of the 2,267.00 of D.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    Apprentice,
    FixedTerm,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_ID = "chimica-affini-pmi-unionchimica"
_ACT = date(2026, 4, 30)
_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_MANUAL, _OFFICE = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


def _notice(worker: Leaver, cause: TerminationCause) -> Decimal | None:
    """Return what a notice not given is worth.

    Returns:
        The indemnity of a dismissal, or the pay withheld from who resigns.
    """
    reason = {
        _FIRED: "notice_indemnity_due",
        _LEFT: "notice_withheld_from_worker",
    }[cause]
    hours = Decimal(0) if cause is _LEFT else None
    result = terminate(worker, _ACT, cause, training_hours=hours)
    return decision(result, reason).amount


@pytest.mark.parametrize("cause", [_FIRED, _LEFT], ids=["dismissal", "resignation"])
@pytest.mark.parametrize(
    ("hired", "apprentice", "amount"),
    [
        (date(2025, 9, 1), (8, date(2028, 8, 31)), "1982.97"),
        (date(2023, 5, 1), (36, _ACT), "2202.80"),
        (date(2023, 5, 1), None, "1684.79"),
    ],
    ids=["during-the-training", "at-its-end", "kept-on"],
)
def test_an_apprentice_has_one_month(
    hired: date,
    apprentice: tuple[int, date] | None,
    amount: str,
    cause: TerminationCause,
) -> None:
    """Whoever withdraws; the worker kept on has the days of the level."""
    contract = None
    if apprentice is not None:
        months, ends = apprentice
        contract = Apprentice(months, "professionalizzante_C_H", training_ends_on=ends)
    worker = Leaver(_ID, "D", hired, _MANUAL, contract)

    assert _notice(worker, cause) == Decimal(amount)


@pytest.mark.parametrize(
    ("term", "amount"),
    [(date(2026, 10, 31), "5856.63"), (date(2026, 5, 31), "2976.32")],
    ids=["a-long-term", "a-month-left"],
)
def test_a_fixed_term_resigned_early_owes_no_day_past_it(
    term: date, amount: str
) -> None:
    """Two months at F, or up to the last day of the contract."""
    contract = FixedTerm(term_ends_on=term)
    worker = Leaver(_ID, "F", date(2025, 11, 1), _OFFICE, contract)

    assert _notice(worker, _LEFT) == Decimal(amount)


@pytest.mark.parametrize("cause", [_FIRED, _LEFT], ids=["dismissal", "resignation"])
def test_no_notice_in_the_probation(cause: TerminationCause) -> None:
    """The days served are paid, and no month more."""
    result = terminate(
        Leaver(_ID, "D", date(2026, 4, 1), _OFFICE),
        date(2026, 4, 15),
        cause,
        probation_until=date(2026, 7, 31),
    )
    (base,) = (i for i in result.pay_items if i.item_id.startswith("base_salary"))

    assert decision(result, "notice_not_owed_in_probation").amount == 0
    assert base.amount == Decimal("1133.50")


@pytest.mark.parametrize(
    ("hours", "amount"),
    [(Decimal(0), "5856.63"), (Decimal(8), "8784.95")],
    ids=["untrained", "trained"],
)
def test_a_funded_training_adds_a_month(hours: Decimal, amount: str) -> None:
    """Art. 62, renewal of 23 February 2026: "incrementati di n. 1 mese".

    An impiegato of F who resigns with the training behind: three months of
    2,703.06 x 13 / 12 instead of two.
    """
    result = terminate(
        Leaver(_ID, "F", date(2025, 11, 1), _OFFICE),
        _ACT,
        _LEFT,
        training_hours=hours,
    )

    assert decision(result, "notice_withheld_from_worker").amount == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "category", "amount"),
    [
        ("B", _OFFICE, "991.48"),
        ("D", _OFFICE, "2455.92"),
        ("D", _MANUAL, "1674.49"),
    ],
    ids=["B-impiegato", "D-impiegato", "D-operaio"],
)
def test_the_category_sets_the_notice(
    level: str, category: WorkerCategory, amount: str
) -> None:
    """Arts. 11 and 62: impiegati and operai share levels B, C and D.

    Dismissed on 30 April 2026: half a month for an impiegato of B, a month at
    D, 15 working days of May's 22 for an operaio: 2,267.00 x 13 / 12 =
    2,455.92.
    """
    worker = Leaver(_ID, level, date(2025, 1, 1), category)

    assert _notice(worker, _FIRED) == Decimal(amount)
