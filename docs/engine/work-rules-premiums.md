# Maggiorazioni per orario

Vuoi pagare la maggiorazione per un turno, la notte o un festivo? Indica le ore e il tipo di evento. Per le ore oltre l’orario normale vedi [Straordinari](work-rules.md).

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(2)),)),
    )
)
for item in result.pay_items:
    if 'holiday' in item.kind:
        print(item.kind, item.amount)
```

Risultato:

```text
night_holiday_shift_earning 12.48
night_holiday_shift_earning 24.95
```

## Scegliere l'evento

Passa `hours` per ricavare la cifra dal CCNL, oppure `supplement_amount` se la conosci. Le maggiorazioni sono soggette a INPS e IRPEF. Per sapere quali fasce può ricavare il motore, consulta la [scheda del CCNL](../contracts/index.md).

### Notturno { #nightshiftevent }

`NightShiftEvent`.

### Festivo, domenica o riposo { #holidayworkevent }

`HolidayWorkEvent` con `kind` (`HOLIDAY` se omesso).

### Turno { #shiftworkevent }

`ShiftWorkEvent` con `kind`.

## Paga oraria e maggiorazioni CCNL { #hourly-rate-supplements-and-absence-quota-from-the-ccnl }

La paga di un'ora è la paga mensile a tempo pieno divisa per il divisore orario valido alla data, le ore di un mese per il CCNL. Il part time non riduce la tariffa. Per l'apprendista vale la percentuale della progressione. Serve una fonte verificata per ricavare la tariffa. Per le assenze vedi [quota giornaliera e oraria](work-rules-unpaid.md#absenceevent).

Una maggiorazione ricavata è aliquota per ore per base oraria, o per la base propria della fascia (la riga del CCNL per quel lavoro). Cerca tra le decisioni `ccnl_hourly_rate_derived` o `ccnl_supplement_applied`.

`hourly_base_method` sceglie quali voci della paga mensile entrano nella paga di un'ora:

- `minimo_tabellare`;
- `minimo_e_anzianita`, con gli scatti di anzianità (chimica art. 15 punto 1);
- `minimo_anzianita_e_contingenza` (Terme art. 24);
- `gross_incl_allowances` (minimo, scatti e indennità fisse in denaro).

Per superminimi (paga oltre il minimo), merito e assegni ad personam (`Employment.individual_elements`), `time_supplements.individual_elements` dice `included` (nell'ora e maggiorazione), `excluded` (da entrambe) o `hour_only` (solo ora: Commercio e Terziario art. 149, ora sulla retribuzione di fatto, maggiorazione su quella normale; decisione con `multiplier_on_hour`).

La fascia sulla sola paga base, al più con contingenza, li esclude. La decisione indica `individual_elements`: `included`, `not_included` o `none`. Con elementi individuali e senza regola `verified` o `derived`, il motore non ricava la tariffa.

Alcuni CCNL usano il divisore di 40 ore (`hourly_divisor_weekly_hours`: Turismo, Pubblici Esercizi, Terziario). Con un tempo pieno diverso il divisore non è modellato.

Alcuni livelli hanno più settimane normali (`usual_levels` in `week_divisors`: FISM: 32 ore docenti, 35 educatori). Se non dichiari `full_time_weekly_hours`, il motore usa il divisore del CCNL e avvisa `full_time_week_default`.

Con `role_week` (Chimica affini PMI art. 16: `discontinuo` fino a 48 ore), dichiara ruolo e `full_time_weekly_hours`: minimo, scatti, divisore e `long_week_overtime_bands` seguono l'orario.

La clausola `lower` di un sottosettore anticipa lo straordinario (concerie: fino a 45 ore, 10% dalla 46ª invece della 49ª).

`SupplementBand` copre `night`, `holiday`, `holiday_compensatory_rest`, `sunday`, `rest_day`, `day_shift` e `night_shift`, talvolta solo per livelli o ruoli di `Employment.roles` (Turismo `qualifica_notturna`: 12%; Terziario `impianto_carburante_autostradale`: 10% domenica). Indica i ruoli per le fasce di ruolo.

`role_overtime_bands` sostituisce le fasce generali dello stesso tipo. `weekly_count: overtime` conta solo le ore straordinarie della settimana.

Il motore registra soltanto la maggiorazione, non la paga ordinaria di quelle ore. Se il CCNL la paga a parte (`hours_paid_apart: true`, Turismo art. 220) o la clausola è incerta (`null`, chimica e metalmeccanici), segnala `provisional` `supplement_hours_not_posted`.

Se un ruolo non riceve lo straordinario e non dichiari i ruoli, il motore paga come agli altri e avvisa `overtime_role_exclusion_unknown`.

Notte o turno di domenica valgono come notte ordinaria. Se la fascia ha `sunday_apart`, il problema `provisional` `sunday_night_paid_as_ordinary_night` indica quale `HolidayWorkEvent` inviare.

Se notte e festivo coincidono, invia un solo evento `NIGHT_HOLIDAY` o `NIGHT_SUNDAY`: per Federmeccanica art. 7 la maggiorazione è onnicomprensiva (comprende tutto), per Chimica affini PMI art. 17 la maggiore assorbe la minore. Due eventi pagano due maggiorazioni.

Se la categoria cambia la tariffa (Terme art. 24: domenica 50% operai, 65% impiegati), senza `Employment.category` il motore confronta le categorie del livello. Paga la tariffa comune; se è diversa, o c'è solo per una, paga le ore senza maggiorazione.

| Manca | Il motore segnala |
|---|---|
| la categoria, se cambia la tariffa | `incomplete` `premium_category_unknown`, solo su quell'evento |
| una regola applicabile | `MissingRuleError`, con motivo e campo da fornire |
| un dato: giorni lavorativi dell'assenza, ruoli, tipo di turno | `InvalidInputError`, che lo nomina |

Un valore passato da te vale così com'è: decisione `caller_supplied`, con i soli campi passati.

## Straordinari e maggiorazioni nella base TFR { #overtime-and-premiums-in-the-tfr-base }

L'art. 2120 c. 2 c.c. include nel TFR (trattamento di fine rapporto) le somme non occasionali, salvo diversa previsione del CCNL. Il motore legge prima `tfr` della fascia, poi `work_rules.supplement_tfr`, che distingue:

- `overtime`: le ore oltre l'orario normale;
- `premiums`: notte, turni, domenica, festivo, supplementari part time e ore plurisettimanali entro l'orario normale.

| Valore | Effetto |
|---|---|
| `included` | incluso |
| `excluded` | escluso |
| `if_regular` | incluso se abituale, quando il CCNL tace |

`ordinary_hours`, se presente, separa la paga ordinaria dell'ora dalla maggiorazione. Sanità privata AIOP/ARIS (artt. 22, 31 e 73) mette nella base TFR l'ora dell'art. 58 delle supplementari part time e delle festività senza riposo, ed esclude il 15%. Se l'evento paga la sola maggiorazione (ora spostata o accantonata in banca ore), nulla entra nella base.

Indica l'abitualità con `NightShiftEvent.regular`, `HolidayWorkEvent.regular`, `ShiftWorkEvent.regular` o `OvertimeEvent.non_occasional`. Il turno è abituale salvo `regular=False`; gli altri eventi senza indicazione restano esclusi.

| Manca | Il motore segnala |
|---|---|
| l'indicazione di abitualità | avviso `supplement_regularity_unstated`, con l'importo escluso |
| la lettura della regola CCNL | avviso `supplement_tfr_not_read`; somma esclusa |

Nessuno dei due avvisi blocca il cedolino. Chi nella PA matura il TFS (trattamento di fine servizio) non matura TFR e non riceve questi avvisi.
