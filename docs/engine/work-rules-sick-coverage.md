# Copertura INPS della malattia

Verifica se l’INPS paga l’indennità prima di interpretare l’importo. Categoria, settore e inquadramento dell’azienda possono cambiare il risultato.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Permanent, WorkerCategory

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            category=WorkerCategory.OPERAIO,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(SicknessEpisode("cert-2026-0316", date(2026, 3, 16), date(2026, 3, 20)),)),
    )
)
for item in result.pay_items:
    if item.kind == 'sickness_inps_item':
        print(item.kind, item.amount)
```

Risultato:

```text
sickness_inps_item 83.01
```

## Chi riceve l’indennità

Il motore considera coperti operai industria e terziario e impiegati terziario (fonte secondaria), operai edilizia e artigianato, quadri terziario e apprendisti (non verificati); esclusi impiegati e quadri industria (fonte secondaria), dirigenti, dipendenti pubblici e domestici (non verificati). Vedi le fonti nella decisione. Senza regola, paga solo il CCNL e segnala `provisional` `sickness_inps_cover_unknown`, indicando `category` se il livello non la determina.

## Regimi particolari

`work_rules.sickness_rules.inps_regime` sostituisce le aliquote INPS, non carenza, massimo di 180 giorni e copertura. Il bundle contiene `pubblici_esercizi`: 80% dal giorno 4 al 180 per dipendenti di pubblici esercizi e laboratori di pasticceria, con contributo datoriale aggiuntivo 0,77% (pagina INPS e circ. 71/1985). Regime senza tabella è errore dati. `inps.sick_pay_supplements` dell'anno aggiunge il contributo `sick_pay_supplement_employer` sul relativo imponibile INPS; se manca è errore dati. `meta.insured_groups` del CCNL associa i livelli ai gruppi; `inps.insured_groups` dell'anno esclude contributi di categoria (proprietari di fabbricati: portiere con IVS ridotta e senza malattia, impiegato senza malattia, circ. INPS 194/2014 Tabella 7.20). Senza contributo non c'è indennità INPS; l'apprendista segue aliquote e copertura legali. `sickness_rules.entitlement` specifica anzianità minima `service_months` e primi giorni non pagati `short_unpaid_days` di una malattia breve.

Stabilimenti balneari e alberghi diurni sono esclusi dal regime dei pubblici esercizi: artt. 250 e 266 CCNL danno INPS al 50% e a due terzi; la circ. 71/1985 collega l'80% e lo 0,77% alla classificazione dell'azienda. Usa `EmployerProfile.subsector` `stabilimenti_balneari` o `alberghi_diurni`. Il bar o ristorante interno è pubblico esercizio (art. 1 c. 1, I g): elabora il personale senza `subsector`, con 80% e 0,77%. Non è stato trovato un testo INPS che specifichi l'aliquota del CSC 7.05.03 o degli alberghi diurni.
