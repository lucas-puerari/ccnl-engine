"""Turismo arts. 211 cc. 2-3 and 262 cc. 2-3, 2010 scan pp. 180 and 199.

"Uguale indennizzo, ad eccezione del viaggio, spetterà al datore di lavoro in
caso di constatato ingiusto allontanamento da parte del personale, con diritto
ad esso datore di lavoro di trattenersi l'ammontare di tale indennizzo sulle
somme in sue mani di spettanza del dipendente.  Tale diritto permane anche nel
verificarsi dell'ipotesi di licenziamento per colpa del dipendente."

Level 4, hired on 1 June 2026 to 30 September, gone on 15 August: a month and
a half of 1,695.69 x 14 / 12 is 2,967.46 (small hotels 1,688.98: 2,955.72).
The run withholds what the final pay holds and reports the rest.

Arts. 172 cc. 3-4, pp. 149-150: "l'anticipazione sarà detratta dalla
retribuzione, ratealmente [...] i restanti importi da recuperare saranno
trattenuti, complessivamente, dalle competenze di fine rapporto".  231.72 of
INAIL advance at 100 a month: 100 in March, 131.72 left for the end of April.

Art. 187 c. 2, p. 159: "Durante il periodo di preavviso per licenziamento, il
dipendente avrà diritto ad un permesso straordinario di due ore giornaliere per
le pratiche relative alla ricerca di altra occupazione."  Whether they are paid
is not said; general criterion: they are.  Dismissed in March 2026 with the
notice worked to the 31st, the month is whole: 1,660.69 (1,653.98).

Art. 189 c. 2, p. 159: "Quando il datore di lavoro voglia di sua iniziativa far
cessare il rapporto prima della scadenza del termine di preavviso, potrà farlo
corrispondendo però al dimissionario l'indennità relativa al periodo di
anticipata risoluzione del rapporto."  Two years of service, resigned on 1 March
2026: twenty days, to the 21st.  Out on the 5th, sixteen are left: 1,660.69 x
14 / 12 x 16 / 30 = 1,033.32 (1,653.98: 1,029.14).
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_CCNLS = pytest.mark.parametrize("ccnl", [MAIN, SMALL])
_LAST = date(2026, 8, 15)
_OWED = {MAIN: Decimal("2967.46"), SMALL: Decimal("2955.72")}
_GONE = TerminationCause.RESIGNATION
_SENT = TerminationCause.DISMISSAL


def _end(
    ccnl: str,
    cause: TerminationCause,
    *,
    just_cause: bool | None = None,
    disciplinary: bool | None = None,
    withheld: bool | None = None,
) -> PeriodResult:
    return run(
        "regular",
        8,
        ccnl=ccnl,
        period=EmploymentPeriod(
            date(2026, 6, 1),
            _LAST,
            cause,
            just_cause=just_cause,
            disciplinary_dismissal=disciplinary,
        ),
        employment={"contract_type": FixedTerm(term_ends_on=date(2026, 9, 30))},
        events=(NoticeIndemnityEvent(_LAST, withheld_from_worker=withheld),),
    )


def _debt(result: PeriodResult) -> Decimal:
    """Return the sum withheld and the rest the run reports.

    Returns:
        The debt of the worker.
    """
    held = [i.amount for i in result.pay_items if "notice_worker_debt" in i.item_id]
    left = [
        Decimal(found[1])
        for i in result.issues
        if i.code == "notice_worker_debt_residual"
        and (found := re.search(r"owes ([\d.]+) of", i.message))
    ]
    return sum([*held, *left], Decimal(0))


@pytest.mark.parametrize(
    ("ccnl", "cause", "just_cause", "disciplinary"),
    [
        (MAIN, _GONE, False, None),
        (SMALL, _GONE, False, None),
        (MAIN, _SENT, True, True),
        (SMALL, _SENT, True, True),
    ],
)
def test_the_worker_owes_the_pay_to_the_term(
    ccnl: str, cause: TerminationCause, just_cause: bool, disciplinary: bool | None
) -> None:
    """The unjust departure and the dismissal for a fault, when withheld."""
    result = _end(
        ccnl, cause, just_cause=just_cause, disciplinary=disciplinary, withheld=True
    )
    assert _debt(result) == _OWED[ccnl]


@_CCNLS
def test_nothing_is_withheld_before_the_employer_states_it(ccnl: str) -> None:
    """Not stated, the run asks; stated false, it is settled outside."""
    asked = _end(ccnl, _GONE, just_cause=False)
    assert _debt(asked) == Decimal(0)
    assert "fixed_term_end_owed_by_worker" in {i.code for i in asked.issues}
    refused = _end(ccnl, _GONE, just_cause=False, withheld=False)
    assert _debt(refused) == Decimal(0)
    assert "fixed_term_end_owed_by_worker" not in {i.code for i in refused.issues}


@_CCNLS
def test_a_departure_for_just_cause_owes_nothing(ccnl: str) -> None:
    """The departure is not "ingiusto"."""
    assert _debt(_end(ccnl, _GONE, just_cause=True, withheld=True)) == Decimal(0)


@_CCNLS
def test_the_inail_advance_is_taken_back(ccnl: str) -> None:
    """The instalment in the month, the whole rest at the end."""
    advance = PersonalWithholding(
        "inail",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal("231.72"),
        Decimal(100),
        whole_at_end=True,
    )
    march = run(
        "regular", 3, ccnl=ccnl, employment={"personal_withholdings": (advance,)}
    )
    end = date(2026, 4, 30)
    april = run(
        "regular",
        4,
        ccnl=ccnl,
        ended=end,
        employment={"personal_withholdings": (advance,)},
        opening=march.closing_state,
        events=(
            TerminationTFREvent(end, Decimal(0), separate_tax_rate=Decimal("0.23")),
        ),
    )
    taken = [
        [
            d.amount
            for d in result.decisions
            if d.inputs.get("withholding_id") == "inail"
        ]
        for result in (march, april)
    ]
    assert taken == [[Decimal(100)], [Decimal("131.72")]]


@_CCNLS
def test_the_hours_to_look_for_work_are_paid(ccnl: str) -> None:
    """The month of the notice of a dismissal has no deduction."""
    last = date(2026, 3, 31)
    notice = NoticeIndemnityEvent(date(2026, 3, 1))
    result = run("regular", 3, ccnl=ccnl, ended=last, events=(notice,))
    pay = {MAIN: "1660.69", SMALL: "1653.98"}[ccnl]
    (month,) = [i for i in result.pay_items if i.item_id.startswith("base_salary")]
    assert month.amount == Decimal(pay)
    assert not [i for i in result.pay_items if "_abs" in i.item_id]


@pytest.mark.parametrize(("ccnl", "owed"), [(MAIN, "1033.32"), (SMALL, "1029.14")])
def test_the_employer_owes_the_notice_it_ends(ccnl: str, owed: str) -> None:
    """The days left go to the worker, who owes them when it is not stated."""
    left = date(2026, 3, 5)
    period = EmploymentPeriod(date(2024, 1, 1), left, _GONE, just_cause=False)

    def leave(*, by_employer: bool | None) -> PeriodResult:
        notice = NoticeIndemnityEvent(date(2026, 3, 1), ended_by_employer=by_employer)
        return run("regular", 3, ccnl=ccnl, period=period, events=(notice,))

    ended, asked = leave(by_employer=True), leave(by_employer=None)
    assert ended.period_gross - asked.period_gross == Decimal(owed)
    assert "notice_owed_by_worker" not in {i.code for i in ended.issues}
    assert "notice_owed_by_worker" in {i.code for i in asked.issues}
