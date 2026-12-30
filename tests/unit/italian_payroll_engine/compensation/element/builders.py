"""Neutral worker and service facts for pay chain tests."""

from __future__ import annotations

from italian_payroll_engine.compensation.element.models import (
    ChainSeniority,
    ChainWorker,
)

CHAIN_WORKER = ChainWorker(
    roles=frozenset(),
    category=None,
    hired_on=None,
    weekly_hours=None,
    full_time_weekly_hours=None,
)
CHAIN_SENIORITY = ChainSeniority(
    months=None,
    increment_months=None,
    level_started_on=None,
    fact=None,
    career_months=None,
)
