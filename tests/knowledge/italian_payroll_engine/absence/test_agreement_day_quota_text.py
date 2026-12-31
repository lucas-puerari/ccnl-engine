"""One ordinary missed day, at the locally cited agreement's pay unit."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

import pytest

from italian_payroll_engine.absence.day.rules import unpaid_day
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.subsector.rules import with_subsector
from italian_payroll_engine.working_time.week.rules import with_week_days

_DAY = date(2026, 12, 9)
_CLERK = WorkerCategory.IMPIEGATO
_OPERATOR = WorkerCategory.OPERAIO

# Amounts in euros: monthly base, scheduled hours, old /26, textual deduction.
_CASES = (
    ("agenzie-marittime-i481", None, None, 5, "1601.09", "8", "61.58", "72.78"),  # /22
    ("anas", None, None, 5, "1888.00", "7.2", "72.62", "87.14"),  # 7.2 /156
    ("anas", None, None, 5, "1888.00", "7.5", "72.62", "90.77"),  # 7.5 /156
    (
        "autoferrotranvieri-internavigatori",
        None,
        None,
        5,
        "1346.11",
        "7.8",
        "51.77",
        "44.87",
    ),  # /30
    (
        "autostrade-trafori",
        None,
        _OPERATOR,
        5,
        "1899.82",
        "8",
        "73.07",
        "91.01",
    ),  # 8 /167
    (
        "autostrade-trafori",
        "acap",
        _OPERATOR,
        5,
        "1899.82",
        "8",
        "73.07",
        "86.36",
    ),  # /22
    ("ced-assoced", None, _CLERK, 5, "1426.80", "8", "54.88", "54.88"),  # /26
    (
        "consorzi-agrari-assocap",
        None,
        None,
        5,
        "1592.60",
        "7.8",
        "61.25",
        "73.50",
    ),  # 7.8 /169
    (
        "contoterzismo-caiagromec",
        None,
        None,
        5,
        "1466.56",
        "8",
        "56.41",
        "56.41",
    ),  # /26
    (
        "energia-petrolio-confindustria",
        None,
        None,
        5,
        "2022.90",
        "8",
        "77.80",
        "96.33",
    ),  # /21
    (
        "esercizi-cinematografici-anec",
        None,
        None,
        5,
        "1186.72",
        "8",
        "45.64",
        "45.64",
    ),  # /26
    (
        "farmacie-municipalizzate-assofarm",
        None,
        None,
        5,
        "1643.37",
        "8",
        "63.21",
        "63.21",
    ),  # /26
    ("federcasa", None, None, 5, "1563.51", "7.2", "60.14", "71.07"),  # /22
    ("federcasa", None, None, 6, "1563.51", "6", "60.14", "60.14"),  # /26
    ("funivie-anef", None, None, 5, "1549.21", "8", "59.59", "59.59"),  # /26
    (
        "grafica-editoria-aieg",
        None,
        _OPERATOR,
        5,
        "1424.42",
        "8",
        "54.79",
        "65.87",
    ),  # 8 /173
    (
        "grafica-editoria-aieg",
        None,
        _CLERK,
        5,
        "1446.08",
        "8",
        "55.62",
        "68.05",
    ),  # 8 /170
    (
        "igiene-ambientale-utilitalia",
        None,
        None,
        5,
        "1499.69",
        "7.8",
        "57.68",
        "57.68",
    ),  # /169 *39 /6
    ("impianti-sportivi-sport", None, None, 5, "1336.82", "8", "51.42", "51.42"),  # /26
    (
        "laterizi-industria-f021",
        None,
        _CLERK,
        5,
        "1646.17",
        "8",
        "63.31",
        "75.69",
    ),  # 8 /174
    ("ooss-unsic-confsal", None, None, 5, "1588.78", "8", "61.11", "61.11"),  # /26
    (
        "panificazione-artigianato-confartigianato",
        None,
        None,
        5,
        "1589.36",
        "8",
        "61.13",
        "73.50",
    ),  # 8 /173
    ("poste-italiane-k700", None, None, 5, "1598.04", "7.2", "61.46", "61.46"),  # /26
    (
        "recapito-corrispondenza-fise",
        None,
        _OPERATOR,
        5,
        "1370.24",
        "8",
        "52.70",
        "63.36",
    ),  # 8 /173
    ("rsa-aiop", None, None, 5, "1223.57", "7.6", "47.06", "47.06"),  # /26
    (
        "tessile-moda-artigianato-confartigianato",
        None,
        _OPERATOR,
        5,
        "1454.41",
        "8",
        "55.94",
        "67.26",
    ),  # 8 /173
    (
        "servizi-postali-appalto-fise",
        None,
        None,
        5,
        "1381.55",
        "8",
        "53.14",
        "53.14",
    ),  # /26
    (
        "sistemazioni-idraulico-forestali-impiegati",
        None,
        None,
        5,
        "1325.73",
        "7.8",
        "50.99",
        "50.99",
    ),  # /26
    (
        "sistemazioni-idraulico-forestali-operai",
        None,
        None,
        5,
        "1325.73",
        "7.8",
        "50.99",
        "50.99",
    ),  # /26
    (
        "telecomunicazioni-asstel",
        None,
        None,
        5,
        "1429.80",
        "8",
        "54.99",
        "54.99",
    ),  # /26
    (
        "vigilanza-privata-federdat-gpg",
        None,
        None,
        5,
        "1350.44",
        "8",
        "51.94",
        "51.94",
    ),  # /26
)


@pytest.mark.parametrize(
    ("slug", "subsector", "category", "week", "monthly", "hours", "old", "new", "role"),
    [
        *[
            pytest.param(*case, None, marks=pytest.mark.census(case[0]), id=case[0])
            for case in _CASES
        ],
        pytest.param(
            "autostrade-trafori",
            None,
            _OPERATOR,
            5,
            "1899.82",
            "8",
            "73.07",
            "73.07",
            "shift_worker",
            marks=pytest.mark.census("autostrade-trafori"),
            id="autostrade-trafori-shift",  # 1,899.82 / 26
        ),
        pytest.param(
            "grafica-editoria-aieg",
            None,
            _CLERK,
            5,
            "1446.08",
            "8",
            "55.62",
            "74.16",
            "night_shift",
            marks=pytest.mark.census("grafica-editoria-aieg"),
            id="grafica-editoria-aieg-night",  # 1,446.08 x 8 / 156
        ),
        pytest.param(
            "tessile-moda-artigianato-confartigianato",
            None,
            _OPERATOR,
            6,
            "1454.41",
            "6",
            "55.94",
            "55.94",
            "team_36_hours",
            marks=pytest.mark.census("tessile-moda-artigianato-confartigianato"),
            id="tessile-moda-team",  # 1,454.41 x 6 / 156
        ),
    ],
)
def test_one_day(
    slug: str,
    subsector: str | None,
    category: WorkerCategory | None,
    week: int,
    monthly: str,
    hours: str,
    old: str,
    new: str,
    role: str | None,
) -> None:
    """Check the hand sum of one missed day under the signed clause."""
    ccnl = load_ccnl(slug)
    if subsector is not None:
        ccnl, _ = with_subsector(ccnl, subsector, category)
    ccnl = with_week_days(with_sickness_variant(ccnl, category, Permanent()), week)
    work = ccnl.work_rules
    assert work is not None
    rules = work.absence_rules
    assert rules is not None
    for rule in rules.unpaid_day or (rules,):
        assert rule.provenance is not None
        assert rule.provenance.status is ProvenanceStatus.VERIFIED
    terms = HourlyTerms(
        ccnl=ccnl,
        chain=MonthlyPayChain(
            base=Decimal(monthly), seniority=Decimal(0), allowances=()
        ),
        roles=frozenset(() if role is None else (role,)),
        full_time_week_days=week,
    )
    event = AbsenceEvent(
        _DAY, Decimal(hours), working_days=1, reason="unjustified_absence"
    )
    assert (Decimal(monthly) / 26).quantize(Decimal("0.01"), ROUND_HALF_UP) == Decimal(
        old
    )
    assert resolve_absence(event, terms).amount == Decimal(new)


# EUR 2,000 monthly base, one scheduled day of 8 or 7 hours (5 or 6 days).
# The ordinary day proxy was EUR 76.92 (2,000 / 26).
_DERIVED_CASES = (
    ("metalmeccanico-federmeccanica", None, "92.49", "80.92"),
    ("metalmeccanico-confapi", None, "92.49", "80.92"),
    ("metalmeccanico-confimi-pmi", None, "92.49", "80.92"),
    ("metalmeccanica-cooperative", None, "92.49", "80.92"),
    ("orafi-argentieri-industria-federorafi", _OPERATOR, "92.49", "80.92"),
    ("orafi-argentieri-industria-federorafi", _CLERK, "92.49", "80.92"),
    ("carta-cartone-assocarta", None, "92.49", "80.92"),
    ("cinema-audiovisivi-industria", _OPERATOR, "92.49", "80.92"),
    ("cinema-audiovisivi-industria", _CLERK, "92.49", "80.92"),
    ("legno-arredamento-federlegno", _OPERATOR, "91.95", "80.46"),
    ("legno-arredamento-federlegno", _CLERK, "91.95", "80.46"),
    ("fiori-recisi-ancef", None, "76.92", "76.92"),
    ("cooperative-consorzi-agricoli", _CLERK, "76.92", "76.92"),
    ("trasporto-ferroviario-agens", None, "76.92", "76.92"),
    ("trasporto-aereo-assaeroporti", None, "76.92", "76.92"),
    ("alimentaristi-cooperative-e016", None, "92.49", "80.92"),
    ("bcc-credito-cooperativo", None, "84.33", "69.74"),  # 1813.20 / 21.5 or 26
    ("cemento-calce-gesso-industria", _OPERATOR, "90.39", "76.48"),  # 174/175
    ("occhiali-occhialeria-industria", _OPERATOR, "90.91", "76.92"),  # 8/176 or 7/182
    ("occhiali-occhialeria-industria", _CLERK, "92.49", "80.92"),
    ("gas-acqua-utilitalia", None, "91.02", "75.85"),  # 2,000 /167 x38 /5 or /6
    ("vetro-meccanizzato-assovetro", _OPERATOR, "92.49", "80.92"),
    ("vetro-meccanizzato-assovetro", _CLERK, "92.49", "80.92"),
)


@pytest.mark.parametrize(
    ("slug", "category", "week", "hours", "month_hours", "new", "reason"),
    [
        *[
            pytest.param(
                slug,
                category,
                week,
                hours,
                month_hours,
                new,
                "unjustified_absence",
                marks=pytest.mark.census(slug),
                id=f"{slug}-{category}-{week}",
            )
            for slug, category, five, six in _DERIVED_CASES
            for week, hours, month_hours, new in ((5, 8, 176, five), (6, 7, 182, six))
        ],
        pytest.param(
            "vetro-meccanizzato-assovetro",
            _OPERATOR,
            5,
            8,
            176,
            "80.00",
            "unpaid_permit",
            marks=pytest.mark.census("vetro-meccanizzato-assovetro"),
            id="vetro-permit-uses-25-not-173",
        ),
    ],
)
def test_derived_one_day(
    slug: str,
    category: WorkerCategory | None,
    week: int,
    hours: int,
    month_hours: int,
    new: str,
    reason: str,
) -> None:
    """Check the pending arithmetic without activating or signing the stored rule."""
    ccnl = with_sickness_variant(load_ccnl(slug), category, Permanent())
    work = ccnl.work_rules
    assert work is not None
    rules = work.absence_rules
    assert rules is not None
    assert rules.unpaid_day
    event = AbsenceEvent(
        _DAY,
        Decimal(hours),
        working_days=1,
        reason=reason,
        contract_month_hours=Decimal(month_hours),
        listed_annual_pay=Decimal(24000),
    )
    roles: frozenset[str] = frozenset()
    assert unpaid_day(event, rules, roles) is None
    preview = tuple(
        rule.model_copy(
            update={
                "provenance": rule.provenance.model_copy(
                    update={"status": ProvenanceStatus.VERIFIED}
                )
            }
        )
        for rule in rules.unpaid_day
    )
    preview_work = work.model_copy(
        update={"absence_rules": rules.model_copy(update={"unpaid_day": preview})}
    )
    terms = HourlyTerms(
        ccnl=ccnl.model_copy(update={"work_rules": preview_work}),
        chain=MonthlyPayChain(base=Decimal(2000), seniority=Decimal(0), allowances=()),
        roles=roles,
        full_time_week_days=week,
        full_time_weekly_hours=Decimal(38) if slug == "gas-acqua-utilitalia" else None,
    )
    assert resolve_absence(event, terms).amount == Decimal(new)
