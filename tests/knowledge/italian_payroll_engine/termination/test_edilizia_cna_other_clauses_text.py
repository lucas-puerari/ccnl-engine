"""Building crafts: fines, damages, advances and the end after a long suspension.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.

- Art. 88 A c) (p. 132): a fine "fino al massimo di 3 ore di retribuzione", 11.24 an
  hour at level 3 and 12.54 at level 5; art. 87: for an absence without a reason
  "3 ore della retribuzione base", 1,426.72 / 173 x 3 = 24.74;
- art. 60 (p. 90): the damages of an impiegato by at most 10% of the stipendio minimo
  a month, 164.60 of 1,646.04; arts. 32 and 88 F (pp. 61 and 133) for the operai;
- art. 12 (p. 35): the advance of a wage guarantee the INPS refuses is set off
  "sulle spettanze dovute all'operaio a qualsiasi titolo", at the end too; after a
  suspension of over two weeks for another reason the operaio leaves "con diritto
  alla corresponsione dell'indennità sostitutiva del preavviso";
- art. 91 (p. 134): up to eight hours a month for a union body at the "normale
  retribuzione", ordinary hours of an operaio;
- art. 24 (p. 48): with the night away "l'operaio non ha diritto alla diaria", board
  and lodging are refunded; the pay of the province of the site, when higher, is an
  "indennità territoriale temporanea": its ITS, 0.30 an hour more here, in the 4.95%
  and in the 18.5% as any ITS;
- art. 16 (p. 37): the profit of a cottimo, 8% of the minimo, 5% for a concottimista;
- art. 84 (p. 130): the cost of the territorial safety representative is set locally.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import (
    BilateralFundEvent,
    DisciplinaryFineEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import (
    PersonalWithholding,
    PersonalWithholdingKind,
    SecondLevelAgreement,
    SecondLevelElement,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID = "edilizia-artigianato-cna"
_THIRD, _FIFTH = f"{_ID} 3 operaio", f"{_ID} 5 impiegato"


@pytest.mark.parametrize(
    ("worker", "hours", "absence", "withheld"),
    [
        (_THIRD, 173, False, "33.72"),
        (_THIRD, 173, True, "24.74"),
        (_FIFTH, None, False, "37.61"),
        (_FIFTH, None, True, "28.54"),
    ],
    ids=["operaio", "operaio_absent", "impiegato", "impiegato_absent"],
)
def test_the_most_of_a_fine(
    worker: str, hours: int | None, absence: bool, withheld: str
) -> None:
    """Fifty euro are cut to three hours, off the net alone."""
    fine = DisciplinaryFineEvent(
        date(2026, 3, 10), Decimal(50), unjustified_absence=absence
    )
    plain = building_payslip(worker, hours=hours)
    fined = building_payslip(worker, hours=hours, events=(fine,))
    assert fined.period_gross == plain.period_gross
    assert amounts(fined, "disciplinary_fine") == [Decimal(withheld)]


def _owed(total: str, installment: str) -> PersonalWithholding:
    return PersonalWithholding(
        "sum",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal(total),
        Decimal(installment),
        whole_at_end=True,
    )


@pytest.mark.parametrize(
    ("worker", "hours", "ended", "withheld"),
    [
        (_FIFTH, None, None, "164.60"),
        (_THIRD, 173, None, "164.60"),
        (_THIRD, 173, date(2026, 3, 31), "400.00"),
    ],
    ids=["damage_impiegato", "operaio_a_month", "operaio_at_the_end"],
)
def test_the_sums_taken_back(
    worker: str, hours: int | None, ended: date | None, withheld: str
) -> None:
    """400.00 of a damage or of an advance refused: by the month, whole at the end."""
    result = building_payslip(
        worker, hours=hours, ended=ended, withholdings=(_owed("400.00", "164.60"),)
    )
    assert amounts(result, "personal_withholding") == [Decimal(withheld)]


def test_the_end_after_a_long_suspension() -> None:
    """The caller states the reason: the notice of a dismissal, seven working days."""
    worker = Leaver(_ID, "3", date(2025, 5, 1), WorkerCategory.OPERAIO)
    result = terminate(
        worker, date(2026, 6, 10), TerminationCause.RESIGNATION, just_cause=True
    )
    assert decision(result, "notice_indemnity_due").amount == Decimal("622.01")


def test_the_hours_of_a_union_body_are_ordinary() -> None:
    """Eight hours of permit and 165 of work are the pay of 173."""
    permit = building_payslip(_THIRD, hours=165 + 8)
    assert permit.period_gross == Decimal("2410.91")


@pytest.mark.parametrize(
    ("hours", "pay"),
    [(8, "111.51"), (6, "83.62"), (2, "27.88")],
    ids=["first_entry", "safety_update", "short_stop"],
)
def test_paid_hours_move_the_pay(hours: int, pay: str) -> None:
    """Arts. 83, 40 and 11: 11.3000 an hour, with the 23.45% of 11.2403: 13.936.

    The month rounds each of the three on its own, a cent or two apart.
    """
    whole = building_payslip(_THIRD, hours=173)
    without = building_payslip(_THIRD, hours=173 - hours)
    assert whole.period_gross - without.period_gross == Decimal(pay)


@pytest.mark.parametrize("role", ["", " armamento_ferroviario"], ids=["site", "rail"])
def test_a_night_away_pays_the_expenses_alone(role: str) -> None:
    """90.00 of board and lodging refunded, no diaria."""
    night = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="both",
        overnight=True,
        documented_expenses=Decimal(90),
        worked_hours=Decimal(8),
    )
    plain = building_payslip(_THIRD + role, hours=173)
    paid = building_payslip(_THIRD + role, hours=173, events=(night,))
    assert paid.period_gross == plain.period_gross


def test_the_pay_of_the_province_of_the_site() -> None:
    """The employer states the higher ITS: 0.30 x 173 = 51.90, and 23.45% of it."""

    def month(hourly: str) -> Decimal:
        its = SecondLevelElement(
            code="its",
            monthly=Decimal(hourly) * 173,
            agreement=SecondLevelAgreement.TERRITORIAL,
            valid_from=date(2025, 1, 1),
        )
        return building_payslip(_THIRD, hours=173, elements=(its,)).period_gross

    assert month("1.10") - month("0.80") == Decimal("64.07")


def test_the_safety_representative_costs_the_firm_alone() -> None:
    """5.10 of the local agreement."""
    local = BilateralFundEvent(date(2026, 3, 31), Decimal(0), Decimal("5.10"))
    plain = building_payslip(_THIRD, hours=173)
    paid = building_payslip(_THIRD, hours=173, events=(local,))
    assert paid.period_gross == plain.period_gross
    charged = {i.item_id: i.amount for i in paid.pay_items}
    for item in plain.pay_items:
        charged.pop(item.item_id)
    assert list(charged.values()) == [Decimal(0), Decimal("5.10")]
    assert paid.period_net == plain.period_net


def test_the_territorial_dues_are_half_of_the_worker() -> None:
    """Allegato E (p. 175): 3.60 withheld from the net, 3.60 of the firm."""
    dues = BilateralFundEvent(
        date(2026, 3, 31),
        Decimal("3.60"),
        Decimal("3.60"),
        in_cassa_edile_share=False,
        fund="adesione_territoriale",
    )
    plain = building_payslip(_THIRD, hours=173)
    paid = building_payslip(_THIRD, hours=173, events=(dues,))
    assert paid.period_gross == plain.period_gross
    assert plain.period_net - paid.period_net == Decimal("3.60")
    assert paid.period_employer_cost - plain.period_employer_cost == Decimal("3.60")


def test_the_union_contribution_the_firm_states() -> None:
    """4.65 for one employee, 7,500 and 1,500 lire: firm cost, the net is the same.

    The amount is of the accord of 21 July 1988 (CCNL 15 June 2000, CNEL 4845);
    art. 91 and the Allegato G in force give none, so the engine posts none.
    """
    stated = BilateralFundEvent(
        date(2026, 3, 31),
        Decimal(0),
        Decimal("4.65"),
        in_cassa_edile_share=False,
        fund="rappresentanza_sindacale",
    )
    plain = building_payslip(_THIRD, hours=173)
    paid = building_payslip(_THIRD, hours=173, events=(stated,))
    assert paid.period_gross == plain.period_gross
    assert paid.period_net == plain.period_net
    cost = paid.period_employer_cost - plain.period_employer_cost
    assert cost == Decimal("4.65")


@pytest.mark.parametrize(
    ("role", "profit", "least"),
    [
        ("", "114.13", "114.14"),
        ("", "114.14", None),
        (" concottimista", "71.33", "71.34"),
        (" concottimista", "71.34", None),
    ],
    ids=["under_8", "at_8", "helper_under_5", "helper_at_5"],
)
def test_a_profit_under_the_minimum_is_said(
    role: str, profit: str, least: str | None
) -> None:
    """Art. 16 (p. 37): 8% of 1,426.72, 5% for a concottimista."""
    result = building_payslip(
        _THIRD + role,
        hours=173,
        individual=(
            IndividualElement("utile_cottimo", Decimal(profit), extra_months=False),
        ),
    )
    said = [n.message for n in result.notices if n.code == "piecework_below_minimum"]
    assert len(said) == (0 if least is None else 1)
    assert all(f"guarantees {least} at full time" in m for m in said)


def test_the_premio_di_produzione_of_the_place() -> None:
    """Art. 50 (p. 85): 200.00 of the place, in the month and in the tredicesima."""
    premio = SecondLevelElement(
        code="premio_produzione",
        monthly=Decimal(200),
        agreement=SecondLevelAgreement.TERRITORIAL,
        valid_from=date(2025, 1, 1),
    )
    for run in (None, PayrollRun.thirteenth(2026, 12)):
        month = 3 if run is None else 12
        plain = building_payslip(_FIFTH, month, run=run)
        paid = building_payslip(_FIFTH, month, run=run, elements=(premio,))
        assert paid.period_gross - plain.period_gross == Decimal(200)
