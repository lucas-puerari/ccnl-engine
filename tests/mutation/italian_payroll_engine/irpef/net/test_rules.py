"""net_irpef: the art. 16-ter c. 5-bis TUIR reduction stays out of payroll.

L. 199/2025 art. 1 c. 4 (Gazzetta Ufficiale text, read on 7 October 2026)
inserts art. 16-ter c. 5-bis TUIR: "Per i contribuenti titolari di un
reddito complessivo superiore a 200.000 euro e' diminuito di un importo pari
a 440 euro l'ammontare della detrazione dall'imposta lorda [...] spettante
in relazione ai seguenti oneri: a) gli oneri la cui detraibilita' e' fissata
nella misura del 19 per cento [...], fatta eccezione per le spese sanitarie
[...]; b) le erogazioni liberali in favore dei partiti politici [...]; c) i
premi di assicurazione per rischio eventi calamitosi [...]".  The art. 12
and art. 13 TUIR deductions and the ulteriore detrazione of L. 207/2024
art. 1 c. 6 are not in the list.

Source: https://www.gazzettaufficiale.it/atto/serie_generale/caricaArticolo?\
art.codiceRedazionale=26A00149&art.dataPubblicazioneGazzetta=2026-01-21&\
art.flagTipoArticolo=0&art.idArticolo=1&art.idGruppo=1&art.idSottoArticolo=1&\
art.idSottoArticolo1=10&art.progressivo=1&art.versione=1
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.irpef.models import WorkDeductionMinimum
from italian_payroll_engine.irpef.net.rules import CapacityTest, NetIrpef, net_irpef
from tests.unit.italian_payroll_engine.builders import (
    WORK_DEDUCTION_2026,
    make_year_rules,
)

#: The rules carry the 16-ter block, so the test fails if the engine uses it.
_RULES = make_year_rules(
    sterilizzazione_detrazioni={"threshold": "200000.00", "reduction": "440.00"}
)


def test_family_deductions_above_200k_are_not_reduced() -> None:
    """Income 210,000 EUR with 500 EUR of art. 12 deductions keeps all 500.

    - gross (art. 11 c. 1 TUIR, 23% / 33% / 43%): 28,000 * 23% + 22,000 *
      33% + 160,000 * 43% = 6,440 + 7,260 + 68,800 = 82,500.00;
    - art. 13 c. 1 lett. c) TUIR: zero above 50,000;
    - art. 16-ter c. 5-bis TUIR: no 19% oneri, donation or catastrophe
      premium, nothing to reduce; the 500 stays 500 (the old reading cut
      it to 500 - 440 = 60);
    - net: 82,500.00 - 500 = 82,000.00.
    """
    result = net_irpef(
        Decimal(210_000),
        _RULES,
        family_deductions=Decimal(500),
        eligible_work_days=365,
        fixed_term=False,
    )
    assert result.gross == Decimal("82500.00")
    assert result.work_deduction == Decimal(0)
    assert result.total_deductions == Decimal(500)
    assert result.net == Decimal("82000.00")
    assert result.ulteriore_effect == Decimal(0)


def test_the_art13_minimum_of_the_rules_reaches_the_net() -> None:
    """A versioned minimum of 2,000 / 2,400 for 92 days of 10,000 EUR.

    2,000 * 92 / 365 = 504.11 and 2,400 * 92 / 365 = 604.93, both above
    1,955 * 92 / 365 = 492.77 (art. 13 c. 1 lett. a) TUIR).
    """
    rules = make_year_rules().model_copy(
        update={
            "work_deduction": WORK_DEDUCTION_2026.model_copy(
                update={
                    "minimum": WorkDeductionMinimum(
                        open_ended=Decimal(2000), fixed_term=Decimal(2400)
                    )
                }
            )
        }
    )

    def work(fixed_term: bool) -> Decimal:
        return net_irpef(
            Decimal(10_000),
            rules,
            family_deductions=Decimal(0),
            eligible_work_days=92,
            fixed_term=fixed_term,
        ).work_deduction

    assert (work(False), work(True)) == (Decimal("504.11"), Decimal("604.93"))


def test_the_ulteriore_removes_only_the_tax_left_after_art12_and_art13() -> None:
    """The ulteriore detrazione (L. 207/2024 art. 1 c. 6) removes what is left.

    Income 25,000 with 3,000 EUR of art. 12 deductions: the IRPEF left
    after art. 12 and art. 13 is below the 1,000 EUR of the ulteriore, so
    its effect is that residual, not the whole 1,000.
    """
    rules = make_year_rules(
        ulteriore_detrazione={
            "threshold_low": "20000",
            "threshold_mid": "32000",
            "threshold_high": "40000",
            "max_amount": "1000",
        }
    )
    result = net_irpef(
        Decimal(25_000),
        rules,
        family_deductions=Decimal(3000),
        eligible_work_days=365,
        fixed_term=False,
    )
    residual = result.gross - result.work_deduction - Decimal(3000)

    assert result.ulteriore is not None
    assert Decimal(0) < residual < result.ulteriore.amount
    assert result.ulteriore_effect == residual


def test_other_income_enters_both_deductions_but_not_gross_tax() -> None:
    """€18,000 here plus €10,000 elsewhere gives the deduction band at €28,000.

    €4,140 tax on this job less €1,910 + €65 work deduction and €1,000
    ulteriore leaves €1,165.
    """
    rules = make_year_rules(
        ulteriore_detrazione={
            "threshold_low": "20000",
            "threshold_mid": "32000",
            "threshold_high": "40000",
            "max_amount": "1000",
        }
    )
    result = net_irpef(
        Decimal(18000),
        rules,
        family_deductions=Decimal(0),
        eligible_work_days=365,
        fixed_term=False,
        other_income=Decimal(10000),
    )
    assert result.gross == Decimal(4140)
    assert result.work_deduction == Decimal(1975)
    assert result.ulteriore_effect == Decimal(1000)
    assert result.net == Decimal(1165)


def test_the_capacity_test_adds_the_substitute_income_to_both_sides() -> None:
    """14,000 ordinary and 2,000 at 5%: gross tax and deduction of 16,000.

    16,000 x 23% = 3,680.00; 1,910 + 1,190 x 12,000 / 13,000 (0.9230, art. 13
    c. 6 TUIR) = 3,008.37.  The net tax keeps those of 14,000.
    """
    rules = make_year_rules()

    annual = net_irpef(
        Decimal(14000),
        rules,
        family_deductions=Decimal(0),
        eligible_work_days=365,
        fixed_term=False,
        substitute_income=Decimal(2000),
    )

    assert annual.gross == Decimal("3220.00")
    assert annual.work_deduction == Decimal("1955.00")
    assert annual.tested == CapacityTest(
        Decimal(2000), Decimal("3680.00"), Decimal("3008.37")
    )


def test_the_capacity_test_reads_days_and_term_not_other_income() -> None:
    """The deduction of the test follows the same facts as the one withheld.

    92 days, minimum of 2,400 for a fixed term: 604.93 (as above), against
    504.11 open-ended.  With 10,000 of other income the deduction withheld is
    of 17,000, that of the test still of 8,000, the minimum of 2,000.
    """
    rules = make_year_rules().model_copy(
        update={
            "work_deduction": WORK_DEDUCTION_2026.model_copy(
                update={
                    "minimum": WorkDeductionMinimum(
                        open_ended=Decimal(2000), fixed_term=Decimal(2400)
                    )
                }
            )
        }
    )

    def tested(days: int, other: int, *, fixed_term: bool) -> Decimal:
        return net_irpef(
            Decimal(7000),
            rules,
            family_deductions=Decimal(0),
            eligible_work_days=days,
            fixed_term=fixed_term,
            other_income=Decimal(other),
            substitute_income=Decimal(1000),
        ).tested.work_deduction

    assert tested(92, 0, fixed_term=True) == Decimal("604.93")
    assert tested(92, 0, fixed_term=False) == Decimal("504.11")
    assert tested(365, 10000, fixed_term=False) == Decimal(2000)


def test_without_a_test_the_ordinary_amounts_are_compared() -> None:
    """An annual tax built by hand tests its own gross tax and deduction."""
    annual = NetIrpef(Decimal(2000), Decimal(1955), Decimal(0), None)

    assert annual.tested == CapacityTest(Decimal(0), Decimal(2000), Decimal(1955))
