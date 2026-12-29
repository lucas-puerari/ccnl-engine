# Eventi con tassazione propria { #events-with-their-own-tax }

Usa questa pagina quando un evento ha regole fiscali diverse dalla busta paga ordinaria: fringe benefit, arretrati, acconti TFR e casi agricoli. Per gli altri eventi leggi [Assenze e cessazione](work-rules-events.md).

## Fringe benefit { #fringe-benefits }

Dal 2025 al 2027 beni e servizi sono esenti da IRPEF e INPS fino a 1.000 € annui. Il limite è 2.000 € se il lavoratore dichiara al datore i codici fiscali dei figli nelle condizioni dell'art. 12 c. 2 TUIR (L. 207/2024 art. 1 cc. 390-391, in deroga all'art. 51 c. 3 TUIR).

Passa ogni figlio, anche minorenne, come `Dependent` in `PeriodFacts.family_composition` dopo la dichiarazione. Conta se il suo periodo di carico tocca l'anno fiscale e `own_income` non supera 2.840,51 €, oppure 4.000 € se compie al massimo 24 anni nell'anno. Non valgono i requisiti di età e residenza della detrazione dell'art. 12. Se manca la composizione familiare, oppure `own_income` è `None` e nessun altro figlio rientra nel limite, il motore usa 1.000 €. Se usare 2.000 € cambierebbe l'imposta, la decisione è `provisional`, con problema `incomplete` `fringe_threshold_undetermined` (`fact="own_income"` se la composizione è presente). Il calcolo non è liquidabile.

La soglia funziona tutto o niente (AdE circ. 4/E del 16 maggio 2025, par. 2.7). Fino alla soglia l'intero importo è esente; superata la soglia è imponibile tutto il totale annuo. Passa lo stato di chiusura di ogni calcolo al successivo: il totale è in `opening_state.cash.fringe`. Se versi 600 € a febbraio e 600 € a marzo, a marzo diventano imponibili 1.200 €; altri 300 € ad aprile sono imponibili da soli.

Ogni `FringeEvent` produce:

| Dove | Campi e significato |
|---|---|
| `FringeBenefitItem` | `threshold_annual`: soglia; `ytd_total`: totale annuo incluso il benefit; `taxable_amount`: imponibile, anche maggiore di `amount` nell'evento che supera la soglia. |
| `result.decisions`, decisione `fringe_benefit` | Motivo `within_threshold`, `above_threshold` o `above_threshold_retroactive`; riporta soglia, condizione dei figli, totali annui, `retroactive_amount` e imponibile come `amount`. |

## Regimi a imposta sostitutiva { #substitute-tax-regimes }

Passa reddito da lavoro dell'anno precedente e rinunce scritte una sola volta in `PriorYearTaxFacts`, non nei singoli eventi. Indica il settore in `Employment` e l'attività del datore in `EmployerProfile`. Se un dato manca, si applica la tassazione ordinaria; per maggiorazioni notturne, festive e di turno e aumenti da rinnovo il risultato è provvisorio. Per un aumento da rinnovo usa `BonusEvent` con `kind="contract_renewal"` e data di firma in `agreement_signed_on`. Vedi [Regimi a imposta sostitutiva](substitute-tax-regimes.md).

## Arretrati da rinnovo { #renewal-arrears }

`ReinstatementBackpayEvent.event_date` indica il giorno del pagamento.
`first_day` indica il primo giorno non lavorato.
`last_day` indica l'ultimo giorno non lavorato.
`already_paid` sottrae le somme già corrisposte, se note.
`separate_tax_rate` indica l'aliquota degli arretrati di anni precedenti, se nota.
`unused_deductions` indica le detrazioni non utilizzate, se note.
Le mensilità reintegrate seguono il rapporto di orario parziale della richiesta e le detrazioni dichiarate si consumano una sola volta sui mesi tassati separatamente.

L'art. 17 c. 1 lett. b TUIR tassa separatamente gli arretrati di anni precedenti dovuti a un accordo collettivo. Passa `separate_tax_rate` oppure `PriorYearTaxFacts.net_income_biennio`: l'art. 21 c. 1 TUIR applica l'aliquota media degli scaglioni dell'anno fiscale a metà del reddito complessivo netto dei due anni precedenti. Se un anno non ha reddito si usa metà dell'altro; se non ne ha nessuno si usa il primo scaglione (c. 3). Le detrazioni non usate negli anni degli arretrati riducono l'imposta (art. 21 c. 4): dichiarale in `ArrearsEvent.unused_deductions`, oppure, per l'una tantum pagata dal motore, in `PriorYearTaxFacts.arrears_unused_deductions`. Se mancano, nessuna riduzione e blocco `arrears_unused_deductions_unknown` con `missing_fact unused_deductions`. Se mancano sia l'aliquota sia il reddito biennale, niente calcolo dell'imposta separata: problema `arrears_separate_rate_unknown` e blocco `missing_fact net_income_biennio`.

Confronta `reference_period` con l'anno fiscale del calcolo: dicembre pagato entro il 12 gennaio appartiene al suo anno.

| `reference_period` | Trattamento | Decisione `contract_renewal_arrears` |
|---|---|---|
| Un anno fiscale anteriore a quello del calcolo | Separata: `(amount - INPS) x rate` su `separate_tax` (codice 1002) | `separate_taxation`, definitiva |
| Anno fiscale del calcolo | IRPEF ordinaria del periodo, senza usare l'aliquota separata | `ordinary_taxation`, definitiva |
| `None` | Simulazione separata; problema `arrears_reference_period_unknown`, blocco `missing_fact reference_period` | `reference_period_unknown`, `incomplete` |
| Un anno fiscale posteriore a quello del calcolo | `InvalidInputError` | |

Gli arretrati entrano sempre nell'imponibile INPS. I contributi a carico del lavoratore relativi agli arretrati tassati separatamente riducono quel solo imponibile, non quello ordinario (art. 51 c. 2 lett. a TUIR; [istruzioni CU 2026](https://www.agenziaentrate.gov.it/portale/documents/20143/9602395/CU_istr_2026_agg+24+02.pdf/4184818b-05a3-acce-5956-70811c7d2233), punti 511-516, p. 43). Il motore ripartisce i contributi in proporzione agli imponibili INPS di arretrati e altre retribuzioni, compresi adeguamento al minimale, IVS aggiuntiva dell'1% e massimale. La decisione registra `employee_inps` e `taxable`. Se il datore non è sostituto d'imposta, non trattiene nulla (`not_withholding_agent`) e non deve indicare l'aliquota.

Gli arretrati entrano anche nella base TFR dell'anno di pagamento: l'art. 2120 c. 2 c.c. include le somme non occasionali, salvo diversa previsione del CCNL. Per voci escluse dal CCNL, come straordinari, indennità di trasferta o una tantum, indica `in_tfr_base=False`. Se la somma contiene entrambe le categorie, crea due eventi. L'una tantum pagata direttamente dal motore resta esclusa.

---

## Acconto TFR durante il rapporto { #tfr-advance-during-the-employment }

Usa `TfrAdvanceEvent(event_date, amount)` per pagare un acconto TFR nel periodo. Il motore lo paga per intero, fuori dagli imponibili INPS e TFR, e lo detrae dal TFR finale (art. 2120 c. 9 c.c.). `PeriodState.accrual.tfr_quotas` conserva anno e giorno in `TfrQuotaYtd.advances`. Nell'anno il conguaglio lo sottrae; dall'anno seguente passa `TfrFundBalance.amount` già al netto, per non sottrarlo due volte.

Il TFR maturato comprende il fondo dell'anno precedente e le quote dell'anno, inclusa quella del periodo, meno gli acconti dell'anno; non comprende la rivalutazione dell'anno. Il fondo che copre l'acconto si rivaluta solo fino al pagamento, con l'aliquota di un rapporto cessato quel giorno: una frazione di almeno 15 giorni conta come mese. `tfr_revaluation` mostra `advances_of_year`, `fund_left` e `revaluation_of_advances`. Due acconti si fermano ciascuno al proprio mese. La parte oltre il fondo usa quote dell'anno, non rivalutate.

| Caso | Risultato |
|---|---|
| Entro la clausola `work_rules.tfr_advance` del CCNL | Pagato: `tfr_advance_paid` |
| Oltre la quota del CCNL o secondo acconto annuo | Pagato con avviso non bloccante `tfr_advance_above_share` o `tfr_advance_second_of_year`: la clausola limita ciò che il lavoratore può esigere |
| Oltre il TFR maturato o dopo il calcolo di dicembre che rivaluta il fondo | `InvalidInputError` |
| Fondo, quote o periodo di lavoro ignoti | Pagato come dichiarato, senza verifica, con blocco |
| Acconti non verificati superiori al TFR dell'intero rapporto | Conguaglio non calcolato: `advances_above_tfr` |
| Rivalutazioni o acconti precedenti ignoti, assunzione prima del 2001 o anno senza regole (dal 2027) | Pagato senza trattenuta fiscale, con blocco `tfr_advance_tax_...` |

Se il datore è sostituto d'imposta, tassa l'acconto separatamente (art. 19 c. 4 TUIR, decisione `tfr_advance_taxed`, conto `separate_tax`). Usa l'aliquota media del TFR maturato fino al mese, inclusi gli acconti precedenti ed escluse le rivalutazioni già tassate; la applica a tutti gli acconti e sottrae le imposte già trattenute. L'acconto è tassato senza la sua quota di rivalutazioni e senza detrazioni (Agenzia delle Entrate circ. 29/E del 20 marzo 2001, par. 1.1.4-1.1.5). `TfrAdvancePaid.taxable` e `tax` conservano i valori per il conguaglio finale.

Senza `amount`, l'evento paga la quota maturata nel periodo solo se il CCNL prevede il TFR mensile del lavoratore stagionale a tempo determinato (`work_rules.monthly_tfr`: operai agricoli, art. 58 e Allegato 14). Un altro contratto o CCNL dà `InvalidInputError`; se non dichiari la stagionalità, ricevi `tfr_monthly_seasonal_only`. La quota non entra nell'imponibile INPS né nel Fondo di Tesoreria (messaggio INPS 1493 del 5 maggio 2026, par. 2.2).

## Giornate CISOA dell'operaio agricolo { #days-of-cisoa-of-a-farm-worker }

Per `WeatherStopEvent` e regola `farm_stop` (operai agricoli art. 64), ogni giornata intera riduce il mese di un ventiseiesimo. Il datore anticipa l'80% della paga giornaliera con i ratei delle mensilità aggiuntive, meno il 5,84%, senza massimale (L. 457/1972, D.Lgs. 148/2015 art. 18 c. 2). Aggiunge all'imponibile INPS il 10% della paga contrattuale, scatti inclusi. Il limite è 90 giorni annui: se `days_in_year` manca quando potresti superarlo, c'è `missing_fact`. `other_cause` indica una sospensione non meteorologica. Da luglio a dicembre 2026, per maltempo paga INPS, anche per tempi determinati e mezze giornate (messaggio INPS 2418/2026): il motore registra solo il 10%. INPS calcola l'80% sulla paga del mese precedente, `daily_pay_before` (media giornaliera senza ratei). Se manca, usa il mese corrente; nel mese di una nuova tabella segnala `missing_fact` `farm_stop_pay_before_unknown`.

## Infortunio del florovivaista { #injury-of-a-florovivaista }

Con `injury_rules.february_wage` (operai florovivaisti art. 62), l'integrazione porta l'indennità INAIL alla paga contrattuale giornaliera del 1 febbraio dell'anno: minimo, elemento provinciale e scatti di quel giorno divisi per 26. Puoi sostituirla con `WorkInjuryEvent.contractual_wage_by_year`. Se l'elemento provinciale decorre dopo, il motore usa la paga del mese e segnala `missing_fact` `injury_reference_wage_unknown`.

Se una cassa extra legem provinciale paga le integrazioni dell'art. 62 ai lavoratori delle imprese associate, imposta `EmployerProfile.extra_legem_fund_member` a true: il datore non paga né l'integrazione per infortunio né il 25% per malattia. Se il dato manca, paga il datore.

Per un tempo determinato, `injury_rules.fixed_term` dà l'integrazione dal giorno 31 del rapporto, fino a 45 giorni per anno solare. Indica gli eventuali giorni di infortuni precedenti in `top_up_days_in_year`; se mancano, il motore ne conta zero e segnala `missing_fact` `injury_top_up_days_unknown` quando si potrebbe superare 45. La clausola richiede trenta giorni consecutivi di lavoro: se paghi l'integrazione, o il 25% per malattia, prima di cinque settimane dall'assunzione, ricevi `continuous_work_assumed`.

## TFR di notti e festivi abituali dell'operaio agricolo { #tfr-of-the-regular-nights-and-holidays-of-a-farm-worker }

Per operai agricoli a tempo determinato, art. 58, il TFR è il 10% della paga per ore di lavoro non ordinario non occasionali e l'8,63% per le altre. Lo straordinario `non_occasional` usa il 10%. Le ore ordinarie notturne o festive `regular`, e le notti di turno salvo indicazione di occasionalità, aggiungono la differenza dell'1,37%. A queste aliquote, superiori alla quota di legge, non si sottrae lo 0,50% della L. 297/1982 art. 3 previsto per i lavoratori a tempo indeterminato.

## Indennità scolastiche, rischio e rimborso chilometrico { #education-risk-and-mileage }

`Employment.roles={"radiation_continuous"}` indica esposizione continua: l'indennità mensile è EUR 103,29.

`Employment.roles={"radiation_partial"}` indica esposizione parziale: l'indennità mensile è EUR 25,82, non cumulabile con quella continua.

`Employment.roles={"school_2023_24_teacher_eligible"}` chiede in questa esecuzione l'una tantum di EUR 111,70 per il servizio pregresso idoneo da docente.

`Employment.roles={"school_2023_24_other_staff_eligible"}` chiede in questa esecuzione l'una tantum di EUR 270,70 per il servizio pregresso idoneo del personale ATA.

`UnaTantumInstallment.paid_in=None` lascia al chiamante la scelta del mese tramite il ruolo richiesto, senza inventare una data.

`TravelAllowanceEvent.mileage_reimbursement` indica il rimborso chilometrico totale approvato dal datore, per esempio EUR 42 su 70 km, senza presumere una tariffa.

Il rimborso chilometrico documentato è esente da imposte e contributi, dentro e fuori il comune (art. 51 c. 5 TUIR come modificato dal D.Lgs. 192/2024, in vigore dal 2025).

`FineCap.derived_annual_hours=324` ricava un tetto di multa di EUR 421,52 da quattro ore della retribuzione mensile di EUR 2.845,25, senza modificare il divisore dello straordinario.
