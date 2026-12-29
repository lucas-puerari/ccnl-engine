# Addizionali regionali e comunali

Usa questa pagina per leggere le addizionali nel cedolino e capire quando una tabella rende il risultato provvisorio o non pagabile.

Il motore calcola le addizionali solo per le giurisdizioni indicate nella richiesta. Indica la residenza fiscale con questi campi:

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `regione` | Codice ISO 3166-2:IT, `IT-` e due cifre: `IT-45` Emilia-Romagna, `IT-25` Lombardia. Usa `IT-BZ` per Bolzano e `IT-TN` per Trento; `IT-32` (Trentino-Alto Adige) non è valido perché le province autonome stabiliscono l'addizionale separatamente. [Elenco ISO](https://www.iso.org/obp/ui/#iso:code:3166:IT); `italian_payroll_engine.catalog.regions(year)` elenca codici e nomi. | Per l'addizionale regionale. |
| `comune_belfiore` | Codice catastale Belfiore: una lettera maiuscola e tre cifre, per esempio `F257` per Modena. | Per l'addizionale comunale. |

Se passi `comune_belfiore` ma lasci `regione` a `None`, l'esecuzione ricava la regione dalla provincia del comune nell'elenco MEF dell'anno di pagamento, poi di competenza, prima di usarla. Trento e Bolzano fanno eccezione. Per esempio `A192` (Alghero) dà `IT-88`. Se l'elenco non assegna una provincia, la regione resta ignota. Una `regione` esplicita incompatibile con il comune viene respinta.

Codici malformati come `ER`, `Lombardia`, `IT45`, `f257` causano `InvalidInputError`. Un codice ben formato senza riga nella tabella dell'anno fiscale non è invece un errore di input. `None` significa residenza ignota, non assenza di addizionale. Conta il domicilio fiscale al 1° gennaio dell'anno fiscale: l'addizionale regionale spetta alla regione (art. 50 c. 5 D.Lgs. 446/1997: "alla regione in cui il contribuente ha il domicilio fiscale alla data del 1° gennaio dell'anno cui si riferisce l'addizionale stessa"); quella comunale al comune (art. 1 c. 4 D.Lgs. 360/1998: "L'addizionale è dovuta alla provincia e al comune nel quale il contribuente ha il domicilio fiscale alla data del 1° gennaio dell'anno cui si riferisce l'addizionale stessa"). Se manca il codice, il motore non sa se e quanto sia dovuto. Con un datore sostituto d'imposta registra `residence_unknown` e il blocco `requirement_unresolved`: vedi [Pagabilità del risultato](../trust/reading-a-result.md#fail-closed-payability).

```python
--8<-- "docs/examples/surtax/example.py"
```

## Quando avviene la trattenuta { #when-the-surtax-is-withheld }

Il conguaglio dell'anno N determina le addizionali di N. I cedolini di N+1 le trattengono:

| Componente | Calcolo al conguaglio di N | Trattenuta in N+1 | Codice tributo | Norma |
|---|---|---|---|---|
| Addizionale regionale N | Importo di N | Fino a 11 rate, da gennaio a novembre | 3802 | art. 50 c. 4 D.Lgs. 446/1997 |
| Saldo comunale N | Addizionale N meno acconto trattenuto in N | Fino a 11 rate, da gennaio a novembre | 3848 | art. 1 c. 5 D.Lgs. 360/1998 |
| Acconto comunale N+1 | 30% dell'addizionale sul reddito di N; aliquota e soglia di N, oppure di N+1 se il bundle contiene una delibera di N+1 pubblicata entro il 20 dicembre di N | Fino a 9 rate, da marzo a novembre | 3847 | art. 1 cc. 4-5 D.Lgs. 360/1998 |

L'art. 50 c. 4 prevede al massimo undici rate dal periodo di paga successivo al conguaglio, non oltre il periodo le cui ritenute si versano a dicembre. L'art. 1 c. 5 applica la stessa regola al saldo comunale e prevede al massimo nove rate mensili per l'acconto da marzo. Le ritenute versate a dicembre riguardano il cedolino di novembre. Il motore fa il conguaglio nell'ultimo cedolino dell'anno e:

- trattiene una rata su ogni cedolino **ordinario** nel periodo previsto. Divide in quante più rate uguali possibili, arrotonda ai centesimi e assegna il residuo all'ultima. A novembre trattiene tutto ciò che resta;
- non trattiene nulla su tredicesima, quattordicesima, cedolino di dicembre o esecuzione di rettifica;
- nell'**ultima esecuzione del rapporto** trattiene tutto il residuo in un'unica soluzione (art. 50 c. 4 e art. 1 c. 5). Questa esecuzione è anche il conguaglio dell'anno: trattiene l'addizionale regionale e il saldo comunale dell'anno, senza determinare l'acconto per l'anno dopo (istruzioni CU 2026, punto 29: "non dovrà essere compilato" alla cessazione).

Se l'acconto trattenuto supera l'addizionale comunale dovuta, il conguaglio restituisce l'eccedenza nella voce `SURTAX_REFUNDS`. Le istruzioni CU 2026, punto 26, considerano l'acconto «effettivamente trattenuto, al netto, quindi, di quanto eventualmente restituito» alla cessazione. Il motore rimborsa anche al conguaglio ordinario se il saldo determinato (art. 1 c. 5) è negativo.

Una cessazione successiva all'ultima rata è un secondo conguaglio: ricalcola l'addizionale dell'anno sul reddito finale, elimina il rinvio del primo conguaglio e trattiene la differenza rispetto a quanto già trattenuto al primo. Ogni debito conserva la regione o il comune dell'anno che lo ha determinato: le rate in N+1 non leggono `regione` e `comune_belfiore` delle esecuzioni di N+1.

### Primo anno gestito dal motore { #first-year-computed-by-the-engine }

In N il motore trattiene solo le addizionali già determinate da un conguaglio precedente. Se inizi a calcolare un rapporto da gennaio 2026, importa saldi 2025 e acconto 2026 determinati dal conguaglio 2025 del precedente fornitore o del datore. Passa `OpeningBalances.surtax_obligations` e `municipal_advance_withheld`. Senza questi dati il motore **non trattiene addizionali nel 2026** e rimanda tutta l'addizionale 2026 al 2027. Il datore che ha certificato gli importi 2025 deve comunque trattenerli nel 2026.

Per un assunto in N senza precedente rapporto con lo stesso datore, non si trattiene l'acconto N, che dipende dal conguaglio dell'anno prima. Il conguaglio N determina tutta l'addizionale comunale come saldo; calcola l'acconto N+1 sul reddito pagato da questo datore in N.

## Decisioni sulle addizionali { #surtax-decisions }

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

`table_unknown` produce a ogni esecuzione, non solo al conguaglio, una `CalculationIssue` `regional_surtax_unknown` o `municipal_surtax_unknown`. Non determina l'addizionale; periodo e anno sono `incomplete` e **non pagabili così**. Anche `residence_unknown` rende l'esecuzione `incomplete`, con `calculation_issue`, `capability_not_computed` e `requirement_unresolved`. Non determina, trattiene, rimborsa né rinvia l'addizionale dell'anno, neppure al conguaglio, e non carica la tabella annua. Trattiene comunque le rate già importate, che conservano la giurisdizione originaria. Al conguaglio non registra una rata di acconto comunale dell'anno: la assorbirebbe il saldo, che qui non può calcolare. Non apre obblighi per l'anno dopo; lo stato finale ha `history_known=False`. Ogni esecuzione successiva, anche la prima dell'anno fiscale seguente, ha il blocco `missing_fact opening_state` finché ricalcoli il conguaglio con la residenza. Vedi [Stato iniziale](opening-state.md).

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

`regionale-2026.json` deriva dalle pagine MEF Dipartimento delle Finanze per regione o provincia autonoma (`addregirpef.php?reg=NN&anno=2026`, consultate il 27 settembre 2026). Ogni riga conserva URL, data di pubblicazione MEF e provenienza `derived`. Vedi [Provenienza e revisione](../trust/provenance.md). Per Molise e Puglia, con due delibere 2026, il bundle usa la più recente, che aumenta le aliquote ai sensi dell'art. 1 c. 174 L. 311/2004.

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

Il motore non applica le detrazioni per figlio (Bolzano, Campania, Piemonte, Puglia, Sardegna, Trento) né le aliquote ridotte per contribuente o familiare disabile (Marche, Veneto). La riga le descrive in `dependent_provisions`. Se `family_composition` dichiara un figlio o un familiare disabile, la decisione regionale è `provisional`, con `regional_surtax_dependent_provisions_not_applied`; la trattenuta può essere troppo alta. Non c'è un input per la disabilità del lavoratore: senza familiari a carico, l'aliquota veneta per il contribuente disabile non viene segnalata.

### Aliquote comunali dell'anno fiscale { #municipal-rates-of-the-tax-year }

L'acconto N+1 usa aliquota e soglia vigenti nell'anno prima (art. 1 c. 4), quindi quelle di N al conguaglio N. Anche il saldo N le usa. `scripts/knowledge/build.py` genera `comunale-2026.json` dai CSV MEF dell'*elenco generale* 2026, 2025 e 2024, scaricati il 28 dicembre 2026 (sha256 nelle note del file), dopo la chiusura dell'elenco 2026 il 20 dicembre.

Le aliquote dei 7.011 comuni che le hanno pubblicate o confermate per il 2026, inclusi Milano, Roma, Napoli e Torino, sono `final`. Gli 882 comuni con `0*` nell'elenco chiuso non hanno mai istituito l'addizionale: hanno una riga ad aliquota zero. Per Bova, Campana e Palizzi la delibera 2026 è inapplicabile perché adottata dopo la scadenza. Restano le aliquote 2025 (art. 1 c. 169 L. 296/2006), con `rates_year: 2025` e stato `final`. Castegnero Nanto (`M439`), nato da fusione, applica aliquote diverse ai residenti dei due ex comuni: il codice non basta, quindi non ha una riga, risulta sconosciuto e impedisce il pagamento.

Finché l'elenco dell'anno resta aperto, fino al 20 dicembre, un comune senza delibera corrente conserva provvisoriamente le aliquote precedenti con riga `assumed`. La decisione è `provisional`, con `municipal_surtax_prior_year_rates`, finché non aggiorni la tabella.

Le esenzioni limitate a una categoria di reddito (`FLAG_NUOVA` 5 e 6, per esempio lavoro dipendente fino a 12.000 €) restano come testo in `specific_exemptions`: il motore non le calcola. La riga è `provisional`, con `municipal_surtax_specific_exemptions_not_applied`. Per aggiornare i dati vedi [Operazioni sui dati](../trust/data-operations.md). Una riga che lo script non riesce a leggere interrompe la generazione.
