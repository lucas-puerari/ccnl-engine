# Decisioni e tabelle delle addizionali { #surtax-decisions }

Vuoi capire se puoi usare l’addizionale calcolata? Leggi il motivo della decisione. L’esempio mostra che a gennaio il comune è noto, ma l’imposta annua si determina solo al conguaglio.

```python
from datetime import date
from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=1),
    payment_date=date(2026, 1, 27),
    employment=Employment(
        ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
    ),
    employer=EmployerProfile(headcount=Headcount(50)),
    facts=PeriodFacts(comune_belfiore="F257"),
))
for decision in result.decisions:
    if decision.capability == "addizionale_comunale":
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
determined_at_conguaglio 0
```

## Decisione annuale

In ogni esecuzione di un sostituto d'imposta trovi in `result.decisions` una `CalculationDecision` per addizionale e anno fiscale. La funzione è `addizionale_regionale` o `addizionale_comunale`, senza `inputs["component"]`. Al conguaglio, per una giurisdizione indicata, `amount` è l'addizionale annua sul reddito imponibile annuo; nelle altre esecuzioni non viene determinata. `inputs` contiene codice, nome della riga, anno fiscale e imponibile. `rule` e `rule_version` indicano l'insieme di regole del bundle.

| `reason_code` | Stato | Importo | Significato |
|---|---|---|---|
| `determined_at_conguaglio` | `final` | 0 | Prima del conguaglio, la tabella esiste ma l'importo annuo non è ancora determinato. |
| `table_applied` | `final` | calcolato | Riga dell'anno applicata: scaglioni, oppure aliquota sul reddito intero e detrazioni legate solo al reddito per la regione. |
| `dependent_provisions_not_applied` | `provisional` | calcolato | Regione con agevolazioni per familiari o disabilità non applicate; è dichiarato un figlio o un familiare disabile. La segnalazione `regional_surtax_dependent_provisions_not_applied` le riporta. |
| `prior_year_rates_in_force` | `final` | calcolato | Aliquote comunali di anno precedente (`inputs["rates_year"]`), da elenco recuperato dopo il 20 dicembre (riga `derived`). Non possono più entrare in vigore nuove delibere (art. 14 c. 8 D.Lgs. 23/2011): restano le aliquote vigenti (art. 1 c. 169 L. 296/2006). |
| `prior_year_rates_applied` | `provisional` | calcolato | Aliquote dell'anno prima (`inputs["rates_year"]`), elenco recuperato entro il 20 dicembre (riga `assumed`): può ancora entrare in vigore una delibera. Segnalazione `municipal_surtax_prior_year_rates`. |
| `specific_exemptions_not_applied` | `provisional` | calcolato | Esenzione comunale per una categoria di reddito, per esempio lavoro dipendente sotto un limite, non applicata. Segnalazione `municipal_surtax_specific_exemptions_not_applied`. |
| `below_exemption_threshold` | `final` | 0 | L'imponibile rientra nella soglia di esenzione regionale o comunale. |
| `no_irpef_due` | `final` | 0 | IRPEF netta annua, al lordo meno le detrazioni, pari a zero: addizionale non dovuta. |
| `table_unknown` | `incomplete` | `None` | Codice ben formato, ma senza riga nella tabella dell'anno fiscale. |
| `residence_unknown` | `incomplete` | `None` | `regione` o `comune_belfiore` è `None`: non si conoscono giurisdizione e importo dovuto. `inputs["fact"]` e il blocco `requirement_unresolved` indicano `facts.regione` o `facts.comune_belfiore`. `rule` vale `dlgs446-1997-art50-c5` o `dlgs360-1998-art1-c4`; `rule_version` è l'anno fiscale. Mai `not_applicable`: residenza ignota non esclude l'addizionale. |

`table_unknown` produce a ogni esecuzione, non solo al conguaglio, una `CalculationIssue` `regional_surtax_unknown` o `municipal_surtax_unknown`. Non determina l'addizionale; periodo e anno sono `incomplete` e **non pagabili così**.

Anche `residence_unknown` rende l'esecuzione `incomplete`, con `calculation_issue`, `capability_not_computed` e `requirement_unresolved`. In questo caso il motore:

- non determina, trattiene, rimborsa né rinvia l'addizionale dell'anno, neppure al conguaglio, e non carica la tabella annua;
- trattiene comunque le rate già importate, che conservano la giurisdizione originaria;
- al conguaglio non registra una rata di acconto comunale dell'anno: la assorbirebbe il saldo, che qui non può calcolare;
- non apre obblighi per l'anno dopo, e lo stato finale ha `history_known=False`.

Ogni esecuzione successiva, anche la prima dell'anno fiscale seguente, ha il blocco `missing_fact opening_state` finché ricalcoli il conguaglio con la residenza. Vedi [Stato iniziale](opening-state.md).

Il conguaglio e ogni rata aggiungono una decisione per componente, con la stessa funzione, `inputs["component"]` (`regional_balance`, `municipal_balance`, `municipal_advance`), `inputs["reference_year"]` e `inputs["jurisdiction"]`:

| `reason_code` | Importo | Significato |
|---|---|---|
| `deferred_to_installments` | rinviato | Il conguaglio apre l'obbligo; indica `inputs["installments_total"]` e, per il saldo, `inputs["advance_withheld"]`. |
| `withheld_at_termination` | trattenuto | L'ultima esecuzione del rapporto trattiene l'addizionale dell'anno in una volta. |
| `surtax_refunded` | negativo | Restituisce la differenza quando il trattenuto annuo, di solito l'acconto, supera il dovuto. |
| `installment_posted`, `last_installment_posted` | trattenuto | Rata di obbligo precedente, con `inputs["installment_number"]`, `installments_total`, `residual_before`. |
| `settled_at_termination` | trattenuto | Residuo di obbligo precedente nell'ultima esecuzione del rapporto. |

Le addizionali sono dovute solo se è dovuta IRPEF netta delle detrazioni (art. 50 c. 2 D.Lgs. 446/1997; art. 1 c. 4 D.Lgs. 360/1998). Se le detrazioni azzerano l'IRPEF lorda, non sono dovute.

### Credito per imposte estere { #foreign-tax-credit }

Entrambi gli articoli considerano anche il credito per imposte pagate all'estero: l'art. 50 c. 2 D.Lgs. 446/1997 cita i «crediti di cui agli articoli 14 e 15» del TUIR nella vecchia numerazione (l'art. 15 ora è l'art. 165); l'art. 1 c. 4 D.Lgs. 360/1998 cita l'art. 165. Vedi [Credito estero al conguaglio](fiscal-adjustments.md#foreign-tax-credit-at-the-conguaglio). Se il credito azzera l'IRPEF netta, entrambe le decisioni sono `no_irpef_due`.

### Aliquote regionali 2026 { #regional-rates-of-2026 }

Le righe regionali 2026 derivano dal MEF e conservano URL e data di pubblicazione. Vedi [Provenienza e revisione](../trust/provenance.md). Per Molise e Puglia, con due delibere 2026, il bundle usa la più recente, che aumenta le aliquote ai sensi dell'art. 1 c. 174 L. 311/2004.

Il motore applica le agevolazioni legate solo al reddito:

| Regione | Regola |
|---|---|
| Valle d'Aosta | Esente fino a 15.000 €; poi 1,23% sul reddito intero. |
| Trento | Deduzione di 30.000 € per redditi fino a 30.000 €, registrata come soglia di esenzione. |
| Friuli-Venezia Giulia | 0,70% sul reddito intero fino a 15.000 €, altrimenti 1,23% sul reddito intero. |
| Lazio | 1,73% sul reddito intero fino a 28.000 €; detrazione di 60 € sopra 28.000 € e fino a 30.000 €. |
| Umbria | 1,23% sul reddito intero fino a 28.000 €; detrazione di 150 € sopra 28.000 € e fino a 50.000 €. |
| Bolzano | Detrazione di 430,50 € fino a 90.000 € e fino a 125 € sopra 50.000 € (125 x (reddito - 50.000) / 25.000). |

Le detrazioni regionali non generano credito: il minimo è zero. Il motore verifica le soglie sull'imponibile IRPEF del rapporto, anche se la norma regionale parla di *reddito complessivo* (Valle d'Aosta) o include redditi tassati separatamente (Bolzano).

Il motore non applica le detrazioni per figlio (Bolzano, Campania, Piemonte, Puglia, Sardegna, Trento) né le aliquote ridotte per contribuente o familiare disabile (Marche, Veneto). La riga le descrive in `dependent_provisions`.

Se `family_composition` dichiara un figlio o un familiare disabile, la decisione regionale è `provisional`, con `regional_surtax_dependent_provisions_not_applied`; la trattenuta può essere troppo alta. Non c'è un input per la disabilità del lavoratore: senza familiari a carico, l'aliquota veneta per il contribuente disabile non viene segnalata.

### Aliquote comunali dell'anno fiscale { #municipal-rates-of-the-tax-year }

Le tabelle 2026 usano gli elenchi MEF 2026, 2025 e 2024, recuperati dopo la chiusura dell’elenco 2026.

Le aliquote dei 7.011 comuni che le hanno pubblicate o confermate per il 2026 sono `final`. Gli 882 comuni con `0*` nell'elenco chiuso non hanno mai istituito l'addizionale: hanno una riga ad aliquota zero.

Casi particolari:

- Per Bova, Campana e Palizzi la delibera 2026 è inapplicabile perché adottata dopo la scadenza. Restano le aliquote 2025 (art. 1 c. 169 L. 296/2006), con `rates_year: 2025` e stato `final`.
- Castegnero Nanto (`M439`), nato da fusione, applica aliquote diverse ai residenti dei due ex comuni: il codice non basta, quindi non ha una riga, risulta sconosciuto e impedisce il pagamento.

Finché l'elenco dell'anno resta aperto, fino al 20 dicembre, un comune senza delibera corrente conserva provvisoriamente le aliquote precedenti con riga `assumed`. La decisione è `provisional`, con `municipal_surtax_prior_year_rates`, finché non aggiorni la tabella.

Le esenzioni limitate a una categoria di reddito (per esempio lavoro dipendente fino a 12.000 €) restano come testo in `specific_exemptions`: il motore non le calcola. La riga è `provisional`, con `municipal_surtax_specific_exemptions_not_applied`. Per aggiornare i dati vedi [Operazioni sui dati](../trust/data-operations.md). Per chi mantiene le tabelle: una riga illeggibile interrompe la generazione.
