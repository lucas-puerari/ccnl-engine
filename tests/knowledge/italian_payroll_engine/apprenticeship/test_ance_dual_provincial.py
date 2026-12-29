"""Edilizia ANCE first-level apprentices in Milano take the provincial elements.

Art. 92 (ANCE text of 4 April 2019, sha256 2c1dd751…, pp. 5-6): the
percentages apply to "minimo di paga base [...], ex indennità di
contingenza, indennità territoriale di settore per gli operai [...], EDR,
eventuale elemento variabile della retribuzione"; the training at the
employer takes "il 10% di quella che gli sarebbe dovuta", the school hours
nothing.  First semester (65%), 40 school, 20 training and 100 work hours:
share (100 x 0.65 + 20 x 0.065) / 160 = 0.414375.

January 2026, 168 hours, Milano table (Cassa Edile paghe gennaio 2026):

- diploma_ifts, conventional level 2 whatever the destination: ITS 1.35 x
  168 x 0.414375 = 93.98, EVR 0.29 x 168 x 0.414375 = 20.19; minimo
  2.99 x 168 = 502.32, contingenza 1.24 x 168 = 208.32, EDR 3.36.
  Riposi annui 4.95% and Cassa Edile 18.5% of 502.32 + 208.32 + 93.98 =
  804.62: 39.83 and 148.85.  The apprentice to level 3 and the one to
  level 2 are paid the same.
- qualifica_altri, conventional level 1: ITS 1.16 x 168 x 0.414375 =
  80.75, EVR 0.25 x 168 x 0.414375 = 17.40.
- The mensa 10.00 and trasporto 4.82 a day stay on the 21 days at work;
  an hourly or monthly mensa or trasporto is paid on the hours at the
  employer, (100 + 20) / 160 = 0.75 (worker-favourable reading).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.employment.apprentice.inputs import (
    ApprenticeshipProgramme,
    DualHours,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    NoPensionFund,
    PeriodState,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER

_ENGINE = PayrollEngine.bundled()
_RUN = "2026-01-regular"
_HOURS = DualHours(Decimal(40), Decimal(20), Decimal(100))


def _run(level: str, track: str, province: str = "IT-MI") -> dict[str, Decimal]:
    result: PeriodResult = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="edilizia-ance",
                level_code=level,
                category=WorkerCategory.OPERAIO,
                seniority=new_hire(2026),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                contract_type=Apprentice(
                    0,
                    programme=(
                        ApprenticeshipProgramme.THIRD_LEVEL
                        if track.startswith("alta")
                        else ApprenticeshipProgramme.FIRST_LEVEL
                    ),
                    track=track,
                    hours=_HOURS,
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(Decimal(168)),
                presence_days=21,
                work_province=province,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )
    return {
        "gross": result.period_gross,
        **{i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in result.pay_items},
    }


@pytest.mark.census("edilizia-ance")
@pytest.mark.parametrize("level", ["2", "3"])
def test_the_diploma_apprentice_weighs_its_and_evr(level: str) -> None:
    """Level 2 amounts at the share: ITS 93.98, EVR 20.19, Cassa on 804.62."""
    pay = _run(level, "diploma_ifts")
    assert pay["allowance_its"] == Decimal("93.98")
    assert pay["allowance_evr"] == Decimal("20.19")
    assert pay["base_salary"] == Decimal("502.32")
    assert pay["riposi_annui"] == Decimal("39.83")
    assert pay["cassa_edile"] == Decimal("148.85")
    assert pay["allowance_mensa"] == Decimal("210.00")
    assert pay["allowance_trasporto"] == Decimal("101.22")


def test_the_destination_does_not_change_the_pay() -> None:
    """Conventional level 2 for both: the same gross, 1328.07."""
    assert _run("3", "diploma_ifts")["gross"] == Decimal("1328.07")
    assert _run("2", "diploma_ifts")["gross"] == Decimal("1328.07")


@pytest.mark.census("edilizia-ance")
def test_the_qualifica_apprentice_takes_the_level_one_amounts() -> None:
    """Conventional level 1: ITS 1.16 and EVR 0.25 at the share."""
    pay = _run("3", "qualifica_altri")
    assert pay["allowance_its"] == Decimal("80.75")
    assert pay["allowance_evr"] == Decimal("17.40")


@pytest.mark.census("edilizia-ance")
def test_the_higher_apprentice_of_the_first_semester() -> None:
    """Art. 92: 70% of the level, the training at the employer a tenth of it.

    (100 x 0.70 + 20 x 0.07) / 160 = 0.44625.  Level 3: 1,387.56 x 0.44625 / 173
    = 3.58, x 168 = 601.44, ITS 1.50 x 168 x 0.44625 = 112.46.
    """
    pay = _run("3", "alta_formazione_ricerca")
    assert pay["base_salary"] == Decimal("601.44")
    assert pay["allowance_its"] == Decimal("112.46")


def test_an_hourly_mensa_is_paid_on_the_hours_at_the_employer() -> None:
    """Roma: mensa 1.00 and trasporto 0.39 an hour on 168 x 120 / 160 hours.

    126.00 and 0.39 x 126 = 49.14: the school hours carry none.
    """
    pay = _run("3", "diploma_ifts", "IT-RM")
    assert pay["allowance_mensa"] == Decimal("126.00")
    assert pay["allowance_trasporto"] == Decimal("49.14")


def test_the_impiegato_weighs_the_premio_and_the_monthly_evr() -> None:
    """Impiegati, level 2 amounts of the Milano table at the same shares.

    Premio di produzione 215.94 x 0.414375 = 89.48, EVR 49.95 x 0.414375 =
    20.70; mensa 160.78 x 0.75 = 120.59 and trasporto 90.56 x 0.75 = 67.92.
    """
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id="edilizia-ance-impiegati",
                level_code="5",
                category=WorkerCategory.IMPIEGATO,
                seniority=new_hire(2026),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                contract_type=Apprentice(
                    0,
                    programme=ApprenticeshipProgramme.FIRST_LEVEL,
                    track="diploma_ifts",
                    hours=_HOURS,
                ),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(presence_days=21, work_province="IT-MI"),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )
    pay = {i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in result.pay_items}
    assert pay["allowance_premio_produzione"] == Decimal("89.48")
    assert pay["allowance_evr"] == Decimal("20.70")
    assert pay["allowance_mensa"] == Decimal("120.59")
    assert pay["allowance_trasporto"] == Decimal("67.92")
