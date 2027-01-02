# Liquidare il TFR

Nel cedolino finale passa `TerminationTFREvent`. Il motore distingue il TFR da pagare e l’imposta da trattenere. L’esempio riguarda un rapporto iniziato e finito nello stesso mese.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import Permanent, EmploymentPeriod, TerminationCause

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                date(2026, 3, 1), date(2026, 3, 20),
                ended_by=TerminationCause.DISMISSAL, just_cause=False,
            ),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(TerminationTFREvent(date(2026, 3, 20)),)),
    )
)
for decision in result.decisions:
    if decision.capability == "termination_tfr":
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
tfr_due 126.20
average_rate 0
```

## Liquidazione alla cessazione { #settlement-at-the-termination }

Inserisci `TerminationTFREvent(event_date)` nel cedolino che chiude il rapporto: il motore liquida il TFR e l'imposta separata (artt. 17 c. 1 lett. a e 19 c. 1 TUIR, testo in vigore fino al 31 dicembre 2026). La data deve essere `EmploymentPeriod.ended_on`, anche se paghi dopo.

Sono rifiutati un evento duplicato, una data diversa, un rapporto aperto e straordinari, assenze e altri eventi di lavoro fuori dal rapporto.

1. **TFR dovuto:** `tfr_fund` dell'anno precedente, più quote maturate presso il datore nell'anno di cessazione (`PeriodState.accrual.tfr_quotas`, compresa la quota del cedolino), più rivalutazione dell'anno al netto del 17%. Un rapporto iniziato nell'anno non ha saldo iniziale.
2. **Imponibile:** TFR dovuto meno `tfr_fund.revaluations` già tassate negli anni precedenti e rivalutazione dell'anno.
3. **Reddito di riferimento:** imponibile x 12 / (mesi di servizio / 12). Conta i mesi del rapporto e le frazioni di almeno 15 giorni come mesi interi (art. 2120 c. 1 c.c.).
4. **Aliquota media:** IRPEF lorda sul reddito di riferimento con gli scaglioni dell'anno di cessazione, divisa per quel reddito, senza arrotondare. Se gli scaglioni in vigore al 31 dicembre 2006 danno meno imposta, valgono quelli (L. 296/2006 art. 1 c. 9). L'imposta è imponibile x aliquota, sul conto `separate_tax` con codice di versamento della liquidazione. Gli uffici la riliquidano sulla media dei cinque anni precedenti: non è un importo del cedolino.
5. **Anticipazioni (art. 19 c. 4 TUIR):** per l'aliquota conta l'intero TFR, comprese le anticipazioni. Passa `tfr_fund.advances_taxable`, l'imponibile delle anticipazioni al netto delle loro rivalutazioni, e `tfr_fund.advances_tax`, le trattenute precedenti. Il motore aggiunge il primo all'imponibile per reddito di riferimento e imposta, poi sottrae detrazione e secondo: imposta = (imponibile + acconti imponibili) x aliquota meno detrazione e imposta già trattenuta.

## Rivalutazione prima di dicembre

Prima del 31 dicembre il motore rivaluta il saldo per la frazione d’anno (art. 2120 c. 5 c.c.). Somma l’1,5% per i mesi dell’anno divisi per 12 e il 75% dell’aumento dell’indice FOI dall’ultimo dicembre all’ultimo mese contato. Una frazione di almeno 15 giorni conta come mese intero. L’ISTAT pubblica un coefficiente per le cessazioni dal 15 di un mese al 14 del seguente.

Cerca `tfr_due` e `average_rate` tra le decisioni `termination_tfr`. Se l’indice non è ancora nel bundle, il motore esclude la rivalutazione dal pagamento: `revaluation_pending`, `incomplete`, con `tfr_settlement_revaluation_pending`. L’imposta resta definitiva.

## Quando mancano dati o regole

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

Ogni lacuna rende la decisione `incomplete` e il cedolino non pagabile.

Un datore che non è sostituto d'imposta (per esempio un datore domestico) non trattiene imposta separata né il 17% sulla rivalutazione. La seconda decisione è `not_withholding_agent`, con importo zero e nessun dato fiscale richiesto. Il lavoratore liquida l'imposta sostitutiva nella dichiarazione dei redditi (art. 11 c. 4 D.Lgs. 47/2000). `tfr_revaluation` espone il 17% come `worker_substitute_tax`, solo informativo; non calcola quello degli anni precedenti.

## Casi particolari

Un contratto a termine di durata effettiva non oltre due anni riduce l'imposta di 61,97 € l'anno (120.000 lire, art. 19 c. 1-ter TUIR). È pro rata mensile e in proporzione alle ore part time, non sotto zero. La decisione la chiama `fixed_term_deduction`.

Ogni liquidazione applica anche la detrazione del D.M. 20 marzo 2008 (L. 244/2007 art. 2 c. 514, in vigore nel 2026), con quote a quattro decimali:

| Reddito di riferimento | Detrazione |
|---|---|
| Fino a 7.500 € | 70 € |
| A 28.000 € | 50 € |
| A 30.000 € | zero |

È `cessation_deduction`. Spetta per una sola cessazione nell'anno fiscale: il motore non sa se un altro datore l'ha già concessa.

Il limite di tre decimali della Certificazione Unica 2026 riguarda il dato trasmesso, non la trattenuta.

Il TFR al Fondo Tesoreria non è una lacuna: il datore liquida anche la quota del Fondo (circ. INPS 70/2007 par. 7.1), poi la recupera nel conguaglio mensile, prima sui contributi dovuti al Fondo. La liquidazione segue le stesse regole del TFR presso il datore, qualunque sia `tfr_treasury_fund`.

Puoi passare solo `separate_tax_rate` per sostituire l'aliquota media sull'imponibile calcolato (`caller_rate`). Con `amount` e `separate_tax_rate` registri il pagamento indicato e `amount x separate_tax_rate`. Un `amount` senza aliquota è rifiutato perché il motore non può dividerlo in quote e rivalutazioni. Ogni valore passato produce una decisione `caller_override`.

Per gli altri obblighi leggi [Fondi del datore di lavoro e opzioni contributive](pay-components-funds.md).

## Cessazione per morte

Se il CCNL prevede un'anzianità minima in caso di morte, indica `eligible_death_survivor=True` solo per il coniuge superstite o per un figlio minorenne già convivente e a carico del lavoratore. Con `False` il motore paga TFR e preavviso ordinari. Se non lo indichi, paga gli importi ordinari e segnala che il risultato è provvisorio.

Il dato sta nell'evento del TFR e sceglie anche la fascia di preavviso per morte, se i due eventi sono nella stessa esecuzione. Chi è in prova, chi ha un contratto a termine e chi ha già superato il minimo mantengono l'anzianità ordinaria.
