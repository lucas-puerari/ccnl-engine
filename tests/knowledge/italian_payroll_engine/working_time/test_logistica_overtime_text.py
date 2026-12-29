"""Logistica arts. 12 and 13: supplements and overtime (pp. 38-39, page image).

Art. 13 c. 6, overtime on the retribuzione globale: "feriale diurno:
maggiorazione 30%"; "nella sesta giornata per il personale non viaggiante con
orario normale settimanale distribuito su 5 giorni: maggiorazione 50%";
"feriale notturno: 50%"; "festivo diurno: 65%"; "festivo notturno: 75%";
"per il personale viaggiante la prestazione lavorativa effettuata di sabato e
di domenica, oltre l'orario ordinario di lavoro, è remunerata con la
maggiorazione del 30%".

Art. 12 c. 4, ordinary hours: night work of the guardiano 20%, in shifts 15%,
outside shifts 25% (the travelling staff excluded); Sunday with a
compensatory rest 20% by day and 50% by night; holidays 50%; "per il
personale viaggiante il lavoro prestato di domenica e/o festivi è maggiorato
del 50%".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.models import TimeSupplements

_DAY = date(2026, 6, 1)


def _supplements(ccnl: str) -> TimeSupplements:
    work = load_ccnl(ccnl).work_rules
    assert work is not None
    assert work.time_supplements is not None
    return work.time_supplements


def _overtime(ccnl: str, code: str) -> Decimal:
    band = next(b for b in _supplements(ccnl).overtime_bands if b.code == code)
    return band.rate.value_at(_DAY)


def _supplement(ccnl: str, code: str) -> Decimal:
    band = next(b for b in _supplements(ccnl).supplement_bands if b.code == code)
    return band.rate.value_at(_DAY)


_OVERTIME = [
    ("logistica-trasporto-confetra", "OT_DIURNO", "0.30"),
    ("logistica-trasporto-confetra", "OT_SESTO_GIORNO", "0.50"),
    ("logistica-trasporto-confetra", "OT_NOTTURNO", "0.50"),
    ("logistica-trasporto-confetra", "OT_FESTIVO", "0.65"),
    ("logistica-trasporto-confetra", "OT_NOTTURNO_FESTIVO", "0.75"),
    ("logistica-trasporto-confetra-viaggiante", "OT_DIURNO", "0.30"),
    ("logistica-trasporto-confetra-viaggiante", "OT_NOTTURNO", "0.50"),
    ("logistica-trasporto-confetra-viaggiante", "OT_FESTIVO", "0.65"),
    ("logistica-trasporto-confetra-viaggiante", "OT_NOTTURNO_FESTIVO", "0.75"),
    ("logistica-trasporto-confetra-viaggiante", "OT_RIPOSO", "0.30"),
]
_SUPPLEMENTS = [
    ("logistica-trasporto-confetra", "NOTTURNO_GUARDIANO", "0.20"),
    ("logistica-trasporto-confetra", "NOTTURNO_TURNO_GUARDIANO", "0.20"),
    ("logistica-trasporto-confetra", "NOTTURNO_TURNO", "0.15"),
    ("logistica-trasporto-confetra", "NOTTURNO", "0.25"),
    ("logistica-trasporto-confetra", "DOMENICALE", "0.20"),
    ("logistica-trasporto-confetra", "DOMENICALE_NOTTURNO", "0.50"),
    ("logistica-trasporto-confetra", "FESTIVO", "0.50"),
    ("logistica-trasporto-confetra-viaggiante", "VIAG_DOMENICA", "0.50"),
    ("logistica-trasporto-confetra-viaggiante", "VIAG_FESTIVO", "0.50"),
    ("logistica-trasporto-confetra-viaggiante", "VIAG_NOTTE", "0"),
]


@pytest.mark.parametrize(
    ("ccnl", "code", "rate"), _OVERTIME, ids=[f"{c}-{k}" for c, k, _ in _OVERTIME]
)
def test_the_overtime_of_art_13(ccnl: str, code: str, rate: str) -> None:
    """Art. 13 c. 6, each band at its rate."""
    assert _overtime(ccnl, code) == Decimal(rate)


@pytest.mark.parametrize(
    ("ccnl", "code", "rate"),
    _SUPPLEMENTS,
    ids=[f"{c}-{k}" for c, k, _ in _SUPPLEMENTS],
)
def test_the_supplements_of_art_12(ccnl: str, code: str, rate: str) -> None:
    """Art. 12 c. 4; the travelling staff has no night supplement of its own."""
    assert _supplement(ccnl, code) == Decimal(rate)
