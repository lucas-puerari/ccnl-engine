"""Simulate a year of pay: every payslip, from a CCNL and a level."""

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
)
from italian_payroll_engine.catalog import search_ccnls
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()  # mode="simulation", the default

# Find the CCNL and its levels: no file name to know in advance.
(contract,) = search_ccnls("terziario, distribuzione")
print(contract.ccnl_id, [level.code for level in engine.list_levels(contract.ccnl_id)])

year = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=contract.ccnl_id, level_code="4", contract_type=Permanent()
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
print(year.annual_gross, year.annual_net, year.annual_employer_cost)
print(year.is_payable)  # False: the facts left unstated are in year.blockers
for blocker in year.blockers[:3]:
    print(blocker.code.value, blocker.feature, blocker.detail)
