"""Hand oracle: the EDR 2024 of the Autoferrotranvieri on the other institutes.

Intesa 11 dicembre 2024, p. 2: "Tale EDR viene erogato per 14 mensilità, non
rientra nella retribuzione normale, è comprensivo dell'incidenza su tutti gli
istituti diretti, indiretti e differiti di legge e di contratto e non è utile
ai fini del trattamento di fine rapporto e della contribuzione del Fondo
Priamo."  Parametro 100: tabellare 1,288.97 (March 2026) and 1,346.11 (from
August 2026), EDR 22.86 (40 x 100 / 175).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.sickness.builders import sickness_episode

_SLUG = "autoferrotranvieri-internavigatori"
_CNEL_735 = "cnel-735"
_EXCLUDED = ("EDR_2024", "TRATT_INTEGRATIVO", "TRATT_INTEGRATIVO_50")


def _run(year: int, month: int, *events: object) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(80)),
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            ccnl_id=_SLUG,
            level_code="100",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=events,  # type: ignore[arg-type]
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _items(result: PeriodResult) -> dict[str, Decimal]:
    return {item.item_id: item.amount for item in result.pay_items}


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_the_edr_is_paid_whole_in_a_month_of_sickness() -> None:
    """Five sick days, 9 to 13 March 2026: the quota is the tabellare's.

    Absence 1,288.97 x 5 / 26 = 247.88 and carenza 1,288.97 x 3 / 26 =
    148.73; with the EDR they were 252.28 and 151.37.  The EDR is neither
    deducted nor topped up.
    """
    episode = sickness_episode("s", date(2026, 3, 9), date(2026, 3, 13))
    items = _items(_run(2026, 3, episode))

    assert items["allowance_EDR_2024_2026-03-regular"] == Decimal("22.86")
    assert items["2026-03-regular_evt0_abs"] == money(
        Decimal("1288.97") * 5 / Decimal(26)
    )
    assert items["2026-03-regular_evt0_crnz"] == money(
        Decimal("1288.97") * 3 / Decimal(26)
    )


def test_a_holiday_on_sunday_pays_the_quota_without_the_edr() -> None:
    """25 April 2027 is a Sunday: 1,346.11 / 26 = 51.77, not 52.65."""
    items = _items(_run(2027, 4))

    assert items["sunday_holiday_2027-04-regular"] == money(
        Decimal("1346.11") / Decimal(26)
    )


@pytest.mark.census("autoferrotranvieri-internavigatori")
def test_the_edr_stays_in_the_extra_months_and_out_of_the_tfr() -> None:
    """14 mensilità: no cut for the 13th and 14th; no TFR, no absence quota."""
    ccnl = load_ccnl(_SLUG)
    edr = [
        a
        for level in ccnl.levels
        for a in level.fixed_allowances
        if a.code == "EDR_2024"
    ]

    assert len(edr) == len(ccnl.levels)
    assert {a.months_per_year for a in edr} == {None}
    assert {a.tfr_relevant for a in edr} == {False}
    assert {a.absence_relevant for a in edr} == {False}
    assert {a.indemnity_relevant for a in edr} == {False}


def test_the_edr_is_out_of_every_quota_of_the_retribuzione_normale() -> None:
    """Hourly base, travel bands of each sub-sector and Sunday holiday.

    The trattamento integrativo repeats the clause and is out of them too.
    """
    work = load_ccnl(_SLUG).work_rules
    assert work is not None
    travel = work.travel_allowance
    assert travel is not None
    assert work.time_supplements is not None

    assert work.time_supplements.hourly_base_excluded == _EXCLUDED
    assert travel.bands_excluded == _EXCLUDED
    assert travel.by_subsector["ferrovie"].bands_excluded == _EXCLUDED
    assert travel.by_subsector["navigazione"].bands_excluded == _EXCLUDED
    assert work.sunday_holidays is not None
    assert work.sunday_holidays.excluded == frozenset(_EXCLUDED)


def test_bands_of_art_11_are_verified_on_the_cnel_deposit() -> None:
    """Overtime and supplement bands on art. 17 of the Testo unico, CNEL 735.

    RIPOSO stays derived: paying the rest-day hours apart comes from the AN
    25 luglio 1997 art. 14, read only in a compilation.
    """
    supplements = load_ccnl(_SLUG).work_rules.time_supplements  # type: ignore[union-attr]
    assert supplements is not None
    bands = [*supplements.overtime_bands, *supplements.supplement_bands]
    status = {b.code: b.provenance.status for b in bands}
    source = {b.code: b.provenance.location.source_document.document_id for b in bands}

    assert status.pop("RIPOSO") is ProvenanceStatus.DERIVED
    assert set(status.values()) == {ProvenanceStatus.VERIFIED}
    assert {source[code] for code in status} == {_CNEL_735}


def test_the_hourly_base_and_divisor_cite_the_cnel_deposits() -> None:
    """Art. 3 of 2000 (CNEL 728) and art. 15 of 1976 (CNEL 735): 195."""
    ccnl = load_ccnl(_SLUG)
    supplements = ccnl.work_rules.time_supplements  # type: ignore[union-attr]
    assert supplements is not None
    base = supplements.hourly_base_provenance
    assert base is not None
    (period,) = ccnl.parameters.hourly_divisor.periods
    divisor = period.provenance
    assert divisor is not None

    assert base.status is ProvenanceStatus.VERIFIED
    assert base.location.source_document.document_id == "cnel-728"  # type: ignore[union-attr]
    assert period.value == Decimal(195)
    assert divisor.status is ProvenanceStatus.VERIFIED
    assert divisor.location.source_document.document_id == _CNEL_735  # type: ignore[union-attr]
