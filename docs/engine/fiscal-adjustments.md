# Rettifiche fiscali e imponibili contributivi

Usa questa guida per indicare i dati fiscali che cambiano il conguaglio. Se hai una CU di un altro datore, indica il reddito sia in `other_employment_income` sia in `prior_employers`.

## Rettifiche { #adjustments }

### Liquidazione del 730-4 { #settlement-of-the-730-4-statement }

Il datore di lavoro liquida il 730 in busta paga (art. 19 DM 164/1999, istruzioni 730/2026 per il sostituto). Passa ogni dichiarazione in `Employment.tax_returns` come `Form730Settlement`: data di ricezione, righe `Form730Line` e numero di rate richieste, da 1 a 6. Le righe indicano saldo IRPEF, primo e secondo acconto, addizionale regionale, saldo e acconto comunale. Un importo positivo è una trattenuta, uno negativo un rimborso. Il motore usa gli importi della dichiarazione, non li ricalcola.

| Quando | Regola |
|---|---|
| Prima busta paga ordinaria del mese successivo alla ricezione | Liquida il 730 per prima. Non trattiene né rimborsa una riga di 12 € o meno. |
| Rimborso | Lo paga per intero nella prima busta paga e il datore lo compensa (`CREDITS`, codici 1631, 3796, 3797). Il motore vede un solo lavoratore, non le trattenute degli altri dipendenti compensabili dal datore (art. 19 c. 2). |
| Saldi e primi acconti | Li divide nelle rate richieste, fino a novembre. Ogni rata dopo la prima aggiunge lo 0,33% per mese di rinvio (codici 4731, 4730, 3803, 3846, 3845; interessi 1630, 3790, 3795). Il secondo acconto è intero a novembre. |
| Busta paga insufficiente dopo le altre voci | Riporta il debito alla busta successiva dell'anno con interesse mensile dello 0,4% (art. 19 c. 1, istruzioni p. 173). Comunica al lavoratore il residuo di dicembre in `form730_debt_unrecovered` (c. 5). |

Questi importi liquidano la dichiarazione, non sono trattenute sul reddito della busta corrente. Restano fuori dall'IRPEF e dalle addizionali trattenute nell'anno e dai controlli di continuità. `EmploymentObligations.form730` conserva le rate residue (schema di stato 18). Ogni elaborazione che liquida un importo registra la decisione `fiscal_adjustment`, con trattenuto, rimborsato e residuo.

### Rapporti di lavoro precedenti nel conguaglio { #earlier-employments-of-the-year-at-the-conguaglio }

Se il lavoratore lo chiede e consegna le altre CU, passa un `PriorEmployerIncome` per ciascuna in `CurrentYearTaxFacts.prior_employers` (art. 23 c. 4 DPR 600/1973). Indica il periodo `EmploymentSpell`, l'imponibile, l'IRPEF trattenuta e il trattamento integrativo pagato. Includi lo stesso imponibile in `other_employment_income`: il conguaglio lo sposta da quel conto al reddito di questo rapporto senza contarlo due volte nel reddito complessivo.

Il motore calcola imposta lorda e detrazioni sul totale. Conta i giorni dell'art. 13 sull'unione dei periodi, senza duplicare i giorni sovrapposti. Somma IRPEF e trattamento integrativo già pagati ai rispettivi totali dell'anno. Calcola le addizionali regionali e comunali sul reddito totale e considera le trattenute precedenti per addizionale regionale, acconto e saldo comunale (punti 546-548 della CU). Registra la decisione finale `additional_irpef_base` con il reddito. Anche un pagamento successivo che rifà il conguaglio acquisisce le trattenute una sola volta.

La somma esente pagata dagli altri datori (punto 725 della CU) entra nel conto annuale: il conguaglio recupera quella non dovuta sul totale. Non serve indicare l'ulteriore detrazione: il motore la calcola sul totale e quella già riconosciuta è compresa nell'IRPEF trattenuta dagli altri datori.

Esempio: i 3.000 € della CU vanno in entrambi i campi, ma nel totale contano una volta.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts, EmploymentSpell, IncomeEstimateQuality,
)
from italian_payroll_engine.irpef.prior.inputs import PriorEmployerIncome

zero = Decimal(0)
current_year = CurrentYearTaxFacts(
    tax_year=2026,
    other_employment_income=Decimal(3000),
    other_employment_inps_base=Decimal(3000),
    other_income=zero,
    main_dwelling_income=zero,
    exempt_regime_income=zero,
    estimated_on=date(2026, 12, 1),
    quality=IncomeEstimateQuality.CERTIFIED,
    prior_employers=(
        PriorEmployerIncome(
            spell=EmploymentSpell(date(2026, 1, 1), date(2026, 2, 28), False),
            taxable=Decimal(3000),
            irpef_withheld=Decimal(500),
            trattamento_paid=zero,
            regional_surtax_withheld=zero,
            municipal_advance_withheld=zero,
            municipal_surtax_withheld=zero,
            somma_esente_paid=zero,
        ),
    ),
)
```

### Detrazioni dell'art. 15 al conguaglio { #art-15-deductions-at-the-conguaglio }

Nel conguaglio indica in `CurrentYearTaxFacts.art15_expenses` una voce `Art15Expense` per ogni spesa `Art15Kind` trattenuta dal datore o pagata in base a un accordo collettivo o aziendale (art. 23 c. 3 DPR 600/1973). La detrazione è del 19% secondo le istruzioni AdE 730/2026. La pagina Normattiva riporta invece 22% per tutte le date dal 2004, senza un atto di modifica.

| Spesa | Limite |
|---|---|
| Medica, lett. c | Solo la parte oltre la franchigia di 129,11 €. Nessuna riduzione per reddito. |
| Premi, lett. f | Fino a 530 € per morte o invalidità permanente almeno del 5%; fino a 750 € per coperture di persone con disabilità grave; fino a 1.291,14 € per non autosufficienza, al netto dei premi precedenti. Spettano per intero fino a 120.000 € di reddito complessivo, poi si riducono con `(240,000 - reddito) / 120,000` (c. 3-bis). |

L'art. 16-ter limita le spese sopra 75.000 € di reddito, ma esclude quelle mediche. Il suo limite minimo di 4.000 € supera il massimo della lett. f: qui non interviene. La detrazione riduce l'IRPEF netta nel conguaglio, nel componente e nella decisione finale `art15_deductions`. Le elaborazioni precedenti non la applicano.

### Credito per imposte estere al conguaglio { #foreign-tax-credit-at-the-conguaglio }

Se il reddito dipendente comprende somme prodotte all'estero, il sostituto applica al conguaglio il credito dell'art. 165 TUIR (art. 23 c. 3 DPR 600/1973; art. 33 c. 4 D.Lgs. 33/2025 dal 2027). Vale per imposte estere pagate definitivamente, entro l'imposta italiana relativa a quel reddito. Si calcola separatamente per ogni Stato.

Passa `PriorYearTaxFacts.foreign_taxes`: una voce `ForeignTaxPaid(country, income, tax)` per Stato. `income` è il reddito estero incluso nell'imponibile italiano dell'anno, cioè la retribuzione convenzionale quando si applica l'art. 51 c. 8-bis TUIR. `tax` è l'imposta definitiva entro l'aliquota convenzionale. Se il reddito entra nell'imponibile solo in parte, passa l'imposta già ridotta ai sensi dell'art. 165 c. 10 TUIR (circ. AdE 9/E/2015 par. 5). Due voci dello stesso Stato sono rifiutate.

Solo al conguaglio, nell'ultima trattenuta utile o nell'ultima elaborazione del rapporto, il motore calcola per Stato:

    quota  = imposta lorda × min(1, income / taxable income)   (al centesimo)
    credit = min(imposta estera, quota)

Prima del conguaglio applica solo le detrazioni degli artt. 12 e 13 (art. 23 c. 2). La somma dei crediti non supera l'imposta netta (art. 165 c. 1 TUIR; circ. AdE 9/E/2015 par. 3.1, LIMITE 1 e LIMITE 2). La quota usa l'imposta lorda e un rapporto massimo di 1, come nelle istruzioni Redditi PF 2026, fascicolo 3, quadro CE, sezione I-A. Poiché il sostituto conosce solo il reddito che paga, usa come reddito complessivo l'imponibile annuo del conguaglio. Il componente `foreign_tax_credit` riduce l'IRPEF netta annua. La decisione `foreign_tax_credit` registra per Stato reddito, imposta, quota e credito; la ragione è `credit_applied` oppure `limited_to_net_tax`.

Esempio: Metalmeccanico C3 nel 2026, 10.000 € prodotti in Francia, 500 € d'imposta francese. Imponibile 25.779,81 €, imposta lorda al 23% pari a 5.929,36 €; quota `5,929.36 × 10,000 / 25,779.81 = 2,300.00`, credito 500 €. IRPEF annua: 2.751,23 € meno 500 €, cioè 2.251,23 €. Se tutto il reddito è tassato in Francia per 20.000 €, la quota copre l'intera imposta lorda e il credito l'imposta netta: non sono dovute IRPEF né addizionali e il conguaglio rimborsa il trattenuto.

Per redditi esteri tassati in Italia in anni precedenti, passa `earlier` come `EarlierYearTax` (art. 165 c. 7 TUIR; art. 23 ammette anche periodi d'imposta precedenti). Indica anno e dati certificati dalla CU: imposta lorda (punto 361), netta (punto 375), reddito complessivo, credito già usato (punto 376). La quota usa l'imposta lorda di quell'anno e il rapporto fra reddito estero e reddito dell'anno. Il credito non supera l'imposta estera né l'imposta netta dell'anno meno il credito già usato. Si sottrae all'imposta del conguaglio insieme agli altri crediti (circ. AdE 9/E/2015 par. 3.3). È ammessa una voce per Stato e anno. Restano alla dichiarazione il riporto dell'eccedenza di imposta estera (art. 165 c. 6) e il credito oltre l'imposta netta (art. 11 c. 4 TUIR).

## Datori senza ruolo di sostituto d'imposta { #employers-that-are-not-withholding-agents }

Le regole fiscali sopra richiedono un datore sostituto d'imposta. Il datore domestico non lo è (art. 23 c. 1 DPR 600/1973; art. 33 c. 1 D.Lgs. 33/2025 dal 2027). Per i CCNL domestici il motore non trattiene IRPEF o addizionali, non fa conguagli, non paga trattamento integrativo, somma esente o ulteriore detrazione e non applica imposte sostitutive. Ciascuna funzione registra `not_withholding_agent`. Vedi [Lavoro domestico](domestic-work.md#no-withholding-on-the-payslip).

## Detrazioni per familiari (art. 12 TUIR) { #family-deductions-art-12-tuir }

Per calcolare le detrazioni familiari, passa i familiari e il reddito dell'anno. L'art. 12 TUIR, testo vigente consultato su [Normattiva](https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:decreto.del.presidente.della.repubblica:1986-12-22;917~art12!vig=) il 3 ottobre 2026, usa il **reddito complessivo**: reddito di lavoro proiettato nell'anno più i redditi di `CurrentYearTaxFacts` (altri datori e altri redditi), meno il reddito dell'abitazione principale (c. 4-bis). Importi, limiti e fonti sono in `family/<year>.json`.

| Familiare | Importo annuo; R è il reddito complessivo |
|---|---|
| Coniuge, lett. a | `800 − 110 × R/15,000` fino a 15.000 €; 690 € fino a 40.000 €; `690 × (80,000 − R)/40,000` fino a 80.000 € |
| Aumento coniuge, lett. b | +10 € oltre 29.000 € fino a 29.200 €; +20 € fino a 34.700 €; +30 € fino a 35.000 €; +20 € fino a 35.100 €; +10 € fino a 35.200 € |
| Figlio, lett. c | `950 × (C − R)/C`, C = 95.000 € più 15.000 € per ogni figlio avente diritto dopo il primo; da 21 a 29 anni, da 30 solo con disabilità (art. 3 L. 104/1992) |
| Ascendente, lett. d | `750 × (80,000 − R)/80,000`, solo se convive con il lavoratore |

- **Rapporti, c. 4:** tronca ogni rapporto a quattro decimali prima di moltiplicarlo. Se è zero o negativo non spetta la detrazione; per figli e ascendenti non spetta neppure con rapporto pari a uno (nessun reddito).
- **Mesi, c. 3:** conta sia il mese iniziale sia quello finale. `Dependent.dependent_from` e `dependent_until` delimitano la condizione (matrimonio, separazione, convivenza); per i figli conta dal mese dei 21 anni al mese dei 30. Moltiplica l'importo annuo per mesi su dodici e per `allocation_pct`, poi arrotonda una sola volta al centesimo.
- **Reddito proprio, c. 2:** massimo 2.840,51 €, oppure 4.000 € per il figlio che compie al massimo 24 anni nell'anno; vale per tutto l'anno secondo le istruzioni 730 dell'Agenzia delle Entrate.
- **Genitore solo, lett. c, ultimo periodo:** con `FamilyComposition.sole_parent`, il figlio maggiore avente diritto prende la detrazione per coniuge se più alta.

Dichiara le condizioni in `Dependent`: il motore non può verificarle. `None` significa sconosciuto, non soddisfatto.

| Campo | Per chi | Cosa indica e quando serve |
|---|---|---|
| `own_income` | Ogni familiare | Il limite di reddito proprio del c. 2: 2.840,51 €, oppure 4.000 € per un figlio fino a 24 anni. |
| `residency_eligibility` | Ogni familiare | Il c. 2-bis esclude la detrazione per familiari residenti all'estero se il contribuente non è cittadino italiano, UE o di uno Stato SEE. `True` se il lavoratore ha tale cittadinanza oppure il familiare non risiede all'estero. |
| `cohabiting` | Ascendente | La convivenza richiesta dalla lett. d. |
| `allocation_pct` | Figlio, ascendente | Per genitori non separati legalmente ed effettivamente, la lett. c assegna il 50% ciascuno, oppure il 100% al genitore con reddito più alto previo accordo. Esistono regole per i separati; se un coniuge è fiscalmente a carico dell'altro, quest'ultimo prende tutto. La lett. d ripartisce pro quota fra gli aventi diritto. Poiché il motore non conosce separazione, accordo o reddito dell'altro genitore, non presume una quota. La detrazione del coniuge non si divide: accetta solo `None` o `100`. |

Se un familiare potrebbe avere diritto in un mese ma manca una condizione, non riceve detrazioni. La decisione `required_fact_missing` indica `inputs["missing_facts"]`; per ogni campo compare l'issue `dependent_condition_unknown` (`incomplete`, `fact` uguale al nome del campo) e un blocco `missing_fact`. Una condizione ignota non blocca se il familiare non può aver diritto, per esempio figlio sotto i 21 anni per tutto l'anno o ascendente dichiarato non convivente. L'intervallo non ha default: passa `dependent_from=None` e `dependent_until=None` per gli estremi aperti.

La decisione `family_deductions` registra reddito, mesi e importo per rapporto:

| Ragione | Stato | Quando |
|---|---|---|
| `deductions_applied`, `no_deduction_due` | `final` | Reddito complessivo noto; oppure reddito non necessario perché nessuno ha diritto in alcun mese o il reddito di questo rapporto da solo azzera ogni detrazione. |
| `required_fact_missing` | `provisional` | Condizione ignota, oppure familiare avente diritto e `current_year` assente o di altro anno fiscale. Nessun importo nella decisione: `inputs["simulated_amount"]` contiene la detrazione simulata sul solo reddito del rapporto, usata dall'IRPEF della busta (come per massimale IVS e anzianità). L'issue `family_income_unknown` (`incomplete`, `fact="current_year"`) produce un blocco `missing_fact`: risultato `incomplete`, non pagabile. |
| `estimated_income_at_conguaglio` | `provisional` | Il conguaglio usa `current_year` di qualità `estimated`: fornisci dati `declared` o `certified` per chiudere l'anno. |

Il reddito mancante non diventa zero. Se il lavoratore ha solo questo reddito, usa `CurrentYearTaxFacts.employment_only(tax_year, estimated_on)`. A `TaxYearPlan.current_year` spetta sostituire i dati dei suoi anni di competenza: una busta di dicembre pagata a gennaio legge i dati dell'anno di pagamento.

## Massimale IVS { #ivs-ceiling }

Per applicare il massimale IVS, passa `Employment.contribution_history` (`ContributionHistory`). Indica la data del primo contributo accreditato a una pensione obbligatoria e l'eventuale opzione contributiva. Il massimale limita l'imponibile IVS e l'addizionale dell'1% per chi non ha contributi prima del 1 gennaio 1996 o ha scelto il sistema contributivo (art. 2 c. 18 e art. 1 c. 23 L. 335/1995). Il valore, con fonte, sta nelle regole INPS dell'anno: 122.295 € per il 2026 (circ. INPS 6/2026).

Usa la storia vigente nell'elaborazione. Contributi precedenti al 1996 accreditati su richiesta eliminano il massimale solo dal mese dopo la richiesta (art. 1 c. 280 L. 208/2015); l'opzione vale da quando è esercitata. Per elaborazioni anteriori passa la storia di allora: il motore non modella la data di effetto delle modifiche.

Ogni elaborazione con regole INPS che prevedono il massimale registra `ivs_ceiling_eligibility`:

| Ragione | Condizione | Esito |
|---|---|---|
| `first_enrolment_after_1995` | Primo contributo dal 1 gennaio 1996 | Applica il massimale |
| `contributory_option` | Opzione contributiva esercitata | Applica il massimale |
| `enrolled_before_1996` | Contributi precedenti, senza opzione | Non lo applica |
| `ceiling_not_reached` | Storia assente, imponibile INPS progressivo più elaborazione non oltre il massimale | I due calcoli coincidono |
| `required_fact_missing` | Storia assente, massimale superato | Esito indeterminato |

Nell'ultimo caso la decisione è `provisional` e mostra nei dati i contributi di lavoratore e datore per entrambi i calcoli. `inps_employee` e `inps_employer` sono `incomplete`, senza importo. L'issue `ivs_ceiling_eligibility_unknown` indica `contribution_history`: il blocco `missing_fact` rende il risultato non pagabile. Dettaglio, contabilità e netto mostrano solo una simulazione senza massimale. Il massimale comprende tutti i datori dell'anno (circ. INPS 237/2016 par. 3.1): importa l'imponibile degli altri in `InpsBaseYtd.other_employers` con `engine.import_opening_balances`. Imponibile e massimale seguono l'anno di competenza: dicembre pagato a gennaio conta nell'anno di dicembre, vedi [Imponibile INPS per competenza](payroll-state.md#inps-base-by-competence). Le condizioni che riducono l'affidabilità compaiono in `result.issues`, mai come testo libero.

## Addizionale IVS dell'1% { #additional-1-ivs }

L'art. 3-ter D.L. 384/1992 pone a carico del lavoratore l'1% sulla retribuzione oltre la prima fascia pensionabile annua, entro il massimale se applicato. Nel 2026 la fascia è 56.224 €. INPS applica la *mensilizzazione* (circ. 6/2026 par. 5, circ. 7/2010 par. 3, msg. 5327/2015 par. 2.1): per ciascun mese prende l'imponibile INPS che supera la fascia mensile, 4.685 € nel 2026, indipendentemente dal progressivo annuo. Le elaborazioni dello stesso mese di competenza condividono la soglia. Lo stato conserva solo l'imponibile dell'ultimo mese: una rettifica di un mese precedente e una nuova elaborazione del mese corrente ripartono ciascuna da zero; il conguaglio corregge la differenza. Le due soglie pubblicate da INPS stanno nel blocco `employee_additional` delle regole annuali.

Le elaborazioni di competenza di dicembre, del mese di cessazione e quella di chiusura del rapporto conguagliano l'anno (msg. 5327/2015 par. 2.3; circ. 156/2025 par. 5). Calcolano l'1% dell'imponibile annuo entro il massimale oltre la fascia annuale, meno l'1% già trattenuto. Se una prima elaborazione di dicembre ha già conguagliato, la successiva liquida solo il residuo. Un credito al lavoratore appare negativo nel componente `addizionale_1pct_conguaglio` e può rendere altrettanto negativi i contributi del lavoratore; il componente mensile è `addizionale_1pct`.

`InpsBaseYtd.additional_ivs` conserva le trattenute per anno di competenza. Gli imponibili degli altri datori concorrono alla fascia: importa dalla CU anche quanto hanno trattenuto in `InpsBaseYtd.other_employers_additional_ivs`. Se ci sono imponibili di altri datori ma il campo è `None`, il conguaglio non può detrarre la trattenuta: `other_employers_additional_ivs_unknown` (`incomplete`, `fact="other_employers_additional_ivs"`) crea un blocco `missing_fact` e impedisce il pagamento.

## Contributi degli apprendisti { #apprentice-contributions }

Per i datori fino a nove dipendenti, l'aliquota IVS datoriale dell'apprendistato passa dall'1,5% al 3% e poi al 10%. Durante la formazione, se l'anniversario cade il primo del mese, la nuova aliquota vale da quel mese; se cade più avanti, vale dal mese successivo. È una lettura dichiarata: la circolare INPS 108/2018, par. 3.2, non indica come ripartire il mese dell'anniversario.

Nei dodici mesi dopo la formazione si mantiene lo scaglione dell'ultimo mese di apprendistato, salvo le assunzioni escluse dall'art. 47, comma 4, del D.Lgs. 81/2015. Se al datore spetta la riduzione del FIS dallo 0,50% allo 0,30%, si riducono anche le quote FIS dell'apprendista e del suo datore (circolare INPS 5/2025, par. 2.1).

## Imponibile minimo INPS { #minimum-inps-base }

Per calcolare i contributi INPS, confronta l'imponibile con due minimi (circ. INPS 6/2026 par. 1):

- **Retribuzione contrattuale:** quella del CCNL comparativamente più rappresentativo nella categoria (art. 1 c. 1 D.L. 338/1989; art. 2 c. 25 L. 549/1995). Il motore ricava dalle tabelle il CCNL richiesto: la sua catena retributiva costituisce questo minimo. Non sa se sia il più rappresentativo; verifica esternamente i casi in cui non lo sia.
- **Minimo giornaliero:** 9,5% della pensione minima FPLD (art. 7 c. 1 D.L. 463/1983), 58,13 € al giorno nel 2026. Un mese interamente pagato a tempo pieno e retribuito mensilmente vale 26 giorni (sei giorni settimanali per 52 settimane su 12 mesi, come nel documento tecnico Uniemens): 1.511,38 €. Per il part time il minimo orario dell'art. 11 c. 1 D.Lgs. 81/2015 è 8,72 € per 40 ore settimanali (circ. 6/2026 par. 4, `58,13 euro x 6/40`), moltiplicato per le ore settimanali pattuite sui medesimi 26 giorni. Una qualifica oltre 58,13 € nella Tabella A dell'allegato 1 mantiene il proprio importo (`daily_by_category`, senza minimo orario pubblicato).

L'elaborazione della mensilità alza l'imponibile al minimo (`minimum_base_reason`: `raised_to_minimum`). Retribuzione, lordo e quota TFR non cambiano; seguono l'imponibile alzato i contributi, lo 0,50% IVS detratto dal TFR, l'imponibile IRPEF e il progressivo annuo. L'art. 7 c. 5 esclude apprendisti e operai agricoli (`apprentice_excluded`, `category_excluded`); il lavoro domestico ha contributi orari propri. Non è chiarito se i 51,70 € della Tabella A per gli operai agricoli siano un minimo (limite `inps_minimum_base_exempt_category`).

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

Se la retribuzione supera ogni minimo possibile, il risultato è pagabile senza avviso. Se i conteggi danno imponibili diversi, il motore rifiuta il pagamento (`week_partly_absent`, `week_days_unknown`, `absence_in_month`): l'issue mostra l'imponibile per il massimo e il minimo numero di giorni. Se esiste un solo conteggio e il minimo supera la retribuzione, alza l'imponibile e segnala giorni o ore con `inps_minimum_base_days`, senza bloccare.

#### Quando non puoi pagare il risultato { #when-the-result-cannot-be-paid }

Il minimo resta incerto, sotto il massimo possibile del mese, anche quando:

- nessuno paga alcuni giorni di malattia o assenza (`days_paid_by_nobody`);
- un part timer entra o esce nel mese (`partial_month`);
- la retribuzione è oraria (`paid_by_the_hour`), salvo ore calcolate da calendario o non inferiori a quelle;
- manca la regola del CCNL per la paga mensile (`month_pay_unknown`);
- l'elaborazione aggiunge retribuzione a un mese già contabilizzato (`pay_added_to_month`);
- i contributi del lavoratore sul minimo superano la paga residua (`contributions_above_pay`): una `hourly_rate` indicata o ferie fruite in eccesso possono assorbirla quasi tutta; l'issue riporta gli importi;
- manca una fonte per il minimo orario del part time (sono pubblicati solo quello per 40 ore e quello per 36 della Gestione pubblica), per i giorni mensili della Gestione pubblica o per la categoria di un livello agricolo.

Il massimo minimo usa 26 giorni, oppure 27 se non esiste una fonte per il conteggio, proporzionati alle ore part time. Per un risultato rifiutato, `inps_employee` e `inps_employer` sono `incomplete`, con ragione `minimum_base_undetermined` e senza importo; l'issue `inps_minimum_base_undetermined` indica la causa. Vedi [Lettura di un risultato](../trust/reading-a-result.md) per i codici. Se l'imponibile supera il massimo minimo, non serve contare i giorni e il risultato è definitivo.

### Part-time: ore supplementari { #minimum-of-part-timers }

Il minimo orario si moltiplica per le ore retribuite nel periodo (circolare INPS 68/1989, par. 2). Si contano le ore supplementari pagate e quelle aggiunte da una clausola elastica, non quelle accantonate e non pagate nel mese. Per lettura dichiarata, la paga dello straordinario concorre all'imponibile da confrontare con il minimo, ma le ore di straordinario non si sommano al moltiplicatore.

### Mensilità aggiuntive e fine rapporto { #the-extra-months-and-the-end-of-the-employment }

Una mensilità aggiuntiva elaborata separatamente non ha minimo (`minimum_base_reason`: `extra_month`): i contributi seguono la sua retribuzione. Per ratei pagati con la mensilità, per accordo o a fine rapporto, ferie residue e indennità di preavviso, il minimo si applica alla sola retribuzione mensile, poi si aggiungono tali importi. Le ferie in eccesso trattenute alla cessazione compensano prima questi importi; l'eventuale residuo riduce la retribuzione confrontata col minimo.

Non esiste una fonte generale che dica se tali importi concorrano al minimo mensile, come fa la circ. INPS 196/1995 per il Fondo Volo. Due fonti suggeriscono di includere i ratei mensili senza risolvere la questione: il documento tecnico UniEmens (pp. 46 e 54) ammette le mensilità aggiuntive già nella retribuzione mensile in `<RetribTeorica>`, portata al minimo per le prestazioni di disoccupazione; la circ. INAIL 25/2026 (p. 14) le include nella retribuzione oraria contrattuale del part timer confrontata con il minimo orario per il premio INAIL. Con questa lettura, tutto o parte dell'aumento non spetterebbe. L'avviso `inps_minimum_base_extra_month` indica l'aumento e, se l'elaborazione paga entrambi, l'imponibile secondo l'altra lettura (limite `inps_minimum_extra_month`). La regola sta nel blocco `minimum_base` delle regole INPS dell'anno.

**Riferimenti API:** [`CalculationDecision`](../api/results.md), [`REGION_CODES`](surtax.md), [`FamilyComposition`](../api/inputs.md)
