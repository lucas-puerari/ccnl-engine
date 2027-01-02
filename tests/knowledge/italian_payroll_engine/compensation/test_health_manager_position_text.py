"""The signed appointment, the fixed position and the Art. 17 floor."""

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
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_MEDICAL = "dirigenza-sanitaria-medico-veterinaria-aran"
_HEALTH = "dirigenza-sanitaria-area-sanita-aran"


def _march(
    agreement: str,
    roles: set[str],
    hired: int,
    hours: int = 38,
    position_variable: int = 0,
) -> dict[str, Decimal]:
    """Calculate the March 2026 payroll.

    Returns:
        The nonzero payroll lines keyed by item stem.
    """
    start = date(hired, 1, 1)
    individual = (
        (IndividualElement("posizione_variabile", Decimal(position_variable)),)
        if position_variable
        else ()
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=agreement,
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(start, None),
                seniority=SeniorityFact.since(start, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(roles),
                full_time_weekly_hours=WeeklyHours(Decimal(38)),
                weekly_hours=WeeklyHours(Decimal(hours)),
                individual_elements=individual,
            ),
            employer=EmployerProfile(headcount=Headcount(500)),
        )
    )
    return {
        item.item_id.removesuffix("_2026-03-regular"): item.amount
        for item in result.pay_items
        if item.amount
    }


@pytest.mark.parametrize(
    ("agreement", "role", "code", "monthly"),
    [
        (_MEDICAL, "incarico_sc_chirurgica", "SC_CHIRURGICA", "1654.31"),
        (_MEDICAL, "incarico_sc_medica", "SC_MEDICA", "1562.46"),
        (_MEDICAL, "incarico_sc_territorio", "SC_TERRITORIO", "1470.54"),
        (_HEALTH, "incarico_sc_medica", "SC_MEDICA", "1562.46"),
        *[
            (agreement, role, code, monthly)
            for agreement in (_MEDICAL, _HEALTH)
            for role, code, monthly in (
                ("incarico_ss_dipartimentale", "SS_DIPARTIMENTALE", "1148.85"),
                ("incarico_ss", "SS", "1011.00"),
                (
                    "incarico_altissima_dipartimentale",
                    "ALTISSIMA_DIPARTIMENTALE",
                    "1148.85",
                ),
                ("incarico_altissima", "ALTISSIMA", "1011.00"),
                ("incarico_alta_specializzazione", "ALTA_SPECIALIZZAZIONE", "618.00"),
                ("incarico_professionale", "PROFESSIONALE", "522.92"),
                ("incarico_professionale_iniziale", "PROFESSIONALE_INIZIALE", "193.15"),
            )
        ],
    ],
)
def test_fixed_position(
    agreement: str,
    role: str,
    code: str,
    monthly: str,
) -> None:
    """Art. 14(3), p. 20: divide each annual line by thirteen for March.

    Complex: 21,506 / 13 = 1,654.31; 20,312 / 13 = 1,562.46;
    19,117 / 13 = 1,470.54. Smaller structures: 14,935 / 13 = 1,148.85
    and 13,143 / 13 = 1,011. Professional: 8,034 / 13 = 618;
    6,798 / 13 = 522.92; 2,511 / 13 = 193.15.
    """
    pay = _march(agreement, {role}, 2024)
    positions = {
        key: value
        for key, value in pay.items()
        if key.startswith("allowance_POSIZIONE_")
    }
    assert positions == {f"allowance_POSIZIONE_FISSA_{code}": Decimal(monthly)}


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
def test_nonexclusive_position_keeps_only_reduced_fixed_pay(agreement: str) -> None:
    """Art. 14(9): 6,798 x 65% / 13 = 339.90; exclusivity is zero."""
    pay = _march(agreement, {"incarico_professionale", "rapporto_non_esclusivo"}, 2012)
    assert pay["allowance_POSIZIONE_FISSA_PROFESSIONALE_NON_ESCLUSIVO"] == Decimal(
        "339.90"
    )
    assert not any(
        key.startswith(("allowance_ESCLUSIVITA", "allowance_GARANZIA")) for key in pay
    )
    assert "allowance_POSIZIONE_FISSA_PROFESSIONALE" not in pay


@pytest.mark.census("dirigenza-sanitaria-area-sanita-aran")
def test_no_position_or_guarantee_without_appointment() -> None:
    """Art. 23(12): the employment alone is not a signed appointment."""
    pay = _march(_HEALTH, set(), 2005)
    assert pay["base_salary"] == Decimal("3846.60")
    assert not any(
        key.startswith(("allowance_POSIZIONE", "allowance_GARANZIA")) for key in pay
    )


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("hired", "floor", "top_up"),
    [
        (2020, "522.92", "329.77"),
        (2009, "584.62", "391.47"),
        (2005, "700.00", "506.85"),
    ],
)
def test_guaranteed_position(
    agreement: str, hired: int, floor: str, top_up: str
) -> None:
    """Art. 17(2): 6,798, 7,600 or 9,100 / 13, less 193.15 fixed.

    Art. 17(4): an existing 100 variable counts before the residual is paid.
    """
    roles = {"incarico_professionale_iniziale"}
    pay = _march(agreement, roles, hired, position_variable=100)
    residual = sum(
        value for key, value in pay.items() if key.startswith("allowance_GARANZIA_")
    )
    assert pay["allowance_posizione_variabile"] == Decimal(100)
    assert residual == Decimal(top_up) - 100
    assert pay[
        "allowance_POSIZIONE_FISSA_PROFESSIONALE_INIZIALE"
    ] + residual + 100 == Decimal(floor)


@pytest.mark.parametrize(
    ("agreement", "hired", "code", "monthly"),
    [
        (_MEDICAL, 2024, "FINO_5_ANNI", "246.11"),
        (_MEDICAL, 2019, "5_15_ANNI", "993.33"),
        (_MEDICAL, 2008, "OLTRE_15_ANNI", "1353.78"),
        (_MEDICAL, 2000, "STRUTTURA_COMPLESSA", "1804.70"),
        (_HEALTH, 2024, "FINO_5_ANNI", "166.86"),
        (_HEALTH, 2019, "5_15_ANNI", "565.09"),
        (_HEALTH, 2008, "OLTRE_15_ANNI", "1315.07"),
        (_HEALTH, 2000, "STRUTTURA_COMPLESSA", "1804.70"),
    ],
)
def test_exclusivity_is_paid_in_full_at_reduced_hours(
    agreement: str,
    hired: int,
    code: str,
    monthly: str,
) -> None:
    """Art. 64: 23,461.08 / 13 = 1,804.70 for a complex director.

    Other medical appointments: 3,199.37, 12,913.35 and 17,599.13 / 13.
    Other health appointments: 2,169.22, 7,346.16 and 17,095.93 / 13.
    Art. 87(10): at 19 / 38 hours, the tabellare is 1,923.30 but the
    exclusivity allowance retains its amount.
    """
    roles = {"direttore_sc"} if code == "STRUTTURA_COMPLESSA" else set()
    pay = _march(agreement, roles, hired, hours=19)
    assert pay["base_salary"] == Decimal("1923.30")
    exclusivity = {
        key: value
        for key, value in pay.items()
        if key.startswith("allowance_ESCLUSIVITA_")
    }
    assert exclusivity == {f"allowance_ESCLUSIVITA_{code}": Decimal(monthly)}


@pytest.mark.census(_HEALTH)
@pytest.mark.parametrize(
    ("hired", "director"), [(2024, False), (2019, False), (2008, False), (2000, True)]
)
def test_health_professions_have_no_exclusivity(hired: int, director: bool) -> None:
    """Art. 19(1), p. 30, and art. 64, p. 99 (CCNL of 23 January 2024).

    The managers of the health professions are outside the choice between an
    exclusive and a non-exclusive appointment, and the allowance is of the
    "dirigenti medici, veterinari e sanitari" only. At any length of service
    they keep tabellare 3,846.60, specificity 124.19 and the whole fixed
    position, 522.92 or 1,562.46 for a complex structure.
    """
    post = "incarico_sc_medica" if director else "incarico_professionale"
    roles = {"professioni_sanitarie", post} | ({"direttore_sc"} if director else set())
    pay = _march(_HEALTH, roles, hired)
    assert not any(key.startswith("allowance_ESCLUSIVITA") for key in pay)
    code = "SC_MEDICA" if director else "PROFESSIONALE"
    assert pay[f"allowance_POSIZIONE_FISSA_{code}"] == Decimal(
        "1562.46" if director else "522.92"
    )
    assert pay["base_salary"] == Decimal("3846.60")
    assert pay["allowance_SPECIFICITA_SANITARIA"] == Decimal("124.19")


@pytest.mark.parametrize(
    ("agreement", "code", "monthly"),
    [
        (_MEDICAL, "FINO_5_ANNI", "193.78"),
        (_MEDICAL, "5_15_ANNI", "782.15"),
        (_MEDICAL, "OLTRE_15_ANNI", "1065.97"),
        (_HEALTH, "FINO_5_ANNI", "131.39"),
        (_HEALTH, "5_15_ANNI", "444.95"),
        (_HEALTH, "OLTRE_15_ANNI", "1035.49"),
    ],
)
def test_2020_exclusivity_rates(agreement: str, code: str, monthly: str) -> None:
    """Art. 89 on p. 108: price March 2020, before the Art. 64 increase.

    Medical: 2,519.19, 10,167.99 and 13,857.58 divided by 13.
    Other health: 1,708.05, 5,784.38 and 13,461.36 divided by 13.
    """
    level = load_ccnl(agreement).level_by_code("DIRIGENTE")
    rate = next(
        a.monthly for a in level.fixed_allowances if a.code == f"ESCLUSIVITA_{code}"
    )
    assert rate.value_at(date(2020, 3, 1)) == Decimal(monthly)


@pytest.mark.parametrize("agreement", [_MEDICAL, _HEALTH])
@pytest.mark.parametrize(
    ("band", "monthly", "top_up"),
    [
        ("5_15", "384.62", "269.24"),
        ("15_20", "461.54", "346.16"),
        ("OLTRE_20", "538.46", "423.08"),
    ],
)
def test_2020_initial_position_and_guarantee(
    agreement: str,
    band: str,
    monthly: str,
    top_up: str,
) -> None:
    """Arts. 91-92: 1,500 / 13 = 115.38 fixed in March 2020.

    Floors of 5,000, 6,000 and 7,000 divided by thirteen yield 384.62,
    461.54 and 538.46. Subtract the rounded fixed amount from each.
    """
    level = load_ccnl(agreement).level_by_code("DIRIGENTE")
    rates = {line.code: line.monthly for line in level.fixed_allowances}
    month = date(2020, 3, 1)
    fixed = rates["POSIZIONE_FISSA_PROFESSIONALE_INIZIALE"].value_at(month)
    adjustment = rates[
        f"GARANZIA_POSIZIONE_PROFESSIONALE_INIZIALE_{band}_ANNI"
    ].value_at(month)
    assert fixed == Decimal("115.38")
    assert rates["POSIZIONE_FISSA_PROFESSIONALE_INIZIALE_NON_ESCLUSIVO"].value_at(
        month
    ) == Decimal("63.46")
    assert adjustment == Decimal(top_up)
    assert fixed + adjustment == Decimal(monthly)


@pytest.mark.census(
    "dirigenza-sanitaria-medico-veterinaria-aran",
    "dirigenza-sanitaria-area-sanita-aran",
)
@pytest.mark.parametrize(
    ("agreement", "hired", "roles", "hours", "code", "monthly"),
    [
        (_MEDICAL, 2024, {"specializzando"}, 32, "SPECIALIZZANDO_FINO_5", "207.25"),
        (_HEALTH, 2024, {"specializzando"}, 32, "SPECIALIZZANDO_FINO_5", "140.51"),
        (_MEDICAL, 2024, set(), 32, "FINO_5_ANNI", "246.11"),
        (_MEDICAL, 2021, {"first"}, 38, "TRATTENUTA_FINO_5", "246.11"),
        (_HEALTH, 2021, {"first"}, 38, "TRATTENUTA_FINO_5", "166.86"),
        (_MEDICAL, 2011, {"second"}, 38, "TRATTENUTA_5_15", "993.33"),
        (_HEALTH, 2011, {"second"}, 38, "TRATTENUTA_5_15", "565.09"),
        (_MEDICAL, 2016, {"former"}, 38, "EX_DIRETTORE_SC", "1353.78"),
        (_HEALTH, 2016, {"former"}, 38, "EX_DIRETTORE_SC", "1315.07"),
    ],
    ids=[
        "medical-trainee",
        "health-trainee",
        "medical-part-time",
        "medical-first-band-held",
        "health-first-band-held",
        "medical-second-band-held",
        "health-second-band-held",
        "medical-former-director",
        "health-former-director",
    ],
)
def test_exclusivity_of_trainees_and_after_a_negative_evaluation(
    agreement: str, hired: int, roles: set[str], hours: int, code: str, monthly: str
) -> None:
    """The one exclusivity line of the month, in the special cases.

    2019-2021 Art. 86(7), PDF p. 124: the whole pay of the trainee follows the
    hours, 246.11 x 32/38 = 207.25 and 166.86 x 32/38 = 140.51; Art. 87(10),
    p. 127, keeps it whole for a part-time dirigente. 2016-2018 Art. 62(3)-(4),
    p. 77: after five or fifteen years a negative evaluation delays the higher
    band (993.33, 1,353.78; 565.09, 1,315.07) by one year. Art. 62(2): the head
    of a complex structure who is not confirmed falls to the band just below,
    the one over fifteen years, after ten years of service too.
    """
    names = {
        "first": "esclusivita_trattenuta_fino_5",
        "second": "esclusivita_trattenuta_5_15",
        "former": "esclusivita_ex_direttore_sc",
    }
    pay = _march(agreement, {names.get(r, r) for r in roles}, hired, hours)
    lines = {k: v for k, v in pay.items() if k.startswith("allowance_ESCLUSIVITA")}
    assert lines == {f"allowance_ESCLUSIVITA_{code}": Decimal(monthly)}


@pytest.mark.parametrize(
    ("agreement", "post", "monthly", "before"),
    [
        (_MEDICAL, "SC_CHIRURGICA", "827.15", "600"),
        (_MEDICAL, "SC_MEDICA", "781.23", "600"),
        (_MEDICAL, "SC_TERRITORIO", "735.27", "600"),
        (_MEDICAL, "SS_DIPARTIMENTALE", "574.42", "300"),
        (_HEALTH, "SC_MEDICA", "781.23", "600"),
        (_HEALTH, "SS_DIPARTIMENTALE", "574.42", "300"),
    ],
)
def test_substitution_of_the_head_of_a_structure(
    agreement: str, post: str, monthly: str, before: str
) -> None:
    """2019-2021 Art. 25(5), PDF p. 44: half the fixed position of the post.

    Of the amounts of Art. 14(3): 21,506 / 13 / 2 = 827.15, 20,312 / 26 =
    781.23, 19,117 / 26 = 735.27, 14,935 / 26 = 574.42, on top of the own post
    (1,011.00). Until January 2024, 2016-2018 Art. 22(7), p. 38: 600 or 300.
    """
    code = f"SOSTITUZIONE_{post}"
    pay = _march(agreement, {"incarico_ss", code.lower()}, 2012)
    assert pay[f"allowance_{code}"] == Decimal(monthly)
    assert pay["allowance_POSIZIONE_FISSA_SS"] == Decimal("1011.00")
    level = load_ccnl(agreement).level_by_code("DIRIGENTE")
    (rate,) = (a.monthly for a in level.fixed_allowances if a.code == code)
    assert rate.value_at(date(2024, 1, 31)) == Decimal(before)


@pytest.mark.parametrize(
    "agreement",
    [
        pytest.param(name, marks=pytest.mark.census(name))
        for name in (_MEDICAL, _HEALTH)
    ],
)
@pytest.mark.parametrize(
    ("roles", "missing"),
    [
        ({"ufficiale_polizia_giudiziaria"}, True),
        ({"ufficiale_polizia_giudiziaria", "incarico_professionale"}, False),
        ({"rapporto_non_esclusivo", "incarico_ss"}, False),
    ],
    ids=["no-post", "post", "non-exclusive-post"],
)
def test_a_manager_without_a_post_is_pointed_out(
    agreement: str, roles: set[str], *, missing: bool
) -> None:
    """2019-2021 art. 22 c. 2, p. 35: every manager is given a post after probation.

    "A tutti i dirigenti, anche neo-assunti, dopo il periodo di prova, deve essere
    conferito un incarico dirigenziale." Roles that name none leave 522.92 or more
    a month out: the run says so and is not stopped.
    """
    result = commercio_run(
        ccnl_id=agreement, level_code="DIRIGENTE", roles=frozenset(roles)
    )
    found = [i for i in result.issues if "incarico_professionale" in i.message]
    assert bool(found) is missing
    assert not any(i.blocks for i in found)
