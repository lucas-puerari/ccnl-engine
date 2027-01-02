"""The employer cost without the sums an institution gives back to the employer.

- D.L. 663/1979 art. 1 (L. 33/1980): the employer pays the sickness and maternity
  indemnities "ponendo a conguaglio l'importo complessivo di detti trattamenti con
  quelli dei contributi".
- D.Lgs. 151/2001 art. 43 c. 1, rests and permits: "L'indennità è anticipata dal
  datore di lavoro ed è portata a conguaglio con gli apporti contributivi".
- D.Lgs. 148/2015 art. 7 c. 2, wage support: "è rimborsato dall'INPS all'impresa o
  conguagliato da questa".
- D.P.R. 1124/1965 art. 70, work injury: "L'ammontare delle indennità è rimborsato
  al datore di lavoro dall'Istituto assicuratore".
- D.P.R. 797/1955 artt. 42-43, family allowance: set off against the contributions;
  art. 79 leaves out the staff of the State, the municipalities and the other
  public bodies, whose employer bears it.

Commercio, level IV of March 2026: 1,257.46 + 41.32 + 524.22 = 1,823.00 a month.
The cost is the pay the employer bears, 30.11333% of it on the whole euro for INPS
and the TFR, a 13.5th of its own base less 0.50% of the INPS base.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import (
    BonusEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    NursingRestEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    PaternityLeaveEvent,
    SickLeaveEvent,
    SicknessEpisode,
    WageSupportEvent,
    WorkEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.builders_autoscuole import autoscuole_run
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    march_run,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_D = Decimal
_MARCH = (date(2026, 3, 9), date(2026, 3, 20))
_BASE = InpsSicknessBase(_D(1900), _D(0))


def _cost(pay: str, inps: str, tfr: str) -> Decimal:
    return _D(pay) + _D(inps) + _D(tfr)


@pytest.mark.parametrize(
    ("event", "advance", "cost"),
    [
        # 1,823.00 - 631.03 of ten days + 210.35 of three days + 82.43 of top-up.
        pytest.param(
            SicknessEpisode(
                "s",
                _MARCH[0],
                date(2026, 3, 18),
                inps_base=InpsSicknessBase(_D(1766), _D(0)),
            ),
            "210.34",
            _cost("1484.75", "447.18", "127.61"),
            id="sickness",
        ),
        # The whole month is off: the employer bears 1,823.00 / 13.5 of TFR alone.
        pytest.param(
            MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31)),
            "1758.18",
            _cost("0", "0", "135.04"),
            id="maternity",
        ),
        # 1,823.00 x 2/26.
        pytest.param(
            PaternityLeaveEvent((date(2026, 3, 16), date(2026, 3, 17))),
            "141.79",
            _cost("1682.77", "506.81", "126.62"),
            id="paternity",
        ),
        pytest.param(
            ParentalLeaveEvent(
                *_MARCH,
                date(2025, 6, 1),
                ParentalLeaveTaken(0, 0, 0),
                single_parent=False,
                parental_base_pay=_BASE,
            ),
            "680.59",
            _cost("1051.73", "316.79", "72.65"),
            id="parental",
        ),
        # 1,823.00 x 5/26.
        pytest.param(
            GenderViolenceLeaveEvent(
                days=tuple(date(2026, 3, n) for n in range(9, 14)),
                violence_base_pay=_BASE,
            ),
            "354.47",
            _cost("1472.42", "443.27", "127.68"),
            id="gender-violence",
        ),
        # 1,823.00 / 26 of one day.
        pytest.param(
            DisabilityPermitEvent((date(2026, 3, 16),)),
            "70.11",
            _cost("1752.89", "527.89", "126.27"),
            id="disability-permit",
        ),
        # 1,823.00 / 168 x 2.
        pytest.param(
            NursingRestEvent((LeaveHours(date(2026, 3, 16), _D(2)),), date(2025, 9, 1)),
            "21.70",
            _cost("1801.30", "542.34", "126.03"),
            id="nursing-rest",
        ),
        pytest.param(
            ExtraordinaryLeaveEvent(*_MARCH, last_fixed_pay=_D(1900)),
            "874.52",
            _cost("1051.73", "316.79", "72.65"),
            id="extraordinary-leave",
        ),
        pytest.param(
            MilitaryRecallEvent(*_MARCH),
            "899.82",
            _cost("1051.73", "316.79", "129.78"),
            id="military-recall",
        ),
        # A month worked costs 2,497.89: the allowance adds nothing to it.
        pytest.param(
            BonusEvent(date(2026, 3, 10), _D(40), kind="family_allowance"),
            "40",
            _cost("1823.00", "548.97", "125.92"),
            id="family-allowance",
        ),
    ],
)
def test_the_cost_is_what_the_employer_bears(
    event: WorkEvent, advance: str, cost: Decimal
) -> None:
    """The indemnity is in the gross and in the net, not in the cost."""
    result = commercio_run(event, category=WorkerCategory.OPERAIO)
    assert result.recovered_advances == _D(advance)
    assert result.period_employer_cost == cost


def test_wage_support_of_a_bank() -> None:
    """2,514.11 - 600.00 of suspended hours; the Fondo refunds the 405.66."""
    claim = WageSupportEvent(
        date(2026, 3, 10), _D(40), _D(160), _D("2592.03"), _D(17), _D(600)
    )
    result = commercio_run(claim, ccnl_id="bancari-abi", level_code="1e2A")
    assert result.recovered_advances == _D("405.66")
    assert result.period_employer_cost == _cost("1914.11", "514.73", "176.66")


def _injury(ccnl_id: str, level: str) -> tuple[Decimal, Decimal]:
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 20))
    result = march_run(ccnl_id, level, None, injury)
    return result.recovered_advances, result.period_employer_cost


def test_an_injury_indemnity_is_refunded_when_the_employer_pays_it() -> None:
    """The waiting days and the top-up stay in the cost.

    FIPE: 1,718.79 - 1,057.72 + 119.00 + 159.88.  UNEBA: the 80% advanced, and
    1,521.78 - 936.48 + 158.03 + 79.45.
    """
    assert _injury("pubblici-esercizi-fipe-angem", "4") == (
        _D("699.51"),
        _cost("939.95", "290.31", "122.62"),
    )
    assert _injury("uneba-uneba", "4") == (
        _D("493.65"),
        _cost("822.78", "247.83", "108.60"),
    )


def test_an_injury_indemnity_inail_pays_itself_is_not_taken_off() -> None:
    """Commercio: 1,823.00 - 1,121.85 + 126.21, and nothing to recover."""
    injury = WorkInjuryEvent(date(2026, 3, 2), date(2026, 3, 20))
    result = commercio_run(injury)
    assert result.recovered_advances == 0
    assert result.period_employer_cost == _cost("827.36", "249.03", "130.90")


def test_a_municipality_bears_the_family_allowance() -> None:
    """D.P.R. 797/1955 art. 79 lett. c: the 40.00 are a cost of the body."""
    ccnl, level = "funzioni-locali-aran", "ISTRUTTORI"
    allowance = BonusEvent(date(2026, 3, 10), _D(40), kind="family_allowance")
    worked = commercio_run(ccnl_id=ccnl, level_code=level)
    paid = commercio_run(allowance, ccnl_id=ccnl, level_code=level)
    assert paid.recovered_advances == 0
    assert paid.period_employer_cost - worked.period_employer_cost == 40


def test_the_award_of_a_bilateral_fund_costs_its_contributions() -> None:
    """Fiavet 2019, p. 92: the EBNT pays the award "ai datori di lavoro".

    The employer owes INPS on 2,625.10 and no TFR on the 984.41: the quota is
    1,640.69 / 13.5 less 0.50% of 2,625.
    """
    award = BonusEvent(
        date(2026, 3, 10),
        _D("984.41"),
        kind="bilateral_income_support",
        support_contributions_due=True,
    )
    result = run("regular", 3, ccnl="agenzie-viaggio-fiavet", events=(award,))
    assert result.recovered_advances == _D("984.41")
    assert result.period_employer_cost == _cost("1640.69", "790.48", "108.40")


def test_a_sick_pay_stated_in_one_sum_stays_in_the_cost() -> None:
    """The event does not say which part of the 500.00 INPS gives back."""
    event = SickLeaveEvent(_MARCH[0], _D(500), sick_days=10)
    result = commercio_run(event)
    assert result.recovered_advances == 0
    assert result.period_employer_cost == _cost("2323.00", "699.53", "123.42")


def test_a_credit_of_the_withholding_agent_was_never_a_cost() -> None:
    """20 hours of 40: the 129.30 paid for the Treasury are out of the gross.

    The employer offsets them in the F24 (D.L. 3/2020 art. 1 c. 4, L. 207/2024
    art. 1 c. 8): 911.50 of pay, 274.63 of INPS and 62.96 of TFR are the cost.
    """
    result = commercio_run(
        weekly_hours=WeeklyHours(_D(20)), full_time_weekly_hours=WeeklyHours(_D(40))
    )
    credits_paid = [e.amount for e in result.ledger_entries if e.account == "credits"]
    assert sum(credits_paid) == _D("129.30")
    assert result.recovered_advances == 0
    assert result.period_employer_cost == _cost("911.50", "274.63", "62.96")


def test_the_part_of_the_extra_months_is_recovered_once() -> None:
    """Autoscuole art. 23 D c. 5: June is sick, the 14th pays less 63.61.

    INPS gives back the whole 890.47 with June, its part of the 14th included.
    June costs 205.89 + 460.94 of pay, 196.85 + 1.50 of contributions, 14.99 to
    the pension fund and 108.50 of TFR; the 14th 251.64 - 63.61, 55.48 and 17.70.
    """
    base = InpsSicknessBase(_D("1509.81"), _D(0))
    illness = SicknessEpisode("S1", date(2026, 6, 1), date(2026, 6, 30), inps_base=base)
    may = autoscuole_run(PayrollRun.regular(2026, 5), PeriodState.zero())
    june = autoscuole_run(PayrollRun.regular(2026, 6), may.closing_state, illness)
    fourteenth = autoscuole_run(PayrollRun.fourteenth(2026, 6), june.closing_state)
    assert june.recovered_advances == _D("890.47")
    assert june.period_employer_cost == _cost("666.83", "198.35", "123.49")
    assert fourteenth.recovered_advances == 0
    assert fourteenth.period_employer_cost == _cost("188.03", "55.48", "17.70")
