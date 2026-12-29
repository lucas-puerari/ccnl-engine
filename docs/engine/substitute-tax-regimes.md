# Regimi di imposta sostitutiva

Usa le decisioni sui regimi per verificare se una voce, per esempio una maggiorazione notturna, paga l'imposta sostitutiva e consuma il limite annuo.

L'imposta sostitutiva applica un'aliquota fissa al posto di IRPEF e addizionali regionale e comunale sulle voci ammesse. Il motore legge i dati del regime (`PreferentialTaxRegime`) da `knowledge/variable_pay/2026.json` per l'anno fiscale del pagamento. Controlla ogni voce sui dati dichiarati del lavoratore prima di applicarlo.

## Dati del regime { #the-regime-model }

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `regime_id` | Identificatore stabile, per esempio `rinnovo`. | Per identificare il regime. |
| `eligible_kinds` | Tipi di voci coperti. | Per scegliere le voci. |
| `valid_from_year`, `valid_until_year` | Anni fiscali in cui vale, riferiti al pagamento. | Per verificare la validità. |
| `flat_tax_rate` | Aliquota sostitutiva. | Per calcolare l'imposta. |
| `annual_cap` | Massimo annuo tassato con l'aliquota sostitutiva; `null` se non c'è limite. L'eccedenza è reddito ordinario. | Per dividere la voce. |
| `income_ceiling`, `income_reference_year` | Massimo reddito da lavoro dipendente nell'anno di riferimento; la soglia è inclusa. | Per verificare il lavoratore. |
| `required_sector` | `private` o `public`; `null` per tutti i settori. | Per verificare il settore. |
| `waivable` | Possibilità di rinuncia scritta. | Per rispettare la scelta del lavoratore. |
| `excluded_activities` | Attività escluse; se non è vuoto, devi indicare l'attività del datore. | Per verificare l'esclusione. |
| `agreements_signed_from`, `agreements_signed_until` | Date ammesse per la firma degli accordi; `null` se non previste. | Per gli incrementi da rinnovo. |
| `source` | Fonte normativa, sezione e citazione testuale. | Per verificare la regola. |

## Decisione di ammissibilità { #eligibility-decision }

Ogni voce coperta genera una `CalculationDecision` in `result.decisions`, con `reason_code` stabile:

| Esito | Codici | Tassazione | Stato |
|---|---|---|---|
| `eligible` | `requirements_met` | Sostitutiva sulla quota ammessa, ordinaria oltre il limite | `final` |
| `ineligible` | `regime_not_in_force`, `waived_by_worker`, `sector_not_eligible`, `employer_activity_excluded`, `agreement_signed_outside_window`, `prior_income_above_ceiling` | Ordinaria | `final` |
| `unknown` | `sector_unknown`, `activity_unknown`, `agreement_signing_date_unknown`, `prior_income_unknown` | Ordinaria | `provisional` |

Un'esclusione certa prevale sui dati mancanti: un dipendente pubblico resta escluso anche se non conosci il reddito precedente. Il motore controlla i codici nell'ordine della tabella. Se l'esito è `unknown`, aggiunge una `CalculationIssue` `<regime_id>_eligibility_unknown`, con `fact` che indica cosa passare: `sector` (`Employment.sector`), `activity` (`EmployerProfile.activity`), `agreement_signed_on` (`BonusEvent.agreement_signed_on`) o `employment_income` (`PriorYearTaxFacts.employment_income`). Il risultato è `provisional`; non applica mai l'aliquota sostitutiva se il lavoratore potrebbe non averne diritto. Gli importi cambiano quando fornisci il dato.

La decisione conserva in `inputs` i dati normalizzati: `eligibility`, `tax_year`, `prior_income`, `sector` (`unknown` se manca), `waived`, `eligible_amount`, `ordinary_amount`. Aggiunge `employer_activity` per attività escluse e `agreement_signed_on` per accordi con finestra di firma, entrambi `unknown` se mancanti. `amount` è l'imposta sostitutiva registrata.

## Dati del lavoratore { #worker-facts }

Dichiara questi dati nell'input una volta sola. Il motore non li deduce dal CCNL:

| Dato | Input | Significato di `None` |
|---|---|---|
| Reddito da lavoro dipendente dell'anno prima | `PriorYearTaxFacts.employment_income` | Sconosciuto: i regimi con soglia sono `unknown`; il PdR non si applica. |
| Rinuncia scritta | `PriorYearTaxFacts.waived_regimes`, insieme di `SubstituteTaxRegime` | Nessuna rinuncia. |
| Settore privato o pubblico | `Employment.sector` (`EmploymentSector`) | Sconosciuto: i regimi riservati a un settore sono `unknown`. |
| Attività del datore | `EmployerProfile.activity` (`EmployerActivity`) | Sconosciuta: il regime per lavoro notturno, festivo e a turni è `unknown`. |
| Data di firma del rinnovo | `BonusEvent.agreement_signed_on` | Sconosciuta: il regime per rinnovi è `unknown`. |

Un datore pubblico può applicare un CCNL privato, ma per questi regimi il rapporto resta pubblico. Per i pagamenti 2026 l'anno precedente è il 2025, anno di riferimento di entrambi i regimi della L. 199/2025.

```python
from decimal import Decimal

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.inputs import (
    EmployerActivity,
    EmploymentSector,
    Permanent,
    PriorYearTaxFacts,
    SubstituteTaxRegime,
)

employment = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
    sector=EmploymentSector.PRIVATE,
)
employer = EmployerProfile(headcount=Headcount(50), activity=EmployerActivity.OTHER)
prior_year = PriorYearTaxFacts(employment_income=Decimal(20_000))  # 2025 income
waived = PriorYearTaxFacts(
    employment_income=Decimal(20_000),
    waived_regimes=frozenset({SubstituteTaxRegime.RINNOVO}),
)
```

## Incrementi da rinnovo contrattuale { #contract-renewal-increments-rinnovo }

L'art. 1 c. 7 L. 199/2025 tassa al 5%, anziché con IRPEF e addizionali, gli incrementi pagati nel 2026 per rinnovi CCNL firmati dal 1° gennaio 2024 al 31 dicembre 2026. Si applica ai dipendenti privati con reddito da lavoro dipendente 2025 non superiore a 33.000 €, salvo rinuncia scritta. Non c'è limite annuo.

Passa il rinnovo come `BonusEvent`, con `kind="contract_renewal"` e data di firma in `agreement_signed_on`. Il motore verifica le date incluse tra `agreements_signed_from` e `agreements_signed_until`:

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import BonusEvent

renewal = BonusEvent(
    event_date=date(2026, 3, 10),
    amount=Decimal(2_000),
    kind="contract_renewal",
    agreement_signed_on=date(2025, 3, 1),
)
# With the private-sector employment and 2025 income of 20,000 declared
# above: substitute tax 2,000 x 5% = 100.00.
# Income 100,000 or a waiver of SubstituteTaxRegime.RINNOVO: ordinary IRPEF.
# Unknown income, sector or signing date: ordinary IRPEF, provisional result.
# Signed on 2023-12-31: agreement_signed_outside_window, ordinary IRPEF.
```

`agreement_signed_on` è ammesso solo per un rinnovo contrattuale.

### Incrementi nel minimo { #increments-paid-inside-the-minimo }

Di solito il rinnovo aumenta il minimo tabellare mensile, non una voce separata. Il motore tassa al 5% l'incremento del minimo se il CCNL indica rinnovo e tabella precedente. Negli altri casi decide solo ciò che i dati del lavoratore permettono.

Nelle esecuzioni 2026 di un sostituto d'imposta valuta il minimo se il livello ha una tabella con data nella finestra di firma, non successiva alla competenza. Se il CCNL elenca i rinnovi in `parameters.renewals` (data di firma, prima tranche, fonte citata), aspetta l'avvio di un rinnovo firmato nella finestra. Le tabelle precedenti, anche se datate nella finestra, non bastano: gli adeguamenti IPCA di Metalmeccanico di giugno 2024 e 2025 non sono rinnovi. La decisione `rinnovo_substitute_tax` indica `paid_in="minimum"` e in `table_from` la prima data tabellare nella finestra.

La circolare Agenzia delle Entrate 2/E del 24 febbraio 2026, par. 1, misura l'incremento rispetto alla tabella precedente al rinnovo. Comprende ogni tranche pagata nel 2026 di rinnovi firmati nel 2024-2026, anche tranche iniziate nel 2024 o 2025: paga diretta per dodici mesi, 13ª e 14ª, ma non scatti di anzianità. Il motore sottrae al minimo a tempo pieno della data dell'esecuzione quello in vigore il giorno prima della prima tranche del primo rinnovo ammesso. Riproporziona come il minimo (tempo parziale, frazioni di periodo, mensilità aggiuntive). Come per l'evento, tassa l'incremento lordo. La circolare non cita le ferie godute: il motore le considera paga ordinaria, con incremento tassato al 5%.

Con assenze, tassa al 5% solo la quota di paga a carico del datore. La circolare include «le assenze, per la sola parte integrata dal datore di lavoro, che danno diritto alla conservazione del posto di lavoro (malattia, maternità/paternità, infortunio)»:

- i giorni non pagati riducono l'incremento; senza paga non ce n'è;
- l'indennità INPS o INAIL non restituisce alcuna quota, anche se anticipata;
- l'integrazione e la carenza pagate dal datore restituiscono la quota corrispondente; ferie, permessi e festività interamente pagati non la perdono;
- dalla tredicesima o quattordicesima esclude la parte già pagata da INPS o INAIL;
- la quota non supera mai l'imponibile dell'esecuzione.

Nessuna fonte assegna a specifici euro dell'integrazione l'incremento. Il motore lo distribuisce proporzionalmente: un'integrazione pari a un decimo della paga giornaliera contiene un decimo dell'incremento. Un'altra lettura include tutto l'incremento nell'integrazione, perché l'ente paga sulla retribuzione precedente. Con maternità Metalmeccanico C3 a luglio 2026 il motore tassa 5,55 € dei 53,17 €; l'altra lettura li tassa tutti, con 8,93 € netti in più nel mese. Con due settimane di malattia Turismo livello 4 tassa 104,64 € dei 145,00 €, con 5,65 € netti in meno. La decisione conserva l'incremento mensile in `increment` e la quota tassata in `eligible_amount`.

Per chi è pagato a ore non si sottraggono giorni: l'integrazione del datore aggiunge la propria quota di incremento a quella delle ore lavorate, in proporzione alla paga mensile di riferimento. Il motore valuta anche un mese senza ore lavorate ma con integrazione.

| Dati e situazione | Decisione | Effetto |
|---|---|---|
| Esclusione certa: settore pubblico, reddito 2025 sopra 33.000 €, rinuncia scritta | `final`, per esempio `prior_income_above_ceiling` | Nessuno. |
| Settore o reddito 2025 ignoto | `provisional`, per esempio `prior_income_unknown` | Una segnalazione `rinnovo_eligibility_unknown` per dato mancante; blocco `missing_fact` per `sector` o `employment_income`. |
| Requisiti rispettati; rinnovo e tabella precedente nel bundle | `final`, `renewal_increment_in_minimum_taxed`, imposta sostitutiva; `increment`, `eligible_amount`, `pre_renewal_minimum`; fonte circolare 2/E | Esclude l'incremento dall'imponibile IRPEF ordinario e registra il 5% come `substitute_tax` (codice tributo del regime). |
| Requisiti rispettati; CCNL senza rinnovo elencato o senza tabella precedente | `provisional`, `renewal_increment_in_minimum_unquantified` | Segnalazione `rinnovo_minimum_increment_unquantified` e blocco `calculation_issue`: l'IRPEF ordinaria sull'intero minimo potrebbe essere troppo alta. |

L'incremento esce dal reddito complessivo ma conta ancora per il trattamento integrativo: vedi [Paga a imposta sostitutiva](tax-credits.md#pay-under-a-substitute-tax). Chi deve poca o nessuna IRPEF può pagare di più con il 5%: il motore lo applica fino alla rinuncia in `waived_regimes`.

Il file accordi del CCNL elenca i rinnovi in `parameters.renewals` con firma, prima tranche e citazione della tabella. Un rinnovo firmato prima della finestra non ottiene né imposta né segnalazione. Se la prima tranche precede la firma, o paga anche una tranche del rinnovo precedente, il file indica il minimo anteriore in `minimum_before` o, per sottosettori con tabella propria, `minimum_before_by_subsector`.

Il rinnovo può aumentare voci fuori dal minimo, elencate in `allowances` con clausola e interpretazione della circolare 2/E/2026:

- una voce **creata** dal rinnovo (`created`, l'EPA di Logistica) è tutta incremento;
- una voce **calcolata sul minimo** contiene la quota di incremento della sua base. Per l'indennità di cassa di Commercio, pari al 5% del minimo, al livello 4 da novembre 2026 la voce è 64,62 €, di cui 8,50 € incremento. La circolare non tratta questo caso; un'altra lettura tassa gli 8,50 € con IRPEF ordinaria.

La quota segue le mensilità della voce: l'indennità di cassa Autoscuole non è pagata nelle mensilità aggiuntive, quindi non incrementa la tredicesima. Restano fuori gli scatti, la paga per lavoro extra e le una tantum. La decisione indica la quota fuori dal minimo in `allowance_increment`. Se nessuna tabella del minimo cade nella finestra, per esempio Farmacie private con ultima tabella 2021, l'esecuzione non decide sul minimo.

### Paga separata con poca altra retribuzione { #pay-taxed-apart-in-a-month-with-little-other-pay }

Incrementi al 5% e maggiorazioni al 15% escono lordi dall'imponibile ordinario, ma i contributi INPS del lavoratore su quelle voci restano deducibili dall'imponibile ordinario. Se l'altra paga mensile non copre quei contributi, la quota tassata a parte si ferma all'imponibile disponibile senza sottrarla: l'imponibile ordinario non diventa negativo. Con 100 € di notturno e nessun'altra paga, il 15% si applica a 90,24 €.

Se più voci condividono il limite, il motore dà precedenza all'aliquota minore: incrementi da evento, poi nel minimo, poi maggiorazioni nell'ordine degli eventi. Nessuna fonte stabilisce l'ordine: questa scelta favorisce il lavoratore. La parte esclusa dal 15% non consuma il limite annuo. Invertendo la precedenza, con 100 € di notturno e 100 € di rinnovo senza altra paga le imposte sostitutive sarebbero 19,02 € invece di 17,07 €. Per gli eventi la decisione registra il limite in `taxable_left`.

## Maggiorazioni per notturno, festivi e turni { #night-holiday-and-shift-supplements }

L'art. 1 cc. 10-11 L. 199/2025 prevede per il 2026 il 15% al posto di IRPEF e addizionali sulle maggiorazioni per lavoro notturno, festivi, riposo settimanale e turni, fino a 1.500 € annui. Vale per datori privati («sostituti d'imposta del settore privato») e lavoratori con reddito dipendente 2025 non oltre 40.000 €, salvo rinuncia scritta. L'eccedenza è reddito ordinario.

| Lettera del c. 10 | Paga | Evento |
|---|---|---|
| a) | Maggiorazioni e indennità di lavoro notturno (art. 1 c. 2 D.Lgs. 66/2003, CCNL). | `NightShiftEvent` |
| b) | Maggiorazioni e indennità per festivi e riposi settimanali (CCNL). | `HolidayWorkEvent` |
| c) | Indennità di turno e altre voci per turni (CCNL). | `ShiftWorkEvent` |

I tre eventi generano `night_holiday_shift_earning`, unico tipo coperto. Legge reddito 2025 e rinunce da `PriorYearTaxFacts`, settore da `Employment`, attività da `EmployerProfile`.

Il c. 11 esclude le attività del c. 18, i cui lavoratori ricevono invece il *trattamento integrativo speciale*: «esercizi di somministrazione di alimenti e bevande, di cui all'articolo 5 della legge 25 agosto 1991, n. 287» e «comparto del turismo, ivi inclusi gli stabilimenti termali». `FOOD_AND_BEVERAGE_SERVICE`, `TOURISM` e `THERMAL_ESTABLISHMENT` danno `ineligible` (`employer_activity_excluded`); `OTHER` supera il controllo. Con attività `None`, l'esito è `unknown` (`activity_unknown`).

Questi esempi costruiscono eventi, non calcolano un cedolino. Passali in `PeriodFacts.events` con `PeriodInput.employment`, `employer` e `prior_year`; leggi l'ammissibilità in `result.decisions`.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine.events import HolidayWorkEvent, NightShiftEvent

night = NightShiftEvent(
    event_date=date(2026, 3, 10), supplement_amount=Decimal(2_000)
)
# Eligible worker: substitute tax 1,500 x 15% = 225.00; the other 500 is
# ordinary income.
holiday = HolidayWorkEvent(event_date=date(2026, 3, 1), supplement_amount=Decimal(500))
# Alone: 500 x 15% = 75.00.  After the night supplement above, in the same
# run or a later run of 2026: the cap is used up and the 500 is ordinary.
```

### Conto del limite annuo { #annual-cap-account }

Il limite usato si trova nello stato fiscale progressivo `PeriodState.cash.work_time_regime` (`RegimeCapAccount.used`). `close_tax_year()` lo azzera all'apertura dell'anno dopo. Ogni maggiorazione usa l'aliquota sostitutiva su `min(amount, cap - used)`; il resto è ordinario. Dopo ogni voce il conto aumenta della quota ammessa, nella stessa esecuzione e tra esecuzioni tramite lo stato finale: notturno, festivi e turni condividono il limite. Le voci `ineligible` o `unknown` non lo consumano. I premi di risultato (PdR) hanno un tipo di voce distinto e non lo consumano (c. 11).

Il conto rifiuta importi usati negativi. Ogni decisione con limite include `annual_cap` e `cap_available` (residuo prima della voce). Il controllo `substitute_tax_plafond` verifica che il conto finale sia quello iniziale più le quote ammesse, non superi il limite, e che ogni decisione rispetti il residuo lasciato dalle precedenti. Verifica anche che il progressivo PdR cresca secondo `bonus_pdr` e resti nel suo limite annuo. `substitute_tax_eligibility` verifica che `SUBSTITUTE_TAX` corrisponda alle imposte delle decisioni e che una voce non `eligible` non paghi imposta sostitutiva.

### Cosa non è gestito { #not-modelled }

- Il c. 11 esclude le maggiorazioni che sostituiscono la paga ordinaria: spetta a chi chiama non dichiararle come eventi notturni, festivi o di turno.
- Se la CU 2025 proviene da un altro datore, chi chiama deve procurare la dichiarazione scritta del reddito 2025. Il motore legge `PriorYearTaxFacts.employment_income`.
- Il trattamento integrativo speciale del c. 18 non è calcolato.

## Altri regimi { #other-regimes }

Il premio di risultato (PdR) usa regole dedicate (`PdRRules`) e lo stesso `PriorYearTaxFacts.employment_income`. Se manca il reddito, applica l'IRPEF ordinaria. Il limite e l'imposta dell'1% si applicano al premio al netto dei contributi INPS del lavoratore («al lordo della ritenuta fiscale [...] e al netto delle trattenute previdenziali obbligatorie», circolare AdE 28/E/2016 par. 1.4). Con 1.000 € e aliquota contributiva 9,757%, restano 902,43 € tassati con imposta sostitutiva di 9,02 €; quei contributi non si deducono dall'imponibile ordinario. Il motore assegna al premio i contributi del lavoratore dell'esecuzione in proporzione: ripartisce allo stesso modo l'1% aggiuntivo, il massimale IVS e le esenzioni contributive per madri lavoratrici o cooperative sociali. Rinnovi e maggiorazioni per notturno, festivi e turni usano invece il lordo: le circolari AdE 2/E e 3/E del 2026 non specificano se la loro base e il limite di 1.500 € siano al netto dei contributi INPS del lavoratore.
