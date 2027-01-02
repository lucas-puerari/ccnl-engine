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

Il motore divide le voci mensili a tempo pieno per il divisore orario valido alla data. Non riduce la tariffa per il part time. Per l'apprendista usa la percentuale della progressione. Serve una fonte verificata per ricavare la tariffa. Per le assenze vedi [quota giornaliera e oraria](work-rules-unpaid.md#absenceevent).

Per una maggiorazione ricavata, moltiplica aliquota, ore e base oraria. Se la fascia indica una propria base, usa quella. Cerca `ccnl_hourly_rate_derived` o `ccnl_supplement_applied` tra le decisioni.

`hourly_base_method` sceglie quali elementi della paga mensile a tempo pieno entrano nella paga di un'ora:

- `minimo_tabellare`;
- `minimo_e_anzianita` (chimica art. 15 punto 1);
- `minimo_anzianita_e_contingenza` (Terme art. 24);
- `gross_incl_allowances` (minimo, scatti e indennità fisse in denaro).

Per `Employment.individual_elements` (superminimi, merito, assegni ad personam), `time_supplements.individual_elements` stabilisce `included` nell'ora e maggiorazione, `excluded` da entrambe, oppure `hour_only` (Commercio e Terziario art. 149: ora sulla retribuzione di fatto, maggiorazione sulla retribuzione normale; decisione con `multiplier_on_hour`). Se la fascia usa la sola paga base, eventualmente con contingenza, li esclude.

La decisione indica `individual_elements`: `included`, `not_included` o `none`. Con elementi individuali e nessuna regola `verified` o `derived`, il motore non ricava la tariffa.

Se il CCNL ha `hourly_divisor_weekly_hours` (Turismo, Pubblici Esercizi, Terziario: 40) e l'orario a tempo pieno dichiarato è diverso, il divisore non è modellato.

Per livelli con più settimane normali (`usual_levels` in `week_divisors`: FISM 32 ore docenti, 35 educatori), senza `full_time_weekly_hours` il motore usa il divisore CCNL e avvisa `full_time_week_default`.

Per `role_week` (Chimica affini PMI art. 16: `discontinuo` fino a 48 ore), dichiara ruolo e `full_time_weekly_hours`: minimo, scatti, divisore e `long_week_overtime_bands` seguono l'orario.

La clausola `lower` del sottosettore anticipa la soglia (concerie fino a 45 ore, 10% dalla 46ª invece della 49ª).

`role_overtime_bands` sostituisce le fasce generali dello stesso tipo; `weekly_count: overtime` conta solo le ore straordinarie settimanali.

`SupplementBand` copre `night`, `holiday`, `holiday_compensatory_rest`, `sunday`, `rest_day`, `day_shift`, `night_shift`, talvolta solo livelli o ruoli di `Employment.roles` (Turismo `qualifica_notturna`: 12%; Terziario `impianto_carburante_autostradale`: 10% domenica). Per fasce di ruolo, indica i ruoli.

Il motore registra soltanto la maggiorazione: se le ore vanno pagate a parte (`hours_paid_apart: true`, Turismo art. 220) o la clausola è incerta (`null`, chimica e metalmeccanici), segnala `provisional` `supplement_hours_not_posted`: cioè non aggiunge la paga ordinaria di quelle ore.

Se un ruolo non riceve straordinario, senza ruoli dichiarati il motore paga come agli altri e avvisa `overtime_role_exclusion_unknown`.

Notte o turno di domenica sono trattati come ordinaria notte. Con `sunday_apart` nella fascia, il problema `provisional` `sunday_night_paid_as_ordinary_night` indica quale `HolidayWorkEvent` inviare. Se notte e festivo coincidono, invia un solo evento `NIGHT_HOLIDAY` o `NIGHT_SUNDAY` (Federmeccanica art. 7, maggiorazione onnicomprensiva, cioè che comprende tutto; Chimica affini PMI art. 17, la maggiore assorbe la minore). Due eventi pagano due maggiorazioni.

Se la categoria cambia la tariffa (Terme art. 24: domenica 50% operai, 65% impiegati), senza `Employment.category` il motore confronta le categorie del livello: paga la tariffa comune, ma se diversa o disponibile solo a una paga le ore senza maggiorazione. Il motore segnala `incomplete` `premium_category_unknown` solo su quell'evento.

Senza regola applicabile, `MissingRuleError` indica motivo e campo da fornire. Se manca un input (giorni lavorativi dell'assenza, ruoli, tipo di turno), `InvalidInputError` lo nomina. Un valore passato dall'utente viene usato come tale nella decisione `caller_supplied`, con i soli campi passati.

## Straordinari e maggiorazioni nella base TFR { #overtime-and-premiums-in-the-tfr-base }

L'art. 2120 c. 2 c.c. include nel TFR le somme non occasionali salvo diversa previsione CCNL. Il motore legge prima `tfr` della fascia, poi `work_rules.supplement_tfr`, distinto per `overtime` (oltre l'orario normale) e `premiums` (notte, turni, domenica, festivo, supplementari part time e ore plurisettimanali entro l'orario normale).

| Valore | Effetto |
|---|---|
| `included` | incluso |
| `excluded` | escluso |
| `if_regular` | incluso se abituale, quando il CCNL tace |

`ordinary_hours`, se presente, separa la paga ordinaria dell'ora dalla maggiorazione: Sanità privata AIOP/ARIS (artt. 22, 31 e 73) include l'ora dell'art. 58 delle supplementari part time e delle festività senza riposo ed esclude il 15%. Se l'evento paga la sola maggiorazione (ora spostata o accantonata in banca ore), nulla entra nella base.

Indica l'abitualità con `NightShiftEvent.regular`, `HolidayWorkEvent.regular`, `ShiftWorkEvent.regular` o `OvertimeEvent.non_occasional`. Il turno è abituale salvo `regular=False`; gli altri eventi senza indicazione restano esclusi e danno l'avviso `supplement_regularity_unstated` con l'importo escluso. Se la regola CCNL non è stata letta, esclude e avvisa `supplement_tfr_not_read`. Nessuno dei due avvisi blocca il cedolino. Chi matura TFS nella PA non matura TFR e non riceve questi avvisi.
