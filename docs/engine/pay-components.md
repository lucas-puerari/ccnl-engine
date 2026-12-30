# Componenti della retribuzione { #pay-components }

Qui trovi i dati che modificano la retribuzione lorda oltre il minimo del CCNL: orario, anzianità, categoria, elementi individuali e TFR. Per fondi bilaterali e opzioni contributive leggi [Fondi del datore di lavoro](pay-components-funds.md); per il quadro giuridico, [Dominio: componenti](../domain/components.md).

Per il compenso accessorio dei supplenti tecnici, indica in `Employment.roles` l'incarico su posto vacante annuale oppure fino al termine didattico: solo il secondo ha il limite di dieci mesi per anno accademico.

Indica in `EmploymentPeriod.started_on` la data di assunzione affinché l'ultimo mese utile del compenso accessorio sia liquidato per i giorni spettanti, ciascuno pari a un trentesimo.

Per i tecnologi universitari, `seniority_increments.effective_from: "next_january"` rinvia ogni posizione stipendiale al 1 gennaio successivo all'anno in cui si completa il servizio richiesto. `SeniorityFact.step_months_adjustment` applica prima gli eventuali ritardi comunicati dall'Ateneo: -12 mesi per valutazione negativa o sospensione fino a cinque giorni, -24 per sospensione più lunga. Senza comunicazione si presume valutazione positiva; gli altri contratti non cambiano.

`parameters.absorb_seniority_steps: true` riduce un `IndividualElement` assorbibile anche degli scatti diventati pagabili dopo la data `as_of` dell'elemento, oltre agli aumenti del minimo tabellare. Serve l'anzianità riconosciuta comunicata dal datore; l'importo residuo non scende mai sotto zero. L'opzione è attiva solo per i tecnologi universitari e resta disattivata per gli altri contratti.

## Part time { #part-time }

Passa `weekly_hours` e `full_time_weekly_hours` in `Employment`. Sono `WeeklyHours`: un `Decimal` maggiore di zero, non oltre 168, con al massimo due decimali (`Decimal("37.5")` significa 37 ore e 30 minuti; un `int` viene rifiutato). `weekly_hours` non può superare `full_time_weekly_hours`. Il motore ricava il rapporto tra i due e riduce la retribuzione contrattuale: 20 ore su 40 dimezzano il minimo mensile.

Per gran parte dei contratti mensilizzati servono entrambi i valori. Nel lavoro domestico, il non convivente ha 40 ore a tempo pieno come default; il convivente a orario ridotto riceve un importo fisso fino a 30 ore. Leggi [Lavoro domestico](domestic-work.md#convivente-vs-non-convivente). La fascia fino a 24 ore settimanali dipende dalla paga oraria effettiva (circ. INPS 9/2026): retribuzione mensile comprensiva di vitto e alloggio, distribuita su `weekly_hours` x 52 / 12 ore, più la tredicesima. Il cedolino della tredicesima non addebita ore INPS proprie.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, WeeklyHours

engine = PayrollEngine.bundled()


def gross(weekly_hours: WeeklyHours | None = None) -> str:
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        contract_type=Permanent(),
        weekly_hours=weekly_hours,
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    result = engine.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=employment,
            employer=EmployerProfile(headcount=Headcount(50)),
        )
    )
    return str(result.period_gross)


print("Full time:", gross())
print("Half time:", gross(WeeklyHours(Decimal(20))))
```

### Distribuzione delle ore, part time verticale e misto { #hours-of-each-day-vertical-and-mixed-part-time }

Imposta `Employment.work_pattern` con un `WorkPattern`. Se le ore sono distribuite su ogni giorno della settimana a tempo pieno (cinque, oppure sei se lo indica `full_time_week_days`), il part time è orizzontale. Con meno giorni o solo alcuni `months` è verticale o misto.

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `weekday_hours` | Ore dei sette giorni, da lunedì. Devono sommare `weekly_hours`. | Per esempio 8 ore da lunedì a mercoledì. Se `weekly_hours=None`, la somma diventa l'orario: (4, 4, 4, 4, 4, 0, 0) dà 20 ore. |
| `months` | Mesi di calendario lavorati, per esempio `frozenset(range(1, 7))` da gennaio a giugno. Da soli non indicano ore. | `weekly_hours` descrive la settimana nei mesi lavorati (40 per una settimana piena), non la media annua: altrimenti dimezzi due volte retribuzione e ferie. |

Il rapporto del part time dipende sempre da `weekly_hours`: 24 ore su tre giorni pagano quanto 24 su cinque. In un mese fuori da `months`, il cedolino ordinario o di cessazione non paga il mese. La decisione `base_salary` indica `vertical_part_time_month_not_worked`, con `month_worked=false`; il minimo INPS indica `month_not_worked`. Non è dovuto il fondo contrattuale del mese, ma resta dovuto quello sanitario ([Fondi del datore di lavoro](pay-components-funds.md)). Il motore non calcola la malattia, ma paga l'importo passato in `SickLeaveEvent`. I mesi non lavorati non maturano ratei delle mensilità aggiuntive: da gennaio a giugno maturi metà tredicesima, calcolata sulla paga del mese di pagamento. La proiezione delle trattenute considera zero i mesi futuri non lavorati.

Se cambi orario con `EmploymentChange`, anche durante il mese, ciascun rateo usa le ore del proprio mese di maturazione, compresi quelli liquidati alla cessazione. Nei mesi non lavorati il fondo sanitario resta dovuto senza trattenere la quota del lavoratore (`contractual_fund_share_not_withheld`).

Il motore non ripartisce i mesi parziali per assunzione, cessazione o assenza non retribuita secondo `weekday_hours`: usa le quote giornaliere CCNL del calendario. Non gestisce ore variabili senza una modifica dichiarata (clausola elastica), né i giorni di detrazione dell'art. 13 TUIR nei mesi non lavorati: conta i giorni di calendario del rapporto. Non calcola il fondo contrattuale sui ratei delle mensilità aggiuntive liquidati in un mese non lavorato, il minimo contributivo settimanale INPS per l'accredito pensionistico (per nessun lavoratore), né clausole CCNL che pagano diversamente il part time verticale, per esempio ratei calcolati sulle ore dell'anno.

## Indennità legate al ruolo { #role-allowances }

Dichiara i ruoli con `Employment.roles`, un `frozenset` di codici. `frozenset()` significa nessun ruolo; `roles=None`, il default, significa dato sconosciuto. Se un'indennità del livello richiede un ruolo, per esempio `IND_FUNZIONE_QUADRO` per Alimentari 1S e `quadro`, senza dato il motore la esclude e segnala `missing_fact` per `roles`.

La categoria `QUADRO` in `Employment.category` vale già come ruolo `quadro` (L. 190/1985): paga l'indennità anche con `roles=None` o vuoto. Se servono anche altri ruoli, resta il blocco per quelli sconosciuti. Conta solo la categoria dichiarata, non quella fissata dal livello; un livello riservato ai quadri non basta. Dichiarare `quadro` come ruolo con un'altra categoria genera `InvalidInputError`. Nessun'altra categoria abilita indennità di ruolo.

Il ruolo seleziona anche fasce di maggiorazione riservate, come `qualifica_notturna` nel Turismo e `impianto_carburante_autostradale` nel Terziario. Se `roles=None`, il motore non ricava la maggiorazione.

## Paga oraria di base { #hourly-base }

Se non passi la tariffa di un evento, il motore divide gli elementi mensili a tempo pieno indicati in `work_rules.time_supplements.hourly_base_method` per `parameters.hourly_divisor`. Per un part time usa la tariffa a tempo pieno, non la paga ridotta divisa per il divisore pieno. Per un apprendista applica la percentuale di apprendistato. La ricava solo per i CCNL con `hourly_base_provenance` verificata (gli 8 pilota). Gli elementi individuali, come i superminimi, non vi entrano automaticamente. Leggi [Regole di lavoro](work-rules-premiums.md#hourly-rate-supplements-and-absence-quota-from-the-ccnl).

## Elementi individuali (*superminimo*, *assegno ad personam*) { #individual-elements-superminimo-assegno-ad-personam }

Inserisci gli importi concordati sopra le tabelle in `Employment.individual_elements`: un `IndividualElement` con codice distinto per ciascuno. Il motore li paga come indennità fisse del livello. Riduce l'importo per part time e mese parziale e calcola i ratei delle mensilità aggiuntive come per il minimo; all'apprendista lo paga intero. `extra_months` decide se entra nelle mensilità aggiuntive e `tfr_relevant` se entra nel TFR (entrambi default true). Resta escluso dal TFR dove lo impone `supplement_tfr.individual`, come nelle concerie di Chimica affini PMI.

Per un elemento assorbibile (`absorbable=True`) passa `as_of`, la data dell'importo: gli aumenti del minimo tabellare del livello da allora riducono l'elemento fino a zero. Una diminuzione del minimo non lo aumenta. Ogni cedolino registra una decisione `base_salary` per elemento, `individual_element_paid` oppure `individual_element_absorbed`, con l'importo mensile a tempo pieno pagato.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine.inputs import IndividualElement

superminimo = IndividualElement(
    "superminimo", Decimal(200), absorbable=True, as_of=date(2026, 1, 1)
)
```

Nella base oraria di straordinari, maggiorazioni e assenze gli elementi entrano secondo il CCNL: nell'ora e nelle maggiorazioni, solo nell'ora, oppure mai. Leggi [Paga oraria di base](#hourly-base).

## Mansioni affidate al portiere (Proprietari di fabbricati) { #tasks-entrusted-to-a-porter-proprietari-di-fabbricati }

Gli artt. 115 e 118 remunerano ascensori, scale, vani, cortili, caldaie, posta, chiavi e rifiuti oltre alla paga. Passa le unità mensili in `Employment.assigned_tasks`, usando i codici di `parameters.task_allowances`: il CCNL stabilisce l'importo per livello.

```python
from decimal import Decimal

assigned_tasks = {
    "lifts": Decimal(2),
    "cadastral_rooms": Decimal(84),  # all of them: 50 are in the salary
    "sums_collected": Decimal("12500.00"),  # euros of the month: 0.50%
}
```

* La mappa dichiarata è completa: le mansioni assenti non sono affidate. `None` non paga nulla e segnala `assigned_tasks_unstated`.
* La reperibilità dell'art. 46 è parte del contratto a tempo pieno: A2, A4, A7 e A9 ricevono `on_call` (12,52 €) e `assigned_task_by_default`, salvo che la mappa indichi 0.
* Una mansione non pagata al livello, un codice sconosciuto o due mansioni incompatibili generano `InvalidInputError`.
* Togli da `Employment.individual_elements` le indennità già indicate qui, altrimenti vengono pagate due volte e il cedolino lo segnala.
* `yard_square_metres` e `green_square_metres` indicano l'intera area: oltre 300 e 100 metri quadrati si paga tutta.
* Dichiara le caldaie a ogni cedolino, solo nella stagione. 2 unità indicano due caldaie nello stesso locale (+50%); il testo non disciplina due locali diversi.

## Scatti di anzianità { #seniority-increments-scatti-di-anzianità }

`SeniorityFact.step_months_adjustment` sposta la data degli scatti di un numero intero di mesi, negativo per un rinvio e positivo per un anticipo documentato.

Passa `Employment.seniority` come `SeniorityFact`: mesi di servizio compiuti alla data `as_of` e origine `SenioritySource`. In alternativa, `SeniorityFact.since(date, source)` indica l'inizio dell'anzianità riconosciuta. Al primo giorno del mese di competenza il motore aggiorna i mesi: uno scatto maturato nel mese si paga dal successivo. Se il servizio comincia nel mese, per esempio il 15, conta zero mesi. Un cedolino anteriore all'inizio dichiarato genera `InvalidInputError`. Cadenza e importo dipendono dal CCNL e dal livello.

Di norma la tabella del cedolino rivaluta tutti gli scatti dopo una promozione (Federmeccanica art. 6, «ragguagliato agli importi previsti per la categoria di arrivo»). Se conservano l'importo maturato, per le norme transitorie dello stesso articolo o un passaggio da altro CCNL, usa `SeniorityFact.earned`: `EarnedIncrements(count, monthly)` riprende gli scatti del cedolino di `as_of`. Il motore aggiunge solo quelli maturati dopo, al prezzo della tabella, fino al massimo.

Alcuni CCNL rivalutano gli scatti precedenti solo al prossimo scatto (`seniority_increments.on_promotion.at_next_increment`): Turismo art. 158 c. 6, FIPE art. 182 c. 5, Commercio e Terziario art. 205. Prima resta l'importo del vecchio livello; al nuovo scatto tutti prendono quello nuovo. Indica `SeniorityFact.promotion` con `SeniorityPromotion(effective_on, from_level)` per una promozione precedente al piano; `CompetenceYearPlan` registra le modifiche di livello da `EmploymentChange`. Per due promozioni senza scatti intermedi resta l'importo del primo livello: il piano registra la sequenza, oppure passa `SeniorityPromotion.earlier`. Multiservizi art. 22 conserva per ogni scatto livello e tabella del mese di maturazione. Federmeccanica art. 6, Confapi art. 41, Studi art. 134 e i CCNL senza quella clausola rivalutano subito.

Se il lavoratore torna a un livello già ricoperto dopo mansioni superiori temporanee, gli scatti tornano agli importi di quel livello; gli scatti intermedi o successivi maturano alla propria data. Durante le mansioni superiori vale la regola CCNL sulla promozione. Vale anche per una promozione e un ritorno definitivi nello stesso piano: registra eventuali importi conservati in `SeniorityFact.earned`. Il piano copre un anno. Se il livello superiore è già in vigore il 1 gennaio, indica in `SeniorityFact.promotion` il primo giorno delle mansioni, altrimenti il rientro nell'anno nuovo conserverebbe gli importi superiori. L'avviso non bloccante `seniority_kept_from_higher_level` segnala scatti pagati all'importo del livello superiore lasciato.

| Motivo della decisione `seniority` | Condizione | Importo |
|---|---|---|
| `not_applicable_by_contract` | Nessuno scatto previsto: importo assente, massimo zero o categoria esclusa, per esempio operai edili tramite Cassa Edile | `0` |
| `zero_confirmed` | Anzianità nota, nessuno scatto maturato | `0` |
| `increments_applied` | Anzianità nota, scatti dovuti | Scatti |
| `required_fact_missing` | `seniority=None` con scatti previsti o indennità condizionata ai mesi | `None` |

L'anzianità serve solo se il livello paga scatti alla categoria (se sconosciuta, basta che li paghi a una categoria), oppure un'indennità condizionata ai mesi per i ruoli del lavoratore. Senza dato, la decisione è `provisional`, l'errore `seniority_unknown` identifica il dato, e il blocco `missing_fact` su `seniority` rende il risultato non pagabile. Gli importi provvisori escludono scatti e indennità condizionate: non sono la retribuzione definitiva.

```python
--8<-- "docs/examples/seniority/example.py"
```

### Categoria del lavoratore { #worker-category }

Passa `Employment.category` come `WorkerCategory` (`operaio`, `impiegato`, `quadro`, `dirigente`) quando gli scatti dipendono dalla categoria legale (art. 2095 c.c.): in Servizi Postali in Appalto FISE operaio e impiegato dello stesso livello hanno importi diversi. La categoria seleziona anche le aliquote INPS del datore di lavoro, per esempio gli impiegati nell'artigianato.

* Se il livello è riservato a una categoria, per esempio `quadro`, il motore la ricava quando la ometti; una categoria diversa genera `InvalidInputError`.
* Se passi `seniority` ma non la categoria e gli scatti sono definiti solo per categoria, il motore paga quelli identici per operai e impiegati (anche zero). Se divergono li esclude: il risultato è `incomplete`, con `seniority_category_unknown` che chiede `Employment.category`.

## TFR { #tfr }

Ogni cedolino matura la quota dell'art. 2120 c.c.: imponibile TFR diviso 13.5, meno lo 0.50% IVS aggiuntivo della L. 297/1982 art. 3 c. 16 nei settori che lo detraggono. L'apprendista non lo deve (circ. INPS 70/2007, nota 5). Due dati di `Employment` stabiliscono destinazione e rivalutazione.

### Retribuzione variabile nei giorni di assenza { #variable-pay-of-the-days-away }

Per malattia, infortunio, maternità e paternità obbligatoria la base conserva la retribuzione che sarebbe spettata lavorando (art. 2120 c. 3 c.c.; D.Lgs. 151/2001 art. 29). Alla paga fissa dei giorni aggiunge le quote delle provvigioni medie (`CommissionFacts.twelve_month_average`), maggiorazioni di turno medie (`PeriodFacts.shift_premium_average`), parte retributiva della diaria concordata (`PeriodFacts.agreed_diaria_average`) e [cottimo medio](work-rules-sickness.md#piecework-of-the-days-away). Usa le unità detratte e il divisore CCNL.

| Assenza | Media nella base TFR | Motivo |
|---|---|---|
| Malattia, anche carenza non pagata | Sì | art. 2110 c.c. |
| Malattia oltre il comporto, rapporto ancora attivo | Sì | Resta malattia; il c. 3 non pone un termine. L'altra interpretazione, che limita la tutela al comporto, escluderebbe anche la paga fissa. |
| Infortunio e maternità | Sì | art. 2110 c.c. |
| Paternità obbligatoria | Sì | D.Lgs. 151/2001 art. 29 c. 1 rinvia agli artt. 22 cc. 2 a 7 e 23. |
| Congedo per violenza di genere | Sì | D.Lgs. 80/2015 art. 24 c. 4. |
| Congedo parentale, assenza non retribuita, aspettativa dopo il comporto (Commercio art. 196) | No | Non rientrano nell'art. 2110 c.c. o sono aspettativa non retribuita; esclusa anche la paga fissa. |
| Permessi L. 104/1992, richiamo alle armi | No | Non sono cause dell'art. 2110 c.c.; i permessi conservano la paga fissa, il richiamo la «normale retribuzione» (Commercio art. 182). |

Per chi è pagato a provvigione (`work_rules.commission_guarantee`), il minimo mensile considera pagata la media delle assenze, ma non per giornate in cui la paga non comprende provvigioni: carenza, oltre il comporto senza pagamento, o giornate pagate solo dall'assicuratore sulla paga fissa del cedolino (senza `inps_base`, `maternity_base_pay` o `paternity_base_pay`). Una giornata pagata al 75% o al 60% conta intera. Nel TFR entra invece la media di tutti i giorni di sospensione: tutti riducono il minimo; la quota per i giorni esclusi diventa `commission_guarantee_absence`, fuori dal TFR.

### Fondo Tesoreria { #fondo-tesoreria }

Imposta `tfr_treasury_fund` per indicare se il TFR non destinato a previdenza complementare va al Fondo Tesoreria INPS (L. 296/2006 art. 1 cc. 755-756). Non basta il numero di dipendenti del cedolino: conta la media annua del 2006 o dell'anno di inizio attività (DM 30 gennaio 2007 art. 1 c. 6). Dal 2026 conta anche la media dell'anno precedente per chi supera 50 addetti, con almeno 60 nel 2026 e 2027 (c. 756 in vigore dal 12 agosto 2026). Sono esclusi a ogni dimensione i contratti a termine sotto tre mesi, i lavoratori a domicilio e gli impiegati agricoli assicurati ENPAIA (DM art. 1 c. 8).

| `tfr_treasury_fund` | Conto | Blocco |
|---|---|---|
| `True` | `tfr_treasury_fund` | Nessuno |
| `False` | `tfr_accrual` | Nessuno |
| `None` | `tfr_accrual` | `missing_fact` `tfr_treasury_fund` se il TFR fuori dal fondo pensione è diverso da zero |

L'importo non cambia. Per datori domestici e pubbliche amministrazioni `None` e `False` mantengono il TFR in azienda; `True` genera `InvalidInputError`. Il TFR conferito dal lavoratore al fondo pensione va sempre a `pension_fund_tfr`.

### Sgravi sul TFR conferito { #compensations-of-the-tfr-conferred }

Se il TFR va al fondo pensione o al Fondo Tesoreria, due esoneri riducono i contributi del datore sull'imponibile INPS in proporzione al TFR conferito (`TfrAccrual.conferred_share`):

| Componente | Aliquota | Fonte |
|---|---|---|
| `tfr_guarantee_fund_exemption` | 0.20%, oppure 0.40% per dirigenti di industria o edilizia | D.Lgs. 252/2005 art. 10 c. 2; circ. INPS 70/2007 par. 6 |
| `tfr_relief_exemption` | 0.28 punti | D.L. 203/2005 art. 8 e Tabella A; circ. INPS 4/2008 |

Sono componenti negativi del dettaglio contributivo, senza portare i contributi sotto zero. Si applicano a industria, terziario, artigianato, credito ed edilizia. Lavoro domestico e pubbliche amministrazioni sono fuori dal Fondo di garanzia; agricoltura non riceve esoneri perché le aliquote per contratto non sono modellate. Con destinazione al Fondo Tesoreria sconosciuta (`None`) non si applicano esoneri. L'apprendista riceve solo lo sgravio di 0.28 punti: non è documentata una quota Fondo di garanzia da esonerare nella sua aliquota. Il limite compare come `tfr_compensation_apprentice_guarantee_fund`.

### Rivalutazione al 31 dicembre { #revaluation-at-31-december }

Passa `tfr_fund` come `TfrFundBalance(year, amount)`: saldo presso il datore al 31 dicembre di `year`, già rivalutato e al netto dell'imposta sostitutiva e delle anticipazioni pagate. Include il Fondo Tesoreria, non il fondo pensione. Il cedolino ordinario di dicembre rivaluta il saldo, esclusa la quota maturata nell'anno (art. 2120 c. 4 c.c.). Aliquota: 1.5% più il 75% della crescita dell'indice ISTAT FOI senza tabacchi tra due dicembre (L. 81/1992 art. 4 c. 1). Se cambia la base, moltiplica il rapporto per il coefficiente di raccordo ISTAT: 1.214 dalla base 2015 alla base 2025. L'imposta sostitutiva del 17% riduce il fondo (D.Lgs. 47/2000 art. 11 cc. 3-4).

| Motivo `tfr_revaluation` | Caso | Importo |
|---|---|---|
| `revalued` | Saldo dell'anno precedente e indice di dicembre nel bundle, oppure indice dell'ultimo mese conteggiato alla cessazione | Rivalutazione; input `substitute_tax`, `net_revaluation`; per un datore domestico `worker_substitute_tax` |
| `no_opening_fund` | Saldo zero oppure `tfr_fund=None` per rapporto iniziato nell'anno | `0` |
| `required_fact_missing` | `tfr_fund=None` per rapporto preesistente o senza data d'inizio | `None`, `missing_fact` `tfr_fund` |
| `fund_of_another_year` | `tfr_fund.year` diverso dall'anno precedente | `None`, `missing_fact` `tfr_fund` |
| `price_index_not_published` | Manca nel bundle l'indice di dicembre, dell'ultimo mese alla cessazione o del mese di un acconto | `None` |
| `termination_not_computed` | Cessazione senza ultimo giorno del rapporto | `None` |
| `negative_rate` | Indice sceso tanto da rendere negativa l'aliquota; manca una fonte per applicarla | `None` |

Tranne i primi due motivi, la decisione è `incomplete` e il cedolino non è pagabile. L'indice di dicembre 2026 esce a metà gennaio 2027: fino al suo ingresso nel bundle, i cedolini di dicembre 2026 con saldo da rivalutare sono bloccati. La rivalutazione non entra nel libro paga: modifica il fondo, non la paga, il netto o il costo del cedolino.

Per un rapporto iniziato nell'anno il motore presume saldo zero. Se il TFR è stato trasferito con il lavoratore, per esempio ai sensi dell'art. 2112 c.c. o alla riassunzione, passa comunque `tfr_fund`. Il motore non restituisce il saldo: per l'anno seguente calcola `tfr_fund` + `net_revaluation` + le registrazioni annue `tfr_accrual` e `tfr_treasury_fund`, meno le anticipazioni pagate.

Non calcola qui la rivalutazione infrannuale alla cessazione (la liquidazione la tratta sotto), né l'acconto dell'imposta sostitutiva (90% entro il 16 dicembre), il saldo (16 febbraio), la quota di rivalutazione del Fondo Tesoreria recuperabile dal datore, o il TFR dei dipendenti pubblici gestito dall'INPS. Per questi ultimi `tfr_fund` resta richiesto a dicembre.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, TfrFundBalance

engine = PayrollEngine.bundled()
result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=12),
        payment_date=date(2026, 12, 23),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            tfr_fund=TfrFundBalance(2025, Decimal("15000.00")),
            tfr_treasury_fund=True,
        ),
        employer=EmployerProfile(headcount=Headcount(60)),
    )
)
(revaluation,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
print(revaluation.reason_code)  # price_index_not_published until January 2027
```

### Liquidazione alla cessazione { #settlement-at-the-termination }

Inserisci `TerminationTFREvent(event_date)` nel cedolino che chiude il rapporto: il motore liquida il TFR e l'imposta separata (artt. 17 c. 1 lett. a e 19 c. 1 TUIR, testo in vigore fino al 31 dicembre 2026). La data deve essere `EmploymentPeriod.ended_on`, anche se paghi dopo. Un evento duplicato, una data diversa o un rapporto aperto vengono rifiutati. Anche straordinari, assenze e altri eventi di lavoro fuori dal rapporto sono rifiutati.

1. **TFR dovuto:** `tfr_fund` dell'anno precedente, più quote maturate presso il datore nell'anno di cessazione (`PeriodState.accrual.tfr_quotas`, compresa la quota del cedolino), più rivalutazione dell'anno al netto del 17%. Un rapporto iniziato nell'anno non ha saldo iniziale.
2. **Imponibile:** TFR dovuto meno `tfr_fund.revaluations` già tassate negli anni precedenti e rivalutazione dell'anno.
3. **Reddito di riferimento:** imponibile x 12 / (mesi di servizio / 12). Conta i mesi del rapporto e le frazioni di almeno 15 giorni come mesi interi (art. 2120 c. 1 c.c.).
4. **Aliquota media:** IRPEF lorda sul reddito di riferimento con gli scaglioni dell'anno di cessazione, divisa per quel reddito, senza arrotondare. L'imposta è imponibile x aliquota, sul conto `separate_tax` con codice di versamento della liquidazione. Gli uffici la riliquidano sulla media dei cinque anni precedenti: non è un importo del cedolino.
5. **Anticipazioni (art. 19 c. 4 TUIR):** per l'aliquota considera l'intero TFR, comprese le anticipazioni. `tfr_fund.advances_taxable` è l'imponibile delle anticipazioni al netto delle loro rivalutazioni; aggiungilo all'imponibile per il reddito di riferimento e l'imposta. Sottrai la detrazione e le trattenute precedenti `tfr_fund.advances_tax`: imposta = (imponibile + acconti imponibili) x aliquota meno detrazione e imposta già trattenuta. Passa `advances_taxable` e `advances_tax`.

Il cedolino registra due decisioni `termination_tfr`: pagamento (`tfr_due`) e imposta (`average_rate`). Gli input includono `fund`, `quotas_before_run`, `run_quota`, `revaluation`, `months_of_service`, `years_of_service`, `taxable`, `reference_income`, `average_rate` e `brackets_year`. Prima del 31 dicembre rivaluta il saldo per la frazione d'anno (art. 2120 c. 5): 1.5% x mesi dell'anno / 12 (frazioni di almeno 15 giorni intere), più 75% dell'aumento FOI dall'ultimo dicembre all'ultimo mese contato. ISTAT pubblica il coefficiente per cessazioni dal 15 del mese al 14 del seguente. Gli input includono `months`, `ended_on`, `month_index`. Se l'indice manca fino a metà del mese successivo, la decisione sul pagamento è `revaluation_pending`, `incomplete`, segnala `tfr_settlement_revaluation_pending` e non include la rivalutazione. L'imposta resta definitiva.

| Dato o caso | Pagamento | Imposta |
|---|---|---|
| TFS o TFR pubblico presso INPS (`tfr_at_inps`), TFR nel fondo pensione (`pension_fund_tfr`) | Non calcolato | Non calcolata |
| Mancano `employment_period`, `tfr_fund` dell'anno prima (salvo rapporti iniziati nell'anno, con saldo vuoto) o quote annue (`tfr_quotas` assenti nei saldi importati o mese ordinario ancora aperto) | `missing_fact`, non calcolato | Non calcolata |
| `tfr_fund.revaluations` assente su saldo non vuoto | Registrato | `missing_fact` `revaluations` |
| `tfr_fund.advances` assente, oppure anticipazioni senza `advances_taxable` e `advances_tax` | Registrato | `missing_fact` `advances` o `advances_taxable` |
| Anticipazioni nell'anno senza imponibile o imposta (`advances_of_year_untaxed`) | Registrato | Non calcolata |
| Imposta sulle anticipazioni maggiore di quella totale | Registrato | `separate_tax` negativo: il conguaglio dell'art. 19 c. 4 TUIR la rimborsa |
| Rapporto iniziato prima del 1 gennaio 2001: TFR fino al 2000 soggetto alle regole precedenti (D.Lgs. 47/2000 art. 11 c. 1, `tfr_before_2001_not_modelled`) | Registrato | Non calcolata |
| Regole di liquidazione assenti dal 2027 (D.Lgs. 117/2026), o pagamento in anno fiscale diverso dalla cessazione (`rule_not_in_bundle`) | Registrato | Non calcolata |

Ogni lacuna rende la decisione `incomplete` e il cedolino non pagabile. Un datore che non è sostituto d'imposta (per esempio un datore domestico) non trattiene imposta separata né il 17% sulla rivalutazione. La seconda decisione è `not_withholding_agent`, importo zero e nessun dato fiscale richiesto. Per l'art. 11 c. 4 D.Lgs. 47/2000 il lavoratore liquida l'imposta sostitutiva nella dichiarazione dei redditi. `tfr_revaluation` espone il 17% come `worker_substitute_tax`, solo informativo; non calcola quello degli anni precedenti.

Un contratto a termine di durata effettiva non oltre due anni riduce l'imposta di 61,97 € l'anno (120.000 lire, art. 19 c. 1-ter TUIR), pro rata mensile e in proporzione alle ore part time, non sotto zero. La decisione la chiama `fixed_term_deduction`. Ogni liquidazione applica anche la detrazione del D.M. 20 marzo 2008 (L. 244/2007 art. 2 c. 514, in vigore nel 2026): 70 € fino a 7.500 € di reddito di riferimento, 50 € a 28.000 €, zero a 30.000 €; le quote hanno quattro decimali. È `cessation_deduction`. Spetta per una sola cessazione nell'anno fiscale: il motore non sa se un altro datore l'ha già concessa.

L'aliquota media non si arrotonda: nessuna fonte consultata impone l'arrotondamento. Il campo 896 della Certificazione Unica 2026 (specifiche p. 11, formato «PC») accetta al massimo tre decimali della percentuale, ma disciplina il dato trasmesso, non la trattenuta. Le istruzioni CU, 730 e Redditi 2026 non danno una regola.

Il TFR al Fondo Tesoreria non è una lacuna: il datore liquida anche la quota del Fondo (circ. INPS 70/2007 par. 7.1, PDF sha256 7def4bc121c204925ac5e8a20b640afc9e157243b6e6903c7c1942aab275d49a), poi la recupera nel conguaglio mensile, prima sui contributi dovuti al Fondo. La liquidazione segue le stesse regole del TFR presso il datore, qualunque sia `tfr_treasury_fund`.

Puoi passare solo `separate_tax_rate` per sostituire l'aliquota media sull'imponibile calcolato (`caller_rate`). Con `amount` e `separate_tax_rate` registri il pagamento indicato e `amount x separate_tax_rate`; `amount` senza aliquota è rifiutato perché il motore non può dividerlo in quote e rivalutazioni. Ogni valore passato produce una decisione `caller_override`.

Per gli altri obblighi leggi [Fondi del datore di lavoro e opzioni contributive](pay-components-funds.md).
