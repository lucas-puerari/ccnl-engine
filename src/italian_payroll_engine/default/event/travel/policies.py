(
    """Defaults of the fields of"""
    """ :class:`~italian_payroll_engine.events.TravelAllowanceEvent`."""
)

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.default.models import absence_is_fact

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.default.models import FieldDefault

__all__ = ["TRAVEL_DEFAULTS"]

#: Classification of each defaulted field of a trasferta.
TRAVEL_DEFAULTS: Mapping[str, FieldDefault] = {
    "TravelAllowanceEvent.daily_amount": absence_is_fact(
        "the CCNL amount of the hours away; an amount of the employer's "
        "policy is a fact the event records"
    ),
    "TravelAllowanceEvent.hours_away": absence_is_fact(
        "read only without daily_amount, which then requires it"
    ),
    "TravelAllowanceEvent.tfr_base": absence_is_fact(
        "the TFR rule of the CCNL; a CCNL that states none (Studi art. 115) "
        "requires it on the event, which is otherwise rejected; the agreed "
        "diaria of the operatori di vendita of Commercio enters by half, or by "
        "its taxable part when larger"
    ),
    "TravelAllowanceEvent.abroad": absence_is_fact(
        "a trasferta in Italy; abroad is a fact the event records"
    ),
    "TravelAllowanceEvent.trasfertista": absence_is_fact(
        "an ordinary trasferta; a worker bound to always different places "
        "is a fact of the contract"
    ),
    "TravelAllowanceEvent.not_travelled": absence_is_fact(
        "days of trasferta; the days an agreed diaria is owed a share of "
        "because the worker was not sent travelling are a fact the event records"
    ),
    "TravelAllowanceEvent.mission_hours": absence_is_fact(
        "read only by a CCNL that sets the diaria by mission duration "
        "(Studi art. 115, Forze di polizia) and without daily_amount; some "
        "clauses pay with a notice when it is unstated (Federdat GPG art. 100)"
    ),
    "TravelAllowanceEvent.habitual_travel": absence_is_fact(
        "occasional travel; travel habitual to the job is a fact of the "
        "contract that lowers the diaria where the CCNL says so"
    ),
    "TravelAllowanceEvent.mission_over_month": absence_is_fact(
        "a mission within one calendar month; a longer one is a fact the "
        "event records, which lowers the diaria where the CCNL says so"
    ),
    "TravelAllowanceEvent.mission_over_two_months": absence_is_fact(
        "a mission within two calendar months; a longer one is a fact the "
        "event records, which lowers the diaria further where the CCNL says so"
    ),
    "TravelAllowanceEvent.destination_population": absence_is_fact(
        "the standard destination rate; state the population to select a larger "
        "town rate where the CCNL distinguishes town sizes"
    ),
    "TravelAllowanceEvent.host_province": absence_is_fact(
        "works in the province of the ordinary pay; another one, whose higher "
        "indennità territoriale is due on the days with the overnight stay "
        "(Edilizia ANCE operai art. 21 A), is a fact the event records"
    ),
    "TravelAllowanceEvent.hourly_service": absence_is_fact(
        "a trasferta; a service paid by the hour away (Mobilità Area AF art. "
        "77.2, the train crews) is a fact the event records"
    ),
    "TravelAllowanceEvent.company_dormitory": absence_is_fact(
        "an overnight stay outside a company dormitory (Autoferrotranvieri art. "
        "20 c. 11: the night in a dormitory pays 10% instead of 40%)"
    ),
    "TravelAllowanceEvent.reduced_diaria": absence_is_fact(
        "an ordinary trasferta; an absence on shift of the travelling staff "
        "(Autoferrotranvieri art. 83/A) is a fact the event records"
    ),
    "TravelAllowanceEvent.meals": absence_is_fact(
        "read only by a CCNL that pays the trasferta by meals and lodging "
        "(Federmeccanica): there, unstated, the event without daily_amount is "
        "rejected"
    ),
    "TravelAllowanceEvent.agreed_at_hiring": absence_is_fact(
        "read only by a CCNL that pays a share of the daily minimum (Lavoro "
        "domestico art. 33): there, unstated, the event without daily_amount "
        "is rejected"
    ),
    "TravelAllowanceEvent.mission_days": absence_is_fact(
        "read only by a CCNL that pays a mission of several days only "
        "(AGIDAE Scuola art. 36 c. 2): there, unstated, the event without "
        "daily_amount is rejected"
    ),
    "TravelAllowanceEvent.mission_day": absence_is_fact(
        "read only by a CCNL whose share of the daily pay steps down with the "
        "days of the mission (Tessile moda artigianato art. 85, vetro "
        "impiegati): there, unstated, the event without daily_amount is "
        "rejected"
    ),
    "TravelAllowanceEvent.distance_km": absence_is_fact(
        "read only by a CCNL that pays bands by the kilometres of the trip "
        "(Contoterzismo art. 25): there, unstated, the event without "
        "daily_amount is rejected"
    ),
    "TravelAllowanceEvent.board_in_kind": absence_is_fact(
        "read only by a CCNL that pays bands of hours away when board and "
        "lodging are agreed in kind (Autorimesse art. 22): there, unstated, "
        "the event without daily_amount is rejected"
    ),
    "TravelAllowanceEvent.breakfast": absence_is_fact(
        "no separate breakfast was claimed for the mission days"
    ),
    "TravelAllowanceEvent.overnight": absence_is_fact(
        "read by a CCNL whose diaria depends on the overnight stay: unstated, "
        "the event of such a CCNL without daily_amount is rejected"
    ),
    "TravelAllowanceEvent.eligible_meal_expenses": absence_is_fact(
        "no request to price documented meals when approved meal cost is unstated"
    ),
    "TravelAllowanceEvent.special_mission": absence_is_fact(
        "ordinary trip unless the caller confirms a special mission instead"
    ),
    "TravelAllowanceEvent.fuel_mileage": absence_is_fact(
        "no authorised journey priced from a fuel rate and tolls"
    ),
    "TravelAllowanceEvent.mileage_reimbursement": absence_is_fact(
        "no mileage refund without an employer-confirmed total expense on the "
        "event; no rate is inferred from distance alone"
    ),
    "TravelAllowanceEvent.documented_refund": absence_is_fact(
        "no repayment of an actual expense without an approved cost, its "
        "contractual clause and the exempt portion established by the caller"
    ),
    "TravelAllowanceEvent.documented_expenses": absence_is_fact(
        "read only by a CCNL that pays a share of the documented board and "
        "lodging (Tabacco art. 36): there, unstated on a day with an "
        "overnight stay, the event without daily_amount is rejected"
    ),
    "TravelAllowanceEvent.travel_hours": absence_is_fact(
        "read only by a CCNL that pays the hours of travel outside the "
        "working hours (Laterizi art. 89, Forze di polizia): there, unstated, "
        "the event without daily_amount pays the allowance alone with a notice, "
        "and where a share of the pay is due without an allowance is rejected"
    ),
    "TravelAllowanceEvent.travel_hours_at_work": absence_is_fact(
        "read only by a CCNL that pays whole the first hours of travel of a "
        "day (Terme art. 40): there, unstated, the event with travel_hours "
        "and without daily_amount is rejected"
    ),
    "TravelAllowanceEvent.night_overlap": absence_is_fact(
        "read only by a CCNL that pays the night allowance on an absence "
        "overlapping the night hours (Logistica art. 16): there, unstated "
        "under 18 hours, the event is rejected"
    ),
    "TravelAllowanceEvent.worked_hours": absence_is_fact(
        "read only by a CCNL that pays a share of the hourly pay for the "
        "hours worked on a day trip (Legno-lapidei art. 48 A): there, "
        "unstated, the event without daily_amount is rejected"
    ),
    "TravelAllowanceEvent.rest_day_part": absence_is_fact(
        "read only by a CCNL that pays one more quota of a mission on a "
        "non-working day (Energia art. 42): there, unstated, the event "
        "without daily_amount is rejected"
    ),
    "TravelAllowanceEvent.trip_pay": absence_is_fact("no pay by the trip agreed"),
    "TravelAllowanceEvent.harsh_site": absence_is_fact(
        "neither in the high mountains nor underground, where Federmeccanica "
        "raises the amounts by 10%"
    ),
    "TravelAllowanceEvent.sick_days": absence_is_fact(
        "no day of illness or injury away, which Federmeccanica pays for ten"
    ),
    "TravelAllowanceEvent.sick_days_before": absence_is_fact(
        "no day of the same illness away paid by another event or run"
    ),
    "TravelAllowanceEvent.relocation": absence_is_fact(
        "a trasferta; a transfer of the place of work is a fact the event "
        "records, taxed as art. 51 c. 7 TUIR"
    ),
    "TravelAllowanceEvent.relocation_scope": absence_is_fact(
        "read only by a CCNL that pays a transfer by its distance (Mobilità Area "
        "AF art. 78): there, unstated, the transfer without daily_amount is "
        "rejected"
    ),
    "TravelAllowanceEvent.dependants": absence_is_fact(
        "the worker moves alone; the dependants moving along are a fact of the transfer"
    ),
    "TravelAllowanceEvent.dependent_children": absence_is_fact(
        "no children move along; they are a fact of the transfer"
    ),
    "TravelAllowanceEvent.relocation_exempt_used": absence_is_fact(
        "the first payment of the transfer in the year; an exemption already "
        "applied is a fact of the earlier runs"
    ),
}
