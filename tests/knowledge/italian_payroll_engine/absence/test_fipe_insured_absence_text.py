"""FIPE ANGEM signed CCNL, PDF 32a2831b6ff1.

Art. 191, p. 135: "in caso di infortunio il datore di lavoro corrisponderà
una integrazione dell'indennità corrisposta dall'INAIL fino a raggiungere
il cento per cento della retribuzione" (scan, OCR corrected).
Art. 200, p. 140: "Durante il congedo di maternità ... per un periodo di
cinque mesi ... un'integrazione dell'indennità" to 100% net pay
(scan, OCR corrected).
Art. 190, p. 134: "alla normale retribuzione da corrispondersi da parte dei
datori di lavoro per i primi tre giorni di malattia (periodo di carenza)
qualora la durata della malattia superi i cinque giorni" (scan, OCR corrected).
Five days give 4 elapsed calendar days; six days give 5. The engine's
carenza_min_days counts elapsed days, not inclusive episode days.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode


def _work() -> CCNLWorkRules:
    work = load_ccnl("pubblici-esercizi-fipe-angem").work_rules
    if work is None:
        pytest.fail("missing FIPE work rules")
    return work


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_injury_inail_is_topped_up_to_full_pay() -> None:
    """The employer tops up INAIL injury indemnity to 100% of wages."""
    insured = _work().insured_absence
    if insured is None or insured.injury is None:
        pytest.fail("missing injury insurance")
    assert insured.injury.integration_rate == Decimal(1)


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_maternity_receives_full_net_pay() -> None:
    """The five maternity months reach 100% of net wages."""
    insured = _work().insured_absence
    if insured is None or insured.maternity is None:
        pytest.fail("missing maternity insurance")
    assert insured.maternity.integration_rate == Decimal(1)
    assert insured.maternity.net_basis


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_carenza_is_paid_only_when_illness_exceeds_five_days() -> None:
    """The first three days are paid in full only for illnesses of six days or more."""
    sickness = _work().sickness_rules
    if sickness is None:
        pytest.fail("missing sickness rules")
    assert sickness.full_pay_integration_rate == Decimal(".8")
    pay = SickPayRules(load_sick_pay_rates(), True, sickness)
    for last, expected in ((5, Decimal(0)), (6, Decimal(1))):
        episode = SicknessEpisode("episode", date(2026, 6, 1), date(2026, 6, last))
        day = pay.treatment(episode, SicknessHistory(()))(3, date(2026, 6, 3))
        assert day.carenza_rate == expected
