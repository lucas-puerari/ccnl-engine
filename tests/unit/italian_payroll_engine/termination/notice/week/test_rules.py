"""What the notice says when it assumes a six-day week."""

from __future__ import annotations

from italian_payroll_engine.termination.notice.week.rules import _week_assumed


def test_the_notice_names_the_reason_and_what_a_five_day_week_changes() -> None:
    """Working days are paid over 26 on six days and over 22 on five."""
    message = _week_assumed().message

    assert message.startswith("the notice is in working days and the week")
    assert "(Employment.full_time_week_days)" in message
    assert message.endswith("; a five-day week pays the working days over 22, not 26")
