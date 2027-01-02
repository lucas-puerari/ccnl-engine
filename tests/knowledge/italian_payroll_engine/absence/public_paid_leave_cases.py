"""Signed monthly pay and hand-calculated public leave scenarios."""

from __future__ import annotations

from typing import NamedTuple

from italian_payroll_engine.inputs import WorkerCategory

_IMPIEGATO, _DIRIGENTE = WorkerCategory.IMPIEGATO, WorkerCategory.DIRIGENTE


class _Post(NamedTuple):
    """A post, its month of March 2026 and the days of leave it loses.

    Attributes:
        level: Level of the agreement.
        category: Category of the worker.
        month: Gross pay of the month.
        five: Pay of five days.
        later: What five days at 80% lose.
        pension: Pension contributions of the worker with them.
        ente: Those of the administration.
        left: Pension contributions of the worker with five days without pay.
        tfr: TFR share of that month.
        violence: Working days of the leave of the victims of violence.
    """

    level: str
    category: WorkerCategory
    month: str
    five: str
    later: str
    pension: str
    ente: str
    left: str
    tfr: str
    violence: int = 90


# The CTPS takes 8.80% and 24.20%, the CPDEL and the CPS 8.85% and 23.80%.
POSTS = {
    # 1,834.56 / 30 x 5.
    "funzioni-centrali-aran": _Post(
        "ASSISTENTI",
        _IMPIEGATO,
        "1834.56",
        "305.76",
        "61.15",
        "156.06",
        "429.17",
        "134.53",
        "113.24",
    ),
    # 2,051.69 / 26 x 5, the indennità di comparto in it.
    "funzioni-locali-aran": _Post(
        "ISTRUTTORI",
        _IMPIEGATO,
        "2051.69",
        "394.56",
        "78.91",
        "174.59",
        "469.52",
        "146.66",
        "122.75",
    ),
    # 2,310.69 / 30 x 5, the retribuzione professionale docenti rounded apart.
    "istruzione-ricerca-aran": _Post(
        "DOCENTE_SECONDARIA",
        _IMPIEGATO,
        "2310.69",
        "385.11",
        "77.02",
        "196.56",
        "540.55",
        "169.45",
        "142.64",
        120,
    ),
    "universita-aran": _Post(
        "COLLABORATORE",
        _IMPIEGATO,
        "2132.25",
        "355.38",
        "71.08",
        "181.38",
        "498.80",
        "156.36",
        "131.62",
        120,
    ),
    "universita-tecnologi-aran": _Post(
        "TECNOLOGO",
        _IMPIEGATO,
        "3221.78",
        "536.96",
        "107.39",
        "274.07",
        "753.68",
        "236.26",
        "198.88",
        120,
    ),
    "enti-ricerca-aran": _Post(
        "VI",
        _IMPIEGATO,
        "2170.13",
        "361.69",
        "72.34",
        "184.61",
        "507.67",
        "159.14",
        "133.96",
        120,
    ),
    "afam-aran": _Post(
        "ASSISTENTE",
        _IMPIEGATO,
        "1862.46",
        "310.41",
        "62.08",
        "158.43",
        "435.69",
        "136.58",
        "114.97",
        120,
    ),
    "dirigenza-funzioni-centrali-aran": _Post(
        "SECONDA_FASCIA",
        _DIRIGENTE,
        "5001.62",
        "833.60",
        "166.72",
        "425.47",
        "1170.05",
        "366.79",
        "308.74",
    ),
    "dirigenza-funzioni-locali-aran": _Post(
        "DIRIGENTE",
        _DIRIGENTE,
        "3885.07",
        "647.51",
        "129.50",
        "332.37",
        "893.83",
        "286.52",
        "239.82",
    ),
    "dirigenza-istruzione-ricerca-aran": _Post(
        "SECONDA_FASCIA",
        _DIRIGENTE,
        "5001.61",
        "833.60",
        "166.72",
        "425.47",
        "1170.04",
        "366.78",
        "308.74",
    ),
    # Art. 59(3), p. 96: 4,574.35 (including 565.09 exclusivity) / 26 x 5.
    # Reduced cash for pension: 4,398.41 x 8.85% and 23.8%; unpaid: 3,694.67 x 8.85%.
    "dirigenza-sanitaria-area-sanita-aran": _Post(
        "DIRIGENTE",
        _DIRIGENTE,
        "4574.35",
        "879.68",
        "175.94",
        "389.26",
        "1046.82",
        "326.98",
        "232.44",
    ),
    # 5,606.55 / 26 x 5 = 1,078.18; its elements are rounded apart, a cent more.
    "dirigenza-sanitaria-medico-veterinaria-aran": _Post(
        "DIRIGENTE",
        _DIRIGENTE,
        "5606.55",
        "1078.19",
        "215.64",
        "477.10",
        "1283.04",
        "400.76",
        "232.44",
    ),
}
POLICE = "forze-polizia-ordinamento-civile"
ALL_POSTS = {
    **POSTS,
    POLICE: _Post("AGENTE", _IMPIEGATO, "2419.05", "0", "0", "0", "0", "0", "0"),
}
