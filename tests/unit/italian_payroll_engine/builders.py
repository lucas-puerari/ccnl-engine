"""Pure factory functions shared across the test suite.

These are plain functions (not pytest fixtures) so they can be imported
from any module, including non-pytest code such as builders.py.
"""

from __future__ import annotations

import copy
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

from italian_payroll_engine.agreement.facade import CCNL
from italian_payroll_engine.calendar.tax_year.rules import DEFAULT_PAYMENT_DAY
from italian_payroll_engine.employer.inputs import (
    EmployerProfile,
    Headcount,
    InailCoverage,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.irpef.models import WorkDeductionMinimum, WorkDeductionRules
from italian_payroll_engine.pension_fund.inputs import NoPensionFund
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.inputs import PeriodFacts
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.sector.models import YearRules
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.calendar.inputs import CalendarOverride
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.irpef.declaration.inputs import PriorYearTaxFacts
    from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
    from italian_payroll_engine.period.context.services import RunContext

# ---------------------------------------------------------------------------
# Shared raw data — canonical source for inline fixtures across the test suite
# ---------------------------------------------------------------------------

#: 2026 IRPEF marginal tax brackets (Art. 11 TUIR post L. 207/2024).
IRPEF_BRACKETS_2026: list[dict[str, Any]] = [
    {"up_to": "28000.00", "rate": "0.23"},
    {"up_to": "50000.00", "rate": "0.33"},
    {"up_to": None, "rate": "0.43"},
]

#: INPS rates for terziario sector (no ceiling, simplified).
INPS_RATES_TERZIARIO: dict[str, Any] = {
    "employee_rate": "0.0919",
    "employee_ivs_rate": "0.0919",
    "employer_rate": "0.2898",
    "employer_ivs_rate": "0.2381",
    "ceiling": None,
}

#: Apprentice rates for a large firm (L. 296/2006 art. 1 c. 773 + NASpI).
APPRENTICE_RATES_LARGE_FIRM: dict[str, Any] = {
    "employee_rate": "0.0584",
    "employee_ivs_rate": "0.0584",
    "employer_rate_months_0_11": "0.1161",
    "employer_ivs_rate_months_0_11": "0.1000",
    "employer_rate_months_12_23": "0.1161",
    "employer_ivs_rate_months_12_23": "0.1000",
    "employer_rate_after": "0.1161",
    "employer_ivs_rate_after": "0.1000",
}

#: Flat per-hour domestic contribution table (INPS Circ. 9/2026, con CUAF).
DOMESTIC_CONTRIBUTIONS: dict[str, Any] = {
    "weekly_hours_threshold": 24,
    "hours_bracket": {
        "employee_per_hour": "0.31",
        "employer_per_hour": "0.93",
        "employer_per_hour_fixed_term": "1.01",
    },
    "wage_brackets": [
        {
            "hourly_rate_up_to": "9.61",
            "employee_per_hour": "0.43",
            "employer_per_hour": "1.27",
            "employer_per_hour_fixed_term": "1.39",
        },
        {
            "hourly_rate_up_to": "11.70",
            "employee_per_hour": "0.48",
            "employer_per_hour": "1.44",
            "employer_per_hour_fixed_term": "1.57",
        },
        {
            "hourly_rate_up_to": None,
            "employee_per_hour": "0.59",
            "employer_per_hour": "1.75",
            "employer_per_hour_fixed_term": "1.91",
        },
    ],
}

#: Percentage track: destination level 4 paid at 80% throughout.
TRACK_PERCENTAGE: dict[str, Any] = {
    "type": "percentage",
    "name": "standard",
    "destination_levels": ["4"],
    "periods": [{"months_from": 0, "months_until": None, "percentage": "0.80"}],
}

#: Under-classification track: destination level 4 paid one level below.
TRACK_UNDER_CLASSIFICATION: dict[str, Any] = {
    "type": "under_classification",
    "name": "standard",
    "destination_levels": ["4"],
    "periods": [{"months_from": 0, "months_until": None, "levels_below": 1}],
}


#: Verified ruleset identity dict for test fixtures.
TEST_RULESET_VERIFIED: dict[str, Any] = {
    "id": "test/rules",
    "version": "2026.2",
    "effective_from": "2026-01-01",
    "effective_until": None,
    "published_at": "2026-01-01",
    "source": "https://example.com",
    "source_type": "official_primary",
    "source_hash": "e" * 64,
}

#: Minimal provenance dict for test fixtures — method "manual", unverified.
TEST_PROV: dict[str, Any] = {
    "status": "derived",
    "location": {
        "source_document": {
            "document_id": "test-doc",
            "title": "Test Source",
            "kind": "tabella_retributiva",
            "url": "https://example.com",
        },
        "section": "Test section",
    },
    "extraction": {
        "method": "manual",
        "extraction_timestamp": "2026-01-01T00:00:00",
        "verification_status": "unverified",
        "effective_from": "2020-01-01",
    },
}


def _series(value: str, valid_from: str = "2020-01-01") -> dict[str, Any]:
    return {
        "periods": [{"valid_from": valid_from, "valid_until": None, "value": value}]
    }


def _series_with_prov(value: str, valid_from: str = "2020-01-01") -> dict[str, Any]:
    """Like _series but includes provenance on each period (required by validator).

    Returns:
        A TimeSeries-compatible dict with a single provenance-bearing period.
    """
    return {
        "periods": [
            {
                "valid_from": valid_from,
                "valid_until": None,
                "value": value,
                "provenance": TEST_PROV,
            }
        ]
    }


def _level(code: str, order: int, salary: str) -> dict[str, Any]:
    return {
        "code": code,
        "order": order,
        "description": f"Level {code}",
        "base_salary": _series_with_prov(salary),
        "fixed_allowances": [],
        "provenance": TEST_PROV,
    }


#: Art. 13 TUIR constants of 2026 (``irpef/work_deduction/2026.json``),
#: without provenance: the model has no default, so tests state them.
WORK_DEDUCTION_2026 = WorkDeductionRules(
    detr_flat=Decimal(1955),
    detr_a=Decimal(1910),
    detr_b_coeff=Decimal(1190),
    detr_b_span=Decimal(13000),
    detr_c_span=Decimal(22000),
    detr_lo=Decimal(15000),
    detr_mid=Decimal(28000),
    detr_high=Decimal(50000),
    detr_increment=Decimal(65),
    increment_lo=Decimal(25000),
    increment_hi=Decimal(35000),
    seventy_five=Decimal(75),
    minimum=WorkDeductionMinimum(open_ended=Decimal(690), fixed_term=Decimal(1380)),
)


def make_year_rules(
    brackets: list[dict[str, Any]] | None = None,
    inps: dict[str, Any] | None = None,
    apprentice: dict[str, Any] | None = None,
    sterilizzazione_detrazioni: dict[str, Any] | None = None,
    ulteriore_detrazione: dict[str, Any] | None = None,
    ruleset: dict[str, Any] | None = TEST_RULESET_VERIFIED,
    inps_ruleset: dict[str, Any] | None = TEST_RULESET_VERIFIED,
) -> YearRules:
    """Build a YearRules instance for testing. Defaults to the 2026 terziario values.

    Args:
        brackets: IRPEF bracket list; defaults to 2026 statutory values.
        inps: Raw INPS rates dict; defaults to terziario rates.
        apprentice: Raw apprentice rates dict; defaults to large-firm values.
        sterilizzazione_detrazioni: Optional art. 16-ter c. 5-bis TUIR block
            (L. 199/2025 art. 1 c. 4), ``{"threshold": ..., "reduction":
            ...}``.  The payroll does not apply it.
        ulteriore_detrazione: Optional override for ulteriore detrazione
            rules (Art. 1 c. 6 L. 207/2024). Pass ``{"threshold_low": ...,
            "threshold_mid": ..., "threshold_high": ...,
            "max_amount": ...}`` to activate.
        ruleset: Ruleset identity dict for the tax rules; defaults to a
            verified identity so orchestrator tests can reach ``"high"``
            confidence. Pass ``None`` to simulate absent identity.
        inps_ruleset: Ruleset identity dict for the INPS rules; same
            default and semantics as ``ruleset``.

    Returns:
        A validated YearRules instance.
    """
    raw: dict[str, Any] = {
        "year": 2026,
        "irpef_brackets": brackets or IRPEF_BRACKETS_2026,
        "fixed_term_additional_rate": "0.014",
        "fixed_term_renewal_increment": "0.005",
        "inps": inps or INPS_RATES_TERZIARIO,
        "apprentice": apprentice or APPRENTICE_RATES_LARGE_FIRM,
        "tfr": {"accrual_divisor": "13.5"},
        "work_deduction": WORK_DEDUCTION_2026,
    }
    if ruleset is not None:
        raw["ruleset"] = ruleset
    if inps_ruleset is not None:
        raw["inps_ruleset"] = inps_ruleset
    if sterilizzazione_detrazioni is not None:
        raw["sterilizzazione_detrazioni"] = sterilizzazione_detrazioni
    if ulteriore_detrazione is not None:
        raw["ulteriore_detrazione"] = ulteriore_detrazione
    return YearRules.model_validate(raw)


def make_domestic_year_rules() -> YearRules:
    """Build a YearRules with domestic flat-hour contributions (no standard INPS).

    Returns:
        A validated YearRules with domestic_contributions set and inps=None.
    """
    return YearRules.model_validate({
        "year": 2026,
        "irpef_brackets": IRPEF_BRACKETS_2026,
        "fixed_term_additional_rate": "0.014",
        "fixed_term_renewal_increment": "0.005",
        "domestic_contributions": DOMESTIC_CONTRIBUTIONS,
        "tfr": {"accrual_divisor": "13.5"},
        "work_deduction": WORK_DEDUCTION_2026,
    })


def make_ccnl_dict(*, app_type: str = "percentage") -> dict[str, Any]:
    """Return a minimal three-level CCNL dict (levels 2, 3, 4) as raw data.

    Level 4 has a seniority increment of 20.00; levels 2 and 3 have none.

    Returns:
        A dict suitable for passing to CCNL.model_validate().
    """
    if app_type == "percentage":
        tracks = [copy.deepcopy(TRACK_PERCENTAGE)]
    elif app_type == "under_classification":
        tracks = [copy.deepcopy(TRACK_UNDER_CLASSIFICATION)]
    else:
        tracks = []
    return {
        "schema_version": "0.6",
        "meta": {
            "ccnl_id": "test",
            "name": "Test CCNL",
            "cnel_code": "X001",
            "sector": "test",
            "family": {"id": "commercio", "reason": "Test CCNL of the trade family."},
            "tax_sector": "terziario",
            "signatories": ["A", "B"],
            "sources": [
                {
                    "document_id": "example-com",
                    "title": "https://example.com",
                    "kind": "altro",
                    "url": "https://example.com",
                    "pages": [],
                    "published_on": None,
                }
            ],
            "extraction": {
                "method": "manual",
                "model": None,
                "extraction_timestamp": "2026-01-01T00:00:00Z",
                "verification_status": "verified",
            },
        },
        "coverage": {
            "notes": (
                []
                if tracks
                else [
                    {
                        "kind": "missing",
                        "text": "apprenticeship not modelled.",
                        "capability": "base_salary",
                    }
                ]
            ),
        },
        "parameters": {
            "hourly_divisor": _series("168"),
            "additional_months": _series_with_prov("12"),
            "seniority_increments": {
                "cadence_months": 36,
                "maximum_count": 10,
                "amount_by_level": {"4": _series("20.00")},
                "provenance": TEST_PROV,
            },
        },
        "levels": [
            _level("2", 2, "600.00"),
            _level("3", 3, "800.00"),
            _level("4", 4, "1000.00"),
        ],
        "apprenticeship": tracks,
    }


def make_minimal_ccnl(*, app_type: str = "percentage") -> CCNL:
    """Build a minimal three-level CCNL with configurable apprenticeship type.

    Returns:
        A validated CCNL instance.
    """
    return CCNL.model_validate(make_ccnl_dict(app_type=app_type))


# ---------------------------------------------------------------------------
# Payroll inputs
# ---------------------------------------------------------------------------

#: Employer of 50 employees, the headcount the fixtures assume; the fixtures
#: leave the INAIL premium out of the employer cost.  24 June is a working day
#: from 2025 to 2027, so the patron saint pays no Sunday quota.
EMPLOYER_50 = EmployerProfile(
    patron_saint_day="06-24",
    provincial_pay_element=False,
    headcount=Headcount(50),
    inail_rate=InailCoverage.NOT_APPLICABLE,
)


def year_plan(
    year: int,
    ccnl_id: str,
    level_code: str,
    *,
    employer: EmployerProfile = EMPLOYER_50,
    facts: PeriodFacts | None = None,
    events: Mapping[int, tuple[WorkEvent, ...]]
    | Mapping[str, tuple[WorkEvent, ...]]
    | Mapping[int | str, tuple[WorkEvent, ...]]
    | None = None,
    prior_year: PriorYearTaxFacts | None = None,
    calendar_override: CalendarOverride | None = None,
    payment_day: int = DEFAULT_PAYMENT_DAY,
    opening_state: PeriodState | None = None,
    current_year: CurrentYearTaxFacts | None = None,
    **employment: Any,  # noqa: ANN401
) -> CompetenceYearPlan:
    """Build a :class:`CompetenceYearPlan` whose runs share the same facts.

    Every run takes ``facts``; a run keyed in ``events`` takes ``facts`` with
    those events.  ``employment`` holds the :class:`Employment` fields other
    than the CCNL and the level; the contract defaults to
    :class:`~italian_payroll_engine.inputs.Permanent`, the seniority to
    :func:`~tests.knowledge.italian_payroll_engine.seniority.builders.new_hire`
    of ``year``, the category of a
    Metalmeccanico Federmeccanica level, which fixes none, to impiegato (the
    industria INPS employer rate depends on it) and its roles to none, the
    TFR fund to
    :func:`~tests.knowledge.italian_payroll_engine.severance.builders.no_tfr_fund` of
    ``year`` and the TFR stays in
    the company (``tfr_treasury_fund=False``), not enrolled in a pension
    fund.  ``prior_year`` defaults to
    :data:`~tests.integration.italian_payroll_engine.irpef.declaration.builders.RENEWAL_WAIVED`.

    Returns:
        The year input.
    """
    employment.setdefault("contract_type", Permanent())
    if ccnl_id == "metalmeccanico-federmeccanica":
        employment.setdefault("category", WorkerCategory.IMPIEGATO)
        employment.setdefault("roles", frozenset())
    employment.setdefault("seniority", new_hire(year))
    employment.setdefault("tfr_fund", no_tfr_fund(year))
    employment.setdefault("tfr_treasury_fund", False)
    employment.setdefault("pension_fund", NoPensionFund())
    base = facts if facts is not None else PeriodFacts()
    return CompetenceYearPlan(
        year=year,
        employment=Employment(ccnl_id=ccnl_id, level_code=level_code, **employment),
        employer=employer,
        prior_year=prior_year if prior_year is not None else RENEWAL_WAIVED,
        periods={
            key: replace(base, events=run_events)
            for key, run_events in (events or {}).items()
        },
        default_facts=base,
        calendar_override=calendar_override,
        payment_day=payment_day,
        opening_state=opening_state,
        current_year=current_year,
    )


def run_context(
    ccnl_id: str = "metalmeccanico-federmeccanica",
    level_code: str = "C3",
    *,
    month: int = 3,
    **fields: Any,  # noqa: ANN401
) -> RunContext:
    """Build the context of one 2026 run, paid on the 27th.

    ``fields`` are the :class:`PeriodCalculationRequest` fields that differ
    from a new hire of an employer of 50.

    Returns:
        What ``build_context`` gives for the request.
    """
    fields.setdefault("employer", EMPLOYER_50)
    fields.setdefault("payment_date", date(2026, month, 27))
    fields.setdefault("seniority", new_hire())
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=month),
        ccnl_id=ccnl_id,
        level_code=level_code,
        **fields,
    )
    return build_context(request, bundled_repository(), bundled_policies())
