"""Monthly rates from arts. 11, 15 and 16 of the Area Sanità renewal."""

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
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    WeeklyHours,
)

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"


@pytest.mark.parametrize(
    ("agreement", "roles", "allowance", "expected"),
    [
        pytest.param(
            _MEDICAL,
            {"direttore_sc"},
            "IND_DIREZIONE_STRUTTURA_COMPLESSA",
            "858.23",
            id=f"{_MEDICAL}-director",
        ),
        pytest.param(
            _HEALTH,
            {"direttore_sc"},
            "IND_DIREZIONE_STRUTTURA_COMPLESSA",
            "858.23",
            id=f"{_HEALTH}-director",
        ),
        pytest.param(
            _MEDICAL,
            set(),
            "SPECIFICITA_MEDICO_VETERINARIA",
            "728.15",
            id=f"{_MEDICAL}-specificity",
        ),
        pytest.param(
            _MEDICAL,
            {"ex_secondo_livello"},
            "SPECIFICITA_EX_SECONDO_LIVELLO",
            "1015.57",
            id=f"{_MEDICAL}-former-ii",
        ),
        pytest.param(
            _HEALTH,
            set(),
            "SPECIFICITA_SANITARIA",
            "124.19",
            id=f"{_HEALTH}-specificity",
        ),
    ],
)
def test_monthly_salary_and_allowance(
    agreement: str,
    roles: set[str],
    allowance: str,
    expected: str,
) -> None:
    """50,005.77 / 13 = 3,846.60 in March 2026.

    Art. 16: 11,157 / 13 = 858.23. Art. 15: 9,466 / 13 = 728.15,
    13,202.42 / 13 = 1,015.57, and 1,614.46 / 13 = 124.19.
    """
    run = PayrollRun.regular(2026, 3)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=agreement,
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2020, 1, 1), None),
                pension_fund=NoPensionFund(),
                roles=frozenset(roles),
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    items = {item.item_id: item.amount for item in result.pay_items}
    assert items["base_salary_2026-03-regular"] == Decimal("3846.60")
    # Art. 2(6) continues the 1% renewal advance in March: 3,846.60 / 100.
    assert items["allowance_ANTICIPAZIONE_2025_2027_2026-03-regular"] == Decimal(
        "38.47"
    )
    assert items[f"allowance_{allowance}_2026-03-regular"] == Decimal(expected)
    if allowance == "SPECIFICITA_EX_SECONDO_LIVELLO":
        assert "allowance_SPECIFICITA_MEDICO_VETERINARIA_2026-03-regular" not in items


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
def test_ordinary_medical_specificity_changes_in_january() -> None:
    """The signed rates before 2026 can be priced without unavailable tax data.

    Art. 90bis: 8,476.34 / 13 = 652.03 in March 2021. Art. 65:
    9,162.22 / 13 = 704.79 through the last day of December 2024.
    Art. 15: 9,466 / 13 = 728.15 from the following year.
    """
    level = load_ccnl(_MEDICAL).level_by_code("DIRIGENTE")
    rate = next(
        a.monthly
        for a in level.fixed_allowances
        if a.code == "SPECIFICITA_MEDICO_VETERINARIA"
    )
    assert rate.value_at(date(2021, 3, 1)) == Decimal("652.03")
    assert rate.value_at(date(2024, 12, 31)) == Decimal("704.79")
    assert rate.value_at(date(2025, 1, 1)) == Decimal("728.15")


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
def test_2019_former_second_level_specificity() -> None:
    """Art. 90bis(2): 11,273.82 / 13 = 867.22 in March 2020."""
    level = load_ccnl(_MEDICAL).level_by_code("DIRIGENTE")
    rate = next(
        a.monthly
        for a in level.fixed_allowances
        if a.code == "SPECIFICITA_EX_SECONDO_LIVELLO"
    )
    assert rate.value_at(date(2020, 3, 1)) == Decimal("867.22")


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_ordinary_salary_2020_and_2021(agreement: str) -> None:
    """Art. 85(3): 45,260.77 / 13 = 3,481.60, before retroactive increases.

    Art. 61: add 129 in 2020 (3,610.60) and 135 in 2021 (3,616.60).
    """
    rate = load_ccnl(agreement).level_by_code("DIRIGENTE").base_salary
    assert rate.value_at(date(2020, 1, 1)) == Decimal("3610.60")
    assert rate.value_at(date(2020, 12, 31)) == Decimal("3610.60")
    assert rate.value_at(date(2021, 1, 1)) == Decimal("3616.60")


@pytest.mark.census("dirigenza-sanitaria-medico-veterinaria-aran")
@pytest.mark.parametrize(
    ("level", "current", "historical", "advance", "spring"),
    [
        ("MEDICO_AD_ESAURIMENTO", "2195.85", "2061.85", "21.96", "13.18"),
        ("VETERINARIO_AD_ESAURIMENTO", "2803.58", "2631.58", "28.04", "16.82"),
        ("EX_MEDICO_CONDOTTO", "683.83", "641.83", "6.84", "4.10"),
    ],
)
def test_closed_nonexclusive_salary(
    level: str, current: str, historical: str, advance: str, spring: str
) -> None:
    """Art. 12: 28,546.03, 36,446.59 or 8,889.81 divided by thirteen.

    In 2020: 25,842.03 / 13 + 74; 32,988.59 / 13 + 94; and 8,044.81 / 13 + 23.
    The extra amounts are the Art. 62 retroactive increases on the Art. 86 bases.

    Art. 2(6), PDF p. 17, keeps the 2025-2027 advance of L. 207/2024 art. 1
    c. 128: 1% of these amounts from July 2025, 0.6% from April to June 2025.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_MEDICAL,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(1999, 1, 1), None),
                pension_fund=NoPensionFund(),
                roles=frozenset({"rapporto_non_esclusivo"}),
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    (base,) = (
        i.amount for i in result.pay_items if i.item_id == "base_salary_2026-03-regular"
    )
    assert base == Decimal(current)
    (paid,) = (
        i.amount
        for i in result.pay_items
        if i.item_id == "allowance_ANTICIPAZIONE_2025_2027_2026-03-regular"
    )
    assert paid == Decimal(advance)
    level_data = load_ccnl(_MEDICAL).level_by_code(level)
    assert level_data.base_salary.value_at(date(2020, 3, 1)) == Decimal(historical)
    (rate,) = (a.monthly for a in level_data.fixed_allowances)
    assert rate.value_at(date(2025, 6, 30)) == Decimal(spring)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_trainee_salary_uses_thirty_two_over_thirty_eight(agreement: str) -> None:
    """Arts. 27(2) and 86(4), (7): 3,846.60 x 32/38 gives 3,239.24."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=agreement,
                level_code="DIRIGENTE",
                contract_type=FixedTerm(term_ends_on=date(2026, 9, 30)),
                employment_period=EmploymentPeriod(date(2026, 3, 1), None),
                pension_fund=NoPensionFund(),
                full_time_weekly_hours=WeeklyHours(Decimal(38)),
                weekly_hours=WeeklyHours(Decimal(32)),
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    (base,) = (
        i.amount for i in result.pay_items if i.item_id == "base_salary_2026-03-regular"
    )
    assert base == Decimal("3239.24")


@pytest.mark.parametrize(
    ("agreement", "code", "day", "monthly"),
    [
        (_MEDICAL, "POSIZIONE_FISSA_SC_CHIRURGICA", "2022-01-01", "1426.15"),
        (_MEDICAL, "POSIZIONE_FISSA_SC_TERRITORIO", "2023-12-31", "1267.69"),
        *[
            (agreement, code, day, monthly)
            for agreement in (_MEDICAL, _HEALTH)
            for code, day, monthly in (
                ("POSIZIONE_FISSA_SC_MEDICA", "2022-01-01", "1346.92"),
                ("POSIZIONE_FISSA_SC_MEDICA_NON_ESCLUSIVO", "2023-12-31", "740.81"),
                ("POSIZIONE_FISSA_SS_DIPARTIMENTALE", "2022-01-01", "990.38"),
                ("POSIZIONE_FISSA_SS", "2022-01-01", "871.54"),
                ("POSIZIONE_FISSA_SS_NON_ESCLUSIVO", "2022-01-01", "479.35"),
                ("IND_DIREZIONE_STRUTTURA_COMPLESSA", "2020-03-01", "786.00"),
                ("IND_DIREZIONE_STRUTTURA_COMPLESSA", "2021-12-31", "786.00"),
                ("ANTICIPAZIONE_2022_2023", "2022-06-30", "10.44"),
                ("ANTICIPAZIONE_2022_2023", "2023-12-31", "17.41"),
                ("ANTICIPAZIONE_2022_2023", "2024-01-01", "0.00"),
            )
        ],
    ],
)
def test_amounts_due_before_2024(
    agreement: str, code: str, day: str, monthly: str
) -> None:
    """Dated values of the two earlier agreements and of the RGS table.

    2019-2021 Art. 69(3), PDF p. 103: 18,540 / 13 = 1,426.15; 17,510 / 13 =
    1,346.92; 16,480 / 13 = 1,267.69; 12,875 / 13 = 990.38; 11,330 / 13 =
    871.54. Art. 69(9), p. 105: 55%, 9,630.50 / 13 = 740.81 and 6,231.50 / 13 =
    479.35. 2016-2018 Art. 90(2), p. 109: 10,218 / 13 = 786. Advance of 2022:
    10.44 and 17.41 for every dirigente, absorbed from January 2024.
    """
    level = load_ccnl(agreement).level_by_code("DIRIGENTE")
    (rate,) = (a.monthly for a in level.fixed_allowances if a.code == code)
    assert rate.value_at(date.fromisoformat(day)) == Decimal(monthly)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_overtime_tariffs_from_2020_to_january_2024(agreement: str) -> None:
    """2016-2018 Art. 30(3), PDF p. 49: 27.65 by day, 31.12 and 35.75."""
    rules = load_ccnl(agreement).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    found = {
        band.code: band.rate.value_at(date(2024, 1, 31))
        for band in rules.time_supplements.overtime_bands
        if band.rate is not None
    }
    assert found["OT_DIURNO"] == Decimal("27.65")
    assert found["OT_NOTTURNO_O_FESTIVO"] == Decimal("31.12")
    assert found["OT_NOTTURNO_FESTIVO"] == Decimal("35.75")
