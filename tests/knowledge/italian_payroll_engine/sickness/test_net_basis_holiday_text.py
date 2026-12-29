"""The holiday falling in a sickness, where the ordinary days are net.

Confesercenti, art. 191 (p. 145), and Sport, art. 107 (p. 85), bring the day
to "il 100% [...] della retribuzione di fatto"; the ordinary days of arts. 187
and 103 are a share of the "retribuzione giornaliera netta".  So the INPS
share of the holiday is taken as it is, not divided by one less the 9.757% the
worker pays (9.19 + 0.30 + 0.267).

Sick from 1 to 10 April 2026: three days of carenza, then the INPS pays half
of six days, Easter Monday 6 April among them.  Each step is to the cent.

Confesercenti V, 1,658.01 / 26 = 63.77 a day, INPS 31.89:
- 4 April, 75%: 47.83 - 31.89 / 0.90243 = 12.49;
- 6 April, 100%: 63.77 - 31.89 = 31.88 (28.43 on the net reading);
- 7 to 10 April, 75%: 191.31 - 127.54 / 0.90243 = 49.98;
- 94.35 in all, 90.90 on the net reading.

Sport III, 1,603.71 / 26 = 61.68 a day, INPS 30.84:
- 4 April: 46.26 - 30.84 / 0.90243 = 12.09;
- 6 April: 61.69 - 30.85 = 30.84 (27.50 on the net reading);
- 7 to 10 April: 185.04 - 123.36 / 0.90243 = 48.34;
- 91.27 in all, 87.93 on the net reading.

Sick from 1 to 5 June 2026 the holiday of the 2nd is in the carenza, already
paid whole.  The integration is that of the 4th and the 5th: 95.66 - 63.77 /
0.90243 = 25.00, and 92.53 - 61.69 / 0.90243 = 24.17.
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
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_HIRED = date(2024, 1, 1)
_CONFESERCENTI = ("terziario-confesercenti", "V")
_SPORT = ("impianti-sportivi-sport", "III")
_EASTER = SicknessEpisode("s", date(2026, 4, 1), date(2026, 4, 10))
_REPUBLIC_DAY = SicknessEpisode("s", date(2026, 6, 1), date(2026, 6, 5))


def _integration(bundle: tuple[str, str], sickness: SicknessEpisode) -> Decimal:
    month = sickness.started_on.month
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=bundle[0],
                level_code=bundle[1],
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(sickness,)),
        )
    )
    (amount,) = (i.amount for i in result.pay_items if i.item_id.endswith("_intg"))
    return amount


@pytest.mark.census("terziario-confesercenti", "impianti-sportivi-sport")
@pytest.mark.parametrize(
    ("bundle", "sickness", "amount"),
    [
        pytest.param(_CONFESERCENTI, _EASTER, "94.35", id="confesercenti-paid-by-inps"),
        pytest.param(_SPORT, _EASTER, "91.27", id="sport-paid-by-inps"),
        pytest.param(
            _CONFESERCENTI, _REPUBLIC_DAY, "25.00", id="confesercenti-carenza"
        ),
        pytest.param(_SPORT, _REPUBLIC_DAY, "24.17", id="sport-carenza"),
    ],
)
def test_the_holiday_reaches_the_gross_pay(
    bundle: tuple[str, str], sickness: SicknessEpisode, amount: str
) -> None:
    """The gross pay of the day less what the INPS pays."""
    assert _integration(bundle, sickness) == Decimal(amount)
