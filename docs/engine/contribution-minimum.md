# Imponibile minimo INPS

Vuoi capire se il motore ha aumentato la base dei contributi? Leggi `minimum_base_reason` nella decisione INPS. Nell’esempio la paga supera il minimo.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
for decision in result.decisions:
    if decision.capability == "inps_employee" and "minimum_base_reason" in decision.inputs:
        print(decision.inputs["minimum_base_reason"])
```

Risultato:

```text
above_minimum
```

## Imponibile minimo INPS { #minimum-inps-base }

Per calcolare i contributi INPS, confronta l'imponibile con due minimi (circ. INPS 6/2026 par. 1):

- **Retribuzione contrattuale:** quella del CCNL comparativamente più rappresentativo nella categoria (art. 1 c. 1 D.L. 338/1989; art. 2 c. 25 L. 549/1995). Il motore usa come minimo la paga del CCNL che indichi, dalle sue tabelle. Non sa se sia il più rappresentativo: questo lo verifichi tu, fuori dal motore.
- **Minimo giornaliero:** 58,13 € al giorno nel 2026. È il 9,5% della pensione minima del Fondo pensioni lavoratori dipendenti (FPLD) (art. 7 c. 1 D.L. 463/1983). Un mese interamente pagato, a tempo pieno e con paga mensile, vale 26 giorni: 1.511,38 €. I 26 giorni vengono da sei giorni settimanali per 52 settimane su 12 mesi, come nel documento tecnico Uniemens. Per il part time il minimo orario dell'art. 11 c. 1 D.Lgs. 81/2015 è 8,72 € per 40 ore settimanali (circ. 6/2026 par. 4, `58,13 euro x 6/40`), moltiplicato per le ore settimanali pattuite sui medesimi 26 giorni. Una qualifica oltre 58,13 € nella Tabella A dell'allegato 1 mantiene il proprio importo (`daily_by_category`, senza minimo orario pubblicato).

L'elaborazione della mensilità alza l'imponibile al minimo (`minimum_base_reason`: `raised_to_minimum`). Retribuzione, lordo e quota TFR non cambiano. Seguono invece l'imponibile alzato i contributi, lo 0,50% IVS detratto dal TFR, l'imponibile IRPEF e il progressivo annuo.

L'art. 7 c. 5 esclude apprendisti e operai agricoli (`apprentice_excluded`, `category_excluded`). Il lavoro domestico ha contributi orari propri. Non è chiarito se i 51,70 € della Tabella A per gli operai agricoli siano un minimo (limite `inps_minimum_base_exempt_category`).

### Giorni di un mese pagato solo in parte { #the-days-of-a-month-not-paid-in-full }

Il minimo mensile è il minimo giornaliero per i giorni da retribuire (circ. INAIL 25/2026 p. 7). INPS conta sei giorni per settimana, indipendentemente dai giorni lavorati (documento tecnico UniEmens pp. 55-56), ma non dà esempi di mese pagato in parte. Il motore usa questa lettura:

| Mese | Giorni o ore del minimo |
|---|---|
| Inizio o fine rapporto | Da lunedì a sabato nel periodo, massimo 26 |
| Giorni non pagati | 26 meno uno per giorno, meno sei per settimana priva di tutti i giorni lavorativi |
| Nessun giorno pagabile | Nessun minimo |
| Part time con ore non pagate | Ore mensili meno ore non pagate |
| Retribuzione oraria calcolata da calendario | I lunedì fino ai sabati del mese, da 24 a 27; nel part time le ore pagate |
| Prestazione INPS o INAIL | Nessun minimo: imponibile uguale alla retribuzione (`insurer_benefit_paid`, circ. 6/2026 par. 1), anche con assunzione o giorno non pagato nel mese |

Una malattia o un'assenza pagata dal solo datore, anche parzialmente, conta come tempo pagato. I giorni lavorativi provengono da `Employment.work_pattern` o `full_time_week_days`; se mancano entrambi sono cinque da lunedì.

#### Come contare un mese parziale { #how-the-minimum-is-counted-for-a-partial-month }

Alcune assenze ammettono più conteggi:

- Tre o quattro assenze in una settimana di cinque giorni possono valere un giorno ciascuna o la quota di sei, 1,20 ciascuna (circ. INPS 64/1998).
- Nei CCNL con 26 quote giornaliere, i sabati di `working_days` contano solo se il lavoratore lavora su sei giorni: indica `full_time_week_days` o `work_pattern` (`week_days_unknown`).
- Ore senza indicazione dei giorni interi e assenze pagate parzialmente dal CCNL possono occupare da nessuno a tutti quei giorni. Ore indicate in un totale su meno date di quelle necessarie possono occupare qualunque giorno del mese.

In base ai conteggi:

- se la retribuzione supera ogni minimo possibile, il risultato è pagabile senza avviso;
- se i conteggi danno imponibili diversi, il motore rifiuta il pagamento (`week_partly_absent`, `week_days_unknown`, `absence_in_month`), e il problema mostra l'imponibile per il massimo e il minimo numero di giorni;
- se esiste un solo conteggio e il minimo supera la retribuzione, il motore alza l'imponibile e segnala giorni o ore con `inps_minimum_base_days`, senza bloccare.

#### Quando non puoi pagare il risultato { #when-the-result-cannot-be-paid }

Il minimo resta incerto, se la retribuzione è sotto il massimo possibile del mese, anche quando:

- nessuno paga alcuni giorni di malattia o assenza (`days_paid_by_nobody`);
- un part timer entra o esce nel mese (`partial_month`);
- la retribuzione è oraria (`paid_by_the_hour`), salvo ore calcolate da calendario o non inferiori a quelle;
- manca la regola del CCNL per la paga mensile (`month_pay_unknown`);
- l'elaborazione aggiunge retribuzione a un mese già contabilizzato (`pay_added_to_month`);
- i contributi del lavoratore sul minimo superano la paga residua (`contributions_above_pay`): una `hourly_rate` indicata o ferie fruite in eccesso possono assorbirla quasi tutta; l'issue riporta gli importi;
- manca una fonte per il minimo orario del part time (sono pubblicati solo quello per 40 ore e quello per 36 della Gestione pubblica), per i giorni mensili della Gestione pubblica o per la categoria di un livello agricolo.

Il massimo possibile del minimo usa 26 giorni, oppure 27 se non esiste una fonte per il conteggio, proporzionati alle ore part time.

Per un risultato rifiutato, `inps_employee` e `inps_employer` sono `incomplete`, senza importo, con ragione `minimum_base_undetermined`. Il problema `inps_minimum_base_undetermined` indica la causa. Vedi [Lettura di un risultato](../trust/reading-a-result.md) per i codici. Se l'imponibile supera il valore più alto possibile del minimo, non serve contare i giorni e il risultato è definitivo.

### Part-time: ore supplementari { #minimum-of-part-timers }

Il minimo orario si moltiplica per le ore retribuite nel periodo (circolare INPS 68/1989, par. 2). Si contano le ore supplementari pagate e quelle aggiunte da una clausola elastica, non quelle accantonate e non pagate nel mese. Per lettura dichiarata, la paga dello straordinario concorre all'imponibile da confrontare con il minimo, ma le ore di straordinario non si sommano al moltiplicatore.

### Mensilità aggiuntive e fine rapporto { #the-extra-months-and-the-end-of-the-employment }

Una mensilità aggiuntiva elaborata separatamente non ha minimo (`minimum_base_reason`: `extra_month`): i contributi seguono la sua retribuzione.

Per ratei pagati con la mensilità, per accordo o a fine rapporto, ferie residue e indennità di preavviso, il minimo si applica alla sola retribuzione mensile, poi si aggiungono tali importi.

Le ferie in eccesso trattenute alla cessazione compensano prima questi importi; l'eventuale residuo riduce la retribuzione confrontata col minimo.

Non esiste una fonte generale che dica se tali importi concorrano al minimo mensile; lo dice la circ. INPS 196/1995, ma per il Fondo Volo. Due fonti suggeriscono di includere i ratei mensili, senza risolvere la questione:

- il documento tecnico UniEmens (pp. 46 e 54) ammette le mensilità aggiuntive già nella retribuzione mensile in `<RetribTeorica>`, portata al minimo per le prestazioni di disoccupazione;
- la circ. INAIL 25/2026 (p. 14) le include nella retribuzione oraria contrattuale del part timer, quella confrontata con il minimo orario per il premio INAIL.

Con questa lettura, tutto o parte dell'aumento non spetterebbe. L'avviso `inps_minimum_base_extra_month` indica l'aumento e, se l'elaborazione paga entrambi, l'imponibile secondo l'altra lettura (limite `inps_minimum_extra_month`). La regola sta nel blocco `minimum_base` delle regole INPS dell'anno.
