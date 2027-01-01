# Struttura del repository { #repository-layout }

Usa questi alberi per trovare dati, demo, script e test fuori dal pacchetto di produzione. I dati contrattuali, per esempio, stanno in `src/italian_payroll_engine/knowledge/`. Le regole sono nel [contratto di architettura](architecture-contract.md).

## Albero dei dati { #data-tree }

Il bundle dei dati resta in un solo albero. Dai a ogni dataset il nome del concetto che lo legge; usa `dataset/year/scope.json` e ometti le directory delle dimensioni assenti. Il nome JSON identifica la risorsa, senza ripetere il percorso. Spostare un file non ne modifica il contenuto.

```text
src/italian_payroll_engine/knowledge/
├── manifest.json
├── agreement/<slug>.json                      from contract/agreement/
├── contribution/<year>/<sector>.json          from social_security/contribution/
├── sickness/indemnity/rates.json              from social_security/sickness/
├── sector/<year>/<sector>.json                from taxation/annual/
├── tax_credit/somma_esente/<year>.json        from taxation/exemption/
├── family/<year>.json                         from taxation/family/
├── severance/revaluation/<year>.json          from taxation/severance/
├── variable_pay/<year>.json                   from taxation/variable_pay/
├── surtax/{regional,municipal}/<year>.json    unchanged
├── capability/registry/<year>.json            from capability/<year>/catalog.json
├── limitation/engine.json                     unchanged
└── pay_item/italy.json                        from policy/
```

`sector/<year>/<sector>.json` contiene ancora regole di più concetti, tra cui scaglioni IRPEF, contributo aggiuntivo NASpI, TFR e previdenza complementare, per un settore fiscale. Dividerlo cambierebbe i dati e non rientra in questa struttura.

## Alberi di demo, script ed esempi { #demo-scripts-and-examples-trees }

```text
demo/
├── index.html  simulator.html  payslip.html   the home, and one page per demo
├── page.js  engine.js                         every page; the pages that calculate
├── simulator.js  payslip.js                   the script of each demo
├── app.py  payslip.py  style.css  validation.json  smoke.mjs
├── localization/it.json                    Italian demo strings
└── release/                                   build output, gitignored
    ├── site/                                  the assembled demo site
    └── packages/                              the wheel the site installs

scripts/
├── architecture/  check.py  baseline.json
├── provenance/    check.py  assign.py  rules.py  baseline.json
│   ├── evidence/  check.py
│   ├── fiscal/    rules.py
│   └── label/     check.py
├── knowledge/     build.py  update.py  diff.py
│   └── manifest/  build.py
├── documentation/
│   ├── capability_matrix/  contract_example/  contract_page/
│   ├── coverage_matrix/  trust_count/  limitation/   generate.py
│   └── coverage/  loaders.py
├── quality/       mutation/check.py  smoke/test.py
└── distribution/  build.py                    the hatch build hook
    └── site/      build.py                    assembles the demo site

docs/examples/
├── period/  result/  fixed_term/  family/  seniority/
├── apprenticeship/  surtax/  calendar/  balance/  domestic/
├── explanation/  event/  pension_fund/  tax_year/      example.py
├── catalog/  check_payslip/  compare-case/  comparison/
├── midyear/  payslip_walkthrough/  resume/  simulate_year/  takeover/
└── agreement/<slug>/example.py                generated, one per CCNL
```

Dai agli script il nome dell'azione (`check`, `build`, `generate`, `update`, `diff`, `assign`, `report`, `test`) oppure del ruolo. L'indice della documentazione indica l'ordine degli esempi.

## Albero dei test { #test-tree }

```text
tests/
├── conftest.py  README.md
├── knowledge/
│   └── italian_payroll_engine/   normative oracles, legal scenarios, reference and observed payslips
├── unit/
│   └── italian_payroll_engine/   one module, never a whole payslip
└── integration/
    ├── italian_payroll_engine/   public API, loaders, repositories, wiring, persistence
    ├── demo/
    └── scripts/
```

- Ogni categoria contiene al massimo le radici specchio `italian_payroll_engine`, `demo` e `scripts`. Non creare quelle assenti.
- Sotto una radice specchio, una directory rispecchia una directory o un modulo del codice. Fanno eccezione le directory dei test `knowledge` raggruppati per tema elencate in `scripts/quality/test_tree/check.py`.
- Il test di un modulo si chiama `test_<role>.py`: per `contribution/naspi/services.py` usa `tests/<category>/italian_payroll_engine/contribution/naspi/test_services.py`. I test alla radice specchio verificano moduli di radice (`test_api.py`). Riunisci più test dello stesso modulo; se il file supera il limite, scendi di un sottodominio senza aggiungere suffissi.
- Oltre ai test, una directory di test contiene `conftest.py`, `builders.py`, `oracles.py` e `support.py`.
- Le risorse non Python (`synthetic_contract`, `observed_payslip`, `reference_case`) possono stare sotto la directory specchio del modulo verificato. Contengono solo dati.
