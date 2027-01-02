# Regimi di imposta sostitutiva

Vuoi sapere se una voce paga un’aliquota fissa al posto di IRPEF e addizionali? Nell’esempio la maggiorazione notturna è di 2.000 €. Leggi la parte agevolata, quella ordinaria e l’imposta sostitutiva.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, EmployerActivity, EmploymentSector, PriorYearTaxFacts
from italian_payroll_engine.events import NightShiftEvent
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="commercio-confcommercio", level_code="4", contract_type=Permanent(),
            sector=EmploymentSector.PRIVATE,
        ),
        employer=EmployerProfile(headcount=Headcount(50), activity=EmployerActivity.OTHER),
        prior_year=PriorYearTaxFacts(employment_income=Decimal(20_000)),
        facts=PeriodFacts(events=(NightShiftEvent(
            date(2026, 3, 10), supplement_amount=Decimal(2_000),
        ),)),
    )
)
for decision in result.decisions:
    if decision.capability == "notte_festivi_turni_substitute_tax":
        print(decision.inputs["eligible_amount"], decision.inputs["ordinary_amount"], decision.amount)
```

Risultato:

```text
1500.00 500.00 225.00
```

## Quale regola usare { #the-regime-model }

Usa l’anno fiscale del pagamento, non il mese a cui si riferisce la paga. I regimi per rinnovo e per notte, festivi e turni valgono solo per i pagamenti del 2026. Il premio di risultato all'1% vale per i premi pagati nel 2026 e nel 2027. Questi regimi possono interessare il cedolino:

| Voce | Dove leggere la regola |
|---|---|
| Incremento da rinnovo | <span id="contract-renewal-increments-rinnovo"></span>[Incrementi da rinnovo contrattuale](substitute-tax-renewal.md#contract-renewal-increments-rinnovo) · <span id="increments-paid-inside-the-minimo"></span>[Incrementi nel minimo](substitute-tax-renewal.md#increments-paid-inside-the-minimo) |
| Maggiorazioni di orario | [Notturno, festivi e turni](#night-holiday-and-shift-supplements) |
| Straordinario degli infermieri | [Straordinario degli infermieri](#nurse-overtime) |
| Premio di risultato | [Altri regimi](#other-regimes) |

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

## Decisione di ammissibilità { #eligibility-decision }

Ogni voce coperta genera una `CalculationDecision` in `result.decisions`, con `reason_code` stabile:

| Esito | Codici | Tassazione | Stato |
|---|---|---|---|
| `eligible` | `requirements_met` | Sostitutiva sulla quota ammessa, ordinaria oltre il limite | `final` |
| `ineligible` | `regime_not_in_force`, `waived_by_worker`, `sector_not_eligible`, `employer_activity_excluded`, `agreement_signed_outside_window`, `prior_income_above_ceiling` | Ordinaria | `final` |
| `unknown` | `sector_unknown`, `activity_unknown`, `agreement_signing_date_unknown`, `prior_income_unknown` | Ordinaria | `provisional` |

Un'esclusione certa prevale sui dati mancanti: un dipendente pubblico resta escluso anche se non conosci il reddito precedente. Il motore controlla i codici nell'ordine della tabella.

Se l'esito è `unknown`, il risultato è `provisional`: il motore non applica mai l'aliquota sostitutiva se il lavoratore potrebbe non averne diritto. Aggiunge una `CalculationIssue` `<regime_id>_eligibility_unknown`, con `fact` che indica cosa passare:

| `fact` | Dove passarlo |
|---|---|
| `sector` | `Employment.sector` |
| `activity` | `EmployerProfile.activity` |
| `agreement_signed_on` | `BonusEvent.agreement_signed_on` |
| `employment_income` | `PriorYearTaxFacts.employment_income` |

Gli importi cambiano quando fornisci il dato.

La decisione conserva in `inputs` i dati normalizzati: `eligibility`, `tax_year`, `prior_income`, `sector` (`unknown` se manca), `waived`, `eligible_amount`, `ordinary_amount`. Aggiunge `employer_activity` per attività escluse e `agreement_signed_on` per accordi con finestra di firma, entrambi `unknown` se mancanti. `amount` è l'imposta sostitutiva registrata.

## Maggiorazioni per notturno, festivi e turni { #night-holiday-and-shift-supplements }

L'art. 1 cc. 10-11 L. 199/2025 prevede per il 2026 il 15% al posto di IRPEF e addizionali sulle maggiorazioni per lavoro notturno, festivi, riposo settimanale e turni, fino a 1.500 € annui. Serve un datore privato che trattiene le imposte e reddito da lavoro 2025 fino a 40.000 €. L’eccedenza è reddito ordinario. Il lavoratore può rinunciare per iscritto.

| Lettera del c. 10 | Paga | Evento |
|---|---|---|
| a) | Maggiorazioni e indennità di lavoro notturno (art. 1 c. 2 D.Lgs. 66/2003, CCNL). | `NightShiftEvent` |
| b) | Maggiorazioni e indennità per festivi e riposi settimanali (CCNL). | `HolidayWorkEvent` |
| c) | Indennità di turno e altre voci per turni (CCNL). | `ShiftWorkEvent` |

I tre eventi generano `night_holiday_shift_earning`, unico tipo coperto.

Il c. 11 esclude le attività del c. 18, i cui lavoratori ricevono invece il *trattamento integrativo speciale*: «esercizi di somministrazione di alimenti e bevande, di cui all'articolo 5 della legge 25 agosto 1991, n. 287» e «comparto del turismo, ivi inclusi gli stabilimenti termali». `FOOD_AND_BEVERAGE_SERVICE`, `TOURISM` e `THERMAL_ESTABLISHMENT` danno `ineligible` (`employer_activity_excluded`); `OTHER` supera il controllo. Con attività `None`, l'esito è `unknown` (`activity_unknown`).

### Conto del limite annuo { #annual-cap-account }

Il limite usato si trova nello stato fiscale progressivo `PeriodState.cash.work_time_regime` (`RegimeCapAccount.used`). `close_tax_year()` lo azzera all'apertura dell'anno dopo.

Su ogni maggiorazione l'aliquota sostitutiva si applica a `min(amount, cap - used)`; il resto è ordinario. Dopo ogni voce il conto aumenta della quota ammessa, nella stessa esecuzione e tra esecuzioni tramite lo stato finale. Notturno, festivi e turni condividono il limite. Non lo consumano le voci `ineligible` o `unknown`, né i premi di risultato (PdR), che hanno un tipo di voce distinto (c. 11).

Il conto rifiuta importi usati negativi. Ogni decisione con limite include `annual_cap` e `cap_available` (residuo prima della voce).
### Cosa non è gestito { #not-modelled }

- Il c. 11 esclude le maggiorazioni che sostituiscono la paga ordinaria: spetta a chi chiama non dichiararle come eventi notturni, festivi o di turno.
- Se la CU 2025 proviene da un altro datore, chi chiama deve procurare la dichiarazione scritta del reddito 2025. Il motore legge `PriorYearTaxFacts.employment_income`.
- Il trattamento integrativo speciale del c. 18 non è calcolato.

## Straordinario degli infermieri { #nurse-overtime }

A marzo 2026 un infermiere del SSN, area `PROFESSIONISTI` del CCNL `sanita-aran`, fa 10 ore di straordinario feriale. Con `Employment.roles=frozenset({"infermiere"})` e un `OvertimeEvent` di 10 ore, su 165,84 € lordi restano 150,58 € dopo i contributi del lavoratore. La ritenuta è 7,53 €, invece di 35,80 € di IRPEF ordinaria sullo straordinario in questo esempio.

Il 5% sostituisce IRPEF e addizionali senza limiti di reddito o di importo: dal 2025 per il SSN (L. 207/2024, art. 1 c. 354) e dal 2026 per le strutture sanitarie e socio-sanitarie private accreditate, comprese le RSA che rispettano questi requisiti (L. 199/2025, art. 1 cc. 944-945). Conta l’anno fiscale del pagamento, con la regola del 12 gennaio, non la data delle ore lavorate. I dati fiscali forniti con il motore partono dal 2026.

Per i CCNL privati coperti, imposta `Employment.private_nurse_overtime=True` solo se il lavoratore è infermiere dipendente della struttura privata accreditata. Usa `False` se manca uno dei requisiti; con `None` il motore applica l’IRPEF ordinaria senza bloccare il pagamento. L’avviso indica cosa dichiarare e non compare fuori dai livelli infermieristici, se il CCNL li identifica. Una dichiarazione `True` vale anche fuori da questi livelli. Indica solo lo straordinario contrattuale autorizzato e pagato: turni ordinari e relative maggiorazioni, ore supplementari del part-time e ore accantonate in banca non prendono il 5%.

La decisione `nurse_overtime_substitute_tax` indica la quota netta, i contributi attribuiti e il codice `1069` per F24 ordinario (`176E` per F24 EP nella decisione SSN). Non è stata trovata una regola specifica per le soglie fiscali: come per il premio di risultato, la quota conta nella prova di capienza del trattamento integrativo, ma non nelle soglie di reddito, nelle detrazioni ordinarie o nei limiti familiari.

## Altri regimi { #other-regimes }

Il premio di risultato (PdR) usa regole dedicate (`PdRRules`) e lo stesso `PriorYearTaxFacts.employment_income`. Se manca il reddito, applica l'IRPEF ordinaria.

Il limite e l'imposta dell'1% si applicano al premio al netto dei contributi INPS del lavoratore («al lordo della ritenuta fiscale [...] e al netto delle trattenute previdenziali obbligatorie», circolare AdE 28/E/2016 par. 1.4). Con 1.000 € e aliquota contributiva 9,757%, restano 902,43 € tassati con imposta sostitutiva di 9,02 €; quei contributi non si deducono dall'imponibile ordinario.

Il motore assegna al premio, in proporzione, i contributi del lavoratore dell'esecuzione. Ripartisce allo stesso modo l'1% aggiuntivo, il massimale IVS e le esenzioni contributive per madri lavoratrici o cooperative sociali.

Rinnovi e maggiorazioni per notturno, festivi e turni usano invece il lordo: le circolari AdE 2/E e 3/E del 2026 non specificano se la loro base e il limite di 1.500 € siano al netto dei contributi INPS del lavoratore.

### Paga separata con poca altra retribuzione { #pay-taxed-apart-in-a-month-with-little-other-pay }

Incrementi al 5% e maggiorazioni al 15% escono lordi dall'imponibile ordinario, ma i contributi INPS del lavoratore su quelle voci restano deducibili dall'imponibile ordinario. Se l'altra paga mensile non copre quei contributi, il motore tassa a parte solo l'imponibile disponibile: quello ordinario non diventa negativo. Con 100 € di notturno e nessun'altra paga, il 15% si applica a 90,24 €.

Se più voci condividono il limite, il motore dà precedenza all'aliquota minore: incrementi da evento, poi nel minimo, poi maggiorazioni nell'ordine degli eventi. Nessuna fonte stabilisce l'ordine: questa scelta favorisce il lavoratore.

La parte esclusa dal 15% non consuma il limite annuo. Invertendo la precedenza, con 100 € di notturno e 100 € di rinnovo senza altra paga le imposte sostitutive sarebbero 19,02 € invece di 17,07 €. Per gli eventi la decisione registra il limite in `taxable_left`.
