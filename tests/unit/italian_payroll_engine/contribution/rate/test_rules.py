"""Tests for contribution rate resolution."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.rate.rules import (
    inps_employer_rate,
    resolve_rates,
    with_employer_facts,
)
from italian_payroll_engine.contribution.zone.models import (
    AgriculturalZone,
    ZoneReduction,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fixed_term.inputs import NaspiExclusion
from italian_payroll_engine.employment.inputs import (
    Apprentice,
    FixedTerm,
    Permanent,
)
from italian_payroll_engine.sector.loaders import load_year_rules
from tests.unit.italian_payroll_engine.builders import make_domestic_year_rules
from tests.unit.italian_payroll_engine.contribution.builders import inps_year_rules

_D = Decimal


class TestResolveRates:
    """resolve_rates() by employment type and worker category."""

    def test_permanent(self) -> None:
        """Permanent: sector rates unchanged."""
        r = resolve_rates(inps_year_rules(), Permanent(), None)
        assert (r.employee_rate, r.employer_rate) == (_D("0.0919"), _D("0.2898"))

    def test_permanent_category_override(self) -> None:
        """Category-specific employer rate applies when the category matches."""
        assert resolve_rates(
            inps_year_rules(), Permanent(), WorkerCategory.IMPIEGATO
        ).employer_rate == _D("0.2471")
        assert resolve_rates(
            inps_year_rules(), Permanent(), WorkerCategory.OPERAIO
        ).employer_rate == _D("0.2898")

    def test_fixed_term_adds_naspi(self) -> None:
        """Fixed term renewed once: employer rate + 1.4% + 0.5% (L. 92/2012 c. 28)."""
        contract = FixedTerm(renewals=1, naspi_exclusion=NaspiExclusion.NONE)
        r = resolve_rates(inps_year_rules(), contract, None)
        assert r.employer_rate == _D("0.2898") + _D("0.014") + _D("0.005")
        assert r.employer_ivs_rate == _D("0.2381")

    def test_public_fixed_term_adds_ordinary_naspi_only_to_employer_rate(self) -> None:
        """INPS circ. 140/2012 §3: add 1.31% + 0.30%, outside IVS."""
        rules = load_year_rules(2026, TaxSector.PUBBLICA_AMMINISTRAZIONE, 20)
        contract = FixedTerm(renewals=0, naspi_exclusion=NaspiExclusion.NONE)
        expected = _D("0.2420") + _D("0.0131") + _D("0.0030")

        rates = resolve_rates(rules, contract, None)

        assert rates.employer_rate == expected
        assert rates.employer_ivs_rate == _D("0.2420")
        assert rates.employee_rate == _D("0.0880")

    def test_excluded_fixed_term_keeps_the_permanent_rates(self) -> None:
        """A replacement worker (c. 29 lett. a) pays the permanent rates."""
        contract = FixedTerm(naspi_exclusion=NaspiExclusion.REPLACEMENT)
        assert resolve_rates(inps_year_rules(), contract, None) == resolve_rates(
            inps_year_rules(), Permanent(), None
        )

    def test_fixed_term_takes_the_fixed_term_rate_of_its_category(self) -> None:
        """An operaio agricolo a tempo determinato owes no Fondo garanzia TFR.

        INPS circ. 43/2026: OTI 25.453%, OTD 25.253% net of INAIL; the
        operai agricoli are outside L. 92/2012 art. 2, so no surcharge.
        """
        rules = inps_year_rules()
        assert rules.inps is not None
        inps = rules.inps.model_copy(
            update={
                "employer_fixed_term_rate_by_category": {
                    WorkerCategory.OPERAIO: _D("0.25253")
                },
                "employer_rate": _D("0.25453"),
            }
        )
        agricoltura = rules.model_copy(
            update={
                "inps": inps,
                "fixed_term_exempt_categories": frozenset({WorkerCategory.OPERAIO}),
            }
        )
        assert inps_employer_rate(inps, WorkerCategory.OPERAIO) == _D("0.25453")
        contract = FixedTerm(naspi_exclusion=NaspiExclusion.NONE)
        assert resolve_rates(
            agricoltura, contract, WorkerCategory.OPERAIO
        ).employer_rate == _D("0.25253")
        assert resolve_rates(
            agricoltura, Permanent(), WorkerCategory.OPERAIO
        ).employer_rate == _D("0.25453")

    def test_apprentice_by_months(self) -> None:
        """Apprentice: statutory employee rate, employer rate stepping by months."""
        rules = inps_year_rules()
        assert resolve_rates(rules, Apprentice(months_elapsed=0), None) == (
            resolve_rates(rules, Apprentice(months_elapsed=11), None)
        )
        assert resolve_rates(
            rules, Apprentice(months_elapsed=0), None
        ).employee_rate == (_D("0.0584"))
        assert [
            resolve_rates(
                rules, Apprentice(months_elapsed=m), WorkerCategory.IMPIEGATO
            ).employer_rate
            for m in (0, 12, 24)
        ] == [_D("0.0311"), _D("0.0461"), _D("0.1161")]


def test_equivalent_family_treatment_removes_cuaf_from_the_employer_rate() -> None:
    """INPS circ. 117/2022 annex 1: the exemption removes the 0.68% CUAF."""
    rules = load_year_rules(2026, TaxSector.ENTI_PUBBLICI_ECONOMICI, 10)
    assert rules.inps is not None
    expected = rules.inps.employer_rate - _D("0.0068")
    employer = EmployerProfile(headcount=Headcount(10), cuaf_exemption=True)

    adjusted = with_employer_facts(rules, employer)

    assert adjusted.inps is not None
    assert adjusted.inps.employer_rate == expected
    assert adjusted.inps.employer_ivs_rate == rules.inps.employer_ivs_rate


def test_craft_employer_in_the_indotto_adds_cigs_to_both_rates() -> None:
    """D.Lgs. 148/2015 artt. 20 and 23: above 15, add 0.60% and 0.30%."""
    rules = load_year_rules(2026, TaxSector.ARTIGIANATO, 16)
    assert rules.inps is not None
    expected_employer = rules.inps.employer_rate + _D("0.006")
    expected_employee = rules.inps.employee_rate + _D("0.003")
    employer = EmployerProfile(headcount=Headcount(16), cigs_indotto=True)

    adjusted = with_employer_facts(rules, employer)

    assert adjusted.inps is not None
    assert adjusted.inps.employer_rate == expected_employer
    assert adjusted.inps.employee_rate == expected_employee


def test_mountain_zone_reduces_the_employer_rates() -> None:
    """30.3% becomes 0.3% plus one quarter of 30%; IVS goes from 24% to 6%."""
    rules = inps_year_rules()
    assert rules.inps is not None
    inps = rules.inps.model_copy(
        update={
            "employer_rate": _D("0.303"),
            "employer_ivs_rate": _D("0.24"),
            "zone_reduction": ZoneReduction(
                disadvantaged=_D("0.68"), mountain=_D("0.75"), excluded_rate=_D("0.003")
            ),
        }
    )
    adjusted = with_employer_facts(
        rules.model_copy(update={"inps": inps}),
        EmployerProfile(
            headcount=Headcount(10), agricultural_zone=AgriculturalZone.MOUNTAIN
        ),
    )
    assert adjusted.inps is not None
    assert adjusted.inps.employer_rate == _D("0.078")
    assert adjusted.inps.employer_ivs_rate == _D("0.06")


class TestResolveRatesGuard:
    """resolve_rates() raises when rules.inps or rules.apprentice is None."""

    def test_none_inps_raises(self) -> None:
        """Domestic rules (inps=None) must raise TypeError from resolve_rates."""
        domestic_rules = make_domestic_year_rules()
        with pytest.raises(TypeError, match="resolve_rates requires standard INPS"):
            resolve_rates(domestic_rules, Permanent(), None)
