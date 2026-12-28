# Production map

Current Python source paths under `src/ccnl_engine`. The owner of a
directory is its first path segment. Root files belong to the package root.
Each file name in a row is under that directory. See the
[Architecture contract](architecture-contract.md) for dependency rules.

| Directory | Owner | Files |
|---|---|---|
| `.` | `package root` | `__init__.py`, `api.py`, `errors.py`, `events.py`, `inputs.py`, `repository.py`, `results.py`, `types.py`, `validators.py`, `version.py` |
| `absence` | `absence` | `__init__.py`, `inputs.py`, `models.py`, `paid.py`, `policies.py` |
| `absence/decision` | `absence` | `__init__.py`, `rules.py` |
| `absence/hour` | `absence` | `__init__.py`, `rules.py`, `services.py` |
| `absence/insured` | `absence` | `__init__.py`, `handlers.py`, `injury_hourly.py`, `injury_integration.py`, `injury_models.py`, `injury_pay.py`, `inputs.py`, `loaders.py`, `maternity_base.py`, `maternity_holiday.py`, `maternity_rules.py`, `maternity_variable.py`, `models.py`, `rules.py`, `services.py` |
| `absence/insured/accrual` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/average` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/base` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/clause` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/commission` | `absence` | `__init__.py`, `services.py` |
| `absence/insured/count` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/days` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/disease` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/extraordinary` | `absence` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `absence/insured/holiday` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/hours` | `absence` | `__init__.py`, `inputs.py`, `rules.py` |
| `absence/insured/inail` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/inail/earnings` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/injury` | `absence` | `__init__.py`, `inputs.py` |
| `absence/insured/insurer` | `absence` | `__init__.py`, `models.py`, `services.py` |
| `absence/insured/issue` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/maternity` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/parental` | `absence` | `__init__.py`, `handlers.py`, `holiday.py`, `income.py`, `inputs.py`, `models.py`, `rules.py`, `top_up.py` |
| `absence/insured/parental/hourly` | `absence` | `__init__.py`, `agreement.py`, `cumulation.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py` |
| `absence/insured/parental/unpaid` | `absence` | `__init__.py`, `handlers.py` |
| `absence/insured/paternity` | `absence` | `__init__.py`, `handlers.py`, `models.py`, `rules.py` |
| `absence/insured/payer` | `absence` | `__init__.py`, `models.py`, `rules.py` |
| `absence/insured/permit` | `absence` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `absence/insured/permit/allowance` | `absence` | `__init__.py`, `handlers.py`, `rules.py` |
| `absence/insured/posting` | `absence` | `__init__.py`, `services.py` |
| `absence/insured/probation` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/public` | `absence` | `__init__.py`, `handlers.py`, `models.py`, `rules.py`, `services.py` |
| `absence/insured/public/child` | `absence` | `__init__.py`, `handlers.py`, `rules.py` |
| `absence/insured/public/extraordinary` | `absence` | `__init__.py`, `handlers.py` |
| `absence/insured/public/parental` | `absence` | `__init__.py`, `handlers.py` |
| `absence/insured/public/rest` | `absence` | `__init__.py`, `handlers.py` |
| `absence/insured/qualified` | `absence` | `__init__.py`, `rules.py`, `services.py` |
| `absence/insured/ratei` | `absence` | `__init__.py`, `handlers.py` |
| `absence/insured/recall` | `absence` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py` |
| `absence/insured/reference` | `absence` | `__init__.py`, `rules.py`, `services.py` |
| `absence/insured/rest` | `absence` | `__init__.py`, `handlers.py`, `inputs.py` |
| `absence/insured/term` | `absence` | `__init__.py`, `models.py`, `policies.py`, `rules.py` |
| `absence/insured/violence` | `absence` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py` |
| `absence/insured/waiting` | `absence` | `__init__.py`, `rules.py` |
| `absence/insured/weather` | `absence` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py`, `services.py`, `validators.py` |
| `absence/insured/weather/farm` | `absence` | `__init__.py`, `handlers.py`, `models.py`, `rules.py` |
| `absence/month` | `absence` | `__init__.py`, `models.py`, `policies.py`, `rules.py`, `services.py` |
| `absence/month/limit` | `absence` | `__init__.py`, `rules.py`, `services.py` |
| `absence/month/room` | `absence` | `__init__.py`, `models.py`, `rules.py`, `services.py`, `validators.py` |
| `absence/month/room/quota` | `absence` | `__init__.py`, `rules.py` |
| `absence/named` | `absence` | `__init__.py`, `rules.py`, `validators.py` |
| `absence/part_time` | `absence` | `__init__.py`, `rules.py` |
| `absence/part_time/hours` | `absence` | `__init__.py`, `rules.py` |
| `absence/payer` | `absence` | `__init__.py`, `models.py`, `rules.py` |
| `absence/tfr` | `absence` | `__init__.py`, `rules.py` |
| `absence/unit` | `absence` | `__init__.py`, `rules.py` |
| `agreement` | `agreement` | `__init__.py`, `facade.py`, `models.py`, `types.py`, `validators.py` |
| `agreement/census` | `agreement` | `__init__.py`, `loaders.py`, `models.py` |
| `agreement/cohort` | `agreement` | `__init__.py`, `models.py`, `rules.py` |
| `agreement/cohort/issue` | `agreement` | `__init__.py`, `rules.py` |
| `agreement/coverage` | `agreement` | `__init__.py`, `basis.py`, `models.py`, `rules.py` |
| `agreement/family` | `agreement` | `__init__.py`, `loaders.py`, `models.py` |
| `agreement/metadata` | `agreement` | `__init__.py`, `models.py` |
| `agreement/metadata/review` | `agreement` | `__init__.py`, `models.py` |
| `agreement/validity` | `agreement` | `__init__.py`, `models.py`, `rules.py` |
| `amount` | `amount` | `__init__.py`, `policies.py`, `types.py` |
| `apprenticeship` | `apprenticeship` | `__init__.py`, `area.py`, `completion.py`, `ladder.py`, `models.py`, `period.py`, `rules.py`, `selection.py`, `stated.py`, `unsourced.py` |
| `apprenticeship/cohort` | `apprenticeship` | `__init__.py`, `validators.py` |
| `apprenticeship/dual` | `apprenticeship` | `__init__.py`, `held.py`, `models.py`, `rules.py`, `settlement.py`, `share.py` |
| `apprenticeship/net_cap` | `apprenticeship` | `__init__.py`, `rules.py` |
| `apprenticeship/progress` | `apprenticeship` | `__init__.py`, `rules.py` |
| `apprenticeship/valuation` | `apprenticeship` | `__init__.py`, `rules.py` |
| `assurance` | `assurance` | `__init__.py`, `models.py`, `policies.py`, `rules.py` |
| `assurance/blocker` | `assurance` | `__init__.py`, `rules.py` |
| `assurance/limitation` | `assurance` | `__init__.py`, `services.py` |
| `assurance/rule_source` | `assurance` | `__init__.py`, `services.py` |
| `assurance/ruleset` | `assurance` | `__init__.py`, `services.py` |
| `balance` | `balance` | `__init__.py`, `migrations.py`, `models.py`, `serializers.py` |
| `balance/cash` | `balance` | `__init__.py`, `models.py` |
| `balance/cash/account` | `balance` | `__init__.py`, `models.py` |
| `balance/closing` | `balance` | `__init__.py`, `rules.py`, `services.py` |
| `balance/competence` | `balance` | `__init__.py`, `hours.py`, `models.py`, `order.py`, `validators.py` |
| `balance/obligation` | `balance` | `__init__.py`, `models.py` |
| `balance/opening` | `balance` | `__init__.py`, `rules.py`, `services.py` |
| `balance/opening/provider` | `balance` | `__init__.py`, `services.py`, `validators.py` |
| `balance/persistence` | `balance` | `__init__.py`, `models.py`, `serializers.py` |
| `balance/termination` | `balance` | `__init__.py`, `models.py` |
| `bundle` | `bundle` | `__init__.py`, `facade.py`, `loaders.py`, `validators.py` |
| `calendar` | `calendar` | `__init__.py`, `inputs.py`, `models.py`, `services.py` |
| `calendar/holiday` | `calendar` | `__init__.py`, `loaders.py`, `models.py` |
| `calendar/payment` | `calendar` | `__init__.py`, `models.py` |
| `calendar/schedule` | `calendar` | `__init__.py`, `models.py` |
| `calendar/tax_year` | `calendar` | `__init__.py`, `rules.py` |
| `capability` | `capability` | `__init__.py`, `loaders.py`, `results.py` |
| `capability/applicability` | `capability` | `__init__.py`, `services.py` |
| `capability/registry` | `capability` | `__init__.py`, `models.py`, `services.py` |
| `capability/requirement` | `capability` | `__init__.py`, `rules.py` |
| `capability/rule` | `capability` | `__init__.py`, `services.py` |
| `capability/rule/contribution` | `capability` | `__init__.py`, `services.py` |
| `capability/rule/leave` | `capability` | `__init__.py`, `services.py` |
| `capability/rule/time` | `capability` | `__init__.py`, `services.py` |
| `capability/support` | `capability` | `__init__.py`, `services.py` |
| `capability/trace` | `capability` | `__init__.py`, `models.py`, `services.py` |
| `catalog` | `catalog` | `__init__.py`, `loaders.py`, `models.py`, `services.py` |
| `catalog/family` | `catalog` | `__init__.py`, `services.py` |
| `catalog/level` | `catalog` | `__init__.py`, `models.py`, `rules.py` |
| `codec` | `codec` | `__init__.py`, `serializers.py` |
| `codec/tree` | `codec` | `__init__.py`, `serializers.py` |
| `collection` | `collection` | `__init__.py`, `validators.py` |
| `comparison` | `comparison` | `__init__.py` |
| `comparison/ruleset` | `comparison` | `__init__.py`, `rules.py`, `serializers.py`, `services.py` |
| `comparison/totals` | `comparison` | `__init__.py`, `items.py`, `models.py`, `services.py` |
| `compensation` | `compensation` | `__init__.py`, `models.py` |
| `compensation/accrual_comparison` | `compensation` | `__init__.py`, `models.py` |
| `compensation/accrual_rule` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/allowance` | `compensation` | `__init__.py`, `hourly.py`, `models.py`, `rate.py` |
| `compensation/board` | `compensation` | `__init__.py`, `handlers.py`, `inputs.py` |
| `compensation/board/live_in` | `compensation` | `__init__.py`, `models.py`, `rules.py`, `validators.py` |
| `compensation/board/price` | `compensation` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `services.py` |
| `compensation/category_months` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/change` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/change/stretch` | `compensation` | `__init__.py`, `models.py` |
| `compensation/cohort` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/duties` | `compensation` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `compensation/elastic_allowance` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/element` | `compensation` | `__init__.py`, `indemnity.py`, `rules.py`, `seniority_helpers.py`, `services.py`, `types.py` |
| `compensation/element/supplement` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/entry` | `compensation` | `__init__.py`, `absences.py`, `models.py`, `rules.py`, `service.py`, `transition.py` |
| `compensation/entry/role` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/entry/step` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/entry/term` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/entry/term/comporto` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/equalisation` | `compensation` | `__init__.py`, `issues.py`, `models.py`, `ratei.py`, `rules.py`, `share.py` |
| `compensation/fixed_term` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/fixed_term/tfr` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/hardship` | `compensation` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py` |
| `compensation/holiday_bonus` | `compensation` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `compensation/home_work` | `compensation` | `__init__.py`, `inputs.py`, `models.py`, `policies.py`, `rules.py`, `validators.py` |
| `compensation/hourly` | `compensation` | `__init__.py`, `base.py`, `inclusive.py`, `models.py`, `postings.py`, `services.py` |
| `compensation/hourly/absence` | `compensation` | `__init__.py`, `handlers.py`, `models.py`, `rules.py`, `services.py` |
| `compensation/hourly/absence/suspension` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/hourly/absorption` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/hourly/month` | `compensation` | `__init__.py`, `models.py` |
| `compensation/hourly/rate` | `compensation` | `__init__.py`, `models.py` |
| `compensation/hourly/supplementary` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/individual` | `compensation` | `__init__.py`, `inputs.py`, `rules.py` |
| `compensation/intermittent` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/ladder` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/legacy_holiday` | `compensation` | `__init__.py`, `models.py`, `services.py` |
| `compensation/legacy_section` | `compensation` | `__init__.py`, `rules.py`, `services.py` |
| `compensation/loyalty` | `compensation` | `__init__.py`, `base.py`, `early_exit.py`, `models.py`, `notice.py`, `rules.py`, `termination.py` |
| `compensation/loyalty/cause` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/meal` | `compensation` | `__init__.py`, `handlers.py`, `inputs.py`, `services.py` |
| `compensation/meal/site` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/option_element` | `compensation` | `__init__.py`, `issues.py`, `rules.py` |
| `compensation/overrun` | `compensation` | `__init__.py`, `results.py`, `rules.py`, `services.py` |
| `compensation/part_time` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/payment_day` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/polling_duty` | `compensation` | `__init__.py`, `handlers.py`, `inputs.py`, `rules.py`, `validators.py` |
| `compensation/presence` | `compensation` | `__init__.py`, `inputs.py`, `issues.py`, `models.py`, `rules.py` |
| `compensation/probation_exit` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/proration` | `compensation` | `__init__.py`, `holiday.py`, `hourly.py`, `hourly_rules.py`, `policies.py`, `results.py`, `rules.py`, `services.py` |
| `compensation/proration/duties` | `compensation` | `__init__.py`, `models.py` |
| `compensation/proration/month` | `compensation` | `__init__.py`, `results.py`, `rules.py`, `services.py` |
| `compensation/provincial_element` | `compensation` | `__init__.py`, `services.py` |
| `compensation/provincial_pay` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `compensation/raccordo` | `compensation` | `__init__.py`, `services.py` |
| `compensation/renewal_minimum` | `compensation` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `compensation/renewal_minimum/allowance` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/renewal_minimum/borne` | `compensation` | `__init__.py`, `rules.py`, `services.py` |
| `compensation/rest_extension` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/season_end` | `compensation` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `compensation/seasonal` | `compensation` | `__init__.py`, `models.py`, `rules.py`, `services.py`, `validators.py` |
| `compensation/second_level` | `compensation` | `__init__.py`, `inputs.py`, `rules.py` |
| `compensation/service_percentage` | `compensation` | `__init__.py`, `models.py`, `policies.py`, `rules.py`, `validators.py` |
| `compensation/sunday_holiday` | `compensation` | `__init__.py`, `ccnl_days.py`, `coincidence.py`, `issues.py`, `models.py`, `posting.py`, `rules.py`, `services.py` |
| `compensation/sunday_holiday/absence` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/sunday_holiday/banked` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/sunday_holiday/former` | `compensation` | `__init__.py`, `services.py` |
| `compensation/sunday_holiday/further` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/sunday_holiday/permit` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/sunday_holiday/suspension` | `compensation` | `__init__.py`, `rules.py` |
| `compensation/task` | `compensation` | `__init__.py`, `inputs.py`, `models.py`, `rules.py`, `validators.py` |
| `compensation/una_tantum` | `compensation` | `__init__.py`, `decisions.py`, `models.py`, `policies.py`, `rules.py`, `validators.py` |
| `compensation/welfare` | `compensation` | `__init__.py`, `models.py`, `rules.py` |
| `contribution` | `contribution` | `__init__.py`, `results.py`, `rules.py`, `services.py` |
| `contribution/additional_ivs` | `contribution` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `contribution/apprenticeship` | `contribution` | `__init__.py`, `rules.py` |
| `contribution/base` | `contribution` | `__init__.py`, `models.py` |
| `contribution/base/other_employment` | `contribution` | `__init__.py`, `services.py` |
| `contribution/ceiling` | `contribution` | `__init__.py`, `inputs.py`, `services.py` |
| `contribution/cigo` | `contribution` | `__init__.py`, `activity.py` |
| `contribution/cigs` | `contribution` | `__init__.py`, `models.py` |
| `contribution/cuaf` | `contribution` | `__init__.py`, `models.py` |
| `contribution/decision` | `contribution` | `__init__.py`, `services.py` |
| `contribution/domestic` | `contribution` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `contribution/enam` | `contribution` | `__init__.py`, `services.py` |
| `contribution/exemption` | `contribution` | `__init__.py`, `inputs.py`, `models.py`, `mothers.py`, `rules.py`, `services.py`, `social.py` |
| `contribution/fis` | `contribution` | `__init__.py`, `models.py` |
| `contribution/fpls` | `contribution` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `contribution/headcount` | `contribution` | `__init__.py`, `models.py`, `rules.py` |
| `contribution/inail` | `contribution` | `__init__.py`, `models.py`, `services.py`, `types.py` |
| `contribution/insured_group` | `contribution` | `__init__.py`, `models.py` |
| `contribution/minimum_base` | `contribution` | `__init__.py`, `models.py`, `results.py`, `rules.py`, `services.py` |
| `contribution/minimum_base/day` | `contribution` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `contribution/minimum_base/end` | `contribution` | `__init__.py`, `rules.py` |
| `contribution/minimum_base/month` | `contribution` | `__init__.py`, `rules.py` |
| `contribution/minimum_base/notice` | `contribution` | `__init__.py`, `services.py` |
| `contribution/naspi` | `contribution` | `__init__.py`, `rules.py`, `services.py` |
| `contribution/occupational_fund` | `contribution` | `__init__.py`, `models.py`, `services.py` |
| `contribution/rate` | `contribution` | `__init__.py`, `models.py`, `rules.py` |
| `contribution/sick_pay_supplement` | `contribution` | `__init__.py`, `models.py`, `services.py` |
| `contribution/special_fund` | `contribution` | `__init__.py`, `models.py`, `services.py` |
| `contribution/tfr` | `contribution` | `__init__.py`, `services.py` |
| `contribution/zone` | `contribution` | `__init__.py`, `models.py` |
| `decision` | `decision` | `__init__.py`, `models.py`, `rules.py` |
| `decision/fact` | `decision` | `__init__.py`, `models.py` |
| `default` | `default` | `__init__.py`, `facade.py`, `models.py`, `policies.py`, `services.py` |
| `default/employer` | `default` | `__init__.py`, `policies.py` |
| `default/event` | `default` | `__init__.py`, `fund.py`, `hardship.py`, `overtime.py`, `parental.py`, `policies.py`, `sickness.py`, `travel.py` |
| `default/event/board` | `default` | `__init__.py`, `policies.py` |
| `default/event/fine` | `default` | `__init__.py`, `policies.py` |
| `default/event/leave` | `default` | `__init__.py`, `policies.py` |
| `default/fact` | `default` | `__init__.py`, `fixed_term.py`, `policies.py`, `state.py` |
| `default/fact/pension_fund` | `default` | `__init__.py`, `policies.py` |
| `default/period` | `default` | `__init__.py`, `policies.py` |
| `default/request` | `default` | `__init__.py`, `apprentice_policies.py`, `period_facts.py`, `policies.py`, `role_policies.py` |
| `default/request/seniority` | `default` | `__init__.py`, `policies.py` |
| `default/request/week` | `default` | `__init__.py`, `policies.py` |
| `employer` | `employer` | `__init__.py`, `headcount.py`, `inputs.py`, `validation.py` |
| `employer/option` | `employer` | `__init__.py`, `models.py`, `rules.py` |
| `employment` | `employment` | `__init__.py`, `field_specs.py`, `inputs.py`, `level_start.py` |
| `employment/apprentice` | `employment` | `__init__.py`, `inputs.py`, `rules.py` |
| `employment/category` | `employment` | `__init__.py`, `models.py`, `rules.py` |
| `employment/change` | `employment` | `__init__.py`, `inputs.py`, `services.py` |
| `employment/context` | `employment` | `__init__.py`, `models.py` |
| `employment/contract` | `employment` | `__init__.py`, `types.py` |
| `employment/duties` | `employment` | `__init__.py`, `inputs.py` |
| `employment/entrusted` | `employment` | `__init__.py`, `inputs.py` |
| `employment/fact` | `employment` | `__init__.py`, `cigo.py`, `inputs.py`, `premium.py`, `province.py`, `roles.py`, `services.py`, `subsector.py` |
| `employment/fact/category` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/cohort` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/commission` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/diaria` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/entry_clause` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/hours` | `employment` | `__init__.py`, `inputs.py` |
| `employment/fact/legacy_element` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/passage` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/pay_table` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/piecework` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/reflection` | `employment` | `__init__.py`, `services.py` |
| `employment/fact/section` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/shift` | `employment` | `__init__.py`, `rules.py` |
| `employment/fact/shift/months` | `employment` | `__init__.py`, `rules.py` |
| `employment/fixed_term` | `employment` | `__init__.py`, `inputs.py` |
| `employment/fixed_term/continuity` | `employment` | `__init__.py`, `rules.py` |
| `employment/fixed_term/probation` | `employment` | `__init__.py`, `models.py`, `rules.py` |
| `employment/full_time` | `employment` | `__init__.py`, `rules.py` |
| `employment/lodging` | `employment` | `__init__.py`, `chain.py`, `inputs.py`, `rules.py` |
| `employment/period` | `employment` | `__init__.py`, `causes.py`, `collective.py`, `inputs.py`, `rules.py` |
| `employment/plan` | `employment` | `__init__.py`, `rules.py` |
| `employment/rest_day` | `employment` | `__init__.py`, `inputs.py` |
| `employment/rota` | `employment` | `__init__.py`, `inputs.py` |
| `employment/sharing` | `employment` | `__init__.py`, `inputs.py` |
| `employment/spell` | `employment` | `__init__.py`, `models.py` |
| `employment/week_days` | `employment` | `__init__.py`, `inputs.py` |
| `employment/withheld` | `employment` | `__init__.py`, `inputs.py` |
| `end_of_service` | `end_of_service` | `__init__.py`, `services.py` |
| `event` | `event` | `__init__.py`, `facade.py`, `handlers.py`, `types.py` |
| `event/allocation` | `event` | `__init__.py`, `rules.py`, `services.py` |
| `event/allocation/stretch` | `event` | `__init__.py`, `services.py` |
| `event/registry` | `event` | `__init__.py`, `handlers.py` |
| `event/standard` | `event` | `__init__.py`, `handlers.py` |
| `event/total` | `event` | `__init__.py`, `handlers.py`, `policies.py` |
| `extra_month` | `extra_month` | `__init__.py`, `days.py`, `leave_share.py`, `models.py`, `services.py` |
| `extra_month/balance` | `extra_month` | `__init__.py`, `inputs.py`, `models.py`, `rules.py`, `services.py`, `validators.py` |
| `extra_month/balance/weight` | `extra_month` | `__init__.py`, `rules.py` |
| `extra_month/cumulated` | `extra_month` | `__init__.py`, `rules.py` |
| `extra_month/decision` | `extra_month` | `__init__.py`, `services.py` |
| `extra_month/entitlement` | `extra_month` | `__init__.py`, `models.py` |
| `extra_month/injury` | `extra_month` | `__init__.py`, `rules.py` |
| `extra_month/insurer` | `extra_month` | `__init__.py`, `results.py`, `services.py` |
| `extra_month/liquidation` | `extra_month` | `__init__.py`, `services.py` |
| `extra_month/liquidation/weight` | `extra_month` | `__init__.py`, `rules.py` |
| `extra_month/monthly` | `extra_month` | `__init__.py`, `handlers.py`, `inputs.py`, `rules.py`, `services.py` |
| `extra_month/offset` | `extra_month` | `__init__.py`, `models.py`, `services.py` |
| `extra_month/parental` | `extra_month` | `__init__.py`, `models.py`, `services.py` |
| `extra_month/progress` | `extra_month` | `__init__.py`, `models.py`, `services.py` |
| `extra_month/qualification` | `extra_month` | `__init__.py`, `services.py` |
| `extra_month/schedule` | `extra_month` | `__init__.py`, `models.py`, `rules.py` |
| `extra_month/settlement` | `extra_month` | `__init__.py`, `run.py`, `services.py` |
| `extra_month/sickness` | `extra_month` | `__init__.py`, `rules.py` |
| `extra_month/unpaid` | `extra_month` | `__init__.py`, `rules.py` |
| `extra_month/weight` | `extra_month` | `__init__.py`, `rules.py` |
| `family` | `family` | `__init__.py`, `inputs.py`, `loaders.py`, `models.py`, `rules.py`, `services.py` |
| `family/ascendant` | `family` | `__init__.py`, `rules.py` |
| `family/child` | `family` | `__init__.py`, `rules.py` |
| `family/deduction` | `family` | `__init__.py`, `rules.py` |
| `family/spouse` | `family` | `__init__.py`, `rules.py` |
| `fund` | `fund` | `__init__.py`, `models.py` |
| `fund/assistance` | `fund` | `__init__.py`, `models.py`, `policies.py`, `rules.py` |
| `fund/contractual` | `fund` | `__init__.py`, `models.py`, `policies.py`, `rules.py` |
| `fund/contractual/deferral` | `fund` | `__init__.py`, `models.py`, `rules.py` |
| `fund/contractual/end_sum` | `fund` | `__init__.py`, `services.py` |
| `fund/health` | `fund` | `__init__.py`, `default.py`, `models.py`, `rules.py`, `run.py`, `services.py` |
| `fund/health/alternative` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/alternative/pay` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/association` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/coverage` | `fund` | `__init__.py`, `models.py`, `rules.py` |
| `fund/health/enrolment` | `fund` | `__init__.py`, `models.py`, `rules.py` |
| `fund/health/event` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/first_year` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/fixed_term` | `fund` | `__init__.py`, `models.py`, `rules.py` |
| `fund/health/floor` | `fund` | `__init__.py`, `models.py`, `rules.py` |
| `fund/health/probation` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/reduced` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/solidarity` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/stated` | `fund` | `__init__.py`, `inputs.py`, `rules.py` |
| `fund/health/subsector` | `fund` | `__init__.py`, `models.py` |
| `fund/health/suspension` | `fund` | `__init__.py`, `rules.py` |
| `fund/health/yearly` | `fund` | `__init__.py`, `rules.py` |
| `fund/solidarity` | `fund` | `__init__.py`, `coverage.py`, `models.py`, `services.py` |
| `fund/universal` | `fund` | `__init__.py`, `rules.py` |
| `interchange` | `interchange` | `__init__.py` |
| `interchange/request` | `interchange` | `__init__.py`, `serializers.py`, `types.py`, `validators.py` |
| `interchange/result` | `interchange` | `__init__.py`, `serializers.py` |
| `interchange/state` | `interchange` | `__init__.py`, `services.py` |
| `irpef` | `irpef` | `__init__.py`, `models.py`, `results.py`, `rules.py`, `services.py` |
| `irpef/computation` | `irpef` | `__init__.py`, `services.py` |
| `irpef/declaration` | `irpef` | `__init__.py`, `inputs.py` |
| `irpef/deduction` | `irpef` | `__init__.py`, `rules.py` |
| `irpef/minimum` | `irpef` | `__init__.py`, `rules.py` |
| `irpef/net` | `irpef` | `__init__.py`, `rules.py` |
| `irpef/other_income` | `irpef` | `__init__.py`, `inputs.py` |
| `irpef/position` | `irpef` | `__init__.py`, `models.py` |
| `irpef/prior` | `irpef` | `__init__.py`, `inputs.py`, `rules.py` |
| `irpef/separate` | `irpef` | `__init__.py`, `rules.py` |
| `irpef/taxable` | `irpef` | `__init__.py`, `services.py` |
| `irpef/trace` | `irpef` | `__init__.py`, `results.py` |
| `irpef/work_deduction` | `irpef` | `__init__.py`, `loaders.py` |
| `knowledge` | `knowledge` | `__init__.py` |
| `leave` | `leave` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `services.py`, `types.py` |
| `leave/accrual` | `leave` | `__init__.py`, `models.py`, `patron.py`, `ramp.py`, `rules.py`, `services.py` |
| `leave/accrual/abolished` | `leave` | `__init__.py`, `rules.py` |
| `leave/accrual/absence` | `leave` | `__init__.py`, `rules.py`, `services.py` |
| `leave/accrual/credit` | `leave` | `__init__.py`, `rules.py` |
| `leave/accrual/ferie` | `leave` | `__init__.py`, `models.py`, `rules.py` |
| `leave/accrual/sickness` | `leave` | `__init__.py`, `services.py` |
| `leave/balance` | `leave` | `__init__.py`, `models.py` |
| `leave/bank` | `leave` | `__init__.py`, `models.py`, `services.py` |
| `leave/deadline` | `leave` | `__init__.py`, `models.py`, `rules.py` |
| `leave/flexibility` | `leave` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `services.py` |
| `leave/hours` | `leave` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `leave/hours/change` | `leave` | `__init__.py`, `rules.py` |
| `leave/hours/unstated` | `leave` | `__init__.py`, `rules.py` |
| `leave/insurer` | `leave` | `__init__.py`, `services.py` |
| `leave/permit` | `leave` | `__init__.py`, `absorption.py`, `models.py`, `monetised.py`, `ramp.py`, `supplements.py` |
| `leave/permit/seniority` | `leave` | `__init__.py`, `rules.py` |
| `leave/qualification` | `leave` | `__init__.py`, `rules.py` |
| `leave/run` | `leave` | `__init__.py`, `models.py` |
| `leave/settlement` | `leave` | `__init__.py`, `decision.py`, `models.py`, `rounding.py`, `rules.py`, `services.py` |
| `leave/settlement/basis` | `leave` | `__init__.py`, `models.py` |
| `leave/settlement/unsettled` | `leave` | `__init__.py`, `rules.py` |
| `leave/study` | `leave` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `validators.py` |
| `ledger` | `ledger` | `__init__.py`, `models.py`, `services.py` |
| `ledger/line` | `ledger` | `__init__.py`, `services.py` |
| `ledger/line/base` | `ledger` | `__init__.py`, `services.py` |
| `ledger/line/tax` | `ledger` | `__init__.py`, `services.py` |
| `ledger/posting` | `ledger` | `__init__.py`, `services.py` |
| `ledger/remittance` | `ledger` | `__init__.py`, `models.py` |
| `limitation` | `limitation` | `__init__.py`, `loaders.py`, `models.py`, `types.py` |
| `limitation/scope` | `limitation` | `__init__.py`, `models.py` |
| `limitation/search` | `limitation` | `__init__.py`, `models.py` |
| `pay_item` | `pay_item` | `__init__.py`, `facade.py`, `loaders.py`, `models.py`, `policies.py`, `services.py` |
| `pay_item/base` | `pay_item` | `__init__.py`, `models.py` |
| `pay_item/presence` | `pay_item` | `__init__.py`, `models.py` |
| `pay_item/rounding` | `pay_item` | `__init__.py`, `policies.py` |
| `pay_item/selection` | `pay_item` | `__init__.py`, `policies.py` |
| `pay_item/severance` | `pay_item` | `__init__.py`, `models.py` |
| `pay_item/treatment` | `pay_item` | `__init__.py`, `models.py`, `types.py` |
| `pay_item/voce` | `pay_item` | `__init__.py`, `models.py`, `rules.py` |
| `pension_fund` | `pension_fund` | `__init__.py`, `fixed_base.py`, `inputs.py`, `models.py`, `rules.py`, `services.py` |
| `pension_fund/compulsory` | `pension_fund` | `__init__.py`, `rules.py` |
| `pension_fund/conversion` | `pension_fund` | `__init__.py`, `services.py` |
| `pension_fund/decision` | `pension_fund` | `__init__.py`, `rules.py`, `services.py` |
| `pension_fund/enrolment` | `pension_fund` | `__init__.py`, `rules.py` |
| `pension_fund/enrolment/fee` | `pension_fund` | `__init__.py`, `rules.py`, `services.py` |
| `pension_fund/enrolment/service` | `pension_fund` | `__init__.py`, `rules.py` |
| `period` | `period` | `__init__.py`, `inputs.py`, `ports.py`, `repositories.py`, `requests.py`, `results.py`, `services.py` |
| `period/amount` | `period` | `__init__.py`, `services.py` |
| `period/context` | `period` | `__init__.py`, `services.py` |
| `period/context/agreement` | `period` | `__init__.py`, `commission.py`, `elements.py`, `hire_day.py`, `sector.py`, `services.py` |
| `period/context/agreement/category` | `period` | `__init__.py`, `services.py` |
| `period/context/agreement/week` | `period` | `__init__.py`, `services.py` |
| `period/context/agreement/worker` | `period` | `__init__.py`, `rules.py` |
| `period/context/last_run` | `period` | `__init__.py`, `rules.py` |
| `period/context/outcome` | `period` | `__init__.py`, `rules.py`, `services.py` |
| `period/context/request` | `period` | `__init__.py`, `chain.py`, `services.py`, `window_terms.py` |
| `period/context/request/duties` | `period` | `__init__.py`, `services.py` |
| `period/context/request/material` | `period` | `__init__.py`, `services.py` |
| `period/context/request/month` | `period` | `__init__.py`, `services.py` |
| `period/context/request/month/seniority` | `period` | `__init__.py`, `rules.py` |
| `period/context/request/net_cap` | `period` | `__init__.py`, `services.py` |
| `period/context/request/qualified` | `period` | `__init__.py`, `services.py` |
| `period/context/year_end` | `period` | `__init__.py`, `services.py` |
| `period/decision` | `period` | `__init__.py`, `services.py` |
| `period/decision/override` | `period` | `__init__.py`, `services.py` |
| `period/decision/override/bundle` | `period` | `__init__.py`, `services.py` |
| `period/facts` | `period` | `__init__.py`, `holiday.py`, `inputs.py` |
| `period/input` | `period` | `__init__.py`, `services.py` |
| `period/opening` | `period` | `__init__.py`, `requests.py` |
| `period/payslip` | `period` | `__init__.py`, `services.py` |
| `period/payslip/line` | `period` | `__init__.py`, `models.py`, `services.py` |
| `period/posting` | `period` | `__init__.py`, `services.py` |
| `period/request` | `period` | `__init__.py`, `field_specs.py`, `fields.py`, `meal.py`, `opening_state.py`, `validators.py` |
| `period/request/events` | `period` | `__init__.py`, `validators.py` |
| `period/result` | `period` | `__init__.py`, `rules.py`, `services.py` |
| `period/step` | `period` | `__init__.py`, `accrual.py`, `employer.py`, `services.py` |
| `period/step/arrears` | `period` | `__init__.py`, `services.py` |
| `period/step/input` | `period` | `__init__.py`, `projection.py`, `services.py`, `terms.py` |
| `period/step/renewal` | `period` | `__init__.py`, `services.py` |
| `period/step/severance` | `period` | `__init__.py`, `services.py` |
| `personal_withholding` | `personal_withholding` | `__init__.py`, `inputs.py`, `models.py`, `rules.py`, `services.py` |
| `personal_withholding/advance` | `personal_withholding` | `__init__.py`, `rules.py` |
| `personal_withholding/damage` | `personal_withholding` | `__init__.py`, `inputs.py`, `models.py`, `rules.py`, `services.py` |
| `personal_withholding/fine` | `personal_withholding` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py`, `services.py` |
| `personal_withholding/fine/absence` | `personal_withholding` | `__init__.py`, `models.py`, `rules.py` |
| `personal_withholding/issue` | `personal_withholding` | `__init__.py`, `services.py` |
| `personal_withholding/limit` | `personal_withholding` | `__init__.py`, `rules.py` |
| `personal_withholding/net` | `personal_withholding` | `__init__.py`, `services.py` |
| `personal_withholding/union` | `personal_withholding` | `__init__.py`, `models.py`, `services.py` |
| `provenance` | `provenance` | `__init__.py` |
| `provenance/ruleset` | `provenance` | `__init__.py`, `models.py` |
| `provenance/ruleset/assurance` | `provenance` | `__init__.py`, `models.py` |
| `provenance/source` | `provenance` | `__init__.py`, `models.py` |
| `provenance/source/extraction` | `provenance` | `__init__.py`, `models.py` |
| `provenance/source/rule` | `provenance` | `__init__.py`, `models.py` |
| `provenance/statute` | `provenance` | `__init__.py`, `rules.py` |
| `reconciliation` | `reconciliation` | `__init__.py`, `types.py`, `validators.py` |
| `reconciliation/agent` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/attribution` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/ceiling` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/decision` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/ledger` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/lifecycle` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/remittance` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/sign` | `reconciliation` | `__init__.py`, `validators.py` |
| `reconciliation/transition` | `reconciliation` | `__init__.py`, `validators.py` |
| `regime` | `regime` | `__init__.py`, `handlers.py`, `models.py` |
| `regime/eligibility` | `regime` | `__init__.py`, `rules.py` |
| `regime/impatriati` | `regime` | `__init__.py`, `inputs.py`, `issues.py`, `rules.py` |
| `regime/requirement` | `regime` | `__init__.py`, `rules.py` |
| `regime/room` | `regime` | `__init__.py`, `rules.py` |
| `run` | `run` | `__init__.py`, `models.py`, `types.py` |
| `sector` | `sector` | `__init__.py`, `loaders.py`, `models.py` |
| `sector/raw` | `sector` | `__init__.py`, `loaders.py` |
| `seniority` | `seniority` | `__init__.py`, `credit.py`, `definitions.py`, `earned.py`, `inputs.py`, `maturation.py`, `models.py`, `rules.py`, `services.py`, `validators.py` |
| `seniority/age` | `seniority` | `__init__.py`, `models.py`, `rules.py` |
| `seniority/cadence` | `seniority` | `__init__.py`, `models.py`, `rules.py` |
| `seniority/category` | `seniority` | `__init__.py`, `rules.py` |
| `seniority/cohort` | `seniority` | `__init__.py`, `apprentice.py`, `models.py`, `rules.py` |
| `seniority/freeze` | `seniority` | `__init__.py`, `models.py`, `rules.py` |
| `seniority/ladder` | `seniority` | `__init__.py`, `rules.py` |
| `seniority/promotion` | `seniority` | `__init__.py`, `inputs.py`, `rules.py`, `services.py` |
| `seniority/repricing` | `seniority` | `__init__.py`, `rules.py` |
| `severance` | `severance` | `__init__.py`, `loaders.py`, `models.py`, `services.py` |
| `severance/advance` | `severance` | `__init__.py`, `inputs.py`, `models.py`, `rules.py`, `services.py`, `validators.py` |
| `severance/advance/monthly` | `severance` | `__init__.py`, `rules.py` |
| `severance/advance/notice` | `severance` | `__init__.py`, `rules.py` |
| `severance/advance/posting` | `severance` | `__init__.py`, `services.py` |
| `severance/advance/tax` | `severance` | `__init__.py`, `rules.py` |
| `severance/extra` | `severance` | `__init__.py`, `rules.py` |
| `severance/provision` | `severance` | `__init__.py`, `models.py`, `services.py` |
| `severance/public` | `severance` | `__init__.py`, `services.py` |
| `severance/relief` | `severance` | `__init__.py`, `services.py` |
| `severance/revaluation` | `severance` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `severance/settlement` | `severance` | `__init__.py`, `models.py`, `services.py` |
| `severance/settlement/decision` | `severance` | `__init__.py`, `services.py` |
| `severance/settlement/fund` | `severance` | `__init__.py`, `services.py` |
| `severance/settlement/gap` | `severance` | `__init__.py`, `models.py` |
| `severance/settlement/interest` | `severance` | `__init__.py`, `models.py`, `services.py` |
| `severance/settlement/posting` | `severance` | `__init__.py`, `services.py` |
| `severance/settlement/tax` | `severance` | `__init__.py`, `rules.py` |
| `sickness` | `sickness` | `__init__.py`, `carenza_adjustment.py`, `diagnosis.py`, `handlers.py`, `history.py`, `models.py`, `services.py`, `validators.py` |
| `sickness/agricultural` | `sickness` | `__init__.py`, `inputs.py`, `rules.py` |
| `sickness/base` | `sickness` | `__init__.py`, `inputs.py`, `models.py`, `rules.py` |
| `sickness/base/normal` | `sickness` | `__init__.py`, `rules.py`, `types.py` |
| `sickness/comporto` | `sickness` | `__init__.py`, `chain.py`, `disability.py`, `minimum.py`, `models.py`, `prolonged.py`, `rules.py` |
| `sickness/comporto/leave` | `sickness` | `__init__.py`, `models.py` |
| `sickness/counting` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/cumulation` | `sickness` | `__init__.py`, `events.py`, `exclusions.py`, `extended.py`, `handlers.py`, `hospital_issues.py`, `limits.py`, `pay_count.py`, `restart.py`, `results.py`, `rules.py`, `term.py`, `worker.py` |
| `sickness/cumulation/contract` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/cumulation/doubling` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/cumulation/past` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/cumulation/vertical` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/cumulation/year` | `sickness` | `__init__.py`, `cap.py`, `count.py`, `minimum.py`, `rules.py`, `serious.py` |
| `sickness/cumulation/year/contract_length` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/cumulation/year/history` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/cumulation/year/vertical` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/cure` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/day` | `sickness` | `__init__.py`, `annual.py`, `condition.py`, `episode_extension.py`, `models.py`, `previous.py`, `recognition.py`, `rules.py`, `worker.py` |
| `sickness/day/fixed_term` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/day/unit` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/event` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/event/year` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/fund` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/holiday` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/holiday/category` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/hospital` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/indemnity` | `sickness` | `__init__.py`, `loaders.py`, `models.py`, `services.py` |
| `sickness/integration` | `sickness` | `__init__.py`, `cumulation.py`, `hourly.py`, `models.py`, `share.py`, `tier.py` |
| `sickness/integration/band` | `sickness` | `__init__.py`, `models.py` |
| `sickness/integration/condition` | `sickness` | `__init__.py`, `models.py` |
| `sickness/integration/contract` | `sickness` | `__init__.py`, `models.py` |
| `sickness/integration/entitlement` | `sickness` | `__init__.py`, `models.py` |
| `sickness/integration/proportion` | `sickness` | `__init__.py`, `models.py` |
| `sickness/issue` | `sickness` | `__init__.py`, `condition.py`, `daily_share.py`, `handlers.py`, `rules.py` |
| `sickness/issue/continuous` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/issue/probation` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/issue/restart` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/month` | `sickness` | `__init__.py`, `validators.py` |
| `sickness/notice` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/owed` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/pay` | `sickness` | `__init__.py`, `daily_share.py`, `handlers.py`, `hourly.py`, `reduced.py`, `reference.py` |
| `sickness/pay/agreed` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/pay/guarantee` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/pay/insurer` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/pay/month` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/pay/share` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/seasonal` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/short` | `sickness` | `__init__.py`, `models.py`, `rules.py` |
| `sickness/term` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/term/pattern` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/variant` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/wage` | `sickness` | `__init__.py`, `rules.py` |
| `sickness/window` | `sickness` | `__init__.py`, `rules.py` |
| `surtax` | `surtax` | `__init__.py`, `loaders.py`, `models.py`, `rules.py` |
| `surtax/conguaglio` | `surtax` | `__init__.py`, `rules.py` |
| `surtax/disability` | `surtax` | `__init__.py`, `rules.py` |
| `surtax/jurisdiction` | `surtax` | `__init__.py`, `provinces.py`, `services.py`, `types.py` |
| `surtax/obligation` | `surtax` | `__init__.py`, `models.py` |
| `surtax/residence` | `surtax` | `__init__.py`, `rules.py` |
| `surtax/stage` | `surtax` | `__init__.py`, `rates.py`, `rules.py` |
| `surtax/table` | `surtax` | `__init__.py`, `models.py`, `rules.py` |
| `tax_credit` | `tax_credit` | `__init__.py`, `models.py`, `rules.py` |
| `tax_credit/account` | `tax_credit` | `__init__.py`, `models.py` |
| `tax_credit/art15` | `tax_credit` | `__init__.py`, `inputs.py`, `rules.py` |
| `tax_credit/decision` | `tax_credit` | `__init__.py`, `rules.py` |
| `tax_credit/foreign` | `tax_credit` | `__init__.py`, `inputs.py`, `rules.py` |
| `tax_credit/recovery` | `tax_credit` | `__init__.py`, `models.py`, `rules.py`, `services.py` |
| `tax_credit/somma_esente` | `tax_credit` | `__init__.py`, `loaders.py`, `services.py` |
| `tax_credit/somma_esente/posting` | `tax_credit` | `__init__.py`, `services.py` |
| `tax_credit/somma_esente/settlement` | `tax_credit` | `__init__.py`, `services.py` |
| `tax_credit/trattamento_integrativo` | `tax_credit` | `__init__.py`, `rules.py` |
| `tax_credit/ulteriore_detrazione` | `tax_credit` | `__init__.py`, `rules.py` |
| `tax_credit/ulteriore_detrazione/plan` | `tax_credit` | `__init__.py`, `rules.py` |
| `tax_credit/ulteriore_detrazione/recovery` | `tax_credit` | `__init__.py`, `rules.py` |
| `termination` | `termination` | `__init__.py`, `handlers.py`, `inputs.py`, `services.py` |
| `termination/naspi` | `termination` | `__init__.py`, `loaders.py`, `models.py`, `rules.py`, `services.py` |
| `termination/notice` | `termination` | `__init__.py`, `absences.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py`, `selection.py`, `services.py`, `types.py`, `validators.py`, `workdays.py`, `worker.py` |
| `termination/notice/apprentice` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/band` | `termination` | `__init__.py`, `models.py`, `rules.py` |
| `termination/notice/debt` | `termination` | `__init__.py`, `rules.py`, `services.py` |
| `termination/notice/deferral` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/early_end` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/end` | `termination` | `__init__.py`, `validators.py` |
| `termination/notice/fixed_term` | `termination` | `__init__.py`, `handlers.py`, `models.py`, `rules.py` |
| `termination/notice/fixed_term/debt` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/intermittent` | `termination` | `__init__.py`, `models.py`, `rules.py` |
| `termination/notice/ownership` | `termination` | `__init__.py`, `handlers.py`, `models.py`, `rules.py` |
| `termination/notice/period` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/posting` | `termination` | `__init__.py`, `services.py` |
| `termination/notice/protection` | `termination` | `__init__.py`, `models.py`, `rules.py` |
| `termination/notice/regime` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/service` | `termination` | `__init__.py`, `rules.py` |
| `termination/notice/settlement` | `termination` | `__init__.py`, `services.py` |
| `termination/notice/training` | `termination` | `__init__.py`, `models.py`, `rules.py` |
| `termination/notice/week` | `termination` | `__init__.py`, `rules.py` |
| `territorial` | `territorial` | `__init__.py`, `absence.py`, `loaders.py`, `models.py`, `province.py`, `rules.py` |
| `territorial/condition` | `territorial` | `__init__.py`, `models.py` |
| `territorial/element` | `territorial` | `__init__.py`, `rules.py` |
| `territorial/percentage` | `territorial` | `__init__.py`, `models.py`, `rules.py` |
| `variable_pay` | `variable_pay` | `__init__.py`, `inputs.py`, `loaders.py`, `models.py` |
| `variable_pay/arrears` | `variable_pay` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `services.py` |
| `variable_pay/benefit` | `variable_pay` | `__init__.py`, `handlers.py`, `results.py` |
| `variable_pay/commission` | `variable_pay` | `__init__.py`, `guarantee.py`, `inputs.py`, `models.py`, `rules.py` |
| `variable_pay/commission/window` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/crew` | `variable_pay` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `variable_pay/day_off` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/piecework` | `variable_pay` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py` |
| `variable_pay/piecework/average` | `variable_pay` | `__init__.py`, `policies.py`, `rules.py`, `services.py` |
| `variable_pay/piecework/element` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/reflection` | `variable_pay` | `__init__.py`, `policies.py`, `services.py` |
| `variable_pay/shift_average` | `variable_pay` | `__init__.py`, `models.py`, `rules.py` |
| `variable_pay/shift_premium` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/tfr` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/travel` | `variable_pay` | `__init__.py`, `handlers.py`, `inputs.py`, `rules.py`, `terms.py` |
| `variable_pay/travel/agreed` | `variable_pay` | `__init__.py`, `rules.py`, `services.py` |
| `variable_pay/travel/host` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/travel/hours` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/travel/relocation` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/travel/replaced` | `variable_pay` | `__init__.py`, `rules.py` |
| `variable_pay/travel/trip` | `variable_pay` | `__init__.py`, `rules.py` |
| `withholding` | `withholding` | `__init__.py`, `rules.py` |
| `withholding/agent` | `withholding` | `__init__.py`, `rules.py`, `services.py` |
| `withholding/assistance` | `withholding` | `__init__.py`, `inputs.py`, `rules.py`, `services.py` |
| `withholding/cap` | `withholding` | `__init__.py`, `services.py` |
| `withholding/deferral` | `withholding` | `__init__.py`, `inputs.py`, `services.py` |
| `withholding/deferral/posting` | `withholding` | `__init__.py`, `services.py` |
| `withholding/plan` | `withholding` | `__init__.py`, `services.py` |
| `withholding/schedule` | `withholding` | `__init__.py`, `models.py` |
| `working_time` | `working_time` | `__init__.py`, `event_kinds.py`, `handlers.py`, `inputs.py`, `models.py`, `results.py`, `services.py` |
| `working_time/availability` | `working_time` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `working_time/call_back` | `working_time` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `working_time/category` | `working_time` | `__init__.py`, `models.py`, `services.py` |
| `working_time/flat_pay` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/hourly` | `working_time` | `__init__.py`, `base.py`, `components.py`, `models.py`, `policies.py`, `services.py`, `validators.py` |
| `working_time/overlap` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/overtime` | `working_time` | `__init__.py`, `decisions.py`, `hourly.py`, `models.py`, `multiweek.py`, `policies.py`, `quota.py`, `supplementary.py`, `validators.py` |
| `working_time/overtime/band` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/overtime/day` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/overtime/elastic` | `working_time` | `__init__.py`, `models.py` |
| `working_time/overtime/exclusion` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/overtime/limit` | `working_time` | `__init__.py`, `models.py`, `rules.py` |
| `working_time/overtime/rest_day` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/overtime/role` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/overtime/tier` | `working_time` | `__init__.py`, `policies.py`, `rules.py` |
| `working_time/overtime/week` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/presence` | `working_time` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `working_time/rota` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/separate` | `working_time` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `working_time/standby` | `working_time` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py`, `rules.py` |
| `working_time/standby/share` | `working_time` | `__init__.py`, `models.py`, `rules.py` |
| `working_time/subsector` | `working_time` | `__init__.py`, `bands.py`, `models.py`, `rules.py`, `validators.py` |
| `working_time/subsector/accrual` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/subsector/own` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/supplement` | `working_time` | `__init__.py`, `added.py`, `bands.py`, `checks.py`, `daily.py`, `models.py`, `policies.py`, `turn.py` |
| `working_time/supplement/base` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/supplement/employer` | `working_time` | `__init__.py`, `inputs.py`, `rules.py` |
| `working_time/supplement/overtime` | `working_time` | `__init__.py`, `handlers.py`, `models.py` |
| `working_time/supplement/sunday` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/tfr` | `working_time` | `__init__.py`, `models.py`, `policies.py`, `rules.py` |
| `working_time/tourism` | `working_time` | `__init__.py`, `rules.py`, `services.py` |
| `working_time/training` | `working_time` | `__init__.py`, `handlers.py`, `inputs.py`, `models.py` |
| `working_time/travel` | `working_time` | `__init__.py`, `models.py`, `quotas.py` |
| `working_time/travel/agreed` | `working_time` | `__init__.py`, `models.py` |
| `working_time/travel/band` | `working_time` | `__init__.py`, `models.py` |
| `working_time/travel/hours` | `working_time` | `__init__.py`, `models.py` |
| `working_time/travel/night` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/travel/quota` | `working_time` | `__init__.py`, `models.py` |
| `working_time/travel/relocation` | `working_time` | `__init__.py`, `models.py` |
| `working_time/travel/replaced` | `working_time` | `__init__.py`, `models.py` |
| `working_time/travel/share` | `working_time` | `__init__.py`, `models.py`, `rules.py` |
| `working_time/week` | `working_time` | `__init__.py`, `divisor.py`, `rules.py`, `validators.py` |
| `working_time/week/long` | `working_time` | `__init__.py`, `models.py`, `rules.py` |
| `working_time/week/normal` | `working_time` | `__init__.py`, `models.py` |
| `working_time/week/proportion` | `working_time` | `__init__.py`, `rules.py` |
| `working_time/week/role` | `working_time` | `__init__.py`, `models.py`, `rules.py` |
| `working_time/week/shift` | `working_time` | `__init__.py`, `rules.py` |
| `year` | `year` | `__init__.py`, `results.py` |
| `year/competence` | `year` | `__init__.py`, `apprentice.py`, `inputs.py`, `services.py`, `validators.py` |
| `year/competence/run` | `year` | `__init__.py`, `services.py`, `validators.py` |
| `year/competence/run/accrual` | `year` | `__init__.py`, `rules.py`, `services.py` |
| `year/coverage` | `year` | `__init__.py`, `models.py`, `services.py` |
| `year/payment` | `year` | `__init__.py`, `facade.py`, `order.py`, `services.py` |
| `year/payment/category` | `year` | `__init__.py`, `rules.py` |
| `year/payment/closed` | `year` | `__init__.py`, `rules.py` |
| `year/payment/sequence` | `year` | `__init__.py`, `services.py` |
| `year/payment/settlement` | `year` | `__init__.py`, `rules.py` |
| `year/tax_year` | `year` | `__init__.py`, `inputs.py`, `services.py` |
| `year/tax_year/closing` | `year` | `__init__.py`, `rules.py` |
