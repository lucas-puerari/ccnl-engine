"""A year and a termination of each contribution sector against hand oracles.

The oracles are in :mod:`tests.knowledge.italian_payroll_engine.period.sector.oracles`,
computed by hand from the cited sources.  The engine runs each scenario
through :meth:`~italian_payroll_engine.PayrollEngine.calculate_competence_year`; every
payment (gross, INPS of the worker, TFR accrued, employer cost) and the
year (taxable, IRPEF, credits, surtax withheld, net cash, TFR, employer
cost) are compared, and so is what the assurance says about each total:
the amounts the CCNL owes and the engine does not compute leave the
employer cost short, and the net pay too when they reach the worker.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from functools import cache
from pathlib import Path

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    CompetenceYearResult,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodResult,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    ContributableHours,
    CurrentYearTaxFacts,
    EmploymentPeriod,
    FamilyComposition,
    FixedTerm,
    InailCoverage,
    NaspiExclusion,
    NoPensionFund,
    Permanent,
    PriorYearTaxFacts,
    TaxSector,
    TerminationCause,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.results import BlockerCode
from italian_payroll_engine.run.types import PeriodId, RunKind
from tests.knowledge.italian_payroll_engine.anaste_cases import CCNL as ANASTE
from tests.knowledge.italian_payroll_engine.period.sector.oracles import (
    ALIMENTARI_JUNE,
    ALIMENTARI_YEAR,
    APPRENTICE_JUNE,
    APPRENTICE_YEAR,
    AUTOSCUOLE_JUNE,
    AUTOSCUOLE_YEAR,
    CHIMICA_JUNE,
    CHIMICA_YEAR,
    COMMERCIO_JUNE,
    COMMERCIO_YEAR,
    CONFAPI_JUNE,
    CONFAPI_YEAR,
    COOP_SOCIALI_JUNE,
    COOP_SOCIALI_YEAR,
    DMO_JUNE,
    DMO_YEAR,
    EDILIZIA_IMPIEGATI_JUNE,
    EDILIZIA_IMPIEGATI_YEAR,
    EDILIZIA_JUNE,
    EDILIZIA_YEAR,
    FIPE_JUNE,
    FIPE_YEAR,
    FIXED_TERM_JUNE,
    FIXED_TERM_YEAR,
    INDUSTRIA_JUNE,
    INDUSTRIA_YEAR,
    LOGISTICA_JUNE,
    LOGISTICA_YEAR,
    MID_MONTH_FROM,
    MID_MONTH_UNTIL,
    MID_MONTH_YEAR,
    OVERTIME_HOURS,
    PART_TIME_JUNE,
    PART_TIME_YEAR,
    RISTORAZIONE_JUNE,
    RISTORAZIONE_YEAR,
    SICK_FROM,
    SICK_UNTIL,
    SICKNESS_YEAR,
    STUDI_JUNE,
    STUDI_YEAR,
    TERZIARIO_JUNE,
    TERZIARIO_YEAR,
    TURISMO_JUNE,
    TURISMO_YEAR,
    SectorYear,
)
from tests.knowledge.italian_payroll_engine.period.sector.test_anaste_cost import (
    SCENARIO as ANASTE_SCENARIO,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.legal_scenario

_ENGINE = PayrollEngine.bundled()
_ZERO = Decimal(0)
_JUNE_END = date(2026, 6, 30)
_FULL_TIME = WeeklyHours(Decimal(40))
_FACTS = PeriodFacts(
    regione="IT-88",
    comune_belfiore="A192",
    family_composition=FamilyComposition(),
)


@dataclass(frozen=True)
class Scenario:
    """A plan of the engine, its oracle and what its assurance says."""

    ccnl: str
    level: str
    category: WorkerCategory
    headcount: int
    oracle: SectorYear
    owed: frozenset[str]
    net_pay_reliable: bool
    terminated: bool = False
    hours: Decimal | None = None
    overtime: bool = False
    provincial_pay_element: bool | None = None
    weekly_hours: int | None = None
    apprentice_track: str | None = None
    ends_on: date | None = None
    fixed_term: bool = False
    sickness: bool = False
    starts_on: date = date(2026, 1, 1)
    owed_on_extra_months: bool = True
    inps_sector: TaxSector | None = None


_METAL = "metalmeccanico-federmeccanica"
_TERZ = "terziario-confesercenti"
_COMMERCIO = "commercio-confcommercio"
_EDIL = "edilizia-ance"
_EDILIZIA_IMPIEGATI = "edilizia-ance-impiegati"
_BUILDING = frozenset({_EDIL, _EDILIZIA_IMPIEGATI})
_CONFAPI = "metalmeccanico-confapi"
_RISTORAZIONE = "pubblici-esercizi-fipe-angem-ristorazione-collettiva"
_FIPE = "pubblici-esercizi-fipe-angem"
_DMO = "dmo-federdistribuzione"
_ALIMENTARI = "alimentari-federalimentare"
_CHIMICA = "chimica-farmaceutica-federchimica"
_TURISMO = "turismo-federalberghi"
_STUDI = "studi-professionali-confprofessioni"
_COOP = "cooperative-sociali"
_LOGISTICA = "logistica-trasporto-confetra"
_AUTOSCUOLE = "autoscuole-unasca"
#: mètaSalute and the flexible benefits of Federmeccanica are modelled, on
#: the employer cost only; the scenarios state that the employer pays neither,
#: as their oracles leave them out.
_METAL_OWED: frozenset[str] = frozenset()
_TERZ_OWED = frozenset({"contractual_funds"})
#: Commercio models its funds too; the scenarios leave them unstated.
_COMMERCIO_OWED = frozenset({"contractual_funds"})
#: Studi models CADIPROF and EBIPRO; the scenarios leave them unstated.
_STUDI_OWED = frozenset({"contractual_funds"})
#: The health fund of the Cooperative sociali (Art. 87) is owed for every
#: permanent worker; the oracle pays it.
_COOP_OWED: frozenset[str] = frozenset()
#: The funds of Turismo, FIPE, ristorazione, DMO and Alimentari are modelled;
#: the scenarios leave the employer's funds unstated, as their oracles leave
#: the funds out: a missing fact, owed like an open limitation.
_TURISMO_OWED = frozenset({"contractual_funds"})
#: Logistica models Sanilog, paid for every permanent worker, and Ebilog, a
#: contractual fund the scenarios leave unstated, owed on twelve months only
#: (art. 52 c. 2: "riferita a 12 mensilità") with a worker share.
_LOGISTICA_OWED = frozenset({"contractual_funds"})
_CHIMICA_OWED: frozenset[str] = frozenset()
_ALIMENTARI_OWED = frozenset({"contractual_funds"})
_DMO_OWED = frozenset({"contractual_funds"})
_FIPE_OWED = frozenset({"contractual_funds"})
_RISTORAZIONE_OWED = frozenset({"contractual_funds"})
_CONFAPI_OWED = frozenset({"contractual_funds"})
#: The oracles of the ANCE CCNLs leave the provincial elements out: the
#: scenarios state no work province, so the run leaves them out too and
#: names the missing fact, owed like an open limitation.
_EDILIZIA_IMPIEGATI_OWED = frozenset({"work_province"})
_EDIL_OWED = frozenset({"work_province"})
#: Autoscuole models the Ente bilaterale and Fondo Est, contractual funds
#: the scenarios leave unstated.
_AUTOSCUOLE_OWED = frozenset({"contractual_funds"})

SCENARIOS = {
    "autoscuole-year": Scenario(
        _AUTOSCUOLE,
        "5",
        WorkerCategory.IMPIEGATO,
        50,
        AUTOSCUOLE_YEAR,
        _AUTOSCUOLE_OWED,
        net_pay_reliable=False,
    ),
    "autoscuole-june": Scenario(
        _AUTOSCUOLE,
        "5",
        WorkerCategory.IMPIEGATO,
        50,
        AUTOSCUOLE_JUNE,
        _AUTOSCUOLE_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "industria-year": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        INDUSTRIA_YEAR,
        _METAL_OWED,
        net_pay_reliable=True,
        overtime=True,
    ),
    "industria-june": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        INDUSTRIA_JUNE,
        _METAL_OWED,
        net_pay_reliable=True,
        terminated=True,
    ),
    "terziario-year": Scenario(
        _TERZ,
        "IV",
        WorkerCategory.IMPIEGATO,
        50,
        TERZIARIO_YEAR,
        _TERZ_OWED,
        net_pay_reliable=False,
        provincial_pay_element=True,
    ),
    "terziario-june": Scenario(
        _TERZ,
        "IV",
        WorkerCategory.IMPIEGATO,
        50,
        TERZIARIO_JUNE,
        _TERZ_OWED,
        net_pay_reliable=False,
        terminated=True,
        provincial_pay_element=True,
    ),
    "commercio-year": Scenario(
        _COMMERCIO,
        "4",
        WorkerCategory.IMPIEGATO,
        50,
        COMMERCIO_YEAR,
        _COMMERCIO_OWED,
        net_pay_reliable=False,
        provincial_pay_element=True,
    ),
    "commercio-june": Scenario(
        _COMMERCIO,
        "4",
        WorkerCategory.IMPIEGATO,
        50,
        COMMERCIO_JUNE,
        _COMMERCIO_OWED,
        net_pay_reliable=False,
        terminated=True,
        provincial_pay_element=True,
    ),
    "edilizia-year": Scenario(
        _EDIL,
        "1",
        WorkerCategory.OPERAIO,
        30,
        EDILIZIA_YEAR,
        _EDIL_OWED,
        net_pay_reliable=False,
        hours=Decimal(173),
    ),
    "edilizia-june": Scenario(
        _EDIL,
        "1",
        WorkerCategory.OPERAIO,
        30,
        EDILIZIA_JUNE,
        _EDIL_OWED,
        net_pay_reliable=False,
        terminated=True,
        hours=Decimal(173),
    ),
    "studi-year": Scenario(
        _STUDI,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        STUDI_YEAR,
        _STUDI_OWED,
        net_pay_reliable=False,
    ),
    "studi-june": Scenario(
        _STUDI,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        STUDI_JUNE,
        _STUDI_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "coop-sociali-year": Scenario(
        _COOP,
        "C1",
        WorkerCategory.IMPIEGATO,
        50,
        COOP_SOCIALI_YEAR,
        _COOP_OWED,
        net_pay_reliable=True,
    ),
    "logistica-year": Scenario(
        _LOGISTICA,
        "3S",
        WorkerCategory.IMPIEGATO,
        50,
        LOGISTICA_YEAR,
        _LOGISTICA_OWED,
        net_pay_reliable=False,
        inps_sector=TaxSector.INDUSTRIA,
        owed_on_extra_months=False,
    ),
    "logistica-june": Scenario(
        _LOGISTICA,
        "3S",
        WorkerCategory.IMPIEGATO,
        50,
        LOGISTICA_JUNE,
        _LOGISTICA_OWED,
        net_pay_reliable=False,
        inps_sector=TaxSector.INDUSTRIA,
        owed_on_extra_months=False,
        terminated=True,
    ),
    "coop-sociali-june": Scenario(
        _COOP,
        "C1",
        WorkerCategory.IMPIEGATO,
        50,
        COOP_SOCIALI_JUNE,
        _COOP_OWED,
        net_pay_reliable=True,
        terminated=True,
    ),
    "turismo-year": Scenario(
        _TURISMO,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        TURISMO_YEAR,
        _TURISMO_OWED,
        net_pay_reliable=False,
    ),
    "turismo-june": Scenario(
        _TURISMO,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        TURISMO_JUNE,
        _TURISMO_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "chimica-year": Scenario(
        _CHIMICA,
        "D1",
        WorkerCategory.IMPIEGATO,
        50,
        CHIMICA_YEAR,
        _CHIMICA_OWED,
        net_pay_reliable=True,
    ),
    "chimica-june": Scenario(
        _CHIMICA,
        "D1",
        WorkerCategory.IMPIEGATO,
        50,
        CHIMICA_JUNE,
        _CHIMICA_OWED,
        net_pay_reliable=True,
        terminated=True,
    ),
    "alimentari-year": Scenario(
        _ALIMENTARI,
        "3",
        WorkerCategory.IMPIEGATO,
        50,
        ALIMENTARI_YEAR,
        _ALIMENTARI_OWED,
        owed_on_extra_months=False,
        net_pay_reliable=False,
    ),
    "alimentari-june": Scenario(
        _ALIMENTARI,
        "3",
        WorkerCategory.IMPIEGATO,
        50,
        ALIMENTARI_JUNE,
        _ALIMENTARI_OWED,
        owed_on_extra_months=False,
        net_pay_reliable=False,
        terminated=True,
    ),
    "dmo-year": Scenario(
        _DMO,
        "IV",
        WorkerCategory.IMPIEGATO,
        50,
        DMO_YEAR,
        _DMO_OWED,
        net_pay_reliable=False,
        provincial_pay_element=True,
    ),
    "dmo-june": Scenario(
        _DMO,
        "IV",
        WorkerCategory.IMPIEGATO,
        50,
        DMO_JUNE,
        _DMO_OWED,
        net_pay_reliable=False,
        terminated=True,
        provincial_pay_element=True,
    ),
    "fipe-year": Scenario(
        _FIPE,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        FIPE_YEAR,
        _FIPE_OWED,
        net_pay_reliable=False,
    ),
    "fipe-june": Scenario(
        _FIPE,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        FIPE_JUNE,
        _FIPE_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "ristorazione-year": Scenario(
        _RISTORAZIONE,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        RISTORAZIONE_YEAR,
        _RISTORAZIONE_OWED,
        net_pay_reliable=False,
    ),
    "ristorazione-june": Scenario(
        _RISTORAZIONE,
        "4",
        WorkerCategory.IMPIEGATO,
        10,
        RISTORAZIONE_JUNE,
        _RISTORAZIONE_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "confapi-year": Scenario(
        _CONFAPI,
        "5",
        WorkerCategory.IMPIEGATO,
        50,
        CONFAPI_YEAR,
        _CONFAPI_OWED,
        net_pay_reliable=False,
    ),
    "confapi-june": Scenario(
        _CONFAPI,
        "5",
        WorkerCategory.IMPIEGATO,
        50,
        CONFAPI_JUNE,
        _CONFAPI_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "edilizia-impiegati-year": Scenario(
        _EDILIZIA_IMPIEGATI,
        "3",
        WorkerCategory.IMPIEGATO,
        30,
        EDILIZIA_IMPIEGATI_YEAR,
        _EDILIZIA_IMPIEGATI_OWED,
        net_pay_reliable=False,
    ),
    "edilizia-impiegati-june": Scenario(
        _EDILIZIA_IMPIEGATI,
        "3",
        WorkerCategory.IMPIEGATO,
        30,
        EDILIZIA_IMPIEGATI_JUNE,
        _EDILIZIA_IMPIEGATI_OWED,
        net_pay_reliable=False,
        terminated=True,
    ),
    "part-time-year": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        PART_TIME_YEAR,
        _METAL_OWED,
        net_pay_reliable=True,
        weekly_hours=20,
    ),
    "part-time-june": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        PART_TIME_JUNE,
        _METAL_OWED,
        net_pay_reliable=True,
        terminated=True,
        weekly_hours=20,
    ),
    "apprentice-year": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        APPRENTICE_YEAR,
        _METAL_OWED,
        net_pay_reliable=True,
        apprentice_track="professionalizzante_36",
    ),
    "apprentice-june": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        APPRENTICE_JUNE,
        _METAL_OWED,
        net_pay_reliable=True,
        terminated=True,
        apprentice_track="professionalizzante_36",
    ),
    "fixed-term-year": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        FIXED_TERM_YEAR,
        _METAL_OWED,
        net_pay_reliable=True,
        terminated=True,
        ends_on=date(2026, 12, 31),
        fixed_term=True,
    ),
    "fixed-term-june": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        FIXED_TERM_JUNE,
        _METAL_OWED,
        net_pay_reliable=True,
        terminated=True,
        fixed_term=True,
    ),
    "sickness-year": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        SICKNESS_YEAR,
        _METAL_OWED,
        net_pay_reliable=True,
        sickness=True,
    ),
    "mid-month-year": Scenario(
        _METAL,
        "C3",
        WorkerCategory.IMPIEGATO,
        50,
        MID_MONTH_YEAR,
        _METAL_OWED,
        net_pay_reliable=True,
        terminated=True,
        starts_on=MID_MONTH_FROM,
        ends_on=MID_MONTH_UNTIL,
    ),
}


#: Why the residual leave of a terminated scenario is not paid: the CCNL
#: accrues no leave, or (any other pilot) gives no basis for the indemnity;
#: ``None`` when it is paid.
_RESIDUAL_LEAVE_UNPAID: dict[str, str | None] = {
    _TERZ: None,
    _COMMERCIO: None,
    _TURISMO: None,
    _FIPE: None,
    _STUDI: None,
    _COOP: None,
    _LOGISTICA: None,
    _AUTOSCUOLE: None,
    _DMO: None,
    _RISTORAZIONE: None,
    _EDILIZIA_IMPIEGATI: None,
    _CHIMICA: None,
    _EDIL: "leave_accrual_not_modelled",
    _ALIMENTARI: "leave_accrual_not_modelled",
    # Paid at the termination, but the PAR of a rotation of 15 shifts is
    # unknown without Employment.qualifying_shifts: an estimate.
    _METAL: "residual_leave_estimated",
    _CONFAPI: "residual_leave_estimated",
}


def _period(s: Scenario) -> EmploymentPeriod:
    """Return the employment of the case.

    Returns:
        Its period; one that ends is resigned without just cause.
    """
    ended = s.ends_on or (_JUNE_END if s.terminated else None)
    if ended is None:
        # A sick worker past the probation: some CCNLs pay the sickness after it.
        probation = s.starts_on if s.sickness else None
        return EmploymentPeriod(s.starts_on, probation_until=probation)
    return EmploymentPeriod(s.starts_on, ended, TerminationCause.RESIGNATION, False)


def _contract(s: Scenario) -> Permanent | Apprentice | FixedTerm:
    if s.apprentice_track is not None:
        return Apprentice(months_elapsed=0, track=s.apprentice_track)
    if s.fixed_term:
        return FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
    return Permanent()


@cache
def _year(name: str) -> CompetenceYearResult:
    s = SCENARIOS[name]
    hours = None if s.weekly_hours is None else WeeklyHours(Decimal(s.weekly_hours))
    facts = replace(
        _FACTS,
        ordinary_hours_worked=None if s.hours is None else ContributableHours(s.hours),
    )
    periods = {}
    if s.overtime:
        #: Two weekday hours at the hourly minimo the bundle also states:
        #: the request has no overtime event without a rate.
        rate = (Decimal("2158.26") / 173).quantize(Decimal("0.00001"))
        event = OvertimeEvent(
            event_date=date(2026, 3, 10), hours=OVERTIME_HOURS, hourly_rate=rate
        )
        periods = {3: replace(facts, events=(event,))}
    if s.sickness:
        episode = SicknessEpisode(
            episode_id="sick-march", started_on=SICK_FROM, ended_on=SICK_UNTIL
        )
        periods = {3: replace(facts, events=(episode,))}
    return _ENGINE.calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id=s.ccnl,
                level_code=s.level,
                category=s.category,
                seniority=new_hire(),
                roles=frozenset(),
                employment_period=_period(s),
                tfr_treasury_fund=False,
                pension_fund=NoPensionFund(),
                # Prevedi from the first month: the late start of a new hire has
                # its own tests (fund/test_prevedi_new_hires_text.py).
                paid_into_fund_before=s.ccnl in _BUILDING or None,
                contract_type=_contract(s),
                weekly_hours=hours,
                full_time_weekly_hours=None if hours is None else _FULL_TIME,
            ),
            employer=EmployerProfile(
                legacy_section_applicable=False if s.ccnl == _LOGISTICA else None,
                inail_rate=InailCoverage.NOT_APPLICABLE,
                headcount=Headcount(s.headcount),
                provincial_pay_element=s.provincial_pay_element,
                inps_sector=s.inps_sector,
                # A company premium: no element of guarantee is owed.
                second_level_premium=s.ccnl in {_CHIMICA, _ALIMENTARI} or None,
                contractual_funds=frozenset() if s.ccnl == _METAL else None,
                # The permits of 2026 are carried to 2027 (art. 158): the
                # year of the oracle pays none of them.
                permit_carryover=True,
            ),
            default_facts=facts,
            periods=periods,
            prior_year=PriorYearTaxFacts(employment_income=Decimal(40_000)),
            current_year=CurrentYearTaxFacts.employment_only(2026, s.starts_on),
        )
    )


def _posted(result: PeriodResult, account: str) -> Decimal:
    return sum((e.amount for e in result.ledger_entries if e.account == account), _ZERO)


def _total(name: str, account: str) -> Decimal:
    return sum((_posted(r, account) for r in _year(name).period_results), _ZERO)


_NAMES = sorted(SCENARIOS)


@pytest.mark.parametrize("name", _NAMES)
def test_every_payment_matches_the_oracle(name: str) -> None:
    """Gross, worker and employer INPS, TFR accrued and employer cost."""
    runs = _year(name).period_results
    oracle = SCENARIOS[name].oracle.payments

    assert [r.run.run_id for r in runs if r.run] == [p.run_id for p in oracle]
    for result, payment in zip(runs, oracle, strict=True):
        assert result.period_gross == payment.gross, payment.run_id
        assert _posted(result, "employee_contributions") == payment.employee_inps
        employer = _posted(result, "employer_contributions")
        assert employer == payment.employer_contributions, payment.run_id
        assert _posted(result, "tfr_accrual") == payment.tfr_accrual, payment.run_id
        assert result.period_employer_cost == payment.employer_cost, payment.run_id


@pytest.mark.parametrize("name", _NAMES)
def test_the_year_matches_the_oracle(name: str) -> None:
    """Taxable, IRPEF, credits, surtax, net cash, TFR and employer cost."""
    oracle = SCENARIOS[name].oracle
    runs = _year(name).period_results
    cash = runs[-1].closing_state.cash

    assert cash.earnings.taxable == oracle.taxable
    assert _total(name, "ordinary_tax") == oracle.irpef
    recovered = _total(name, "credit_recoveries")
    assert _total(name, "credits") - recovered == oracle.credits
    assert _total(name, "surtax") == oracle.surtax
    assert sum((r.period_net for r in runs), _ZERO) == oracle.net
    assert _total(name, "tfr_accrual") == oracle.tfr
    assert sum((r.period_employer_cost for r in runs), _ZERO) == oracle.employer_cost


@pytest.mark.parametrize("name", _NAMES)
def test_owed_amounts_leave_the_totals_they_touch_short(name: str) -> None:
    """Every run carries the owed limitations; their totals decide the axes.

    A CCNL that owes nothing the engine leaves out completes the employer
    cost of every run but the one whose residual leave is not computed.
    """
    s = SCENARIOS[name]
    for result in _year(name).period_results:
        if not _owes(s, result):
            continue
        owed = {
            b.detail
            for b in result.blockers
            if b.code in {BlockerCode.OPEN_LIMITATION, BlockerCode.MISSING_FACT}
            and b.detail in s.owed
        }
        assert owed == s.owed
        if s.owed:
            assert not result.is_employer_cost_complete
            assert not result.is_payable
        else:
            features = {b.feature for b in result.blockers}
            # The unmodelled residual leave, the overtime supplement past the
            # exempt quota, the unpaid Sunday holiday and a NASpI contribution
            # decided without its case leave the employer cost short.
            short = bool(
                {
                    "termination_residual_leave",
                    "overtime",
                    "sunday_holiday",
                    "naspi_dismissal",
                }
                & features
            )
            assert result.is_employer_cost_complete is not short


_OCTOBER = PeriodId(2026, 10)
_SUNDAY_HOLIDAY = (
    BlockerCode.OPEN_LIMITATION,
    "sunday_holiday",
    "sunday_holiday_ccnl_clause",
)


def _owes(s: Scenario, result: PeriodResult) -> bool:
    """Return whether the owed amounts of ``s`` reach the run of ``result``.

    Alimentari owes the EDR of its funds on twelve months only (art. 74
    bis): the funds left unstated do not touch the fourteenth.

    Returns:
        False for an extra-month run of a scenario whose owed amounts skip
        the extra months, True otherwise.
    """
    run = result.run
    extra = run is not None and run.run_kind in {RunKind.THIRTEENTH, RunKind.FOURTEENTH}
    return s.owed_on_extra_months or not extra


def _stated_gaps(
    s: Scenario, results: tuple[PeriodResult, ...]
) -> set[tuple[BlockerCode, str, str]]:
    """Return the known gaps of the scenario, besides its owed amounts.

    Returns:
        The (code, feature, detail) of each blocker the scenario expects.
    """
    expected: set[tuple[BlockerCode, str, str]] = set()
    if s.overtime:
        expected |= {
            (BlockerCode.CALLER_SUPPLIED_RULE, "overtime", "hourly_rate"),
        }
    reason = _RESIDUAL_LEAVE_UNPAID.get(s.ccnl, "termination_basis_not_sourced")
    if s.terminated and reason is not None:
        expected.add((
            BlockerCode.CALCULATION_ISSUE,
            "termination_residual_leave",
            reason,
        ))
    if _period(s).ended_on is not None and not s.fixed_term:
        # The end does not state its NASpI case (EmploymentPeriod.naspi_case).
        expected.add((BlockerCode.MISSING_FACT, "naspi_dismissal", "naspi_case"))
    if s.ccnl == _EDIL:
        # The year scenario states worked hours but no eligible holiday count.
        expected.add((BlockerCode.MISSING_FACT, "base_salary", "paid_holiday_days"))
    ccnl = load_ccnl(s.ccnl)
    rules = ccnl.work_rules
    spec = ccnl.parameters.hourly_pay
    # A worker paid the holidays as hours takes no Sunday quota at all.
    by_hour = (
        spec is not None
        and spec.holiday_hours is not None
        and s.category in spec.categories
    )
    unsourced = not by_hour and (rules is None or rules.sunday_holidays is None)
    if unsourced and any(r.period_id.month >= _OCTOBER.month for r in results):
        # 4 October and 1 November 2026 fall on a Sunday: a CCNL whose clause
        # is not sourced may pay them; a clause that leaves 4 October out
        # takes the law (L. 151/2025 adds it to L. 260/1949 art. 2 only).
        expected.add(_SUNDAY_HOLIDAY)
    return expected


@pytest.mark.parametrize("name", _NAMES)
def test_only_the_stated_gaps_block_the_net_pay(name: str) -> None:
    """Besides the owed amounts, only the known gaps of the scenario block."""
    s = SCENARIOS[name]
    year = _year(name)
    others = {
        (b.code, b.feature, b.detail)
        for r in year.period_results
        for b in r.blockers
        if b.detail not in s.owed
    }
    expected = _stated_gaps(s, year.period_results)
    assert others == expected
    owed_only = [
        r
        for r in year.period_results
        if _owes(s, r) and {b.detail for b in r.blockers} <= s.owed
    ]
    if not owed_only:
        # Every edilizia run also carries the partial Prevedi contribution.
        assert not any(r.is_net_pay_payable for r in year.period_results)
        return
    assert {r.is_net_pay_payable for r in owed_only} == {s.net_pay_reliable}


def test_the_scenarios_are_described_for_the_validation_matrix() -> None:
    """``scenarios.json`` describes exactly the scenarios run here."""
    path = Path(__file__).with_name("scenarios.json")
    described = json.loads(path.read_text(encoding="utf-8"))

    assert {name: d["ccnl"] for name, d in described.items()} == {
        ANASTE_SCENARIO: ANASTE,
        "abi-march-cost": "bancari-abi",
        **{name: s.ccnl for name, s in SCENARIOS.items()},
    }
    for name, scenario in SCENARIOS.items():
        d = described[name]
        assert ("termination" in d["cycles"]) == scenario.terminated
        assert ("overtime" in d["variables"]) == scenario.overtime
