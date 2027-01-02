# Decisioni sui crediti fiscali

Leggi queste decisioni per capire i crediti sul cedolino. Per esempio, un recupero del trattamento integrativo mostra le rate ancora dovute.

Quando le regole dell'anno prevedono il beneficio, ogni esecuzione registra in `result.decisions` due `CalculationDecision`: una per l'ulteriore detrazione (art. 1 c. 6 L. 207/2024) e una per il trattamento integrativo (art. 1 D.L. 3/2020). Le capacità sono `ulteriore_detrazione_lavoro` e `trattamento_integrativo`. La decisione è `final`: `amount` è il diritto **annuo**, anche 0; `reason_code` spiega il calcolo.

| Capacità | `reason_code` | Importo |
|---|---|---|
| `ulteriore_detrazione_lavoro` | `income_not_above_lower_threshold` | Zero |
| `ulteriore_detrazione_lavoro` | `full_amount` | Intero, proporzionato ai giorni lavorati |
| `ulteriore_detrazione_lavoro` | `tapered_amount` | Ridotto, proporzionato ai giorni lavorati |
| `ulteriore_detrazione_lavoro` | `income_above_upper_threshold` | Zero |
| `trattamento_integrativo` | `full_amount` | Intero fino a 15.000 € di reddito, se l'IRPEF supera la detrazione da lavoro |
| `trattamento_integrativo` | `irpef_not_above_work_deduction` | Zero fino a 15.000 € |
| `trattamento_integrativo` | `deductions_above_irpef` | Detrazioni meno IRPEF, entro il limite, fra 15.000 e 28.000 € |
| `trattamento_integrativo` | `deductions_not_above_irpef` | Zero fra 15.000 e 28.000 € |
| `trattamento_integrativo` | `income_above_upper_threshold` | Zero |

La decisione del trattamento indica anche `period_amount`, importo con segno pagato o recuperato sul cedolino, e `recovery_in_progress`, `true` durante un recupero rateale (art. 1 c. 3 D.L. 3/2020).

Se il cedolino recupera una parte, registra anche `trattamento_integrativo_recovery`, con importo negativo e una di queste ragioni: `overpayment_recovered`, `overpayment_recovery_opened`, `overpayment_recovered_at_termination`, `installment_posted`, `last_installment_posted`, `installment_posted_adjustment_run` o `settled_at_termination`.

Al conguaglio di fine anno o rapporto, e nelle rettifiche successive, il motore confronta il diritto annuo con quanto pagato, al netto delle rate già recuperate. Un piano aperto su una proiezione infrannuale continua solo se il residuo coincide con l'eccedenza ancora pagata. Altrimenti si chiude: il conguaglio paga il credito dovuto o apre un nuovo recupero.

## Retribuzione soggetta a imposta sostitutiva { #pay-under-a-substitute-tax }

Escludi questa retribuzione dalle soglie del reddito ordinario e dalle detrazioni (art. 3 c. 3 lett. a TUIR). C'è un'eccezione: per il trattamento integrativo sotto 15.000 €, includila nel confronto fra imposta lorda e detrazione da lavoro, su entrambi i lati. L'Agenzia delle Entrate vuole evitare che un aumento tassato al 5% faccia perdere 1.200 € annui. Gli altri redditi dichiarati dal lavoratore contano nelle soglie, ma non nei due lati del confronto (circolare 730/2026 par. 8.2.3.3).

| Verifica | Incrementi rinnovo 5% | Notte, festivi, turni 15% | Premio di risultato | Fonte |
|---|---|---|---|---|
| Trattamento integrativo: imposta lorda oltre detrazione da lavoro, fino a 15.000 € | Dentro, su entrambi i lati | Dentro, su entrambi i lati | Dentro, su entrambi i lati | Circ. 2/E/2026 pp. 7 e 12; 29/E/2020 par. 1; 28/E/2016 par. 1.5; circolare liquidazione 730/2026 par. 8.2.3.3 |
| Trattamento integrativo: soglie 15.000 e 28.000 € | Fuori | Fuori | Fuori | Art. 3 TUIR; circ. 28/E/2016 par. 1.5; circolare 730/2026 par. 8.2.3.2 |
| Trattamento integrativo oltre 15.000 €: detrazioni inferiori all'imposta lorda | Fuori | Fuori | Fuori | Circolare 730/2026 par. 8.2.6.2 (`Rigo 16`, imposta ordinaria) |
| Somma esente: soglia 20.000 € | Fuori | Fuori | Fuori | Art. 3 TUIR; circolare 730/2026 par. 8.3.2 e 19.33 |
| Ulteriore detrazione: 20.000, 32.000 e 40.000 € | Fuori | Fuori | Fuori | Stesse fonti; circ. 2/E/2026 p. 7 |
| Detrazioni artt. 12 e 13 TUIR | Fuori | Fuori | Fuori | Circ. 2/E/2026 p. 7; circ. 28/E/2016 par. 1.5 |
| Addizionali regionali e comunali | Fuori | Fuori | Fuori | Art. 1 cc. 7 e 10 L. 199/2025; art. 50 c. 2 D.Lgs. 446/1997; art. 1 c. 4 D.Lgs. 360/1998 |

La circolare di liquidazione tratta i redditi 2025, quando solo il premio di risultato rientrava nei tre casi. Le circolari 2026 estendono lo stesso trattamento agli altri due. Il trattamento integrativo speciale del turismo (art. 1 c. 18 L. 199/2025) non è un'imposta sostitutiva: non concorre al reddito e resta fuori da tutte le verifiche.

Per controllare il confronto, leggi `substitute_income`, `tested_irpef_gross` e `tested_work_deduction` accanto a `irpef_gross` e `work_deduction`. Lo stato conserva separatamente la retribuzione già tassata in `cash.earnings.renewal_taxed`, `cash.earnings.nurse_overtime_taxed`, `cash.work_time_regime.used` e `cash.fringe.pdr`. Se importi lo stato da un altro fornitore, indica i primi due valori in `OpeningBalances.renewal_taxed` e `OpeningBalances.nurse_overtime_taxed`.

Nessuna fonte chiarisce se la percentuale della somma esente (7,1%, 5,3% o 4,8%) si applichi anche alla retribuzione con imposta sostitutiva. L'art. 1 c. 4 L. 207/2024 dice «reddito di lavoro dipendente del contribuente». Il motore la esclude. Per gli impatriati, caso diverso, la circ. 4/E/2025 par. 1.2 applica la percentuale alla sola quota imponibile. Se inclusa, la retribuzione aumenterebbe la somma esente della percentuale: 90,72 € annui per 1.890 € di incrementi al 4,8%.

## Ulteriore detrazione: riconoscimento e recupero { #ulteriore-detrazione-recognized-and-recovered }

Il datore riconosce automaticamente la detrazione dell'art. 1 c. 6 L. 207/2024 sulla retribuzione e ne verifica la spettanza al conguaglio (c. 7). Se deve recuperare più di 60 €, usa dieci rate uguali dal primo cedolino interessato dal conguaglio.

La detrazione abbassa l'IRPEF trattenuta: il beneficio riconosciuto è la differenza rispetto alla trattenuta senza detrazione. Prima del conguaglio matura in `state.cash.ulteriore_detrazione` (`CreditAccount`). Il motore non la recupera prima: un premio che supera la fascia interrompe solo i benefici successivi. Al conguaglio trova quanto già riconosciuto ma non dovuto.

Nell'ultimo cedolino soggetto a trattenuta:

1. Il conto si allinea al diritto annuo. Il motore compensa l'eccedenza con la somma esente pagata sul cedolino, o una somma esente indebita con la detrazione riconosciuta (circ. AdE 4/E/2025 par. 1.2, pp. 17-18). Sul cedolino entrambi gli importi restano interi; solo il residuo si rinvia.
2. Fino a 60 € di residuo, recupera tutto nell'IRPEF del conguaglio. La soglia considera insieme i due crediti: 40 € dell'uno e 50 € dell'altro, entrambi indebiti, vanno rateizzati.
3. Oltre 60 €, l'IRPEF del conguaglio include la prima di dieci rate uguali. Le nove rimanenti formano un obbligo `ulteriore_detrazione_lavoro`. Le rettifiche dell'anno e le esecuzioni dell'anno fiscale seguente, dalla prima, registrano la riga `ulteriore_detrazione_lavoro_recovery_{N}_{run_id}` nel conto `CREDIT_RECOVERIES`. La riga recupera IRPEF dell'anno N dopo il conguaglio; non è stato verificato un codice tributo.
4. Le nove rate non superano l'IRPEF netta annua, escluse le addizionali. Manca una fonte per questo caso: il motore presume che il sostituto non recuperi più IRPEF di quanta ne abbia trattenuta. Un anno di lunga malattia con imposta nulla non rinvia nulla.

La decisione `ulteriore_detrazione_lavoro_recovery` ha ragione `overpayment_recovered`, `overpayment_recovery_opened` o `overpayment_recovered_at_termination`. L'importo è l'eccedenza negativa; `inputs["deferred"]` indica la parte rateizzata, `inputs["compensated"]` quella compensata con la somma esente. L'invariante `irpef_annual_reconciliation` conta nell'IRPEF trattenuta anche le rate rinviate.

Ogni mese la detrazione segue i giorni del periodo retribuito, come la detrazione dell'art. 13 (art. 23 c. 2 lett. a DPR 600/1973; c. 6: proporzione al periodo di lavoro): l'importo annuo si moltiplica per i giorni del mese e si divide per i giorni lavorati nell'anno. Tredicesima e quattordicesima non prendono detrazione (lett. b).

Esempio: Metalmeccanico C3 a 33 ore su 40 nel 2026, imponibile previsto circa 20.950 €.

- Dodici mesi riconoscono 1.000 € per i rispettivi giorni su 365: 84,93 € per 31 giorni, 82,19 € per 30, 76,71 € a febbraio. Prima del conguaglio sono 999,98 €.
- Con 144 ore di assenza sulla tredicesima, l'imponibile finale è 19.829,55 €: la detrazione non spetta, ma spettano 951,82 € di somma esente (4,8%). Il conguaglio paga 951,82 € e recupera 999,98 €. La differenza di 48,16 € non supera 60 €, quindi non ci sono rate.
- A tempo pieno, con premio di 20.000 €, il reddito arriva a 44.113,10 €: nessuna somma esente, recupero di 100,00 € al conguaglio e nove rate per 899,98 € rinviate al 2027.

Se il rapporto finisce nell'anno fiscale, dopo il conguaglio di cessazione non ci sono altri cedolini. Il motore recupera subito l'intera eccedenza nell'IRPEF (`overpayment_recovered_at_termination`); se la retribuzione non basta, lascia un debito al lavoratore. Vedi [Retribuzione insufficiente per l'imposta](fiscal-shortfall.md#pay-that-does-not-cover-the-tax).

La circ. AdE 4/E/2025 par. 1.2 richiede il recupero in unica soluzione alla cessazione, qualunque sia l'importo. Vale anche per somma esente, trattamento integrativo (circ. 29/E/2020 par. 6) e piani ancora aperti dell'anno o di anni precedenti: [Stato delle elaborazioni](payroll-credit-recovery.md#recovery-at-the-end-of-the-employment).

Una rettifica dell'anno N successiva al conguaglio registra la rata seguente. Ricalcola il saldo cumulato e trattiene quanto resta al netto delle rate ancora rinviate (`installment_posted_adjustment_run`). Se il saldo scende sotto quel residuo, chiude il piano e conguaglia l'anno (`recovery_absorbed_by_conguaglio`). Per le altre decisioni, vedi [Leggere una decisione](trace-a-line.md#reading-a-decision).
