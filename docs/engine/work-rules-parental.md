# Congedo parentale

Registra le ore o i giorni di congedo e indica quanti ne sono già stati pagati per lo stesso figlio. Nell’esempio il genitore prende il primo giorno.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken, InpsSicknessBase
from italian_payroll_engine.inputs import Permanent, WorkerCategory

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            category=WorkerCategory.IMPIEGATO,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(ParentalLeaveEvent(
            date(2026, 3, 10), date(2026, 3, 10), date(2026, 1, 10),
            ParentalLeaveTaken(0, 0, 0), protection_ended_on=date(2026, 3, 9),
            parental_base_pay=InpsSicknessBase(Decimal(2000), Decimal(0)),
        ),)),
    )
)
for item in result.pay_items:
    if item.kind in ('absence_deduction', 'maternity_item'):
        print(item.kind, item.amount)
```

Risultato:

```text
absence_deduction 83.01
maternity_item 57.78
```

## Congedo parentale { #parental-leave }

### Evento a giorni { #parentalleaveevent }

Usa `ParentalLeaveEvent` con `started_on`, `ended_on`, `child_born_on` e `taken`. Indica la paga precedente in `parental_base_pay`.

Passa l'intervallo e la data di nascita del figlio. Il motore trattiene l'assenza e paga la quota INPS spettante. Nel part-time verticale con orario settimanale indicato, le pause contrattuali non sono congedo, ma i riposi interni al periodo sì (INPS, circolare 130/2026, §6).

* D.Lgs. 151/2001 artt. 32 e 34: fuori dalle pause contrattuali contano i giorni del periodo, inclusi sabati, domeniche e festivi. Anche i giorni tra due periodi senza ripresa del lavoro appartengono a un periodo.

    La trattenuta `absence_deduction` resta fuori dagli imponibili INPS e TFR (art. 2120 c. 3 c.c. non include il congedo); l'indennità sulla base dell'art. 23 è `maternity_item`.

* L'80% spetta per un numero di mesi della coppia che dipende da quando è terminato il congedo obbligatorio o è nato il figlio:
    - un mese per congedi dal 2023, se l'ultimo congedo di maternità o paternità è terminato, o il figlio è nato, dal 2023;
    - due mesi dal 2024;
    - tre mesi dal 2025.

    L'80% vale entro i tre mesi non trasferibili del genitore e prima dei sei anni del figlio. Il resto di quei mesi e gli altri tre mesi della coppia sono al 30%; per il genitore solo sono nove mesi.

* In `ParentalLeaveTaken` indica i contatori INPS prima dell'evento in giorni: trenta fanno un mese, e un mese di calendario interamente coperto conta come un mese.

    Oltre i mesi indennizzati spetta il 30% se `individual_income` è sotto 2,5 volte il trattamento minimo annuo (art. 34 c. 3). Se il reddito manca compare `missing_fact`; se il minimo dell'anno non è pubblicato, `parental_income_condition`.

* Con `prolonged=True` indichi il prolungamento per figlio con disabilità grave, art. 33. Tutti i giorni sono al 30% indipendentemente dal reddito, fuori dai contatori e dall'integrazione CCNL dei mesi ordinari. Può durare fino a tre anni insieme al congedo ordinario, limite non verificato.

    L'art. 34 c. 2 D.Lgs. 151/2001, in vigore dal 1 gennaio 2026, prevede il 30% per tutto il prolungamento; il limite di reddito del c. 3 vale solo per i mesi ulteriori dell'art. 32.

    Il prolungamento comincia alla fine del congedo parentale più lungo del genitore: passa un evento distinto. Se non lo indichi e il reddito lascia giorni non pagati, `parental_prolongation_unstated` non blocca.

* Con `taken_by_father=True` indichi il padre. Serve se il CCNL gli paga un mese diverso da quello della madre (Distribuzione cooperativa). Se non lo indichi, vale la regola generale e `parental_parent_unknown` non blocca.
* Se una fascia di aliquota, o i mesi indennizzati, finiscono dentro un mese, ogni giorno prende in ordine l'aliquota del suo periodo, e l'ultimo ciò che resta dei trenta (`parental_month_split`). Per un operaio o un mese incompleto la base richiede anche i giorni: se mancano, ricevi `parental_base_pay_unknown`. Se `protection_ended_on` non è indicato e potrebbe dare altri mesi all'80%, compare `missing_fact`.
* Restano i ratei di tredicesima e ferie, art. 34 c. 5. Il datore paga tutta la tredicesima, anche se la base INPS contiene già il rateo giornaliero: è una scelta registrata come `parental_extra_month_share`.

    Nel mese interamente in congedo non si applica il minimale INPS; i contributi sono figurativi, art. 35 cc. 1-2. Se il motore non ha il trattamento CCNL di questa assenza, il risultato è `provisional` (`insured_absence_ccnl_not_modelled`) e paga solo gli importi di legge.

    Per adozione o affidamento passa `entered_family_on`: il motore conta da quell'ingresso in famiglia.


## Congedo parentale a ore { #hourly-parental-leave }

Passa `HourlyParentalLeaveEvent` con `hours`, `child_born_on`, `taken` e `average_daily_hours`. Il motore trattiene le ore alla base oraria CCNL e indennizza la loro quota.

Se il CCNL non disciplina il congedo a ore né ne fissa le ore, e manca un accordo locale, ogni giornata di congedo corrisponde a metà delle ore medie giornaliere indicate: due mezze giornate fanno un giorno (art. 32 c. 1-ter e INPS circ. 152/2015 par. 2.2). A ogni giornata spetta metà dell'indennità giornaliera alla sua aliquota.

Prevale una regola nazionale CCNL sulle ore della giornata (art. 32 c. 1-bis): `work_rules.parental_hourly` la indica oppure dichiara che manca. Se il CCNL indica `day_hours` da `effective_from`, il motore le rapporta al part time con `part_time_scaled` e calcola la quota di giornata.

Le quote devono formare giorni interi; se una giornata cade in due giorni di congedo, ogni parte usa la propria aliquota (ARAN: 6 ore).

Se il CCNL disciplina le modalità ma non le ore (`regulated`, per esempio Federmeccanica: blocchi di 2 o 4 ore), non vale il criterio dell'art. 32 c. 1-ter, riservato alla mancata regolamentazione delle modalità: un giorno di congedo equivale alle ore medie giornaliere (INPS circ. 152/2015 par. 2.2), senza regola della mezza giornata né divieto di cumulo.

Senza scheda CCNL compare `parental_hourly_ccnl_rule`.

L'accordo aziendale o territoriale è un dato del datore (`local_hourly_agreement`): se manca l'esito è incompleto con `missing_fact`; se è presente l'accordo, è incompleto con `parental_hourly_agreement_unmodelled`, perché mancano le sue regole.

Con criterio delle mezze giornate e senza accordo locale, non puoi usare nello stesso giorno riposi per allattamento (artt. 39-40); le ore degli artt. 33 c. 2 e 42 c. 1 non hanno un evento proprio.
