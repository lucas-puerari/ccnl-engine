"""Classifications of optional medical-visit event fields."""

from __future__ import annotations

from italian_payroll_engine.default.models import absence_is_fact

MEDICAL_DEFAULTS = {
    "MedicalVisitEvent.hours": absence_is_fact(
        "whole-day leave with an accessory-pay cut; hours indicate protected "
        "hourly leave"
    ),
    "MedicalVisitEvent.used_hours": absence_is_fact(
        "unknown previously used hours: the leave bank cannot be confirmed "
        "and a notice is posted"
    ),
    "MedicalVisitEvent.daily_hours": absence_is_fact(
        "unknown scheduled daily hours: a whole-day visit retains certain sick pay "
        "and reports that the contractual hours cap cannot be checked"
    ),
}
