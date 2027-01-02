# Voci occasionali

Usa un evento per le somme che non fanno parte del mensile: per esempio un premio, una trasferta o un compenso per cottimo.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import BonusEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(BonusEvent(date(2026, 3, 10), Decimal(100)),)),
    )
)
for item in result.pay_items:
    if item.kind in ('bonus_earning',):
        print(item.kind, item.amount)
```

Risultato:

```text
bonus_earning 100
```

## Input e trattamento degli eventi { #event-input-and-treatment-reference }

Per i costruttori e i valori predefiniti leggi le [API degli eventi](../api/events.md).

## Premio { #bonusevent }

`amount`, `kind`, `agreement_signed_on`: premio una tantum. `kind` sceglie IRPEF ordinaria, regime del premio di risultato (PdR) o regime del rinnovo.

## Trasferta { #travelallowanceevent }

`days`, `outside_municipality`, `meals_lodging` (obbligatorio), `daily_amount` oppure `hours_away`, `tfr_base`, `abroad`, `host_province`. Indennità giornaliera in denaro. Fuori comune è esente da INPS e IRPEF fino a 46,48 € al giorno (77,47 € all'estero); il limite scende di un terzo o due terzi se vitto o alloggio sono rimborsati o forniti (art. 51 c. 5 TUIR, art. 12 c. 2 L. 153/1969). Nel comune è tutta imponibile.

Senza `daily_amount` il motore usa il CCNL (`work_rules.travel_allowance`): una fascia di `hours_away` per il personale viaggiante Logistica, art. 62, oppure `quotas` per i pasti e il pernottamento (Federmeccanica art. 7). Due pasti e pernottamento danno la trasferta intera; altrimenti valgono le singole quote indicate con `meals` e `overnight`.

La base TFR prende nulla, tutto o la parte oltre l'esenzione secondo `tfr_base` o il CCNL. Il motore rifiuta un `trasfertista`, chi per contratto lavora in luoghi sempre diversi (art. 51 c. 6).

Per Federmeccanica art. 7:

- `harsh_site` aumenta ogni importo del 10% (alta montagna, sottosuolo);
- `sick_days` e `sick_days_before` (quest'ultimo indica i giorni già pagati da altro evento o esecuzione) limitano a dieci i giorni di malattia in trasferta;
- `travel_hours` paga ciascuna ora di viaggio fuori orario all'85% della paga oraria, come retribuzione imponibile; i giorni di viaggio sono eventi separati.

Per Federmeccanica, se `travel_hours` è omesso, l'indennità viene comunque pagata (senza indennità l'evento è rifiutato); un avviso non bloccante chiede il campo, anche 0. Non si applica al quadro, al livello A1 o a `personale_direttivo`, che non ricevono quella paga.

Per Edilizia ANCE operai art. 21 A, nei giorni con pernottamento `host_province` indica la provincia del cantiere: l'indennità territoriale maggiore si paga sulle ore ordinarie come retribuzione ordinaria.

Forze di polizia: un evento è una missione intera. `mission_hours` ne indica tutte le ore e `days` le date che tocca: oltre le 24 ore ogni ora in più vale 0,40 euro.

Nella polizia, `travel_hours` aggiunge 8,00 euro per ogni ora di viaggio oltre il turno, se non è già pagata come straordinario; indica la media per giorno.

Nella polizia, con `relocation` e senza `daily_amount` il trasferimento d'autorità paga una volta 1.500,00 euro se un familiare a carico si trasferisce (`dependants`, `dependent_children`), 775,00 altrimenti. Vale senza alloggio di servizio: lo verifichi tu.

## Reperibilità { #standbyevent }

`kind` (`StandbyKind`: ore, giorno lavorato, riposo, festivo, settimana, settimana con festivo, settimana con festivo e riposo; notte, giorno o mese residenziale a quota fissa in Cooperative sociali e RSA AIOP art. 60; mese intero come quota della paga mensile nelle Farmacie private art. 20), `quantity`, `calls`. Usa le tariffe per fascia di livello e data in `work_rules.standby_rules`, più il compenso per ogni chiamata con intervento. Imponibile IRPEF e INPS; TFR secondo CCNL (Federmeccanica: escluso). Senza tariffa per CCNL o data: `MissingRuleError`.

## Cottimo { #pieceworkevent }

`hours`, `profit`, `guarantee`, `average_profit`, `already_paid`. L'utile di cottimo si aggiunge al mensile; `work_rules.piecework` lo porta al minimo CCNL: quota del minimo orario per ora (Federmeccanica art. 2: 0,87% fino a 0,98%; Chimica affini PMI art. 28: 5%, senza la contingenza del 1994 tolta dal minimo con `base_deduction`). Per tariffa in assestamento o lavoro indiretto della squadra siderurgica vale una quota dell'utile medio.

Per un lavoro lungo, registra l'intero lavoro alla fine e sottrai gli acconti in `already_paid`. Il ruolo `cottimista` maggiora la paga oraria del minimo di cottimo per straordinario, notte, festivi e turni (CCNL Federmeccanica, p. 121), anche senza evento di cottimo. Con cottimo e maggiorazioni ma senza ruoli dichiarati, arriva un avviso non bloccante che chiede il ruolo. Imponibile IRPEF, INPS e TFR, salvo `supplement_tfr.piecework`; senza regola CCNL l'evento è rifiutato. Se il profitto è già parte delle ore (`work_rules.piecework.element`, Edilizia ANCE operai), usa invece un `IndividualElement` con quel codice.

## Collega assente { #absentteammateevent }

`absent_pay`, `sharers`: dividi in parti uguali la paga del membro assente fra chi ha svolto il lavoro (`work_rules.crew_cover`; Federmeccanica, acciaierie, art. 9). Imponibile IRPEF, INPS e TFR. Rifiutato senza clausola nel CCNL o sottosettore.

## Servizio al seggio { #pollingdutyevent }

`days`, `compensatory_rest`: servizio elettorale nel riposo, in giorno non lavorativo o festivo (art. 1 L. 69/1992). Aggiunge una quota giornaliera della paga mensile per giorno; con riposo compensativo non cambia nulla.

## Altre voci già trattate altrove

### Fringe benefit { #fringeevent }

Passa `amount`. Per la soglia annuale e il recupero leggi [Fringe benefit](work-rules-taxed-events.md#fringe-benefits).

### Welfare { #welfareevent }

Passa `amount`. È esente da INPS e IRPEF ed escluso dal TFR.

### Fondo bilaterale { #bilateralfundevent }

Passa `employee_amount`, `employer_amount`, `fund` e, se serve, `in_cassa_edile_share`. La quota datoriale entra nell’imponibile IRPEF se `employer_amount_taxable`. Il fondo cambia netto e costo, non lordo. Vedi [Fondi del datore](pay-components-funds.md#bilateral-funds-fondi-bilaterali).

### Arretrati { #arrearsevent }

Indica importo e periodo di riferimento. Per l’aliquota e la base TFR vedi [Arretrati da rinnovo](work-rules-arrears.md#renewal-arrears).

### Liquidazione TFR { #terminationtfrevent }

Vedi [come liquidare il TFR](pay-components-tfr-settlement.md#settlement-at-the-termination), anche [in caso di morte](pay-components-tfr-settlement.md#cessazione-per-morte).


### Acconto TFR { #tfradvanceevent }

Passa l’importo. Puoi ometterlo solo per il TFR mensile di uno stagionale a tempo determinato, se il CCNL lo prevede. Vedi [Acconto TFR](work-rules-tfr-advance.md#tfr-advance-during-the-employment).

### Vitto e alloggio { #boardlodgingevent }

Per il convivente passa data e giorni senza vitto e alloggio in natura. Il valore mensile diviso per 30 passa in denaro per quei giorni. La base TFR non cambia. Vedi [Vitto e alloggio](domestic-work.md#board-and-lodging-of-a-convivente).

### Indennità pasto { #mealindennityevent }

Passa data e giorni senza il pasto dovuto al domestico con almeno sei ore di presenza continuativa. Il motore paga il valore della tabella del CCNL per ogni giorno.

### Lavoro durante la presenza { #presenceworkevent }

Passa `hours`, `night_hours`, `level_code` e `rest_day_or_holiday`. Il motore paga l’ora del livello più la maggiorazione, con IRPEF, INPS e TFR. Vedi [Assistenza notturna](domestic-work-variants.md#night-care-and-relief-carers).

## Permesso studio { #studypermitevent }

`kind` (`StudyPermitKind`: `exam_preparation`, `right_to_study`, `compulsory_schooling`, `university_exam`, `graduation_exam`), `hours`, `hours_taken_before`. La paga mensile lo include. Il motore rifiuta le ore oltre il limite CCNL, riproporzionato per il part time quando previsto. Se il CCNL concede ore per un esame, usa un evento per ogni esame, indica solo le ore retribuite previste per quell'esame e lascia `hours_taken_before` a zero. Un CCNL può riservare queste ore a un ruolo, per esempio `sales_rep`.
