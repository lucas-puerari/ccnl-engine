"""Default policies of the apprenticeship contract."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import (
    FactEnforcement,
    absence_is_fact,
    requires_fact,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault


APPRENTICE_DEFAULTS: Mapping[str, FieldDefault] = {
    "Apprentice.months_as_of": absence_is_fact(
        "a run counts months_elapsed as stated; a year plan dates it at its "
        "first month and advances it run by run"
    ),
    "Apprentice.levels_below": absence_is_fact(
        "read only by an apprenticeship track the hiring contract states "
        "(Gomma Plastica art. 2 c. 8): there, unstated, the run is rejected"
    ),
    "Apprentice.initial_level": absence_is_fact(
        "the apprentice is still at the level of the hire; read only by the "
        "notice of a resignation (Gomma Plastica art. 2 A c. 15)"
    ),
    "Apprentice.prior_rate": absence_is_fact(
        "no professionalising apprenticeship preceded the dual one"
    ),
    "Apprentice.programme": absence_is_fact(
        "a professionalising apprenticeship (D.Lgs. 81/2015 art. 44), the one "
        "the apprenticeship tracks of the CCNL pay"
    ),
    "Apprentice.school_year": requires_fact(
        "base_salary",
        "employment.contract_type.school_year",
        FactEnforcement.REPORTED,
        "unknown school year: a dual track paying by it raises a missing-fact error",
    ),
    "Apprentice.programme_months": requires_fact(
        "base_salary",
        "employment.contract_type.programme_months",
        FactEnforcement.REPORTED,
        "unknown programme length: a dual track paying by its half or length "
        "raises a missing-fact error",
    ),
    "Apprentice.training_ends_on": absence_is_fact(
        "no employer-communicated end was supplied; a CCNL with suspension "
        "extensions rejects an unknown end at training completion unless "
        "the suspension history is supplied"
    ),
    "Apprentice.suspension_days": absence_is_fact(
        "no verified suspension history was supplied; this is not a claim "
        "that there were no suspensions, and completion without an end date "
        "is blocked"
    ),
    "Apprentice.hours": requires_fact(
        "base_salary",
        "employment.contract_type.hours",
        FactEnforcement.REPORTED,
        "unknown hours: a first- or third-level apprentice raises a missing-fact error",
    ),
    "Apprentice.ratei_hours": requires_fact(
        "base_salary",
        "employment.contract_type.ratei_hours",
        FactEnforcement.REPORTED,
        "unknown hours of the ratei: the final settlement of a first- or "
        "third-level apprentice liquidating extra months raises a "
        "missing-fact error",
    ),
    "Apprentice.objective_one_area": requires_fact(
        "base_salary",
        "employment.contract_type.objective_one_area",
        FactEnforcement.REPORTED,
        "unknown area: a CCNL paying the apprentices of Objective 1 areas "
        "apart raises a missing-fact error",
    ),
    "Apprentice.track": requires_fact(
        "base_salary",
        "employment.contract_type.track",
        FactEnforcement.REPORTED,
        "the unique track of the level; several tracks raise an input error",
    ),
    "Apprentice.fixed_term": absence_is_fact(
        "a permanent apprenticeship (D.Lgs. 81/2015 art. 41 c. 1); a seasonal "
        "one with a term (art. 44 c. 5) is a fact the caller states"
    ),
    "Apprentice.failed_title_extension_start_month": absence_is_fact(
        "ordinary apprenticeship progression, or a competence-consolidation "
        "extension; a failed-title extension is a fact the caller states, "
        "and only a sourced first-level track can pay its previous-year phase"
    ),
    "Apprentice.hired_on_unemployment_benefit": requires_fact(
        "inps_employer",
        "employment.contract_type.hired_on_unemployment_benefit",
        FactEnforcement.REPORTED,
        "unknown hire: in the twelve months after the training the run keeps "
        "the apprentice rates and raises a missing-fact issue",
    ),
    "Apprentice.valuation_passed": requires_fact(
        "base_salary",
        "employment.contract_type.valuation_passed",
        FactEnforcement.REPORTED,
        "unknown valuation: a track whose first period ends earlier for who is "
        "found fit pays the whole period, with a notice of the other amount",
    ),
    "Apprentice.advancement_held": absence_is_fact(
        "the school objectives were met and the rate advances; objectives not "
        "met are a fact the caller states, and only a sourced dual track "
        "keeps the previous year's rate"
    ),
}
