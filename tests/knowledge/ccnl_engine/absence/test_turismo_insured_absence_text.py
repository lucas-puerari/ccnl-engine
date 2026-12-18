"""Turismo Federalberghi, signed CCNL, PDF 47f71f5f3f9e.

Art. 179, p. 153: "Durante l'astensione obbligatoria, la lavoratrice ha diritto,
per un periodo di cinque mesi, ad un'integrazione dell'indennità a carico
dell'INPS ... in modo da raggiungere complessivamente la misura del cento
per cento della retribuzione giornaliera netta" (scan, OCR corrected).
Five months are represented as 5 x 30 = 150 days.
Arts. 170 and 172, p. 149: "Il datore di lavoro è tenuto ad assicurare
presso l'INAIL il personale soggetto all'obbligo assicurativo contro gli
infortuni sul lavoro" (scan, OCR corrected).
Art. 170(3), p. 149: "una indennità pari al sessanta per cento della normale
retribuzione giornaliera per i tre giorni successivi" (scan, OCR corrected).
Art. 228, p. 183: sickness bands are 75% from day 4, 100% from day 21;
the maximum duration is 180 days (scan, OCR corrected).
"""

from decimal import Decimal

import pytest

from ccnl_engine.agreement.models import CCNL
from ccnl_engine.catalog.loaders import load_ccnl


def _work() -> CCNL:
    return load_ccnl("turismo-federalberghi")


@pytest.mark.census("turismo-federalberghi")
def test_five_months_maternity_reaches_full_net_pay() -> None:
    """Five months' maternity reach 100% of daily net pay."""
    work = _work().work_rules
    if work is None or work.insured_absence is None:
        pytest.fail("missing insured absence")
    maternity = work.insured_absence.maternity
    if maternity is None:
        pytest.fail("missing maternity")
    assert maternity.integration_rate == Decimal(1)
    assert maternity.net_basis
    assert maternity.integration_days == 150


@pytest.mark.census("turismo-federalberghi")
def test_injury_is_insured_and_permanent_workers_receive_advance() -> None:
    """INAIL insures injuries; advances are limited to permanent staff."""
    work = _work().work_rules
    if work is None or work.insured_absence is None:
        pytest.fail("missing insured absence")
    injury = work.insured_absence.injury
    if injury is None:
        pytest.fail("missing injury")
    assert injury.inail_indemnity
    assert injury.advanced_permanent_only


@pytest.mark.census("turismo-federalberghi")
def test_sickness_pays_75_then_100_percent_for_180_days() -> None:
    """Sickness pays 75% from day 4 and 100% from day 21, up to 180 days."""
    work = _work().work_rules
    if work is None or work.sickness_rules is None:
        pytest.fail("missing sickness rules")
    assert [
        (b.day_from, b.integration_rate) for b in work.sickness_rules.day_bands
    ] == [(4, Decimal(".75")), (21, Decimal(1))]
    assert work.sickness_rules.max_duration_days == 180


@pytest.mark.census("turismo-federalberghi")
def test_first_three_injury_days_pay_60_percent() -> None:
    """The three days after an injury carry 60% of normal daily pay."""
    work = _work().work_rules
    if work is None or work.insured_absence is None:
        pytest.fail("missing insured absence")
    injury = work.insured_absence.injury
    if injury is None:
        pytest.fail("missing injury")
    assert injury.carenza_rate == Decimal(".60")
