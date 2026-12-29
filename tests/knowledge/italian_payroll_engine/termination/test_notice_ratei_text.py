"""What each clause says of the ratei and of the TFR of the notice indemnity.

Hired on 1 June 2025, dismissed on 10 March 2026, by hand:

- Unsic art. 43 (PDF p. 84, page image), "retribuzione di fatto", level 4, 30
  calendar days from the day of the act, 29 left: 1863.44 x 14 / 12 =
  2174.0133 x 29 / 30 = 2101.55.  "Il periodo di preavviso sarà computato
  agli effetti del T.F.R.": 2101.55 / 13.5 = 155.67 less 0.50%, 10.51: 145.16;
- Formazione professionale art. 60 c. 2 (p. 42), "tutti gli altri elementi
  retributivi [...] corrisposti con carattere continuativo", level V, three
  months: 2057.63 x 13 / 12 x 3 = 6687.30.  Art. 57 c. 3 (p. 40), "anche
  sostituito con la corresponsione della retribuzione, è utile a tutti gli
  effetti contrattuali": 6687.30 / 13.5 = 495.36 less 33.44: 461.92;
- Attività ferroviarie art. 54 c. 2 (p. 107): the clause leaves the 13th and
  the 14th out, letters a) and b) of point 1.2 of art. 68 (p. 116), and the
  run pays them on art. 2121 c.c. (maintainer decision of 2026-12-23).  C1,
  three months: 2057.30 x 14 / 12 x 3 = 7200.55, where the clause alone gives
  6171.90.  Q1, four months, with the 250.00 of the indennità di funzione
  (letter c, which art. 70 puts in both extra months): (2759.01 + 250.00) x
  14 / 12 x 4 = 14042.05, where the clause alone gives 12036.04;
- Dirigenza sanitaria art. 20 c. 9 (p. 28): the pay of art. 59 c. 2 lett. c)
  of 2024, a list without the 13th, that names the tabellare and not its advance,
  which is counted.  Eight months: (3846.60 + 38.47 of
  the advance + 124.19) x 13 / 12 x 8 = 34746.92, 32074.08 without the rateo.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
    tfr_quota,
)

_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "amount"),
    [
        ("ooss-unsic-confsal", "4", "2101.55"),
        ("formazione-professionale", "V", "6687.30"),
        ("trasporto-ferroviario-agens", "C1", "7200.55"),
        ("trasporto-ferroviario-agens", "Q1", "14042.05"),
        ("dirigenza-sanitaria-area-sanita-aran", "DIRIGENTE", "34746.92"),
    ],
    ids=["unsic", "formazione", "ferrovie", "ferrovie-quadri", "dirigenza"],
)
def test_the_indemnity_has_the_ratei(ccnl_id: str, level: str, amount: str) -> None:
    """Each on its own ground: the clause or art. 2121 c.c."""
    due = decision(
        terminate(Leaver(ccnl_id, level, _HIRED), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "quota"),
    [
        ("ooss-unsic-confsal", "4", "145.16"),
        ("formazione-professionale", "V", "461.92"),
    ],
    ids=["unsic", "formazione"],
)
def test_the_indemnity_is_in_the_tfr_base(ccnl_id: str, level: str, quota: str) -> None:
    """Against the same worker dismissed for just cause."""
    leaver = Leaver(ccnl_id, level, _HIRED)
    paid = tfr_quota(terminate(leaver, _ACT))
    just = tfr_quota(terminate(leaver, _ACT, just_cause=True))

    assert paid - just == Decimal(quota)


@pytest.mark.parametrize(
    "ccnl_id",
    [
        "cemento-calce-gesso-industria",
        "concia-unic",
        "poste-italiane-k700",
        "radiotelevisive-radiofonico",
        "radiotelevisive-televisivo",
        "trasporto-ferroviario-agens",
    ],
)
def test_a_list_of_the_tfr_pay_leaves_the_indemnity_out(ccnl_id: str) -> None:
    """The CCNL lists the elements of the base and does not name it."""
    work = load_ccnl(ccnl_id).work_rules
    assert work is not None
    assert work.notice is not None

    assert work.notice.tfr_base is False
