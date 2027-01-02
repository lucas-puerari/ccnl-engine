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

La tabella dei dati decide per settore, categoria, tipo di contratto o CCNL. Prima di leggerla, il motore esclude chi appartiene a un gruppo di assicurati che non versa il contributo di malattia (salvo gli apprendisti). Vedi le fonti nella decisione.

| Lavoratori | INPS paga | Fonte |
|---|---|---|
| Operai di industria e terziario, impiegati del terziario | Sì | Secondaria |
| Operai edili | Sì | INPS |
| Operai artigiani | Sì | Non verificata (analogia con l'industria) |
| Quadri del terziario | Sì | Non verificata (analogia con gli impiegati) |
| Apprendisti | Sì | Non verificata (testo di legge non scaricato) |
| Operai di credito, agricoltura ed enti pubblici economici | Sì | INPS |
| Lavoratori dei CCNL cinema-audiovisivi ed esercizi cinematografici | Sì | INPS |
| Impiegati e quadri di industria, edilizia, credito, agricoltura ed enti pubblici economici | No | INPS (per alcuni quadri, con la L. 190/1985) |
| Impiegati e quadri artigiani, dirigenti, lavoratori domestici | No | INPS |
| Dipendenti pubblici | No | Non verificata |

Senza una riga per il caso, paga solo il CCNL e segnala `provisional` `sickness_inps_cover_unknown`, indicando `category` se il livello non la determina.

## Regimi particolari

`work_rules.sickness_rules.inps_regime` sostituisce le aliquote INPS, non carenza, massimo di 180 giorni e copertura.

Per esempio, il regime `pubblici_esercizi` paga l'80% dal giorno 4 al 180 per dipendenti di pubblici esercizi e laboratori di pasticceria, e il datore versa un contributo aggiuntivo dello 0,77% (pagina INPS e circ. 71/1985). Un regime senza tabella è un errore nei dati.

`inps.sick_pay_supplements` dell'anno aggiunge il contributo `sick_pay_supplement_employer` sul relativo imponibile INPS; se manca è errore dati.

`meta.insured_groups` del CCNL associa i livelli ai gruppi; `inps.insured_groups` dell'anno esclude contributi di categoria (proprietari di fabbricati: portiere con IVS ridotta e senza malattia, impiegato senza malattia, circ. INPS 194/2014 Tabella 7.20). Senza contributo non c'è indennità INPS; l'apprendista segue aliquote e copertura legali.

`sickness_rules.entitlement` specifica anzianità minima `service_months` e primi giorni non pagati `short_unpaid_days` di una malattia breve.

Stabilimenti balneari e alberghi diurni sono esclusi dal regime dei pubblici esercizi: artt. 250 e 266 CCNL danno INPS al 50% e a due terzi; la circ. 71/1985 collega l'80% e lo 0,77% alla classificazione dell'azienda.

Usa `EmployerProfile.subsector` `stabilimenti_balneari` o `alberghi_diurni`. Il bar o ristorante interno è pubblico esercizio (art. 1 c. 1, I g): elabora il personale senza `subsector`, con 80% e 0,77%. Non è stato trovato un testo INPS che specifichi l'aliquota del CSC 7.05.03 o degli alberghi diurni.
