# Esoneri contributivi

Vuoi applicare un esonero INPS? Verifica prima che l’assunzione soddisfi i requisiti. Qui dichiari l’esonero giovani a partire da marzo 2026.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, ContributionExemption, EmploymentPeriod

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 3, 1)),
            contribution_exemption=ContributionExemption("young", date(2026, 3, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
for decision in result.decisions:
    if decision.capability == "contribution_exemption":
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
contribution_exemption_applied 500.00
```

## Esoneri contributivi { #contribution-exemptions }

Indica in `Employment.contribution_exemption` l'esonero INPS applicabile all'assunzione. Il datore di lavoro verifica i requisiti; il motore applica massimali, durate ed esclusioni.

| `measure` | Norma e assunzioni | Quota | Massimale mensile | Mesi | Codice UniEmens (la denuncia mensile all'INPS) |
|---|---|---|---|---|---|
| `young` | art. 22 DL 60/2024, entro il 30 aprile 2026 | 0.7, oppure 1 con crescita netta dell'organico (`share`) | 500; 650 con `territorial` | 24 | `EG35`, `ES35` |
| `women` | art. 23 DL 60/2024, entro il 31 dicembre 2026 | 1 | 650 | 24 | `ED25`, `EDZE` con `territorial` |
| `zes` | art. 24 DL 60/2024, entro il 30 aprile 2026 | 0.7 oppure 1 | 650 | 24 | `EZES` |
| `mothers` | art. 1 cc. 210-213 L. 199/2025, assunzioni nel 2026 | 1 | 666.66 | 12 a termine, 18 con `made_permanent`, 24 | `ELM3` |

Il motore sottrae dai contributi del datore quelli non esonerabili: lo 0.30% per la formazione continua, la quota del Fondo di integrazione salariale (FIS) o del fondo di solidarietà del livello contributivo (`relief_excluded`) e l'eventuale fondo di solidarietà aggiunto alle aliquote di settore (circ. INPS 82/2026 p. 5). Applica l'esonero dopo le compensazioni sul TFR conferito (circ. 90/2025 e 91/2025). Rispetta il massimale del mese: per inizio o fine del rapporto o dell'esonero nel mese, conta i giorni coperti a 1/31 del massimale, troncato al centesimo (500/31 = 16.12); per il tempo parziale lo proporziona. Registra la voce negativa del datore e la decisione `contribution_exemption`, con il codice.

Non sono ammessi apprendisti, lavoro domestico o pubblico, dirigenti per `young` e `zes`, né assunzioni oltre la scadenza. Se le tabelle non separano l'aliquota della categoria, non applica l'esonero e segnala `contribution_exemption_exclusion_unknown`: vale per dirigenti di industria, artigianato e terziario e personale agricolo. Una mensilità aggiuntiva separata o un conguaglio lascia il massimale alla mensilità ordinaria e segnala `contribution_exemption_other_run`.

Le fonti non chiariscono se il massimale inutilizzato si riporti al mese seguente né se l'addizionale NASpI della madre a termine entri nella base. Il motore non gestisce l'esonero parziale dei cc. 153-154 L. 199/2025 né l'orario ridotto dei genitori dei cc. 214-218: mancano i decreti.

Per l'esonero IVS della lavoratrice, indica in `Employment.mothers_exemption` almeno tre figli e la data di nascita del più giovane (art. 1 c. 180 L. 213/2023, circ. INPS 27/2024). Per un contratto a tempo indeterminato, fino alla paga di dicembre 2026 e al mese in cui il più giovane compie diciotto anni, il motore esonera la quota IVS della lavoratrice (`ivs_employee`) fino a 250.00 al mese. All'inizio o alla fine del rapporto nel mese usa 8.06 al giorno; non riduce il limite per il tempo parziale. La voce negativa `mothers_ivs_exemption` riduce i contributi e aumenta l'imponibile fiscale; la decisione riporta `ELA3`. Esclude i contratti a termine e il lavoro domestico. Non include l'IVS aggiuntiva dell'1%, non citata dalla circolare.
