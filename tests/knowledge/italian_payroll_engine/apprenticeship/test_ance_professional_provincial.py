"""Edilizia ANCE professionalising apprentices take the provincial elements.

Art. 92 (ANCE text of 4 April 2019, sha256 2c1dd751…, p. 7): the
percentages apply to "minimo di paga base o stipendio mensile, ex indennità
di contingenza, indennità territoriale di settore per gli operai o premio di
produzione per gli impiegati, EDR, eventuale elemento variabile della
retribuzione"; first semester at 72%.  The mensa and trasporto indemnities
are not in the list and are paid whole.

January 2026, 168 hours, level 2:

- Milano (Cassa Edile paghe gennaio 2026): ITS 1.35 x 0.72 = 0.972 an hour,
  x 168 = 163.296 -> 163.30 (226.80 for a qualified worker); EVR 0.29 x
  0.72 x 168 = 35.0784 -> 35.08 (48.72).  Riposi annui 4.95% and Cassa
  Edile 18.5% of minimo 5.20 x 168 = 873.60 + contingenza 361.20 + ITS 163.30 =
  1398.10: 69.21 and 258.65.  Mensa 10.00 and trasporto 4.82 a day on 21
  days: 210.00 and 101.22, as before.
- Napoli: ITS 1.29 x 0.72 x 168 = 156.0384 -> 156.04 (216.72).
- Roma: the hourly mensa 1.00 and trasporto 0.39 are not reduced: 168.00
  and 65.52 on the 168 hours, as for a qualified worker.
- Impiegati, Milano, level 5: premio di produzione 288.74 x 0.72 = 207.89,
  EVR 64.04 x 0.72 = 46.11; the monthly mensa 160.78 and trasporto 90.56
  whole (reduced to 115.76 and 65.20 before).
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
)
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    NoPensionFund,
    PeriodState,
    Permanent,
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
_APPRENTICE = Apprentice(0, track="standard")


def _run(
    contract: Apprentice | Permanent,
    province: str = "IT-MI",
    *,
    ccnl_id: str = "edilizia-ance",
    level: str = "2",
    category: WorkerCategory = WorkerCategory.OPERAIO,
    roles: frozenset[str] = frozenset(),
) -> dict[str, Decimal]:
    hours = (
        ContributableHours(Decimal(168)) if category is WorkerCategory.OPERAIO else None
    )
    result = _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                seniority=new_hire(2026),
                roles=roles,
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                contract_type=contract,
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                ordinary_hours_worked=hours,
                presence_days=21,
                work_province=province,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )
    return {i.item_id.removesuffix(f"_{_RUN}"): i.amount for i in result.pay_items}


@pytest.mark.census("edilizia-ance")
def test_the_apprentice_takes_the_percentage_on_the_hourly_its_and_evr() -> None:
    """Milano at 72%: ITS 163.30, EVR 35.08, riposi and Cassa on 1398.10."""
    pay = _run(_APPRENTICE)
    assert pay["allowance_its"] == Decimal("163.30")
    assert pay["allowance_evr"] == Decimal("35.08")
    assert pay["base_salary"] == Decimal("873.60")
    assert pay["riposi_annui"] == Decimal("69.21")
    assert pay["cassa_edile"] == Decimal("258.65")
    assert pay["allowance_mensa"] == Decimal("210.00")
    assert pay["allowance_trasporto"] == Decimal("101.22")


@pytest.mark.parametrize("track", ["standard", "lavorazioni_artistiche"])
def test_caposquadra_is_not_discounted_by_apprenticeship(track: str) -> None:
    """Milano level 2, 168 hours: 10% x (1212.72 + 501.50 + 226.80) = 194.10.

    The 10% is on the Art. 24 point 3 elements of the level for the hours
    worked, the provincial indennità territoriale di settore whole (1.35 an
    hour x 168), not on the apprentice's reduced ones.
    """
    pay = _run(Apprentice(0, track=track), roles=frozenset({"caposquadra"}))
    assert pay["allowance_CAPOSQUADRA"] == Decimal("194.10")
    assert pay["allowance_its"] == Decimal("163.30")


def test_the_qualified_worker_keeps_the_whole_rates() -> None:
    """Milano, permanent level 2: ITS 226.80 and EVR 48.72."""
    pay = _run(Permanent())
    assert pay["allowance_its"] == Decimal("226.80")
    assert pay["allowance_evr"] == Decimal("48.72")


def test_another_province_takes_its_own_rate() -> None:
    """Napoli: 1.29 x 0.72 x 168 = 156.04."""
    assert _run(_APPRENTICE, "IT-NA")["allowance_its"] == Decimal("156.04")


@pytest.mark.parametrize("contract", [_APPRENTICE, Permanent()])
def test_an_hourly_mensa_and_trasporto_are_not_reduced(
    contract: Apprentice | Permanent,
) -> None:
    """Roma: mensa 168.00 and trasporto 65.52, apprentice or not."""
    pay = _run(contract, "IT-RM")
    assert pay["allowance_mensa"] == Decimal("168.00")
    assert pay["allowance_trasporto"] == Decimal("65.52")


@pytest.mark.parametrize(
    ("role", "allowance"),
    [
        ("cash_handler_with_error_liability", "cash_handling"),
        ("direttivo_senza_limitazione_orario", "direttivo"),
        ("lavori_galleria", "galleria"),
        ("cassone_fino_10_metri", "cassone_0_10"),
    ],
)
def test_impiegati_role_allowances_are_whole(role: str, allowance: str) -> None:
    """The role supplement is unchanged while the Art. 92 base is reduced."""
    apprentice = _run(
        _APPRENTICE,
        ccnl_id="edilizia-ance-impiegati",
        level="5",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({role}),
    )
    permanent = _run(
        Permanent(),
        ccnl_id="edilizia-ance-impiegati",
        level="5",
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({role}),
    )
    assert (
        apprentice[f"allowance_{allowance.upper()}"]
        == permanent[f"allowance_{allowance.upper()}"]
    )


def test_the_impiegato_keeps_the_monthly_mensa_and_trasporto_whole() -> None:
    """Premio 207.89 and EVR 46.11 reduced; mensa 160.78 and trasporto 90.56."""
    pay = _run(
        _APPRENTICE,
        ccnl_id="edilizia-ance-impiegati",
        level="5",
        category=WorkerCategory.IMPIEGATO,
    )
    assert pay["allowance_premio_produzione"] == Decimal("207.89")
    assert pay["allowance_evr"] == Decimal("46.11")
    assert pay["allowance_mensa"] == Decimal("160.78")
    assert pay["allowance_trasporto"] == Decimal("90.56")
