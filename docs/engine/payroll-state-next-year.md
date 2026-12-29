# Stato dell'anno successivo e conti { #next-year-state-and-ledger }

Usa lo stato finale per portare obblighi e trattenute nell'anno fiscale seguente. Ti serve quando, per esempio, una rata di recupero prosegue sul primo cedolino del nuovo anno.

## Apertura dell'anno fiscale successivo { #opening-the-next-tax-year }

Passa lo stato finale dell'anno N a `PayrollEngine.close_tax_year(closing_state)`. Ottieni lo stato iniziale di N+1:

- `cash` riparte senza pagamenti chiusi, con tutti i progressivi a zero e vincolato a N+1, incluso il tetto annuale per notte, festivi e turni.
- `accrual` resta invariato: una competenza già chiusa in N non si paga di nuovo.
- `cash.obligations` resta invariato. Ogni recupero conserva l'anno fiscale d'origine e riprende dalla prima esecuzione di N+1, una rata per esecuzione, oppure tutto sull'ultima del rapporto. Le addizionali determinate al conguaglio di N (regionale e saldo comunale di N, acconto comunale di N+1) passano ai cedolini ordinari di N+1 (vedi [addizionali](#surtax-carried-into-the-next-year)). L'IRPEF rinviata su richiesta scritta del lavoratore si trattiene da marzo (vedi [rinvio](#deferred-shortfall-carried-into-the-next-year)).

Devi partire da uno stato di fine anno il cui ultimo pagamento ha fatto il conguaglio (`cash.is_complete`). Lo stato dopo dicembre ma prima della tredicesima, uno stato mai eseguito o uno già aperto per N+1 sono rifiutati. Così un nuovo tentativo non apre due volte lo stesso anno.

Con `PayrollEngine.calculate_period()` il motore proietta il calendario standard oltre i pagamenti chiusi. Se l'ultimo pagamento reale non è l'ultimo di quel calendario, passagli `planned_payments=()` oppure usa `calculate_tax_year`.

`PeriodState.zero()` serve a un nuovo rapporto. Al cambio d'anno perderebbe gli obblighi: se il rapporto è già iniziato o non ha data iniziale, causa `missing_fact opening_state`.

```python
from datetime import date

from italian_payroll_engine import (
    CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine,
)
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent

engine = PayrollEngine.bundled()
employment = Employment(  # hired on 1 January 2026: the zero state is the fact
    ccnl_id="metalmeccanico-federmeccanica", level_code="C3",
    contract_type=Permanent(),
    employment_period=EmploymentPeriod(date(2026, 1, 1)),
)
employer = EmployerProfile(headcount=Headcount(50))
year_2026 = engine.calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=employment, employer=employer)
)
opening_2027 = year_2026.next_opening_state  # close_tax_year of the closing state
year_2027 = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2027, employment=employment, employer=employer,
        opening_state=opening_2027,
    )
)
```

`next_opening_state` esiste anche se un'esecuzione è bloccata o non calcolata. Deriva dall'ultimo stato finale disponibile, oppure dallo stato iniziale se nulla è stato calcolato: non prova che l'anno sia completo. Prima di riusarlo, controlla `year_2026.is_payable` e `year_2026.uncovered_runs` e risolvi blocchi ed esecuzioni mancanti.

## Recuperi nell'anno successivo { #recovery-carried-into-the-next-year }

Il conguaglio di N può rilevare trattamento integrativo, somma esente o ulteriore detrazione non dovuti. Sopra 60 €, recupera in rate uguali dal cedolino del conguaglio: otto per il trattamento (art. 1 c. 3 D.L. 3/2020), dieci per gli altri due (art. 1 c. 7 L. 207/2024). Le rate possono continuare in N+1. Anche gli aggiustamenti di N registrano rate; alla cessazione si recupera tutto il residuo.

- Le rate in N aumentano `recovered` del conto credito di N.
- Le rate in N+1 creano la riga `{kind}_recovery_{N}_{run_id}` su `CREDIT_RECOVERIES`, senza modificare il conto credito di N+1, che segue le regole ordinarie.
- `carried_recovery_advance` verifica che ciascun recupero riportato registri la rata seguente e avanzi di una rata, oppure chiuda tutto alla fine del rapporto.
- Ogni rata riportata genera una `CalculationDecision` per `trattamento_integrativo_recovery` (regola `dl3-2020-art1-c3`), `somma_esente_recovery` o `ulteriore_detrazione_lavoro_recovery` (regola `l207-2024-art1-c7`). Contiene anno fiscale d'origine, numero della rata, residuo precedente, importo negativo e motivo: `installment_posted`, `last_installment_posted`, `installment_posted_adjustment_run` o `settled_at_termination`.

Può esserci un solo recupero per credito e anno d'origine. Il recupero aperto nell'anno corrente si gestisce dentro il conguaglio.

## Addizionali nell'anno successivo { #surtax-carried-into-the-next-year }

Il conguaglio di N calcola le addizionali di N e l'acconto comunale di N+1. Le salva in `cash.obligations.surtax`: un `SurtaxObligation` per `SurtaxComponent.REGIONAL_BALANCE`, `MUNICIPAL_BALANCE` o `MUNICIPAL_ADVANCE`, con anno del conguaglio, regione o comune destinatario e piano rateale `RecoveryPlan`.

| Componente | Rate | Periodo e norma |
|---|---|---|
| Addizionale regionale e saldo comunale | undici | gennaio a novembre di N+1 (art. 50 c. 4 D.Lgs. 446/1997; art. 1 c. 5 D.Lgs. 360/1998) |
| Acconto comunale N+1 | nove | marzo a novembre (art. 1 c. 5) |

Ogni cedolino ordinario nel periodo trattiene una rata; novembre trattiene il residuo. Mensilità aggiuntive, dicembre e aggiustamenti non trattengono rate. L'ultima esecuzione del rapporto trattiene tutti i residui. Le righe `surtax_{component}_{reference year}_{run_id}` vanno su `SURTAX`, con codici 3802, 3848 o 3847. `TaxYtd.municipal_advance` conta l'acconto trattenuto nell'anno: il conguaglio lo sottrae dall'addizionale comunale e rimborsa l'eccedenza su `SURTAX_REFUNDS` (`surtax_refund_{run_id}`).

Un'esecuzione di cessazione dopo l'ultimo slot di trattenuta rifà il conguaglio: elimina gli obblighi rinviati dal primo e trattiene le addizionali dell'anno meno quanto già trattenuto (`TaxYtd.regional_settled`, `TaxYtd.municipal_settled`). Si conserva al massimo un obbligo per componente e anno di conguaglio. Vedi [quando si trattengono le addizionali](surtax.md#when-the-surtax-is-withheld) per regole e decisioni.

## IRPEF rinviata nell'anno successivo { #deferred-shortfall-carried-into-the-next-year }

Se `PriorYearTaxFacts.shortfall_deferral` contiene la richiesta scritta del lavoratore, il conguaglio di N sposta l'IRPEF non coperta dal cedolino da `cash.shortfall.irpef` a `cash.obligations.deferred_shortfall`. Conserva un `DeferredShortfall(tax_year=N, signed_on, deferred_from, irpef)` per conguaglio; `deferred_from` è il primo giorno del periodo retributivo del conguaglio. Leggilo con `obligations.deferred_of(N)`. Senza richiesta, il residuo resta in `cash.shortfall` e si chiude con l'anno.

`close_tax_year` lo riporta nell'anno seguente. Dal periodo di marzo di N+1 ogni esecuzione tranne gli aggiustamenti trattiene dal netto, dopo tutte le altre righe, la quota massima di capitale compatibile con gli interessi dello 0,50% al mese da `deferred_from`. Le righe sono `deferred_irpef_{N}_{run_id}` e `deferred_irpef_{N}_interest_{run_id}` su `ORDINARY_TAX`, codice 1066; il resto rimane dovuto. Al conguaglio di N+1 o alla cessazione il residuo viene abbandonato e segnalato come `deferred_shortfall_unrecovered` (`provisional`). Queste righe non entrano in `cash.tax.irpef` di N+1: `irpef_withheld_continuity` esclude il codice 1066, mentre `irpef_annual_reconciliation` conta nell'anno N l'IRPEF rinviata insieme a quella trattenuta. Vedi [rinvio scritto](fiscal.md#written-deferral-of-the-year-end-shortfall).

## Pignoramenti e cessioni dello stipendio { #garnishments-and-salary-assignments }

In `Employment.personal_withholdings` passa ogni ordine o contratto notificato al datore di lavoro come `PersonalWithholding`: id, tipo, data di notifica (`notified_on`), primo pagamento interessato (`starts_on`), debito al creditore (`total_due`) e, per cessione del quinto, delegazione di pagamento o assegno di mantenimento, rata mensile (`installment`). Chi chiama passa i fatti, non la trattenuta: il motore la calcola dal netto della singola esecuzione.

| Tipo | Limite sul netto dell'esecuzione | Fonte |
|---|---|---|
| `salary_assignment` | rata, al massimo un quinto | art. 5 DPR 180/1950 |
| `payment_delegation` | rata | artt. 69-70 DPR 180/1950 |
| `maintenance` | misura fissata dal giudice | art. 545 c. 3 c.p.c. |
| `tax`, `ordinary` | un quinto | art. 545 c. 4 c.p.c. |
| `tax_collection` | un decimo fino a 2.500 €, un settimo fino a 5.000, un quinto oltre | art. 72-ter DPR 602/1973; art. 171 D.Lgs. 33/2025 dal 2027 |
| `employer_advance` | rata, dal netto lasciato dalle altre trattenute | CCNL o accordo, art. 1252 c.c. |

`employer_advance` è un acconto o prestito del datore recuperato dalla busta paga, per esempio un acconto INAIL non rimborsato (Turismo art. 172 cc. 3-4) o un prestito (Terme art. 66). Si trattiene dopo i terzi, senza ridurre quanto spetta loro. Con `whole_at_end=True`, all'ultima esecuzione recupera tutto il residuo dal netto e dal TFR liquidato; altrimenti prende la rata e segnala `employer_advance_residual`. Il motore non restituisce imposte o contributi già versati sull'acconto.

La base è il netto dell'esecuzione prima di queste trattenute («valutato al netto di ritenute», artt. 2 e 5 DPR 180/1950), senza TFR liquidato e relativa tassazione separata. Il motore segue l'ordine di notifica: conserva gli importi delle trattenute precedenti e limita quelle successive secondo limiti propri e complessivi. Dopo ogni trattenuta, il totale non supera metà della base (art. 545 c. 5 c.p.c.; artt. 68 c. 2, 69 e 70 DPR 180/1950). Una cessione successiva a un pignoramento ha il limite di due quinti meno i pignoramenti (art. 68 c. 1). Arrotonda ogni limite per difetto al centesimo. Cessione, delegazione e mantenimento si trattengono solo sul cedolino ordinario del mese. I pignoramenti percentuali si applicano a ogni esecuzione salvo gli aggiustamenti, comprese mensilità aggiuntive e cessazione.

Esempi su un netto di 1.500,00 €:

- Pignoramento ordinario: 1.500,00 / 5 = 300,00 €.
- Cessione da 250 € notificata prima, poi pignoramento ordinario: 250,00 € e 300,00 €. Un mantenimento di 400 € notificato dopo riceve 750,00 - 550,00 = 200,00 €.
- Mantenimento di 400 € notificato prima, poi cessione di 250 €: la cessione riceve 2 x 300,00 - 400,00 = 200,00 €.
- Agente della riscossione: su 2.000,00 € trattiene 200,00 €; su 3.000,00 €, 428,57 €.

`foreign_service` attiva la trattenuta dello stipendio estero quando il contratto la prevede.
`foreign_iis_monthly` indica l'importo personale storico non pagato all'estero: riduce la retribuzione in contanti e l'imponibile IRPEF, ma resta nelle basi previdenziale e TFR.
`meal_voucher_count` dichiara quanti buoni pasto il dipendente ha ricevuto nel mese; se omesso o zero, non sono dovuti buoni né contributi.
`meal_voucher_cost` dichiara il costo unitario del buono per calcolare il contributo del dipendente.
`standard_meal_cost` dichiara il costo del pasto tipo, sopra il quale si calcola il contributo.
`BonusEvent.project_pay` identifica un compenso per progetti soggetto al limite annuo del contratto.
`project_paid_ytd` dichiara i compensi per progetti già pagati nello stesso anno.
Il limite per i compensi di progetto usa dodici mensilità tabellari del livello alla data della competenza, proporzionate all'orario part-time.

Ogni trattenuta crea `personal_withholding_{id}_{run}` su `PERSONAL_WITHHOLDINGS`, mai versato con F24. La decisione `personal_withholdings` registra base, limite di legge, regola e residuo prima e dopo. `cash.obligations.personal_withholdings` conserva un `WithheldToDate` per id con il totale trattenuto; il residuo è `total_due` meno quel totale. `close_tax_year` lo porta nell'anno seguente. Se la trattenuta viene da un'altra gestione paghe, passa in `total_due` solo il residuo.

Due pignoramenti dello stesso tipo, o due cessioni, condividono il limite del tipo nell'ordine di notifica: il limite aperto `personal_withholding_same_kind` segnala che le fonti esaminate non dicono come ripartirlo. All'ultima esecuzione il motore non trattiene nulla dal TFR per questi ordini: segnala `personal_withholding_residual` (`provisional`) con il TFR liquidato, benché le norme estendano le trattenute al TFR (art. 545 c. 4 c.p.c.; artt. 55 c. 2 e 43 c. 3 DPR 180/1950). Dopo la cessazione non riporta il residuo nello stato.

## Conti e versamenti F24 { #ledger-accounts-and-f24-remittance }

Il datore di lavoro versa le imposte trattenute e compensa i crediti pagati con F24, una riga per codice tributo. Ogni movimento nel libro contabile è non negativo e separato per conto. Leggi da qui le righe F24 dell'esecuzione:

| Conto | Cosa indica | Codice tributo |
|---|---|---|
| `ORDINARY_TAX` | IRPEF trattenuta prima delle compensazioni | 1001 |
| `ORDINARY_TAX` | IRPEF rinviata da un conguaglio precedente su richiesta scritta e interessi (`deferred_irpef_{year}_{run}`, `deferred_irpef_{year}_interest_{run}`) | 1066 |
| `TAX_REFUNDS` | IRPEF rimborsata al conguaglio | nessuno |
| `SURTAX` | addizionale regionale (`surtax_regional_balance_{year}_{run}`) | 3802 |
| `SURTAX` | saldo comunale (`surtax_municipal_balance_{year}_{run}`) | 3848 |
| `SURTAX` | acconto comunale (`surtax_municipal_advance_{year}_{run}`) | 3847 |
| `SURTAX` | addizionale non coperta in un'esecuzione precedente (`surtax_{run}`) | nessuno |
| `SURTAX_REFUNDS` | acconto comunale rimborsato al conguaglio | nessuno |
| `SUBSTITUTE_TAX` | PdR, rinnovo, notte, festivi e turni | 1053, 1075, 1076 |
| `SEPARATE_TAX` | arretrati, TFR | 1002, 1012 |
| `CREDITS` | trattamento integrativo e somma esente pagati | 1701, 1704 (colonna a credito) |
| `CREDIT_RECOVERIES` | somma esente recuperata | 1704 (colonna a debito) |
| `CREDIT_RECOVERIES` | trattamento integrativo recuperato e ulteriore detrazione di anni precedenti | nessuno |
| `CREDIT_RECOVERY_SHORTFALL` | recupero non coperto dal cedolino, restituito e riportato | nessuno |

Fonti: allegato 1 al provvedimento AdE del 31 gennaio 2025 (1001, 1002, 1012, 1053, 1701, 1704, 3802, 3847, 3848; gli ultimi due istituiti dalla risoluzione 368/E/2007); risoluzioni 35/E/2020 (1701), 6/E/2021 (1066), 9/E/2025 (1704, «importi a credito compensati» per il pagato e «importi a debito versati» per quanto «già erogata e poi recuperata»), 3/E/2026 (1075), 2/E/2026 (1076). I codici sono in `italian_payroll_engine.ledger.remittance.models`; ogni `LedgerEntry.remittance_code` contiene il proprio codice.

Se un codice non è verificato, il motore non lo inventa:

- l'addizionale riportata per insufficienza del cedolino non distingue i componenti;
- la risoluzione 35/E/2020 assegna 1701 solo ai crediti, non al trattamento integrativo recuperato dal lavoratore;
- l'ulteriore detrazione recuperata nell'anno fiscale successivo è IRPEF dell'anno precedente dopo il conguaglio;
- usa i codici nazionali, senza scegliere le varianti per Sicilia, Sardegna e Valle d'Aosta.

Se il netto non copre le addizionali, il motore trattiene prima il residuo precedente (riga senza codice `surtax_{run}`), poi regionale, saldo comunale e acconto comunale. Riporta il resto all'esecuzione seguente. Il residuo di un recupero credito non distingue il credito: un recupero somma esente con 1704 può quindi tornare in parte sulla riga senza codice dello stesso cedolino.

`PeriodResult.remittance_summary()` restituisce un `RemittanceLine` per conto e codice dell'esecuzione (conto, codice, colonna F24, importo). `YearResult.remittance_summary()` restituisce i totali annui. L'F24 segue il mese del pagamento: usa i riepiloghi delle singole esecuzioni per compilarlo.

La formula del netto usa il verso di ogni conto:

```text
period_net = CASH_EARNINGS + TFR_SETTLEMENT + CREDITS + TAX_REFUNDS
           + SURTAX_REFUNDS + CREDIT_RECOVERY_SHORTFALL - CREDIT_RECOVERIES
           - EMPLOYEE_CONTRIBUTIONS - BILATERAL_FUND_EMPLOYEE
           - PENSION_FUND_EMPLOYEE - EMPLOYEE_DEDUCTIONS
           - ORDINARY_TAX - SURTAX - SUBSTITUTE_TAX - SEPARATE_TAX
           - PERSONAL_WITHHOLDINGS
```

`credit_non_negative` rifiuta importi negativi sui conti dei crediti. `remittance_code_consistent` richiede un codice su ogni riga `ORDINARY_TAX`, `SEPARATE_TAX` e `CREDITS`, e rifiuta i codici non ammessi per il conto.

## Stato iniziale e saldi di un altro fornitore { #opening-state-and-balances-from-a-previous-provider }

Per sapere quali dati iniziali servono, come passare l'imponibile INPS degli altri rapporti e come importare i totali di un altro fornitore, leggi [stato iniziale e saldi importati](opening-state.md).
