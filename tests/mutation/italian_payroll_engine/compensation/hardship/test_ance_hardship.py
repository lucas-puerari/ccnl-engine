"""Edilizia ANCE Art. 20: the percentages of the hours worked in hardship.

Level 2 operaio, March 2026, 160 hours.  The Art. 24 point 3 hour is the
minimo and the ex contingenza over 173, (1,307.31 + 516.43) / 173 =
10.541850, plus the indennità territoriale di settore of the province:
Milano 1.35, so 11.891850; Genova and Roma carry none in the bundle.

Eight hours in water under the rain in Milano: 8 x 11.891850 x 16% =
15.22 and 8 x 11.891850 x 4% = 3.81, the pneumatic hammer (5%) absorbed.
Genova is in situazione extra: 28% and 5%, 23.61 and 4.22.
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.inputs import (
    ContributableHours,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.support import ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 10)
_EIGHT = Decimal(8)


def _run(
    *events: WorkEvent,
    province: str | None = "IT-MI",
    roles: frozenset[str] = frozenset(),
    ccnl_id: str = "edilizia-ance",
) -> PeriodResult:
    impiegato = ccnl_id == "edilizia-ance-impiegati"
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="2",
                category=WorkerCategory.IMPIEGATO
                if impiegato
                else WorkerCategory.OPERAIO,
                seniority=SeniorityFact.since(
                    date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS
                ),
                roles=roles,
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(
                provincial_pay_element=False, headcount=Headcount(10)
            ),
            facts=PeriodFacts(
                ordinary_hours_worked=None
                if impiegato
                else ContributableHours(Decimal(160)),
                work_province=province,
                presence_days=20,
                events=events,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _shares(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix("2026-03-regular_evt0_"): i.amount
        for i in result.pay_items
        if i.item_id.startswith("2026-03-regular_evt0_")
    }


def _tfr_base(result: PeriodResult) -> Decimal:
    (decision,) = [
        d
        for d in result.decisions
        if d.capability == "tfr" and d.reason_code == "accrued"
    ]
    return Decimal(decision.inputs["base"])


def _amount(result: PeriodResult, prefix: str) -> Decimal:
    (amount,) = [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]
    return amount


def _event(*conditions: str, **kwargs: object) -> HardshipWorkEvent:
    return HardshipWorkEvent(_DAY, _EIGHT, conditions, **kwargs)  # type: ignore[arg-type]


def test_the_highest_share_absorbs_the_lower_and_the_rain_adds() -> None:
    """Water (16%) absorbs the hammer (5%), the rain (4%) adds on top."""
    result = _run(_event("pioggia_neve", "martelli_pneumatici", "lavori_in_acqua"))

    assert _shares(result) == {
        "lavori_in_acqua": Decimal("15.22"),
        "pioggia_neve": Decimal("3.81"),
    }
    (decision,) = [d for d in result.decisions if d.capability == "hardship_allowance"]
    assert decision.reason_code == "hardship_allowance_paid"
    assert decision.amount == Decimal("19.03")
    assert decision.inputs["conditions"] == "lavori_in_acqua,pioggia_neve"
    assert decision.inputs["rates"] == "0.16,0.04"
    assert decision.rule.endswith(":hourly_pay.hardship")


def test_a_province_in_situazione_extra_takes_the_extra_column() -> None:
    """Genova: 28% and 5% on the hour without an indennità territoriale."""
    result = _run(_event("lavori_in_acqua", "pioggia_neve"), province="IT-GE")

    assert _shares(result) == {
        "lavori_in_acqua": Decimal("23.61"),
        "pioggia_neve": Decimal("4.22"),
    }


def test_two_blocks_of_hours_are_both_paid() -> None:
    """Conditions on different hours are separate events, each paid."""
    result = _run(_event("martelli_pneumatici"), _event("lavori_in_acqua"))
    amounts = sorted(i.amount for i in result.pay_items if "_evt" in i.item_id)

    assert amounts == [Decimal("4.76"), Decimal("15.22")]


def test_columns_that_differ_need_the_province() -> None:
    """Without the province the column of water cannot be chosen."""
    with pytest.raises(MissingRequiredFactError, match="work province"):
        _run(_event("lavori_in_acqua"), province=None)


def test_equal_columns_need_no_province() -> None:
    """The moulds pay 10% in both columns: 8 x 10.541850 x 10% = 8.43."""
    result = _run(_event("pulizia_stampi"), province=None)

    assert _shares(result) == {"pulizia_stampi": Decimal("8.43")}


def test_a_gallery_takes_the_local_rate_up_to_its_cap() -> None:
    """The gallery front at the local 40%, in the TFR base; at most 46%."""
    plain = _run()
    result = _run(
        _event("galleria_fronte", local_rates={"galleria_fronte": Decimal("0.40")})
    )

    assert _shares(result) == {"galleria_fronte": Decimal("38.05")}
    assert _tfr_base(result) - _tfr_base(plain) == Decimal("38.05")
    with pytest.raises(InvalidInputError, match=r"at most 0\.46"):
        _run(
            _event("galleria_fronte", local_rates={"galleria_fronte": Decimal("0.47")})
        )


def test_a_local_rate_is_a_missing_fact_when_not_stated() -> None:
    """The territorial organisations set the gallery rate: it is asked."""
    with pytest.raises(MissingRequiredFactError, match="galleria_fronte"):
        _run(_event("galleria_fronte"))


def test_a_condition_of_the_ccnl_takes_no_local_rate() -> None:
    """Water has the CCNL rate: a local one is rejected."""
    with pytest.raises(InvalidInputError, match="rate of the CCNL"):
        _run(_event("lavori_in_acqua", local_rates={"lavori_in_acqua": Decimal("0.2")}))


def test_the_further_gallery_allowance_adds_to_the_gallery() -> None:
    """The exceptional 20% adds to the 46%: 8 x 11.891850 x 20% = 19.03."""
    result = _run(
        _event(
            "galleria_fronte",
            "galleria_eccezionale",
            local_rates={
                "galleria_fronte": Decimal("0.46"),
                "galleria_eccezionale": Decimal("0.20"),
            },
        )
    )

    assert _shares(result) == {
        "galleria_fronte": Decimal("43.76"),
        "galleria_eccezionale": Decimal("19.03"),
    }


def test_group_a_is_out_of_the_tfr_and_group_c_in() -> None:
    """Art. 33: the caissons enter the TFR base, the water does not."""
    plain = _tfr_base(_run())
    water = _run(_event("lavori_in_acqua"))
    caisson = _run(_event("cassoni_fino_10"))

    assert _tfr_base(water) == plain
    assert _shares(caisson) == {"cassoni_fino_10": Decimal("51.37")}
    assert _tfr_base(caisson) - plain == Decimal("51.37")


def test_a_tie_takes_the_share_in_the_tfr_base() -> None:
    """A local 16% in the gallery ties with water: the gallery wins."""
    result = _run(
        _event(
            "lavori_in_acqua",
            "galleria_manutenzione",
            local_rates={"galleria_manutenzione": Decimal("0.16")},
        )
    )

    assert _shares(result) == {"galleria_manutenzione": Decimal("15.22")}


def test_the_percentages_have_no_incidence_on_the_cassa_edile() -> None:
    """Art. 18: the 4.95% and the 18.5% do not move."""
    plain = _run()
    result = _run(_event("cassoni_oltre_22"))

    for prefix in ("riposi_annui_", "cassa_edile_2026", "cassa_edile_accrual_"):
        assert _amount(result, prefix) == _amount(plain, prefix)


def test_the_caposquadra_maggiorazione_is_out_of_the_base() -> None:
    """Art. 24 point 4 adds it for Art. 17 and 18 only: the hour stays."""
    result = _run(_event("lavori_in_acqua"), roles=frozenset({"caposquadra"}))

    assert _shares(result) == {"lavori_in_acqua": Decimal("15.22")}


@pytest.mark.parametrize(
    ("dives", "hours", "amount"),
    [
        (1, Decimal("1.4"), "47.57"),
        (1, Decimal("1.5"), "95.13"),
        (2, Decimal("0.5"), "95.13"),
    ],
    ids=["single_short_half_day", "single_long_whole_day", "spread_whole_day"],
)
def test_a_day_of_dives_is_whole_or_half(
    dives: int, hours: Decimal, amount: str
) -> None:
    """100% on 8 hours, or on 4 for a single dive under an hour and a half."""
    result = _run(_event("palombaro", dives=dives, dive_hours=hours))
    (decision,) = [d for d in result.decisions if d.capability == "hardship_allowance"]

    assert _shares(result) == {"palombaro": Decimal(amount)}
    assert decision.inputs["paid_hours"] == ("4" if amount == "47.57" else "8")


def test_a_day_of_dives_needs_its_dives() -> None:
    """Whole or half depends on the dives: they are asked."""
    with pytest.raises(MissingRequiredFactError, match="dives"):
        _run(_event("palombaro", dive_hours=Decimal(2)))
    with pytest.raises(MissingRequiredFactError, match="dives"):
        _run(_event("palombaro", dives=1))


def test_a_day_of_dives_is_alone() -> None:
    """Another condition on a day of dives is rejected."""
    with pytest.raises(InvalidInputError, match="alone"):
        _run(_event("palombaro", "pioggia_neve", dives=1, dive_hours=Decimal(2)))


def test_an_unknown_condition_is_rejected() -> None:
    """A code the CCNL does not have."""
    with pytest.raises(InvalidInputError, match="no hardship condition"):
        _run(_event("lavori_in_aria"))


def test_a_ccnl_without_hardship_rejects_the_event() -> None:
    """The impiegati are paid no Art. 20 percentage."""
    with pytest.raises(InvalidInputError, match="pays no hardship"):
        _run(_event("lavori_in_acqua"), ccnl_id="edilizia-ance-impiegati")


@pytest.mark.parametrize(
    ("kwargs", "field"),
    [
        ({"event_date": datetime(2026, 3, 10, tzinfo=UTC)}, "event_date"),
        ({"hours": Decimal(0)}, "hours"),
        ({"hours": 8}, "hours"),
        ({"hours": Decimal(745)}, "hours"),
        ({"conditions": ()}, "conditions"),
        ({"conditions": ("a", "a")}, "conditions"),
        ({"conditions": ("Acqua",)}, "conditions"),
        ({"conditions": ("a-b",)}, "conditions"),
        ({"conditions": (1,)}, "conditions"),
        ({"conditions": "acqua"}, "conditions"),
        ({"local_rates": {"b": Decimal("0.1")}}, "local_rates"),
        ({"local_rates": {"a": Decimal(0)}}, "local_rates"),
        ({"local_rates": {"a": Decimal("2.01")}}, "local_rates"),
        ({"local_rates": {"a": 0.1}}, "local_rates"),
        ({"local_rates": {"a": Decimal("NaN")}}, "local_rates"),
        ({"local_rates": {"a": Decimal("Infinity")}}, "local_rates"),
        ({"local_rates": [("a", Decimal("0.1"))]}, "local_rates"),
        ({"dives": 0}, "dives"),
        ({"dives": True}, "dives"),
        ({"dive_hours": Decimal(0)}, "dive_hours"),
        ({"dive_hours": Decimal(25)}, "dive_hours"),
    ],
)
def test_the_event_rejects_invalid_fields(
    kwargs: dict[str, object], field: str
) -> None:
    """Every field is checked against its type and range."""
    values: dict[str, object] = {
        "event_date": _DAY,
        "hours": _EIGHT,
        "conditions": ("a",),
    } | kwargs
    with pytest.raises(InvalidInputError) as error:
        HardshipWorkEvent(**values)  # type: ignore[arg-type]

    assert (error.value.code, error.value.field, error.value.feature) == (
        "invalid_input",
        f"HardshipWorkEvent.{field}",
        "hardship_allowance",
    )


def test_the_event_keeps_its_valid_fields() -> None:
    """A list of conditions is stored as a tuple, the rates frozen."""
    rates = {"a": Decimal(2)}
    event = HardshipWorkEvent(
        _DAY,
        Decimal(744),
        ["a", "b"],  # type: ignore[arg-type]
        rates,
        dives=1,
        dive_hours=Decimal(24),
    )

    rates["a"] = Decimal(1)
    assert (event.hours, event.dives, event.dive_hours) == (
        Decimal(744),
        1,
        Decimal(24),
    )
    assert event.conditions == ("a", "b")
    assert event.local_rates == {"a": Decimal(2)}
    with pytest.raises(TypeError):
        event.local_rates["a"] = Decimal(1)  # type: ignore[index]
    plain = _event("a")
    assert (plain.local_rates, plain.dives, plain.dive_hours) == ({}, None, None)
