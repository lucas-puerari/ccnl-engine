# Straordinari

Vuoi pagare ore lavorate oltre l’orario normale? Passa un `OvertimeEvent` con data, ore e tipo di straordinario. Nell’esempio il motore prende sia la tariffa oraria sia la maggiorazione dal CCNL.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(OvertimeEvent(date(2026, 3, 10), Decimal(2)),)),
    )
)
for item in result.pay_items:
    if item.kind in ('overtime_earning',):
        print(item.kind, item.amount)
```

Risultato:

```text
overtime_earning 31.19
```

## Registrare le ore { #overtimeevent }

Per un cedolino usa `PeriodInput.facts.events`. Per l'anno usa `CompetenceYearPlan.periods`, per mese o identificativo dell'elaborazione. Usa `Decimal` per ore e importi.

La paga è `hours × hourly_rate × multiplier`, soggetta a INPS e IRPEF. Se ometti `kind`, vale `OvertimeKind.WEEKDAY`. Puoi indicare `hourly_rate`; altrimenti il motore ricava la [paga oraria](work-rules-premiums.md#hourly-rate-supplements-and-absence-quota-from-the-ccnl). Per ferie o riposo in cambio della paga vedi [banca ore](work-rules-leave.md#banca-ore).

**Sanità privata AIOP–ARIS, art. 18(10).** Da novembre 2020, per chi deve cambiarsi in struttura, includi nei totali di orario ordinario i 14 minuti complessivi di vestizione, svestizione, tragitto e consegne. Per esempio, un turno con 5 ore e 46 minuti alla postazione conta 6 ore riconosciute. Riporta il totale in `PeriodFacts.ordinary_hours_worked` e, per una settimana programmata, in `FlexibilityWeekEvent.hours_worked`. Non inviare un `OvertimeEvent` separato per i 14 minuti. La regola non vale per il solo camice o se il dipendente può scegliere luogo e momento del cambio.

## Moltiplicatore dello straordinario { #overtime-multiplier }

L'art. 5 c. 5 D.Lgs. 66/2003 lascia la maggiorazione al CCNL: non esiste un moltiplicatore legale predefinito.

| `multiplier` | Fascia CCNL | Paga | Esito |
|---|---|---|---|
| `None` | presente | `1 + maggiorazione` | decisione `overtime` `ccnl_overtime_band_applied`, origine `engine`, fascia e fonte |
| `None` | assente | nulla, `MissingRuleError` | elaborazione rifiutata; passa un moltiplicatore esplicito |
| esplicito | uguale alla fascia | valore passato | solo decisione `caller_supplied` |
| esplicito | diverso | valore passato | `caller_supplied` e problema `provisional` `caller_multiplier_differs_from_ccnl`, con entrambi i valori |
| esplicito | fascia assente | valore passato | solo `caller_supplied` |

Ogni moltiplicatore passato dall'utente è un blocco `caller_supplied_rule`: valida il valore fuori dal motore prima di pagare.

`kind` seleziona la fascia tramite `applies_to_kinds` in `work_rules.time_supplements.overtime_bands`: `WEEKDAY`, `NIGHT`, `HOLIDAY`, `REST_DAY`, `NIGHT_HOLIDAY`. `REST_DAY` è lo straordinario diurno nel riposo settimanale, distinto dalle festività dove previsto (Logistica viaggiante art. 13 c. 6: 30% sabato e domenica, 65% festività); senza fascia propria usa `HOLIDAY`. `HOLIDAY_COMPENSATORY_REST` e `NIGHT_HOLIDAY_COMPENSATORY_REST` valgono solo se il riposo è concesso (metalmeccanici: 35% anziché 55%). Altrimenti usa `HOLIDAY` o `NIGHT_HOLIDAY` a tariffa piena; anche in assenza della fascia compensativa. Per lavoro notturno nel riposo, usa `NIGHT_HOLIDAY` se il CCNL equipara riposo e festivo, altrimenti `NIGHT` (Turismo art. 220: dieci ore notturne del livello 4 valgono 157,74 € nel riposo, 177,46 € nel festivo).

## Casi particolari

Per il riposo settimanale a rotazione, `PeriodFacts.weekly_rest_days` indica le date del mese e sostituisce `Employment.weekly_rest_day` solo per la coincidenza con le festività.

`SUNDAY` e `NIGHT_SUNDAY` riguardano chi riposa in un altro giorno. Se li invii nel giorno `Employment.weekly_rest_day` (domenica per default), vengono pagati come inviati; se il CCNL prevede un'altra tariffa per il riposo, l'avviso provvisorio `sunday_overtime_on_the_weekly_rest_day` indica `REST_DAY`.

## Soglie: quali ore indicare

Se superi una soglia, il motore divide le ore per fascia e indica `hour_tiers` nella decisione:

- Settimanale (Commercio: 15% fino a 48 ore, poi 20%): passa `weekly_hours_before`.
- Supplementari part time (Autoscuole: 18% dalla seconda ora settimanale): conta gli eventi da lunedì a domenica per `event_date`. Fai un evento per settimana. Per ore già pagate nel mese precedente passa `weekly_supplementary_hours_before`; altrimenti avviso non bloccante `overtime_supplementary_week_unknown`.
- Giornaliera (metalmeccanici: 25% prime due ore, poi 30%): conta gli eventi della stessa data nell'ordine inviato. Contano tutti gli straordinari, anche notturni, sabato, festivi, riposo, accantonati o con moltiplicatore esplicito. Non contano i supplementari (oltre l'orario part time, entro il tempo pieno), le elastiche (ore del part time spostate o aggiunte con una clausola elastica) e le plurisettimanali (di un orario distribuito su più settimane). Separa i giorni e ordina le ore effettive.
- Ore lavorate nella giornata, ordinarie incluse (`daily_count: worked`: portieri dalla 10ª ora, terme oltre 8 ore nel riposo): passa `daily_hours_before`, che colloca anche gli straordinari successivi della stessa data. Per lo straordinario nel riposo (`REST_DAY`, o `SUNDAY` se domenica è riposo) puoi omettere `daily_hours_before`: contano soltanto il lavoro festivo e lo straordinario precedente della data. Un'ora in due eventi riceve entrambe le maggiorazioni.
- Con soglia giornaliera e settimanale prende la fascia più alta raggiunta; una singola fascia con entrambe richiede entrambe le condizioni.

## Quando il calcolo resta provvisorio

Se il motore non può collocare una soglia, paga le ore alla fascia inferiore e segnala `provisional` `overtime_tier_not_applied`. Succede se:

- manca `weekly_hours_before`;
- una data supera 24 ore straordinarie;
- i supplementari superano le ore disponibili fino al tempo pieno nella settimana;
- manca `daily_hours_before` per la fascia sulle ore lavorate.

Passa un moltiplicatore esplicito per le ore eccedenti; se è uguale alla fascia alta, non genera differenza. Per le eccezioni non verificabili (metalmeccanici: 50% dopo due ore di sabato, salvo riparazione e manutenzione), avviso non bloccante `overtime_tier_exception_not_checked`.

Alcuni CCNL hanno aliquote proprie per i turnisti (Telecomunicazioni: notte 40% invece di 50%; Energia: straordinario feriale dei quadri). Senza `in_periodic_shift` il motore paga come non turnista e avvisa `overtime_shift_status_unknown`.

Nella settimana del terzo turno (Area comunicazione: 36 ore alla stessa paga, mese oltre 156 anziché 173) passa `third_shift_week` sull'evento straordinario, festivo o notturno del turnista. Altrimenti il motore usa l'ora normale e avvisa `third_shift_week_unknown`, senza bloccare.

Se tutte le fasce di quel tipo iniziano oltre una soglia o non valgono alla data, non si ricava un moltiplicatore. Se esiste soltanto una tariffa oraria fissa `indennita_per_hour` (pubblica amministrazione, scuola ATA Tabella E1.7), usa quella al posto di `hourly_rate` con moltiplicatore 1. `levels` restringe la fascia ai livelli indicati. La fonte della regola pagabile `overtime` compare in `capability_report.rule_sources`.

## Altri eventi { #event-types }

Per notturno, festivo e turni vedi [Maggiorazioni](work-rules-premiums.md). Per le ore non lavorate scegli tra [assenza senza paga](work-rules-unpaid.md), [malattia](work-rules-sick-pay.md), [maternità e paternità](work-rules-events.md) e [ferie e permessi retribuiti](work-rules-leave.md). Per gli eventi che aggiungono altre voci vedi [Voci occasionali](work-rules-pay-events.md). Per i costruttori e i valori predefiniti vedi [API degli eventi](../api/events.md).
