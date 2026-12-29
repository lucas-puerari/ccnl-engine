"""Hand oracle: the renewal increments paid outside the minimo, taxed at 5%.

L. 199/2025 art. 1 c. 7; Agenzia delle Entrate circ. 2/E of 24 February 2026,
p. 5: the 5% is for the "soli incrementi retributivi, previsti dai rinnovi
contrattuali interessati, che confluiscono nella retribuzione diretta, vale a
dire le dodici mensilità della retribuzione, la tredicesima e la quattordicesima
mensilità".

- Logistica, renewal of 6 December 2024 (testo unico, pp. 80-82): the increase
  is "composto da € 140,00 sui minimi tabellari e € 120,00 di Elemento
  Professionale d'Area (EPA)", which "avrà effetto su tutti gli istituti".
  Level 3: 1,916.84 less (1,878.05 less 87.27) = 126.06, and the EPA of 30.00:
  156.06.  C3: 1,971.61 less (1,931.46 less 90.34) = 130.49, and 50.00: 180.49.
  With the cash indemnity, 5% of the pay (art. 15): 5% of 156.06 = 7.80.
- Commercio art. 218, 5% of the paga base: level 4 from November 2026, 1,292.46
  less 1,122.46 = 170.00, and 8.50.  Confesercenti art. 222 and DMO art. 202 say
  the same on the same minimi: level IV, in January 1,257.46 less 1,122.46 =
  135.00, and 6.75.
- Autoscuole art. 14, 5% of the minimo, "non concorre al computo [...] della
  tredicesima e quattordicesima": level 4 from November 2026, 140.00 and 7.00
  in the month, 140.00 in the thirteenth.
- Terme art. 49, 7% of the minimo and the contingenza, which does not rise:
  level 4 in June 2026, 60 + 35 + 35 + 35 = 165.00, and 11.55.
- Informatica Unimatica, 7% of the minimo and the contingenza (CCNL 2006, art.
  72), twelve payments: level 3 in 2026, 1,761.59 less 1,623.13 = 138.46, and 9.69
  in the month.
- Metalmeccanica art. 11, 6% of the minimo: C3 from June 2026, 2,211.43 less
  2,158.26 = 53.17, and 3.19.  An apprentice at a percentage has the 6% of the
  whole minimo: the 3.19 stays whole.
- Edilizia industria, impiegati, renewal of 21 February 2025 (allegato 10) and
  minimi of 1 July 2023 (allegato 17 of the accord of 3 March 2022): level 4
  from March 2026, 1,564.31 less 1,382.31 = 182.00.  Art. 50, 8% of the minimo
  and the contingenza: 14.56.  Art. 77, 10% to the caposquadra: 18.20; 8% of
  the minimo to the holder of a diploma, level 3, on 169.00: 13.52; 5% to the
  graduate, level 5, on 195.00: 9.75.  Artt. 47 and 52 a) pay hours beyond the
  normal ones and a condition of the work: their part stays under the IRPEF.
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
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import list_contracts, load_ccnl
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    EmploymentSector,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.legal_scenario

_STAFF = "logistica-trasporto-confetra"
_DRIVERS = "logistica-trasporto-confetra-viaggiante"
_COMMERCIO = "commercio-confcommercio"
_CONFESERCENTI = "terziario-confesercenti"
_DMO = "dmo-federdistribuzione"
_AUTOSCUOLE = "autoscuole-unasca"
_TERME = "aziende-termali-federterme"
_UNIMATICA = "informatica-pmi-unimatica"
_MECC = "metalmeccanico-federmeccanica"
_ANCE = "edilizia-ance-impiegati"
_THIRTEENTH = PayrollRun.thirteenth(2026, 12)
_HIRED = date(2025, 1, 1)


def _taxed(
    ccnl: str,
    level: str,
    run: PayrollRun,
    role: str | None = None,
    contract: Permanent | Apprentice | None = None,
    options: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Return the increment the run taxes at 5%, and the tax.

    Returns:
        The two amounts of the decision.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(2026, run.month, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=contract or Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset() if role is None else frozenset({role}),
                sector=EmploymentSector.PRIVATE,
            ),
            employer=EmployerProfile(headcount=Headcount(20), options=options or {}),
            prior_year=PriorYearTaxFacts(employment_income=Decimal(25_000)),
        )
    )
    (decision,) = (
        d for d in result.decisions if d.capability == "rinnovo_substitute_tax"
    )
    assert decision.reason_code == "renewal_increment_in_minimum_taxed"
    return str(decision.inputs["increment"]), str(decision.amount)


@pytest.mark.parametrize("run", [PayrollRun.regular(2026, 6), _THIRTEENTH], ids=str)
def test_the_epa_is_an_increment_in_every_payment(run: PayrollRun) -> None:
    """126.06 + 30.00 and 130.49 + 50.00, in June and in the thirteenth."""
    assert _taxed(_STAFF, "3", run) == ("156.06", "7.80")
    assert _taxed(_DRIVERS, "C3", run) == ("180.49", "9.02")


def test_the_equalisation_element_of_logistica_rises_with_both() -> None:
    """Art. 38: 1.5% of the minimo and the EPA, so of their increment too.

    3S: 1,970.37 less 1,840.37 = 130.00, the EPA 30.00, 1.5% of 160.00 = 2.40.
    """
    taxed = _taxed(
        _STAFF,
        "3S",
        PayrollRun.regular(2026, 6),
        options={"equalisation_element": "no_agreement"},
    )
    assert taxed == ("162.40", "8.12")


def test_the_cash_indemnity_of_logistica_rises_with_both() -> None:
    """5% of 156.06 = 7.80: 163.86."""
    june = PayrollRun.regular(2026, 6)
    assert _taxed(_STAFF, "3", june, "cassiere") == ("163.86", "8.19")


@pytest.mark.parametrize(
    ("ccnl", "level", "role", "run", "without", "expected"),
    [
        (
            _COMMERCIO,
            "4",
            "cassiere",
            PayrollRun.regular(2026, 11),
            ("170.00", "8.50"),
            ("178.50", "8.93"),
        ),
        (
            _COMMERCIO,
            "4",
            "cassiere",
            _THIRTEENTH,
            ("170.00", "8.50"),
            ("178.50", "8.93"),
        ),
        pytest.param(
            _CONFESERCENTI,
            "IV",
            "cassiere",
            PayrollRun.regular(2026, 1),
            ("135.00", "6.75"),
            ("141.75", "7.09"),
            marks=pytest.mark.census("terziario-confesercenti"),
            id="confesercenti-january",
        ),
        pytest.param(
            _CONFESERCENTI,
            "IV",
            "cassiere",
            PayrollRun.regular(2026, 11),
            ("170.00", "8.50"),
            ("178.50", "8.93"),
            marks=pytest.mark.census("terziario-confesercenti"),
            id="confesercenti-november",
        ),
        pytest.param(
            _CONFESERCENTI,
            "IV",
            "cassiere",
            _THIRTEENTH,
            ("170.00", "8.50"),
            ("178.50", "8.93"),
            marks=pytest.mark.census("terziario-confesercenti"),
            id="confesercenti-thirteenth",
        ),
        pytest.param(
            _DMO,
            "IV",
            "cassiere",
            PayrollRun.regular(2026, 1),
            ("135.00", "6.75"),
            ("141.75", "7.09"),
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-january",
        ),
        pytest.param(
            _DMO,
            "IV",
            "cassiere",
            PayrollRun.regular(2026, 11),
            ("170.00", "8.50"),
            ("178.50", "8.93"),
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-november",
        ),
        pytest.param(
            _DMO,
            "IV",
            "cassiere",
            _THIRTEENTH,
            ("170.00", "8.50"),
            ("178.50", "8.93"),
            marks=pytest.mark.census("dmo-federdistribuzione"),
            id="dmo-thirteenth",
        ),
        (
            _AUTOSCUOLE,
            "4",
            "cassiere",
            PayrollRun.regular(2026, 11),
            ("140.00", "7.00"),
            ("147.00", "7.35"),
        ),
        (
            _AUTOSCUOLE,
            "4",
            "cassiere",
            _THIRTEENTH,
            ("140.00", "7.00"),
            ("140.00", "7.00"),
        ),
        (
            _TERME,
            "4",
            "maneggio_denaro",
            PayrollRun.regular(2026, 6),
            ("165.00", "8.25"),
            ("176.55", "8.83"),
        ),
        (
            _UNIMATICA,
            "3",
            "maneggio_denaro",
            PayrollRun.regular(2026, 6),
            ("138.46", "6.92"),
            ("148.15", "7.41"),
        ),
        (
            _UNIMATICA,
            "3",
            "maneggio_denaro",
            _THIRTEENTH,
            ("138.46", "6.92"),
            ("138.46", "6.92"),
        ),
        (
            _MECC,
            "C3",
            "maneggio_denaro",
            PayrollRun.regular(2026, 6),
            ("53.17", "2.66"),
            ("56.36", "2.82"),
        ),
    ],
)
def test_a_cash_indemnity_rises_with_the_minimo(
    ccnl: str,
    level: str,
    role: str,
    run: PayrollRun,
    without: tuple[str, str],
    expected: tuple[str, str],
) -> None:
    """Its share joins the increment of who has the role, and of no other."""
    assert _taxed(ccnl, level, run) == without
    assert _taxed(ccnl, level, run, role) == expected


def test_an_apprentice_keeps_the_whole_share_of_the_six_per_cent() -> None:
    """At 85% of the pay: 53.17 x 85% = 45.19, and still 3.19."""
    apprentice = Apprentice(months_elapsed=0, track="professionalizzante_36")
    june = PayrollRun.regular(2026, 6)
    alone, _ = _taxed(_MECC, "C3", june, contract=apprentice)
    with_role, _ = _taxed(_MECC, "C3", june, "maneggio_denaro", apprentice)
    assert Decimal(with_role) - Decimal(alone) == Decimal("3.19")


@pytest.mark.parametrize("run", [PayrollRun.regular(2026, 3), _THIRTEENTH], ids=str)
@pytest.mark.parametrize(
    ("level", "role", "expected"),
    [
        ("4", None, ("182.00", "9.10")),
        ("4", "cash_handler_with_error_liability", ("196.56", "9.83")),
        ("4", "caposquadra", ("200.20", "10.01")),
        ("3", "diplomato_tecnico_amministrativo", ("182.52", "9.13")),
        ("5", "laureato_tecnico_amministrativo", ("204.75", "10.24")),
        ("4", "direttivo_senza_limitazione_orario", ("182.00", "9.10")),
        ("4", "cassone_fino_10_metri", ("182.00", "9.10")),
    ],
)
def test_the_building_clerks_percentages_for_ordinary_work_rise(
    level: str, role: str | None, expected: tuple[str, str], run: PayrollRun
) -> None:
    """182.00 at level 4, with the share of the percentages that count."""
    assert _taxed(_ANCE, level, run, role) == expected


def test_every_allowance_a_renewal_names_is_paid_by_a_level() -> None:
    """A misspelt code would leave an increment under the ordinary IRPEF."""
    unknown = []
    for summary in list_contracts():
        ccnl_id = summary.ccnl_id
        ccnl = load_ccnl(ccnl_id)
        paid = {a.code for level in ccnl.levels for a in level.fixed_allowances}
        named = {a.code for r in ccnl.parameters.renewals for a in r.allowances}
        unknown += [(ccnl_id, code) for code in named - paid]
    assert unknown == []
