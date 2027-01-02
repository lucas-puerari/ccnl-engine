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

Invia tutte le assenze del mese. Quelle senza `hourly_rate` condividono il calcolo del CCNL. Se indichi `suspends_accrual`, il giorno non matura i ratei. Per le assenze a ore vedi [Ore di assenza](work-rules-absence-hours.md).

### Contare i giorni

- Con divisore 26 e settimana di sei giorni (`full_time_week_days`), il motore conta anche il sabato. Con 30 conta ogni giorno di calendario. Un festivo infrasettimanale conta. Senza divisore verificato conta da lunedì a sabato.
- Con `working_days` e divisore 26, conta sei giorni anche se lavori su cinque. Cinque è corretto solo se il sabato è lavorato o pagato. L'avviso non bloccante `absence_week_of_five_twenty_sixths` mostra la differenza una volta al mese.
- Se l'assenza supera metà dei giorni pagabili, il motore trattiene almeno metà paga ma di norma lascia almeno una quota per giorno pagabile non assente. Con divisore orario conserva le ore lavorate.

    Se il CCNL impone `quota_per_absent_day`, applica la quota a ogni assenza lasciando almeno una quota per ogni giorno lavorato o pagato dal datore. Con meno giorni pagabili del divisore può restare più di una quota per un solo giorno lavorato.

- Con ore e divisore giornaliero, conserva una quota per giorno non toccato. Con più di 12 ore per data non ricava i giorni e limita solo la paga.
- Con divisore orario, le ore di un giorno lavorato seguono `WorkPattern.weekday_hours`. Se manca lo schema part time, presume ore uguali e segnala `part_time_day_hours_taken_as_even` quando l'assenza supera metà paga.

### Mese senza lavoro né paga

Imposta `no_pay_due=True` se le assenze senza paga coprono tutti i giorni pagabili. La decisione `whole_month_without_pay` trattiene tutta la paga del periodo di rapporto, anche per part time o CCNL senza quota verificata. Non contano le assenze pagate anche in parte dal datore.

Le voci con `absence_relevant=False` restano solo se c'è un giorno lavorato o una festività pagata a parte. Restano sempre le voci `owed_without_pay`. Per un elemento territoriale già ridotto, il motore sottrae solo il residuo. Nel lavoro domestico vitto e alloggio in natura lasciano intera la base TFR.

### Se combini più eventi

Il motore sottrae prima le sospensioni, poi i congedi non pagati dal datore, infine le assenze non retribuite. L'ordine di invio non conta. Se tutti i giorni pagabili sono coperti, i congedi e le assenze non pagati prendono il residuo (`rest_of_month_without_pay`). Indennità e integrazioni restano separate. Lo sciopero non prende il residuo: con malattia può dare `sickness_month_quota_mismatch`.

Non sovrapporre un congedo e un'altra assenza nello stesso giorno, salvo ore e giorno dell'infortunio. Malattia, maternità, paternità, infortunio, richiamo e sospensioni integrate mantengono le proprie quote. Il motore ferma alla paga quelle a giorni, non quelle a ore, come i riposi per allattamento e i permessi 104 a ore: se queste portano la trattenuta oltre la paga, rifiuta il cedolino.

### Part time e casi particolari

- Nel part time orizzontale la quota giornaliera usa la paga ridotta. Ore diseguali non cambiano la quota. Senza schema, il motore presume un part time orizzontale (`part_time_day_taken_as_horizontal`). Se dichiari lavoro in meno giorni o mesi, non puoi usare questa quota per l'assenza ordinaria.
- **Settimana intera nel part time verticale.** Se lavori meno di cinque giorni e più assenze coprono tutti i turni da lunedì a domenica, il motore usa i giorni del divisore del tempo pieno. Vale per malattia, maternità, infortunio, congedo parentale a giorni e congedo straordinario.

    Se coprono tutti i turni mensili, toglie l'intera paga ordinaria, non oltre il divisore. È una lettura dell'art. 7 c. 2 D.Lgs. 81/2015. Non cambia certificati, indennità, carenza o comporto. I festivi nazionali non sono turni da coprire e mantengono il proprio trattamento.

    La carenza pagata per intero usa le quote trattenute. Altrimenti ogni giorno di carenza conta da solo, a un ventiseiesimo se era di lavoro. La regola non vale con divisore 30 o a ore. Le assenze senza paga a ore non completano la settimana. Una settimana a cavallo del mese non crea quote dove non hai dichiarato giorni. Il mese successivo non corregge quello chiuso.

- Un festivo pagato a parte di domenica o sabato libero resta pagato, salvo che `AbsenceEvent.reason` sia una delle causali escluse dal CCNL. Se manca la causale, lo paga con `holiday_absence_reason_unstated`.
- In [Logistica](../contracts/logistica-trasporto-confetra.md), `EmployerProfile.legacy_section_applicable` distingue la Sezione seconda (26) dalla quota ordinaria (22). Se manca quando serve, il motore usa 22 con `incomplete`. Non lo chiede per un mese interamente senza paga.

    Per la Sezione seconda, `reason="personal_or_family_leave"` esclude festivo domenicale e ratei di mensilità aggiuntive, ferie e TFR. Se il permesso finisce nel mese, indica l'anzianità al netto del permesso quando richiesta. Fuori da quella sezione la causale non cambia il risultato.

- Se coesistono assenza non pagata e congedo o malattia nel part time verticale, un CCNL giornaliero conta la settimana a tempo pieno. Quando i giorni pagabili superano il divisore, la regola di metà mese può lasciare meno di una quota per giorno lavorato, ma non meno del residuo con la sola trattenuta delle assenze.

## Limite delle assenze alla paga { #absences-are-bounded-by-the-pay-of-the-run }

Vedi [ore di assenza](work-rules-absence-hours.md) per limiti giornalieri e orari. Assenze non pagate oltre la paga mensile generano `InvalidInputError`. `SicknessEpisode` limita già i giorni alla paga ([malattia](work-rules-sick-pay.md#sickness)). Un `AbsenceEvent` nel giorno di un episodio genera `InvalidInputError`.

In altri giorni, con aliquota indicata dal chiamante o con divisore speciale del CCNL per il mese di malattia, le due assenze non condividono il conteggio: esito `provisional` `sickness_with_unpaid_absence`; se superano la paga, `OutOfScopeError` con causa `sickness_with_unpaid_absence`.

Anche sotto la paga, le trattenute IRPEF e addizionali sul reddito annuo stimato possono eccedere il residuo: il motore trattiene fino al disponibile e rinvia il resto ai cedolini dell'anno fiscale ([fisco](fiscal-shortfall.md#pay-that-does-not-cover-the-tax)). Se invece superano il residuo altre trattenute, INPS, imposta sostitutiva o rate di recupero, genera `OutOfScopeError` con `withholding_shortfall`.

### Assenza { #absenceevent }

Passa `hours`, `hourly_rate` se nota, `working_days` per giorni interi e `end_date` per un intervallo.

Senza tariffa il motore usa la quota del CCNL: giorni per quota con divisore giornaliero; ore per base oraria con divisore a ore. Con `by_month_hours` usa i giorni da lunedì a venerdì o, per le ore, il mensile diviso per le ore del tempo pieno nel mese.

La quota per ore può fermarsi alla quota del giorno (`up_to_day`) o valere per ogni ora (`each_hour`). Il CCNL può escludere voci dal mensile usato per calcolarla. La quota a giorni richiede una fonte verificata, salvo una lettura dichiarata nel CCNL del motore; quella oraria può derivare da una regola analoga. L’assenza senza paga riduce l’imponibile INPS e la base TFR.

### Quota giornaliera per lettura dichiarata

Il testo non fissa la quota per un giorno intero non retribuito in Scuola, AFAM, Università, Tecnologi universitari, Enti di ricerca, Polizia a ordinamento civile e nelle aree dirigenziali Istruzione e Ricerca e Funzioni Centrali. Per questi accordi il motore usa un trentesimo della paga mensile per ogni giorno dichiarato in `working_days`, con un solo avviso non bloccante `absence_declared_daily_quota` per cedolino. Un’assenza da venerdì a lunedì dichiarata come quattro giorni vale quattro trentesimi; il solo venerdì ne vale uno. Il sabato e la domenica non si aggiungono alle giornate dichiarate.

Se conosci un’altra tariffa, indica `hourly_rate`: prevale e l’avviso non viene emesso. Per indicare una quota giornaliera diversa, moltiplicala per i giorni dichiarati e dividi per le `hours` dell’evento. La dirigenza delle Funzioni Locali non adotta questa lettura: per un giorno intero senza una quota verificata devi indicare la tariffa.
