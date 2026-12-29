"""School allowances, authorized hours and credited service."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.variable_pay.inputs import BonusEvent
from tests.knowledge.italian_payroll_engine.compensation.test_istruzione_school_progression_ratei_group_text import (  # noqa: E501
    _pay,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    march_run,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def test_fund_authorized_dsga_hours_up_to_annual_limit() -> None:
    """2007 Art. 89 p. 80: school fund may approve at most 100 hours a year.

    2024 Table E1.7 p. 255 sets a weekday hour for the ATA functionary
    area at EUR 20.35. A school-approved 100-hour allocation costs 2,035.
    The school, not the payroll, controls annual authorizations.
    """
    result = commercio_run(
        OvertimeEvent(date(2026, 3, 10), Decimal(100), kind=OvertimeKind.WEEKDAY),
        ccnl_id=_ID,
        level_code="FUNZIONARIO_ED_ESPERTO",
        roles=frozenset({"dsga"}),
        category=WorkerCategory.QUADRO,
    )
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("2035.00")


def test_overseas_bereavement_keeps_assigned_personal_allowance() -> None:
    """2007 Art. 124 p. 104: three bereavement days pay 'per intero'.

    The assigning authority specifies a EUR 200 monthly personal allowance;
    full pay leaves all EUR 200 due in the leave month.
    """
    result = march_run(
        _ID,
        "DOCENTE_SECONDARIA",
        WorkerCategory.IMPIEGATO,
        roles=frozenset({"overseas_school"}),
        elements=(
            IndividualElement(
                code="overseas_personal", monthly=Decimal(200), extra_months=False
            ),
        ),
    )
    assert sum(
        (i.amount for i in result.pay_items if "overseas_personal" in i.item_id),
        Decimal(0),
    ) == Decimal("200.00")


def test_overseas_personal_leave_pays_half_the_assigned_allowance() -> None:
    """2007 Art. 124 p. 104: personal leave pays 'misura del 50%'.

    The assigning authority reports EUR 200 monthly; it reports the EUR 100
    due for the permitted leave period, rather than a national fixed amount.
    """
    result = commercio_run(
        BonusEvent(date(2026, 3, 10), Decimal("100.00")),
        ccnl_id=_ID,
        level_code="DOCENTE_SECONDARIA",
        roles=frozenset({"overseas_school"}),
        category=WorkerCategory.IMPIEGATO,
    )
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("100.00")


def test_school_delayed_step_uses_credited_seniority() -> None:
    """2007 Art. 79 p. 72: an ATA suspension can defer a step one year.

    2027 Table A2 p. 15: assistant 0-8 = 20,606.44 / 12 = 1,717.20;
    9-14 = 22,623.52 / 12 = 1,885.29. The school records credited
    service from 2019 after choosing a one-year delay on a 2018 hire.
    """
    normal = _pay(PayrollRun.regular(2027, 3), date(2018, 1, 1))
    delayed = _pay(
        PayrollRun.regular(2027, 3), date(2018, 1, 1), service=date(2019, 1, 1)
    )

    def salary(result: PeriodResult) -> Decimal:
        return sum(
            (
                i.amount
                for i in result.pay_items
                if i.item_id.startswith(("base_salary", "seniority"))
            ),
            Decimal(0),
        )

    assert salary(normal) == Decimal("1885.29")
    assert salary(delayed) == Decimal("1717.20")
