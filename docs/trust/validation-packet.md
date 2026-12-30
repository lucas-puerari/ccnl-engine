# Pacchetti di validazione

Usa un pacchetto per registrare il confronto tra il motore e un risultato che non ha calcolato. Ogni confronto esterno utile allo stato di verifica richiede un JSON in `tests/knowledge/italian_payroll_engine/period/validation_packet/`. Il controllo `scripts/provenance/check.py --schema` rifiuta pacchetti incompleti.

## Cosa dichiara un pacchetto { #what-a-packet-declares }

| Sezione | Campi | A cosa serve |
|---|---|---|
| `artifact` | `id`, `kind`, `sha256` | Identifica e fissa tramite hash il risultato con cui il motore viene confrontato: `provider_output`, `official_worked_example`, `hand_oracle` o `engine_provisional` |
| `provenance` | `source`, `obtained_on`, `independence`, `anonymisation`, `retention` | Fonte, indipendenza dal motore e dalle fonti del bundle, rimozione dei dati personali e diritto di conservazione |
| `inputs` | `scenario` e dati della richiesta (`ccnl_id`, `level_code`, `year`, `month`, `headcount`, `contract_type`, residenza, date di assunzione e cessazione, ore, eventi...), con le chiavi per ricostruire il cedolino osservato | Permette a fornitore e motore di rifare il caso |
| `outputs` | Per totale: `output`, `value`, `perimeter`, `tolerance`, `rounding`, `result`, `explanation` | Dichiara ogni confronto |
| `review` | `reviewer`, `date`, `owner`, `review_by` | Revisore, data del controllo, responsabile e data del prossimo controllo |
| `versions` | `engine`, `bundle`, `provider` | Versioni confrontate |
| `limits` facoltativo | `limit`, `text_evidence` | Cosa la prova non dimostra e relativo testo; vedi la [matrice](validation-matrix.md) |

`scenario` può essere `ordinary_month`, `partial_month`, `variable`, `extra_month`, `annual_conguaglio`, `termination` o `employer_cost`.

Dichiara anche i dati necessari a rendere pagabile il caso: `family_composition` (`none`), `employment_sector`, `contractual_funds`, `provincial_pay_element`, `territorial_elements` (importo mensile per codice degli elementi dell'accordo locale dichiarati dal datore), anzianità e `tfr_fund` (fondo, rivalutazioni e acconti al 31 dicembre dell'anno prima). Per il lavoro domestico indica `contributable_hours`, le ore pagate del mese soggette a INPS. `inail_rate` è facoltativo: stringa decimale non negativa in per mille ricavata dalla posizione INAIL del datore, o `"not_applicable"` solo se non è dovuto il premio. `opening` (`zero_balances_at_january`) indica saldi fiscali importati senza residui dell'anno precedente e mesi prima dell'esecuzione calcolati con gli stessi dati. `leave_carried` (`none`) indica nessuna ferie residua dall'anno prima; se non dichiarata, le ferie residue alla cessazione non vengono pagate.

Il pacchetto blocca quindi solo ciò che il motore non calcola e la posizione INAIL mancante nella fonte. I 42 pacchetti pilota sintetici non hanno una fonte per l'aliquota o l'esenzione INAIL del datore: nessuno indica `inail_rate` e tutti i 42 restano non pagabili. In 14 casi il solo blocco è `missing_fact` `inail_rate`, limitato al costo del datore. Un totale INPS senza INAIL non prova l'esenzione. Chiedi al fornitore la posizione reale prima di validare il costo completo.

## Ogni totale separatamente { #each-output-on-its-own }

`output` sceglie uno degli otto totali: `base_salary`, `gross`, `employee_contributions`, `employer_contributions`, `tax`, `net`, `tfr`, `employer_cost`. Un'aliquota INPS non valida i contributi, la paga base non valida il lordo e il netto non valida il costo del datore. Ogni voce dichiara `perimeter` (cosa include), `tolerance` in euro e centesimi e `rounding`: `half_up_cents`, `half_even_cents`, `truncate_cents`, `whole_euro`.

| `result` | Copre il totale? | Richiede |
|---|---|---|
| `match` | Sì | Nessuna spiegazione |
| `explained_difference` | Sì | `explanation` |
| `engine_bug` | No | `explanation` con la correzione |
| `artifact_error` | No | `explanation` dell'errore nel documento |
| `pending` | No | Nessuna spiegazione |

## Dai pacchetti allo stato di verifica { #from-packets-to-readiness }

Per ogni totale coincidente o con differenza spiegata, un pacchetto valido aggiunge `(ccnl, output, independence)` alla [matrice di validazione](validation-matrix.md). `artifact.kind` determina l'indipendenza: `provider_output` e `official_worked_example` valgono come risultato del fornitore, `hand_oracle` come calcolo manuale; `engine_provisional`, calcolato dal motore in attesa del fornitore, non copre nulla. Il controllo dello stato usa queste terne. Così un totale di un CCNL verificato esce dall'elenco `provider output` di `scripts/provenance/readiness/baseline.json`.

## Pacchetti dei CCNL verificati { #the-packets-of-the-verified-ccnls }

Ogni CCNL verificato ha un pacchetto per scenario. I tre pilota sono `commercio-confcommercio` livello 4, `metalmeccanico-federmeccanica` C3 ed `edilizia-ance-impiegati` livello 4. Si aggiungono `pubblici-esercizi-fipe-angem-ristorazione-collettiva` livello 4, `turismo-federalberghi` livello 5 e `pubblici-esercizi-fipe-angem` livello 4: in tutto 42 pacchetti di input per un impiegato assunto il 1 gennaio 2025, residente in IT-25 / A005, pronti per un fornitore paghe. I casi `employer_cost` iscrivono il lavoratore al fondo pensione del CCNL e indicano 60 dipendenti, tranne il lavoro domestico con datore familiare; confrontano solo la quota del datore. I casi `variable` di `edilizia-ance-impiegati` e ristorazione collettiva dichiarano la base oraria dello straordinario, non verificata nel bundle. Un test controlla la presenza dei pacchetti: quando promuovi un CCNL da `draft`, aggiungili nella stessa modifica.

Finché il fornitore non li calcola, sono `engine_provisional`, validi ma con `result` `pending` e senza copertura. `tests/knowledge/italian_payroll_engine/period/validation_packet/test_packets.py` li fissa ai valori odierni del motore. Se una modifica voluta cambia i valori, riscrivili spiegando il motivo e registra data e `rewritten_because` in `review`; lascia invariati quelli che coincidono:

```bash
uv run python -m tests.knowledge.italian_payroll_engine.period.validation_packet.runner \
    --reason "why the values move"
```

Un totale conta solo se il programma lo ha calcolato. Con paga digitata e aliquote proprie del programma, contano INPS, imposte, netto e TFR calcolati dal programma; paga base, lordo e costo del datore composti da importi digitati restano `pending`. `provenance` indica cosa è stato digitato.

Un caso può richiedere due pacchetti per coprire totali diversi:

| CCNL e casi | Cosa prova e cosa resta aperto |
|---|---|
| `autoscuole-unasca_ordinary_month` | Paga uguale ma digitata: imposte, netto e TFR confrontati; paga e INPS `pending` |
| `autoscuole-unasca_ordinary_month_own_table` | Stesso lavoratore, tabella e riga INPS proprie del programma senza importi digitati: spiega paga base, lordo, INPS, TFR e costo del datore |
| `aziende-termali-federterme` | Stessa coppia ai livelli 3 e 1; nessun fondo pensione nel CCNL (art. 76 II), quindi nessuno nel caso `employer_cost` |
| `pubblici-esercizi-fipe-angem` | Livelli 5 e 4 sulla riga INPS del programma; al livello 5 sono digitati solo rinnovo e due elementi del fondo: paga base, lordo e costo restano `pending` |
| `logistica-trasporto-confetra` | Livelli 3S e 3, personale viaggiante C3: nel primo EDR 2021 ed EAR sono digitati, perciò lordo e costo `pending`; nel secondo paga base uguale a quella del programma, i due elementi spiegano la differenza nel lordo |
| `pubblici-esercizi-fipe-angem-ristorazione-collettiva` | Due casi al livello 4, marzo e ottobre 2026, sulla tabella del CCNL affine senza dati digitati: nei due mesi la tabella firmata della ristorazione ha gli stessi importi |
| `turismo-federalberghi` | Due casi al livello 5: nel primo paga tutta digitata, valgono INPS, imposte, netto e TFR con aliquote proprie; il secondo usa la tabella del programma di ottobre 2015 senza dati digitati |
| `commercio-confcommercio` | Due casi al livello 4: nel primo sono digitati due elementi del datore esterno ai fondi, 16,00 € e 5,35 €; nel secondo nulla |
| `terziario-confesercenti`, `dmo-federdistribuzione` | Primo al livello IV con paga digitata, secondo al livello VI sulla tabella Commercio Confcommercio; `dmo-federdistribuzione` al livello III sulla stessa tabella. Il programma non ha tabelle proprie: gli importi sono uguali per livelli e date verificati riga per riga. Eccezioni: livello II (1.701,07 € contro 1.701,04 € da novembre 2025) e indennità quadri (260,77 € contro 260,76 €). Si provano importi e regole INPS, imposte e TFR, non le clausole proprie; `limits` indica le divergenze fra i testi |
| `istituzioni-servizi-socio-assistenziali-anaste` | Solo il primo tipo, livello 4: manca la tabella nel programma, paga digitata e paga base, lordo e costo `pending`; lacuna dichiarata nel riferimento dello stato di verifica |
| `gomma-plastica-federazione-gomma-plastica` | Level F in March 2026: the program holds a 2022 table, with later increases entered by us. Its own-table packet checks that older minimum; the 2026 packet compares the program's INPS, tax, net and TFR calculations, not the entered base salary or gross. Employer cost is `pending`. |
| `tessile-smi` | Livello 3, marzo 2026: la tabella del programma si ferma a gennaio 2017 e 277,86 € sono digitati da noi. Un secondo pacchetto usa quella tabella senza importi digitati e spiega la differenza con le tabelle firmate. Il primo confronta INPS, imposte, netto e TFR calcolati dal programma; paga base, lordo e costo del datore restano `pending` |
| `vigilanza-privata-assiv` | Livello 4 (guardia), marzo 2026: la tabella del programma si ferma a febbraio 2015 (1.258,88 €, l'importo stampato anche nel rinnovo firmato del 2023) e 160,00 € sono digitati da noi. Un secondo pacchetto usa quella tabella senza importi digitati e segue gli aumenti sulle tabelle firmate. Il primo confronta INPS, imposte, netto e TFR: le differenze sono spiegate al centesimo; paga base, lordo e costo del datore restano `pending` |
| `legno-lapidei-artigianato-confartigianato` | Settore legno, livello D, marzo 2026: la tabella del programma è quella di marzo 2024 e 90,00 € sono digitati da noi. Il primo pacchetto confronta INPS, imposte, netto e TFR; paga base, lordo e costo restano `pending`. Il secondo usa la tabella del programma senza importi digitati e spiega la differenza |

I tre mesi ordinari del lavoro domestico usano tabella paga e righe INPS del programma, senza importi digitati. Sono invece digitati la fascia INPS e, per due casi, le 30 ore settimanali: i pacchetti confermano gli importi orari, non fascia e ore. Il fornitore non dà il costo del datore: sommiamo noi le sue quattro componenti.

Quando arriva il risultato del fornitore, registra `artifact` con `kind` e `sha256`, `provenance`, `versions.provider`, i valori e un `result` per totale. Solo allora può coprire qualcosa.

## Registrare il confronto con un fornitore (Federmeccanica C3) { #how-to-record-a-provider-reconciliation-federmeccanica-c3 }

`metalmeccanico-federmeccanica_ordinary_month.json` è il primo caso calcolato da un fornitore: impiegato a tempo indeterminato pieno, marzo 2026, 20 dipendenti, nessun familiare a carico, IT-25/A005. Saldi iniziali di gennaio a zero; gennaio e febbraio calcolati con gli stessi dati. PagheOpen 02.80.34, programma paghe open source eseguito localmente sui dati sintetici, ha esportato un cedolino fissato con SHA-256. Calcolo manuale e confronto automatico sono in `test_federmeccanica_reconciliation.py`.

Registra solo i totali calcolati dal fornitore. Gli altri restano `pending`, non coprono nulla e compaiono in `provider.pending`; il loro `value` resta quello del motore. PagheOpen non calcola il premio INAIL per cedolino e non include mètaSalute: `employer_contributions` ed `employer_cost` restano aperti in `scripts/provenance/readiness/baseline.json`. `inputs.inail_rate = "9.5"` per mille è ancora **illustrativo** (vedi `assumptions`): serve la posizione reale del datore per chiudere entrambi.

`provider_status: reconciled` contiene:

```json
{
  "provider_status": "reconciled",
  "provider": {
    "totals": {"<computed output>": "..."},
    "pending": ["<output the provider does not compute>"],
    "progressivi": {"opening": "...", "jan_feb": "...", "march": "..."},
    "excluded_items": [],
    "perimeter": {"<computed output>": "..."},
    "tolerances": {"<computed output>": "0.01"},
    "date": "YYYY-MM-DD", "reason": "...", "closure_evidence": "...",
    "artifact_sha256": "64 lowercase hexadecimal characters", "provider_version": "..."
  }
}
```

`totals` e `pending` elencano senza sovrapposizioni tutti gli otto totali; `perimeter` e `tolerances` quelli calcolati. Registra `excluded_items` anche se vuoto. Specifica per ogni totale se comprende INAIL, mètaSalute, addizionali, 13ª mensilità e TFR; indica arrotondamento, progressivi e differenze. Conserva documento e SHA-256, data, revisore, versione, anonimizzazione e diritto di conservazione in provenienza e revisione. Il test respinge campi mancanti, valori del pacchetto diversi da quelli del fornitore, totali aperti dichiarati coperti e differenze oltre la tolleranza propria del totale (`compare_totals`). Non chiamare cedolino indipendente del fornitore un calcolo manuale o un'aliquota INAIL illustrativa non verificata.
