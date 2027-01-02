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
| `young` | art. 22 DL 60/2024, entro il 30 aprile 2026 | 0,7, oppure 1 con crescita netta dell'organico (`share`) | 500; 650 con `territorial` | 24 | `EG35`, `ES35` |
| `women` | art. 23 DL 60/2024, entro il 31 dicembre 2026 | 1 | 650 | 24 | `ED25`, `EDZE` con `territorial` |
| `zes` | art. 24 DL 60/2024, entro il 30 aprile 2026 | 0,7 oppure 1 | 650 | 24 | `EZES` |
| `mothers` | art. 1 cc. 210-213 L. 199/2025, assunzioni nel 2026 | 1 | 666,66 | 12 a termine, 18 con `made_permanent`, 24 | `ELM3` |

Il datore paga sempre (circ. INPS 82/2026 p. 5):

- lo 0,30% per la formazione continua;
- la quota del Fondo di integrazione salariale (FIS) o del fondo di solidarietà del livello contributivo (`relief_excluded`);
- l'eventuale fondo di solidarietà aggiunto alle aliquote di settore.

L'esonero si applica dopo le compensazioni sul TFR conferito (circ. 90/2025 e 91/2025). Il massimale vale per il mese, ed è proporzionato per il tempo parziale. Se il rapporto o l'esonero inizia o finisce nel mese, ogni giorno coperto vale 1/31 del massimale, troncato al centesimo (500/31 = 16,12). Ottieni una voce negativa del datore e la decisione `contribution_exemption`, con il codice.

Non sono ammessi apprendisti, lavoro domestico o pubblico, né assunzioni oltre la scadenza; `young` e `zes` escludono anche i dirigenti.

Se le tabelle non separano l'aliquota della categoria, non c'è esonero e hai `contribution_exemption_exclusion_unknown`. Vale per dirigenti di industria, artigianato e terziario e per il personale agricolo. Una mensilità aggiuntiva separata o un conguaglio lascia il massimale alla mensilità ordinaria: hai `contribution_exemption_other_run`.

Le fonti non chiariscono se il massimale inutilizzato si riporti al mese seguente né se l'addizionale NASpI della madre a termine entri nella base. Il motore non gestisce l'esonero parziale dei cc. 153-154 L. 199/2025 né l'orario ridotto dei genitori dei cc. 214-218: mancano i decreti.

Le madri con almeno tre figli hanno un esonero sui propri contributi per la pensione (IVS). Indica in `Employment.mothers_exemption` la data di nascita del figlio più giovane (art. 1 c. 180 L. 213/2023, circ. INPS 27/2024).

La lavoratrice a tempo indeterminato non paga la sua quota IVS (`ivs_employee`) fino a 250,00 al mese. Vale fino alla paga di dicembre 2026, e non oltre il mese in cui il più giovane compie diciotto anni. Se il rapporto inizia o finisce nel mese, il limite è 8,06 al giorno; il tempo parziale non lo riduce.

La voce negativa `mothers_ivs_exemption` riduce i contributi e aumenta l'imponibile fiscale; la decisione riporta `ELA3`. Sono esclusi i contratti a termine e il lavoro domestico. Non è inclusa l'IVS aggiuntiva dell'1%, non citata dalla circolare.
