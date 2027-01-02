"""What each clause says of the ratei and of the TFR of the notice indemnity.

Hired on 1 June 2025, dismissed on 10 March 2026, by hand:

- Unsic art. 43 (PDF p. 84, page image), "retribuzione di fatto", level 4, 30
  calendar days from the day of the act, 29 left: 1863.44 x 14 / 12 =
  2174.0133 x 29 / 30 = 2101.55.  "Il periodo di preavviso sarà computato
  agli effetti del T.F.R.": 2101.55 / 13.5 = 155.67 less 0.50%, 10.51: 145.16;
- Formazione professionale art. 60 c. 2 (p. 42), "tutti gli altri elementi
  retributivi [...] corrisposti con carattere continuativo", level V, three
  months: 2057.63 x 13 / 12 x 3 = 6687.30.  Art. 57 c. 3 (p. 40), "anche
  sostituito con la corresponsione della retribuzione, è utile a tutti gli
  effetti contrattuali": 6687.30 / 13.5 = 495.36 less 33.44: 461.92;
- Attività ferroviarie art. 54 c. 2 (p. 107): the clause leaves the 13th and
  the 14th out, letters a) and b) of point 1.2 of art. 68 (p. 116), and the
  run pays them on art. 2121 c.c. (maintainer decision of 2026-12-23).  The
  professional pay (letter d) is the lowest of the level, art. 72 (pp. 121-122).
  C1, three months: (2057.30 + 64.00) x 14 / 12 x 3 = 7424.55, where the clause
  alone gives 6363.90.  Q1, four months, with the 250.00 of the indennità di
  funzione (letter c, which art. 70 puts in both extra months): (2759.01 +
  250.00 + 329.02) x 14 / 12 x 4 = 15577.47, where the clause alone gives
  13352.12;
- Dirigenza sanitaria art. 20 c. 9 (p. 28): the pay of art. 59 c. 2 lett. c)
  of 2024, a list without the 13th, that names the tabellare and not its advance,
  which is counted. Art. 59 c. 2 lett. b) also includes exclusivity.
  Other health managers: (3846.60 + 38.47 + 124.19 + 166.86) x 13 / 12 x 8
  = 36193.04, or 33408.96 without the rateo.
  Medical/veterinary: (3846.60 + 38.47 + 728.15 + 246.11) x 13 / 12 x 8
  = 42114.19, or 38874.64 without the rateo.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "amount"),
    [
        ("ooss-unsic-confsal", "4", "2101.55"),
        ("formazione-professionale", "V", "6687.30"),
        ("trasporto-ferroviario-agens", "C1", "7424.55"),
        ("trasporto-ferroviario-agens", "Q1", "15577.47"),
        ("dirigenza-sanitaria-area-sanita-aran", "DIRIGENTE", "36193.04"),
        ("dirigenza-sanitaria-medico-veterinaria-aran", "DIRIGENTE", "42114.19"),
    ],
    ids=[
        "unsic",
        "formazione",
        "ferrovie",
        "ferrovie-quadri",
        "dirigenza-sanitaria-area-sanita-aran",
        "dirigenza-sanitaria-medico-veterinaria-aran",
    ],
)
def test_the_indemnity_has_the_ratei(ccnl_id: str, level: str, amount: str) -> None:
    """Each on its own ground: the clause or art. 2121 c.c."""
    due = decision(
        terminate(Leaver(ccnl_id, level, _HIRED), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "quota"),
    [
        ("ooss-unsic-confsal", "4", "145.16"),
        ("formazione-professionale", "V", "461.92"),
    ],
    ids=["unsic", "formazione"],
)
def test_the_indemnity_is_in_the_tfr_base(ccnl_id: str, level: str, quota: str) -> None:
    """Against the same worker dismissed for just cause."""
    leaver = Leaver(ccnl_id, level, _HIRED)
    paid = tfr_quota(terminate(leaver, _ACT))
    just = tfr_quota(terminate(leaver, _ACT, just_cause=True))

    assert paid - just == Decimal(quota)


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "cemento-calce-gesso-industria",
        "concia-unic",
        "poste-italiane-k700",
        "radiotelevisive-radiofonico",
        "radiotelevisive-televisivo",
        "trasporto-ferroviario-agens",
    ],
)
def test_a_list_of_the_tfr_pay_leaves_the_indemnity_out(ccnl_id: str) -> None:
    """The CCNL lists the elements of the base and does not name it."""
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None

    assert work.notice.tfr_base is False


@pytest.mark.parametrize(
    ("agreement", "month_pay"),
    [
        ("dirigenza-sanitaria-area-sanita-aran", "4176.12"),
        ("dirigenza-sanitaria-medico-veterinaria-aran", "4859.33"),
    ],
)
@pytest.mark.parametrize(
    ("cause", "contractual_days", "notice"),
    [
        (TerminationCause.DISMISSAL, 60, 4),
        (TerminationCause.RESIGNATION, 60, 2),
        (TerminationCause.DISMISSAL, 580, 30),
    ],
)
def test_fixed_term_health_manager_notice(
    agreement: str,
    month_pay: str,
    cause: TerminationCause,
    contractual_days: int,
    notice: int,
) -> None:
    """Art. 85(4): 60 / 15 is four days, half on resignation; 580 caps at 30.

    Pay the days over 30 at recurring monthly pay times 13/12.
    """
    hired = date(2026, 3, 1)
    ended = date(2026, 3, 31)
    term = hired + timedelta(days=contractual_days - 1)
    result = commercio_run(
        NoticeIndemnityEvent(
            ended, withheld_from_worker=cause is TerminationCause.RESIGNATION
        ),
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        contract_type=FixedTerm(term_ends_on=term),
        employment_period=EmploymentPeriod(
            hired, ended, ended_by=cause, just_cause=False
        ),
    )
    code = (
        "notice_indemnity_due"
        if cause is TerminationCause.DISMISSAL
        else "notice_withheld_from_worker"
    )
    actual = decision(result, code)
    assert actual.inputs["unworked_days"] == str(notice)
    assert actual.amount == (Decimal(month_pay) * 13 * notice / 360).quantize(
        Decimal("0.01")
    )


@pytest.mark.parametrize(
    ("agreement", "month_pay"),
    [
        ("dirigenza-sanitaria-area-sanita-aran", "4176.12"),
        ("dirigenza-sanitaria-medico-veterinaria-aran", "4859.33"),
    ],
)
@pytest.mark.parametrize(
    ("cause", "incapacity", "months", "code"),
    [
        pytest.param(
            TerminationCause.DEATH, False, 8, "notice_indemnity_due", id="death"
        ),
        pytest.param(
            TerminationCause.DISMISSAL, True, 8, "notice_indemnity_due", id="incapacity"
        ),
        pytest.param(
            TerminationCause.RESIGNATION,
            False,
            3,
            "notice_withheld_from_worker",
            id="resignation",
        ),
    ],
)
def test_health_manager_special_exit(
    agreement: str,
    month_pay: str,
    cause: TerminationCause,
    incapacity: bool,
    months: int,
    code: str,
) -> None:
    """Art. 20: eight paid months on death or incapacity; three on resignation."""
    resigned = cause is TerminationCause.RESIGNATION
    result = commercio_run(
        NoticeIndemnityEvent(_ACT, withheld_from_worker=resigned),
        ccnl_id=agreement,
        level_code="DIRIGENTE",
        contract_type=Permanent(),
        employment_period=EmploymentPeriod(
            _HIRED,
            _ACT,
            ended_by=cause,
            just_cause=None if cause is TerminationCause.DEATH else False,
            permanent_incapacity=incapacity,
        ),
    )
    actual = decision(result, code)
    assert actual.amount == (Decimal(month_pay) * 13 * months / 12).quantize(
        Decimal("0.01")
    )
