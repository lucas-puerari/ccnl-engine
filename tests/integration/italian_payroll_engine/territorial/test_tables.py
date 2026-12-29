"""The bundled edilizia-industria tables, priced by hand from their sources.

Operaio of level 2 working 168 ordinary hours and 21 days in March 2026:
the elements of the table of the work province against the amounts the
Cassa Edile documents print (Milano: paghe dal 1 marzo 2026 p. 1 and
contributi dal 1 gennaio 2026; Alessandria: tabelle operai and contributi
dal 1 marzo 2026; Bari: paghe orarie industria dal 1 marzo 2026, verbale
EVR 12 febbraio 2026 p. 2 and contribuzione dalla denuncia di febbraio
2026; Vicenza: retribuzioni orarie operai dal 1 marzo 2026 and circolare
01/2026; Verona: tabelle dal 1 marzo 2026 pp. 4-5; Treviso: C.E.I.V.
stipendi impiegati Treviso dal 1 marzo 2026 and circolare ANCE Rovigo
Treviso 47/2026 p. 2; Salerno: tabella industria dal 01.03.2026 p. 1,
verbale EVR 9 febbraio 2026 p. 3 and contributi da gennaio 2026; Perugia:
tabella oraria industria dal 1 marzo 2026 pp. 1 and 3 and calcolo EVR
2026; Lecce: tabella industria dal 01/03/2026 p. 1, Confindustria tabelle
dal 1 marzo 2026 p. 2 and CIPL 6 dicembre 2024 pp. 4-7; Varese: paghe
industria dal 01.03.2026 p. 1, verbale EVR 16 marzo 2026 p. 4 and contratto
provinciale 13 luglio 2023 p. 6; Reggio Emilia: paghe industria dal
01/03/2026 p. 1 and integrativo 19 giugno 2023 p. 1; Udine: retribuzioni
industria dal 1 marzo 2026 p. 2), the national minimo and contingenza read
from the run.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.inputs import (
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
_HOURS = Decimal(168)
_DAYS = 21
_RUN = "2026-03-regular"


#: The non-blocking notices of the conditions and of the site meal days.
_NOTICES = frozenset({"territorial_condition_unstated", "site_meal_days_unknown"})


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _run(
    province: str,
    ccnl_id: str = "edilizia-ance",
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> PeriodResult:
    hours = ContributableHours(_HOURS) if category is WorkerCategory.OPERAIO else None
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="2",
                category=category,
                seniority=new_hire(2026),
                roles=frozenset(),
                tfr_fund=no_tfr_fund(2026),
                tfr_treasury_fund=False,
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                ordinary_hours_worked=hours,
                presence_days=_DAYS,
                work_province=province,
            ),
            prior_year=RENEWAL_WAIVED,
            opening_state=PeriodState.zero(),
        )
    )


def _amounts(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.removesuffix(f"_{_RUN}"): item.amount for item in result.pay_items
    }


def _amounts_of_funds(result: PeriodResult) -> dict[str, Decimal]:
    return {
        item.item_id.replace(f"_{_RUN}", ""): item.amount
        for item in result.pay_items
        if item.item_id.endswith(("_er", "_emp"))
        and not item.item_id.startswith(("sanedil_", "quota_nazionale_"))
    }


def _territorial_codes(result: PeriodResult) -> list[str]:
    return [
        i.code
        for i in result.issues
        if i.capability == "territorial_supplement" and i.code not in _NOTICES
    ]


def test_milano_operaio_is_paid_the_table_of_march_2026() -> None:
    """ITS 1.35 and EVR 0.29 an hour, mensa 10.00 and trasporto 4.82 a day."""
    result = _run("IT-MI")
    amounts = _amounts(result)
    assert (
        amounts["allowance_its"] == _cent(Decimal("1.35") * _HOURS) == Decimal("226.80")
    )
    assert amounts["allowance_evr"] == Decimal("48.72")
    assert amounts["allowance_mensa"] == Decimal("10.00") * _DAYS
    assert amounts["allowance_trasporto"] == Decimal("101.22")
    assert _territorial_codes(result) == []


def test_milano_its_is_in_the_percentages_and_the_cassa_base_the_evr_is_not() -> None:
    """Base 1999.20: minimo 7.56 x 168 = 1270.08, contingenza 502.32, ITS 226.80.

    4.95% = 98.96, 18.5% = 369.85, Cassa 1.875% = 37.49 and 0.375% = 7.50,
    istruzione professionale 1% = 19.99, prepensionamenti 0.2% = 4.00; the
    EVR of 48.72 and the EDR of 10.08 are in none of them.
    """
    result = _run("IT-MI")
    amounts = _amounts(result)
    assert amounts["base_salary"] == Decimal("1270.08")
    assert amounts["allowance_CONTINGENZA"] == Decimal("502.32")
    assert amounts["riposi_annui"] == Decimal("98.96")
    assert amounts["cassa_edile"] == Decimal("369.85")
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == Decimal("37.49")
    assert funds["cassa_edile_contributi_emp"] == Decimal("7.50")
    assert funds["istruzione_professionale_er"] == Decimal("19.99")
    assert funds["fondo_prepensionamenti_er"] == Decimal("4.00")


def test_alessandria_puts_the_mensa_and_the_edr_in_the_totale_1() -> None:
    """Mensa 0.45 x 168 = 75.60 and the EDR of 10.08 join minimo, contingenza and ITS.

    The Totale 1 is 2084.88: 4.95% = 103.20, Cassa
    1.87% = 38.99 and 0.38% = 7.92, APE 2.80% = 58.38.
    """
    result = _run("IT-AL")
    amounts = _amounts(result)
    assert amounts["allowance_mensa"] == Decimal("75.60")
    assert amounts["allowance_EDR"] == Decimal("10.08")
    assert amounts["riposi_annui"] == Decimal("103.20")
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == Decimal("38.99")
    assert funds["cassa_edile_contributi_emp"] == Decimal("7.92")
    assert funds["ape_er"] == Decimal("58.38")
    assert amounts["allowance_evr"] == _cent(Decimal("0.27") * _HOURS)
    assert _territorial_codes(result) == []


def test_milano_impiegato_is_paid_premio_evr_and_monthly_allowances() -> None:
    """Level 2: premio 215.94, EVR 49.95, mensa 160.78, trasporto 90.56."""
    result = _run("IT-MI", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)
    amounts = _amounts(result)
    assert amounts["allowance_premio_produzione"] == Decimal("215.94")
    assert amounts["allowance_evr"] == Decimal("49.95")
    assert amounts["allowance_mensa"] == Decimal("160.78")
    assert amounts["allowance_trasporto"] == Decimal("90.56")
    assert "cassa_edile_contributi_er" not in _amounts_of_funds(result)
    assert _territorial_codes(result) == []


def test_roma_leaves_the_its_without_a_signed_amount_to_the_caller() -> None:
    """No signed document of Roma states the ITS: the employer states it.

    The table pays no ITS and blocks nothing: a notice asks the employer to
    state it as a territorial second-level element.
    """
    result = _run("IT-RM")
    assert "allowance_its" not in _amounts(result)
    (issue,) = (
        i
        for i in result.issues
        if i.capability == "territorial_supplement" and i.code not in _NOTICES
    )
    assert (issue.code, issue.status, issue.blocks) == (
        "territorial_value_caller_stated",
        "provisional",
        False,
    )
    assert "of its:" in issue.message


def test_bari_pays_its_and_evr_and_charges_the_funds_on_a_base_with_the_edr() -> None:
    """ITS 1.25 and EVR 0.27 an hour; funds on minimo, contingenza, ITS and EDR.

    Base 1992.48: minimo 1270.08, contingenza 502.32, ITS 210.00, EDR 10.08;
    Cassa 1.875% = 37.36 and 0.375% = 7.47, APE 2.24% = 44.63, diritto allo
    studio 0.05% = 1.00.  The mensa and trasporto of the contratto
    integrativo ended on 31 December 2025: named unpriced, never zero.
    """
    result = _run("IT-BA")
    amounts = _amounts(result)
    assert (
        amounts["allowance_its"] == _cent(Decimal("1.25") * _HOURS) == Decimal("210.00")
    )
    assert (
        amounts["allowance_evr"] == _cent(Decimal("0.27") * _HOURS) == Decimal("45.36")
    )
    assert amounts["allowance_EDR"] == Decimal("10.08")
    assert "allowance_mensa" not in amounts
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == Decimal("37.36")
    assert funds["cassa_edile_contributi_emp"] == Decimal("7.47")
    assert funds["ape_er"] == Decimal("44.63")
    assert funds["diritto_studio_er"] == Decimal("1.00")
    (issue,) = (
        i
        for i in result.issues
        if i.capability == "territorial_supplement" and i.code not in _NOTICES
    )
    assert issue.code == "territorial_value_missing"
    assert "mensa, trasporto" in issue.message


def test_vicenza_pays_its_and_mensa_and_no_evr_outside_august() -> None:
    """ITS 1.35 an hour, mensa 5.29 x 21 = 111.09; the EVR is not owed in March.

    The Veneto EVR is paid once with the August pay, so March owes none and
    names nothing.  Funds on 2009.28 (minimo, contingenza, ITS 226.80, EDR):
    Cassa 1.875% = 37.67 and 0.375% = 7.53, APE 3.04% = 61.08, CPT 0.5% = 10.05.
    """
    result = _run("IT-VI")
    amounts = _amounts(result)
    assert amounts["allowance_its"] == Decimal("226.80")
    assert amounts["allowance_mensa"] == Decimal("5.29") * _DAYS == Decimal("111.09")
    assert "allowance_evr" not in amounts
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == Decimal("37.67")
    assert funds["cassa_edile_contributi_emp"] == Decimal("7.53")
    assert funds["ape_er"] == Decimal("61.08")
    assert funds["cpt_er"] == Decimal("10.05")
    assert _territorial_codes(result) == []


def test_verona_impiegato_is_paid_premio_and_mensa_and_no_cassa_fund() -> None:
    """Level 2: premio 247.60 and mensa 5.29 a day; the table states no fund."""
    result = _run("IT-VR", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)
    amounts = _amounts(result)
    assert amounts["allowance_premio_produzione"] == Decimal("247.60")
    assert amounts["allowance_mensa"] == Decimal("111.09")
    assert "allowance_evr" not in amounts
    assert "cassa_edile_contributi_er" not in _amounts_of_funds(result)
    assert _territorial_codes(result) == []


def test_treviso_impiegato_is_paid_the_treviso_premio_not_the_padova_one() -> None:
    """Level 2: premio 209.80 (Padova 217.92) and mensa 5.29 a day; no EVR in March."""
    result = _run("IT-TV", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)
    amounts = _amounts(result)
    assert amounts["allowance_premio_produzione"] == Decimal("209.80")
    assert amounts["allowance_mensa"] == Decimal("5.29") * _DAYS == Decimal("111.09")
    assert "allowance_evr" not in amounts
    assert _territorial_codes(result) == []


def test_salerno_pays_hourly_allowances_and_a_gestione_without_edr() -> None:
    """ITS 1.290, EVR 0.28 (verbale 2026), mensa 0.75 and trasporto 0.50 an hour.

    Gestione on minimo 1270.08, contingenza 502.32 and ITS 216.72 (art. 16 of
    the contratto integrativo: no EDR), 1989.12: 1.875% = 37.30 and
    0.375% = 7.46, and the APE of the Cassa 1.84% = 36.60; the other funds state
    no base.
    """
    result = _run("IT-SA")
    amounts = _amounts(result)
    assert (
        amounts["allowance_its"]
        == _cent(Decimal("1.290") * _HOURS)
        == Decimal("216.72")
    )
    assert amounts["allowance_evr"] == Decimal("0.28") * _HOURS == Decimal("47.04")
    assert amounts["allowance_mensa"] == Decimal("0.75") * _HOURS == Decimal("126.00")
    assert (
        amounts["allowance_trasporto"] == Decimal("0.50") * _HOURS == Decimal("84.00")
    )
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == Decimal("37.30")
    assert funds["cassa_edile_contributi_emp"] == Decimal("7.46")
    assert funds["ape_er"] == Decimal("36.60")
    assert _territorial_codes(result) == []


def test_perugia_pays_its_evr_and_hourly_mensa_and_no_cassa_fund() -> None:
    """ITS 1.22, EVR 0.26 and mensa 0.70 an hour; the Cassa states no base."""
    result = _run("IT-PG")
    amounts = _amounts(result)
    assert amounts["allowance_its"] == Decimal("1.22") * _HOURS == Decimal("204.96")
    assert amounts["allowance_evr"] == Decimal("0.26") * _HOURS == Decimal("43.68")
    assert amounts["allowance_mensa"] == Decimal("0.70") * _HOURS == Decimal("117.60")
    assert "cassa_edile_contributi_er" not in _amounts_of_funds(result)
    assert _territorial_codes(result) == []


def test_lecce_pays_the_cipl_evr_and_charges_the_cipl_funds() -> None:
    """ITS 1.150 and EVR 0.20 an hour, mensa 4.00 x 21 = 84.00.

    Funds of the CIPL on minimo, contingenza and ITS 193.20 (art. 24 point 3),
    1965.60: APE 2.24% = 44.03, FSC 1% = 19.66, RLST 0.10% = 1.97, fondo di
    garanzia 0.05% = 0.98; the Cassa Edile on the imponibile contributivo
    with the EDR, 1975.68: 1.875% = 37.04 and 0.375% = 7.41.
    """
    result = _run("IT-LE")
    amounts = _amounts(result)
    assert (
        amounts["allowance_its"]
        == _cent(Decimal("1.150") * _HOURS)
        == Decimal("193.20")
    )
    assert amounts["allowance_evr"] == Decimal("0.20") * _HOURS == Decimal("33.60")
    assert amounts["allowance_mensa"] == Decimal("4.00") * _DAYS == Decimal("84.00")
    funds = _amounts_of_funds(result)
    assert funds["cassa_edile_contributi_er"] == Decimal("37.04")
    assert funds["cassa_edile_contributi_emp"] == Decimal("7.41")
    assert funds["ape_er"] == Decimal("44.03")
    assert funds["formazione_sicurezza_er"] == Decimal("19.66")
    assert funds["rlst_er"] == Decimal("1.97")
    assert funds["fondo_garanzia_er"] == Decimal("0.98")
    assert _territorial_codes(result) == []


def test_varese_pays_its_the_2026_evr_and_the_daily_mensa_and_the_ape_alone() -> None:
    """ITS 1.33 and EVR 0.23 an hour (verbale 2026), mensa 9.65 a day.

    APE of Lombardia, 2.83% of 1270.08 + 502.32 + 223.44 = 1995.84: 56.48.
    """
    result = _run("IT-VA")
    amounts = _amounts(result)
    assert amounts["allowance_its"] == Decimal("1.33") * _HOURS == Decimal("223.44")
    assert amounts["allowance_evr"] == Decimal("0.23") * _HOURS == Decimal("38.64")
    assert amounts["allowance_mensa"] == Decimal("9.65") * _DAYS == Decimal("202.65")
    assert _amounts_of_funds(result) == {"ape_er": Decimal("56.48")}
    assert _territorial_codes(result) == []


def test_reggio_emilia_impiegato_is_paid_premio_and_mensa_and_no_evr_in_march() -> None:
    """Level 2: premio 237.43 and mensa 5.50 a day; the EVR runs April to December."""
    result = _run("IT-RE", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)
    amounts = _amounts(result)
    assert amounts["allowance_premio_produzione"] == Decimal("237.43")
    assert amounts["allowance_mensa"] == Decimal("5.50") * _DAYS == Decimal("115.50")
    assert "allowance_evr" not in amounts
    assert _territorial_codes(result) == []


def test_udine_impiegato_is_paid_premio_and_names_the_expired_mensa() -> None:
    """Level 2: premio 213.03, no EVR before June; the mensa is the caller's."""
    result = _run("IT-UD", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)
    amounts = _amounts(result)
    assert amounts["allowance_premio_produzione"] == Decimal("213.03")
    assert "allowance_evr" not in amounts
    assert "allowance_mensa" not in amounts
    (issue,) = (
        i
        for i in result.issues
        if i.capability == "territorial_supplement" and i.code not in _NOTICES
    )
    assert "of mensa:" in issue.message


def test_bari_impiegato_is_paid_the_premio_of_the_2012_table() -> None:
    """Level 2: the premio di produzione of the verbale of 20 April 2012, 214.43."""
    result = _run("IT-BA", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)

    assert _amounts(result)["allowance_premio_produzione"] == Decimal("214.43")


def test_alessandria_impiegato_is_paid_the_evr_of_2026() -> None:
    """Verbale 21 aprile 2026, misura piena: level 2 impiegato 47.06 a month."""
    result = _run("IT-AL", "edilizia-ance-impiegati", WorkerCategory.IMPIEGATO)

    assert _amounts(result)["allowance_evr"] == Decimal("47.06")
