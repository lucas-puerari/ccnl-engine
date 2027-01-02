# Assenze non retribuite

Per togliere dalla paga una giornata o alcune ore non lavorate, passa un `AbsenceEvent`. Il motore somma le trattenute senza cancellare la paga del lavoro svolto.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(AbsenceEvent(date(2026, 3, 10), Decimal(2), hourly_rate=Decimal(15)),)),
    )
)
print(result.unpaid_absence_deduction)
```

Risultato:

```text
30.00
```

## Assenze non retribuite e paga del mese { #unpaid-absences-and-the-pay-of-the-month }

Invia tutte le assenze del mese. Quelle senza `hourly_rate` condividono il calcolo del CCNL. Il divisore è il numero di giorni o ore in cui il CCNL divide la paga del mese. Con `suspends_accrual` il giorno non matura i ratei (le quote di tredicesima e simili). Per le assenze a ore vedi [Ore di assenza](work-rules-absence-hours.md).

### Contare i giorni

- Il motore conta anche il sabato con divisore 26 e settimana di sei giorni (`full_time_week_days`). Con 30 conta ogni giorno di calendario. Un festivo infrasettimanale conta. Senza divisore verificato conta da lunedì a sabato.
- Con divisore 26, in `working_days` metti sei giorni per settimana, anche se lavori su cinque. Cinque è corretto solo se il sabato è lavorato o pagato. L'avviso non bloccante `absence_week_of_five_twenty_sixths` mostra la differenza una volta al mese.
- Se l'assenza supera metà dei giorni pagabili, il motore trattiene almeno metà paga. Di norma lascia però almeno una quota per giorno pagabile non assente. Con divisore orario conserva le ore lavorate.

    Con `quota_per_absent_day` il CCNL trattiene una quota per ogni assenza, lasciandone almeno una per ogni giorno lavorato o pagato dal datore. Se il mese ha meno giorni pagabili del divisore, a un solo giorno lavorato può restarne più di una.

- Se l'assenza è in ore e il divisore è in giorni, resta una quota per ogni giorno non toccato. Con più di 12 ore in una data il motore non ricava i giorni: ferma solo la trattenuta alla paga.
- Con divisore orario, le ore di un giorno lavorato vengono da `WorkPattern.weekday_hours`. Nel part time senza questo schema presume ore uguali e, se l'assenza supera metà paga, segnala `part_time_day_hours_taken_as_even`.

### Mese senza lavoro né paga

Se le assenze senza paga coprono tutti i giorni pagabili, imposta `no_pay_due=True`: la decisione `whole_month_without_pay` trattiene tutta la paga del periodo di rapporto, anche nel part time o senza quota verificata. Le assenze pagate anche solo in parte dal datore non contano.

Le voci con `absence_relevant=False` restano solo se c'è un giorno lavorato o una festività pagata a parte. Le voci `owed_without_pay` restano sempre. Di un elemento territoriale già ridotto, il motore sottrae solo il residuo. Nel lavoro domestico vitto e alloggio in natura lasciano intera la base TFR.

### Se combini più eventi

Il motore sottrae prima le sospensioni, poi i congedi non pagati dal datore, infine le assenze non retribuite. L'ordine di invio non conta. Se tutti i giorni pagabili sono coperti, congedi e assenze non pagati prendono anche il residuo (`rest_of_month_without_pay`). Indennità e integrazioni restano a parte. Lo sciopero non prende il residuo: con una malattia può dare `sickness_month_quota_mismatch`.

Non mettere un congedo e un'altra assenza nello stesso giorno, salvo ore e giorno dell'infortunio. Malattia, maternità, paternità, infortunio, richiamo e sospensioni integrate mantengono le proprie quote. Il motore limita alla paga le quote a giorni, ma non quelle a ore (riposi per allattamento, permessi della legge 104 a ore). Se queste portano la trattenuta oltre la paga, rifiuta il cedolino.

### Part time e casi particolari

- Nel part time orizzontale (meno ore al giorno) la quota giornaliera usa la paga ridotta, anche con ore diseguali. Senza schema il motore presume questo tipo (`part_time_day_taken_as_horizontal`). Se dichiari meno giorni o mesi di lavoro (part time verticale), non puoi usare questa quota per l'assenza ordinaria.
- **Settimana intera nel part time verticale.** Se lavori meno di cinque giorni a settimana e più assenze coprono tutti i turni da lunedì a domenica, il motore usa i giorni del divisore del tempo pieno. Vale per malattia, maternità, infortunio, congedo parentale a giorni e congedo straordinario.

    Se le assenze coprono tutti i turni del mese, toglie l'intera paga ordinaria, senza superare il divisore. È una lettura dell'art. 7 c. 2 D.Lgs. 81/2015. Non cambia certificati, indennità, carenza o comporto. I festivi nazionali non sono turni da coprire e mantengono il proprio trattamento.

    La carenza (primi giorni di malattia) pagata per intero vale le quote trattenute. Altrimenti ogni suo giorno conta da solo: un ventiseiesimo se era di lavoro. La regola non vale con divisore 30 o a ore. Le assenze senza paga a ore non completano la settimana. Una settimana a cavallo del mese non crea quote dove non hai dichiarato giorni. Il mese successivo non corregge quello chiuso.

- Un festivo di domenica o di sabato libero, pagato a parte, resta pagato, salvo che il motivo dell'assenza (`AbsenceEvent.reason`) sia tra le causali che il CCNL esclude. Se la causale manca, il motore lo paga e avvisa `holiday_absence_reason_unstated`.
- In [Logistica](../contracts/logistica-trasporto-confetra.md), `EmployerProfile.legacy_section_applicable` distingue la Sezione seconda (26) dalla quota ordinaria (22). Se manca quando serve, il motore usa 22 con `incomplete`. Non lo chiede per un mese interamente senza paga.

    Per la Sezione seconda, un permesso personale o familiare (`reason="personal_or_family_leave"`) toglie il festivo domenicale e i ratei di mensilità aggiuntive, ferie e TFR. Se il permesso finisce nel mese, indica l'anzianità senza il permesso, quando è richiesta. Fuori da quella sezione la causale non cambia il risultato.

- Nel part time verticale, se ci sono insieme un'assenza non pagata e un congedo o una malattia, un CCNL con quota a giorni conta la settimana a tempo pieno. Quando i giorni pagabili superano il divisore, la regola di metà mese può lasciare meno di una quota per giorno lavorato. Mai però meno di quanto resta trattenendo solo le assenze.

## Limite delle assenze alla paga { #absences-are-bounded-by-the-pay-of-the-run }

Per i limiti giornalieri e orari vedi [ore di assenza](work-rules-absence-hours.md). Se le assenze non pagate superano la paga del mese, ricevi `InvalidInputError`. `SicknessEpisode` ferma già i giorni alla paga ([malattia](work-rules-sick-pay.md#sickness)). Anche un `AbsenceEvent` in un giorno di malattia dà `InvalidInputError`.

In giorni diversi, se passi tu la tariffa o il CCNL ha un divisore speciale per il mese di malattia, le due assenze non condividono il conteggio. L'esito è `provisional` `sickness_with_unpaid_absence`. Se insieme superano la paga, ricevi `OutOfScopeError` con la stessa causa.

Anche sotto la paga, il residuo può non bastare per IRPEF e addizionali, calcolate sul reddito annuo stimato. Il motore trattiene quel che può e rinvia il resto ai cedolini successivi dell'anno fiscale ([fisco](fiscal-shortfall.md#pay-that-does-not-cover-the-tax)). Se invece non basta per le altre trattenute (INPS, imposta sostitutiva, rate di recupero), ricevi `OutOfScopeError` con `withholding_shortfall`.

### Assenza { #absenceevent }

Passa `hours`, `hourly_rate` se nota, `working_days` per giorni interi e `end_date` per un intervallo.

Senza tariffa usa la quota del CCNL: giorni per quota con divisore in giorni, ore per base oraria con divisore a ore. Con `by_month_hours` conta i giorni da lunedì a venerdì; per le ore divide il mensile per le ore del tempo pieno nel mese.

La quota per ore può fermarsi alla quota del giorno (`up_to_day`) o valere per ogni ora (`each_hour`). Il CCNL può escludere voci dal mensile usato per calcolarla. La quota a giorni richiede una fonte verificata, salvo una lettura dichiarata nel CCNL del motore. Quella oraria può derivare da una regola analoga. L’assenza senza paga riduce la base TFR e l’imponibile INPS (base dei contributi).

### Quota giornaliera per lettura dichiarata

Il testo non fissa la quota per un giorno intero non retribuito in Scuola, AFAM, Università, Tecnologi universitari, Enti di ricerca, Polizia a ordinamento civile e nelle aree dirigenziali Istruzione e Ricerca e Funzioni Centrali. Per questi accordi il motore usa un trentesimo della paga mensile per ogni giorno dichiarato in `working_days`, con un solo avviso non bloccante `absence_declared_daily_quota` per cedolino. Un’assenza da venerdì a lunedì dichiarata come quattro giorni vale quattro trentesimi; il solo venerdì ne vale uno. Il sabato e la domenica non si aggiungono alle giornate dichiarate.

Se conosci un’altra tariffa, indica `hourly_rate`: prevale e l’avviso non viene emesso. Se vuoi una quota giornaliera diversa, calcola `hourly_rate` così: quota per giorni dichiarati, diviso le `hours` dell’evento. La dirigenza delle Funzioni Locali non adotta questa lettura: per un giorno intero senza una quota verificata devi indicare la tariffa.
