# Scatti di anzianità

Per pagare gli aumenti legati al servizio, indica l’anzianità riconosciuta dal datore. Nell’esempio il motore calcola gli scatti per 60 mesi.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, SeniorityFact, SenioritySource

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            seniority=SeniorityFact(60, date(2026, 3, 1), SenioritySource.PAYSLIP),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=()),
    )
)
for d in result.decisions:
    if d.capability == "seniority":
        print(d.reason_code, d.amount)
```

Risultato:

```text
increments_applied 59.28
```

## Scatti di anzianità { #seniority-increments-scatti-di-anzianità }

Passa `Employment.seniority` come `SeniorityFact`: mesi di servizio compiuti alla data `as_of` e origine `SenioritySource`. In alternativa, `SeniorityFact.since(date, source)` indica l'inizio dell'anzianità riconosciuta.

Al primo giorno del mese di competenza il motore aggiorna i mesi: uno scatto maturato nel mese si paga dal successivo. Se il servizio comincia nel mese, per esempio il 15, conta zero mesi. Un cedolino anteriore all'inizio dichiarato genera `InvalidInputError`. Cadenza e importo dipendono dal CCNL e dal livello.

| Motivo della decisione `seniority` | Condizione | Importo |
|---|---|---|
| `not_applicable_by_contract` | Nessuno scatto previsto: importo assente, massimo zero o categoria esclusa, per esempio operai edili tramite Cassa Edile | `0` |
| `zero_confirmed` | Anzianità nota, nessuno scatto maturato | `0` |
| `increments_applied` | Anzianità nota, scatti dovuti | Scatti |
| `required_fact_missing` | `seniority=None` con scatti previsti o indennità condizionata ai mesi | `None` |

L'anzianità serve solo se il livello paga scatti alla categoria del lavoratore, oppure un'indennità per i suoi ruoli dipende dai mesi. Se la categoria è sconosciuta, basta che il livello paghi scatti a una categoria.

Senza il dato, la decisione è `provisional`, l'errore `seniority_unknown` identifica il dato, e il blocco `missing_fact` su `seniority` rende il risultato non pagabile. Gli importi provvisori escludono scatti e indennità condizionate: non sono la retribuzione definitiva.

## Categoria del lavoratore { #worker-category }

Passa `Employment.category` come `WorkerCategory` (`operaio`, `impiegato`, `quadro`, `dirigente`) quando gli scatti dipendono dalla categoria legale (art. 2095 c.c.): in Servizi Postali in Appalto FISE operaio e impiegato dello stesso livello hanno importi diversi. La categoria seleziona anche le aliquote INPS del datore di lavoro, per esempio gli impiegati nell'artigianato.

* Se il livello è riservato a una categoria, per esempio `quadro`, il motore la ricava quando la ometti; una categoria diversa genera `InvalidInputError`.
* Se passi `seniority` ma non la categoria e gli scatti sono definiti solo per categoria, il motore paga quelli identici per operai e impiegati (anche zero). Se divergono li esclude: il risultato è `incomplete`, con `seniority_category_unknown` che chiede `Employment.category`.

## Promozioni e rientri di livello

Di norma, dopo una promozione, tutti gli scatti si rivalutano con la tabella del cedolino. A volte conservano l'importo maturato: per le norme transitorie dello stesso articolo o per un passaggio da altro CCNL. Allora usa `SeniorityFact.earned`: `EarnedIncrements(count, monthly)` riprende gli scatti del cedolino di `as_of`. Il motore aggiunge solo quelli maturati dopo, al prezzo della tabella, fino al massimo.

Alcuni CCNL rivalutano gli scatti precedenti solo al prossimo scatto (`seniority_increments.on_promotion.at_next_increment`). Fino ad allora resta l'importo del vecchio livello; al nuovo scatto tutti prendono quello nuovo.

Per una promozione precedente al piano indica `SeniorityFact.promotion` con `SeniorityPromotion(effective_on, from_level)`. Le modifiche di livello da `EmploymentChange` le registra `CompetenceYearPlan`. Con due promozioni senza scatti intermedi resta l'importo del primo livello: il piano registra la sequenza, oppure passi `SeniorityPromotion.earlier`.

Multiservizi art. 22 conserva per ogni scatto livello e tabella del mese di maturazione. I CCNL senza quella clausola rivalutano subito.

Se il lavoratore torna a un livello già ricoperto dopo mansioni superiori temporanee, gli scatti tornano agli importi di quel livello; quelli intermedi o successivi maturano alla propria data. Durante le mansioni superiori vale la regola CCNL sulla promozione.

La regola del ritorno vale anche per una promozione e un ritorno definitivi nello stesso piano: registra eventuali importi conservati in `SeniorityFact.earned`.

Il piano copre un anno. Se il livello superiore è già in vigore il 1 gennaio, indica in `SeniorityFact.promotion` il primo giorno delle mansioni. Altrimenti il rientro nell'anno nuovo conserverebbe gli importi superiori. L'avviso non bloccante `seniority_kept_from_higher_level` segnala scatti pagati all'importo del livello superiore lasciato.

## Tecnologi universitari

`SeniorityFact.step_months_adjustment` rinvia o anticipa gli scatti di un numero intero di mesi. Per i tecnologi universitari indica `-12` per valutazione negativa o sospensione fino a cinque giorni; `-24` per sospensione più lunga. Senza comunicazione dell’Ateneo il motore presume una valutazione positiva.

Per questo CCNL la posizione diventa pagabile il 1° gennaio successivo all’anno in cui si completa il servizio richiesto. Gli scatti diventati pagabili dopo `IndividualElement.as_of` possono ridurre il superminimo assorbibile, oltre agli aumenti tabellari. Serve l’anzianità riconosciuta. Il residuo non scende sotto zero; negli altri CCNL gli scatti non si assorbono così.

Per l’assegno ad personam ABI dell’art. 107 c. 5, usa `IndividualElement.steps_only=True` e indica `as_of`. Il rinnovo del minimo non riduce l’assegno. Lo riduce ogni scatto pagato dopo quella data, per l’intero importo, fino a zero. A un nuovo passaggio di livello il datore indica il residuo aggiornato e la sua data. Il valore predefinito (`False`) lascia invariata la regola di assorbimento ordinaria.

Nel passaggio ABI a QD3 o QD4, se la nomina riavvia l’orologio e il servizio alla nomina poteva già dare diritto a uno scatto, indica in `SeniorityFact.earned` l’importo e il numero di scatti convertiti (anche zero). L’assegno ex intesa 8 dicembre 2007 resta distinto: ogni nuovo scatto QD3 pagato ne assorbe €53,76, non l’intero scatto.
