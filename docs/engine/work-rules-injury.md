# Infortuni e premio INAIL

Per calcolare un infortunio, passa il giorno dell’incidente e l’ultimo giorno di inabilità. Per calcolare il premio del datore, indica invece l’aliquota INAIL.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50), inail_rate=Decimal(10)),
        facts=PeriodFacts(events=(WorkInjuryEvent(date(2026, 3, 10), date(2026, 3, 17)),)),
    )
)
for item in result.pay_items:
    if item.kind in ('absence_deduction', 'work_injury_item', 'absence_integration_item'):
        print(item.kind, item.amount)
```

Risultato:

```text
absence_deduction 498.06
absence_integration_item 249.03
work_injury_item 216.24
absence_integration_item 10.12
```

## Infortuni sul lavoro { #work-injuries }

### Registrare l’infortunio { #workinjuryevent }

Usa `injury_on` e `ended_on`. Dichiara `unjustified_absence_hours_before` se la clausola ne tiene conto. Per l’infortunio agricolo vedi anche [gli input per la paga annua e i giorni già integrati](work-rules-farm.md#injury-of-a-florovivaista).

Ripeti lo stesso evento nei cedolini ordinari interessati. Per un mese intero il motore trattiene tutta la paga ordinaria.

Per il D.P.R. 1124/1965 artt. 68, 73, 116-117:

- il giorno dell'infortunio resta pagato per intero e non viene trattenuto;
- i tre giorni seguenti (la carenza) sono pagati alla percentuale CCNL (60% per legge);
- dal quarto al novantesimo giorno l'INAIL, l'assicurazione contro gli infortuni, paga il 60% della base giornaliera, poi il 75%.

Se il CCNL prevede l'anticipo del datore, l'indennità INAIL è la voce `work_injury_item`. Il CCNL può anticipare solo alcune quote (`advanced_shares`): `indemnity_paid_by_insurer` indica quanto paga direttamente l'INAIL. Il datore aggiunge l'integrazione prevista.

Con `apprentice_as_qualified` (Chimica affini PMI), all'apprendista può essere dovuto il netto di un qualificato del livello finale, tenendo conto dei suoi contributi INPS: il datore integra quanto manca tra INAIL e paga dell'apprendistato.

La base giornaliera è paga mensile divisa per divisore orario, moltiplicata per un sesto della settimana a tempo pieno. Il motore usa la settimana indicata, altrimenti quella del divisore CCNL (Calzaturiero: 169 per 39 ore) o `normal_week` (38 in Elettrico, il cui divisore 168,60 vale per ogni settimana), infine 40 ore. Poi aggiunge un dodicesimo per ogni mensilità aggiuntiva CCNL, come richiesto dalla denuncia INAIL, oppure l'importo `WorkInjuryEvent.inail_extra_months_pay`. Se il CCNL tace, tutta l'indennità riduce l'integrazione.

Se l'INAIL non riconosce l'infortunio, passa `inail_recognized=False`: il motore non conta l'indennità. Il datore paga la carenza e la sua parte; non paga l'integrazione se il CCNL la lega all'indennità (Distribuzione cooperativa). L'avviso `injury_refused_by_inail` ricorda che l'INPS può trattare l'assenza come malattia.

L'integrazione può cambiare per categoria anche nella stessa sezione (`injury_rules_by_category`); una durata aperta è segnalata con `injury_top_up_open`.

Un CCNL può conservare il posto per malattia professionale fino a `disease_days_before`, poi senza trattamento.

Con `extra_months_withheld`, la parte dell'indennità destinata a tredicesima e quattordicesima non riduce l'integrazione quando il datore le paga. Passa anche la paga giornaliera delle ferie compresa nella base INAIL (`inail_ferie_pay`): il motore registra queste quote. Trattiene la quota di tredicesima e quattordicesima con quelle mensilità, e la quota delle ferie quando le usi, dividendo ogni volta per i giorni residui, e alla cessazione (`LeaveAccount.insurer_ferie`). Non ricava le ferie da solo: senza dato segnala `missing_fact` e non trattiene nulla.

Con `whole_indemnity_kept` (Logistica art. 63 B cc. 8-9) il datore tiene subito quelle quote e il lavoratore riceve l'indennità intera solo quando supera il trattamento: il motore paga le quote solo in tali giorni.

Con part time su alcuni giorni (`Employment.work_pattern`), un giorno di carenza non lavorativo pagato meno dell'intero non viene né trattenuto né pagato: l'art. 73 D.P.R. 1124/1965 riconosce il 60% anche allora, ma la paga mensile già lo copre oltre tale misura. È un'interpretazione dichiarata. Un festivo conserva la propria regola; dal quarto giorno il giorno libero viene comunque trattenuto e indennizzato dall'INAIL.

Nell'integrazione al netto il motore aumenta la quota INAIL considerando l'aliquota INPS del lavoratore.

Un mese di lavoro in cui tutti i giorni sono indennizzati, dopo il giorno dell'infortunio, non usa il minimale INPS, perché coperto da contributi figurativi. Se solo parte del mese è indennizzata e l'imponibile è sotto il limite, il minimale resta indeterminato, come per altre assenze.

## Premio INAIL { #inail-premium }

Passa `EmployerProfile.inail_rate`, aliquota per mille della posizione INAIL (art. 29 D.P.R. 1124/1965, basi di calcolo annue). Il motore usa l'imponibile contributivo INPS, comune a INPS e INAIL (art. 12 L. 153/1969 modificato dall'art. 6 D.Lgs. 314/1997): `base × rate / 1000`, arrotondato al centesimo, contributo del datore `inail`. L'autoliquidazione annua usa la somma delle paghe mensili. Se la legge fissa l'aliquota per categoria, per esempio gli operai agricoli, vale anche senza aliquota indicata dal datore.

| `EmployerProfile.inail_rate` | Premio e risultato |
|---|---|
| Aliquota per mille, o `None` con aliquota di settore | Premio nel costo del datore; decisione `inail_premium_accrued`. |
| `InailCoverage.NOT_APPLICABLE` | Nessun premio per lavoratore fuori dall'assicurazione obbligatoria o con versamento fuori busta paga. Prevale sull'aliquota di settore; decisione `inail_not_applicable`, costo completo. |
| `None` senza aliquota di settore | Nessun premio; `inail_rate_unknown` e blocco `missing_fact` `inail_rate` solo sul costo del datore. `is_employer_cost_complete` e `is_payable` sono falsi, `is_net_pay_payable` non cambia. |

Non sono modellati il minimale INAIL giornaliero, premi speciali e riduzioni proprie del datore (OT23): rientrano nell'aliquota applicata o fuori dalla posizione ordinaria.
