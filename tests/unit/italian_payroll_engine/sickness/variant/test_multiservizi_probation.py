"""CNEL 139292 art. 51 p. 23: the treatment is for "l'impiegato non in prova"."""

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory


def test_impiegati_top_up_starts_after_probation() -> None:
    """Impiegati after the probation; the operai text has no such condition."""
    rules = load_ccnl("multiservizi-anip").work_rules
    assert rules is not None
    impiegati = rules.sickness_rules_by_category[WorkerCategory.IMPIEGATO]
    assert impiegati.after_probation
    assert rules.sickness_rules is not None
    assert not rules.sickness_rules.after_probation
