"""The notice of an unstated province, for tables of some provinces only."""

from __future__ import annotations

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from tests.integration.italian_payroll_engine.territorial import (
    test_panificazione_veneto as veneto,
)


def test_no_province_gives_a_notice_naming_what_the_tables_add() -> None:
    """The family, its elements and provinces; the pay is not blocked."""
    (notice,) = (
        i for i in veneto._run(None).issues if i.code == "work_province_unknown"
    )

    assert notice == CalculationIssue(
        code="work_province_unknown",
        capability="territorial_supplement",
        message=(
            "the CCNL pays the elements of the panificazione-artigianato tables "
            "(err_veneto, ert_veneto) to a worker whose place of work is in "
            "IT-BL, IT-PD, IT-RO, IT-TV, IT-VE, IT-VI, IT-VR; the province of "
            "work is not stated, so the amounts shown leave them out and hold "
            "elsewhere: state PeriodFacts.work_province"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="work_province",
        blocks=False,
    )
