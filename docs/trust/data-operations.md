# Gestione dei dati

Usa questa pagina per aggiornare i dati CCNL e di legge, segnalare errori e valutare la compatibilità tra versioni. Prima controlla lo stato delle fonti, poi segui la procedura di aggiornamento.

## Stati degli insiemi di regole { #ruleset-states }

Ogni CCNL ha due segnali indipendenti:

| Nome | Cosa indica | Quando serve |
|---|---|---|
| `verification.readiness` | `draft`, `ai_verified`, `human_verified`: chi ha controllato i valori | Esposto come `RulesetAssurance.readiness`; applicato in modalità `operational` |
| `provenance.status` per ogni regola pagabile | `verified`, `derived`, `assumed`, `missing`: forza della fonte | Una regola letta `assumed` o `missing` rende il risultato non pagabile; `missing` anche `incomplete` |

Vedi [i tre livelli](what-is-verified.md#the-three-levels), [provenienza](provenance.md) e [criteri di promozione](../contributing/quality-and-review.md#promotion-criteria).

## Tempi indicativi di aggiornamento { #update-targets-non-binding }

Sono obiettivi tecnici, non livelli di servizio contrattuali.

| Evento | Obiettivo |
|---|---|
| Rinnovo CCNL pubblicato | Entro 60 giorni dalla firma ufficiale |
| Nuova tranche tabellare | Entro 30 giorni dalla decorrenza |
| Nuovi scaglioni o detrazioni IRPEF | Entro 14 giorni dalla pubblicazione in Gazzetta Ufficiale |
| Nuova aliquota INPS | Entro 14 giorni dalla circolare INPS |

Se il rinnovo è in corso ma non modellato, lascia aperto `effective_until` dell'insieme attivo e imposta `needs_review` sui valori tabellari interessati.

### Responsabili e prossime revisioni { #owners-and-next-reviews }

Ogni CCNL verificato indica due campi, richiesti dal controllo prove di `scripts/provenance/check.py`:

- `verification.owner`: chi aggiorna rinnovi, regole INPS e fiscali del settore nei tempi indicati;
- `verification.review_due`: la data della prossima revisione, successiva all'ultima.

Fissa la data alla prossima tranche o verifica prevista dall'accordo. Se il rinnovo è scaduto o atteso, usa la prossima verifica dello stato. Il [piano revisioni](review-plan.md) elenca responsabile e data per CCNL.

## Aggiornare la tabella delle addizionali comunali { #refreshing-the-municipal-surtax-table }

`scripts/knowledge/build.py` costruisce `surtax/municipal/<year>.json` dai CSV annuali, aggiornati ogni giorno, del MEF Dipartimento delle Finanze ([indice](https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/fiscalitalocale/nuova_addcomirpef/download/tabella.htm)). Le delibere arrivano durante l'anno: ricostruisci la tabella corrente ogni mese e dopo il 20 dicembre. Da allora l'elenco dell'anno è chiuso: contiene le aliquote vigenti o `0*` per comuni che non hanno mai istituito l'addizionale.

1. Scarica l'anno della tabella e i due precedenti in una cartella nuova, vuota e fuori dal repository. Sono file non attendibili: non aprirli con strumenti che eseguono contenuto e non eseguire nulla dalla cartella.

   ```bash
   dl=$(mktemp -d)
   base=https://www1.finanze.gov.it/finanze2/dipartimentopolitichefiscali/fiscalitalocale/nuova_addcomirpef/download/download.php
   for y in 2026 2025 2024; do curl -sSL -o "$dl/$y.csv" "$base?anno=$y"; done
   shasum -a 256 "$dl"/*.csv
   ```

2. Dalla radice del repository, passa prima il CSV più recente, la data di acquisizione e la versione successiva dell'insieme di regole (`YYYY.N`, una in più del bundle): così ogni esecuzione identifica la tabella usata.

   ```bash
   uv run python scripts/knowledge/build.py --year 2026 \
       --current "$dl/2026.csv" --previous "$dl/2025.csv" "$dl/2024.csv" \
       --retrieved YYYY-MM-DD --version 2026.N
   ```

   Il comando registra in `notes` sha256 e conteggi dei CSV; se non legge una riga, non scrive. Correggi il parser con un test oppure aggiungi una voce revisionata a `CORRECTIONS`. Non modificare il JSON a mano.
3. Confronta per codice aliquote, esenzioni e anno delle aliquote con il bundle. Elenca nella pull request i comuni le cui aliquote sono cambiate.
4. Verifica alcune righe cambiate e le città maggiori sulle pagine MEF (`.../nuova_addcomirpef/risultato.htm?lista=1&r=1&pagina=<region>.htm&pr=<province>&cc=<code>&anno=<year>`).
5. Rigenera le pagine con `uv run python scripts/documentation/contract_page/generate.py`, `uv run python scripts/documentation/trust_count/generate.py` e `uv run python scripts/documentation/capability_matrix/generate.py`; esegui i controlli di qualità.

Il build tratta questi casi:

| CSV | Risultato |
|---|---|
| Delibera dell'anno | Aliquote con scheda `derived`, URL e sezione del CSV |
| `0*` entro il 20 dicembre | Aliquote precedenti, `rates_year` indicato, `assumed`: applicazione provvisoria |
| `0*` dopo il 20 dicembre | Aliquote precedenti, `rates_year` indicato, `derived` (D.Lgs. 23/2011 art. 14 c. 8): applicazione definitiva |
| Delibera non applicabile perché tardiva | Come `0*`, fino al più vecchio elenco passato |
| `0*` in elenco precedente già chiuso | Aliquota 0, addizionale mai istituita |
| Comune fuso con `0*`, senza dato precedente o con aliquote dei singoli ex comuni | Omesso e citato in `notes`; codice ignoto, risultato non pagabile |
| Esenzione per categoria di reddito (`FLAG_NUOVA` 5 o 6) | Testo in `specific_exemptions`, risultato provvisorio |
| Provincia (`PR`) | Campo `provincia`; respinge un comune indicato con una regione diversa dalla sua per il domicilio fiscale |

Solo una revisione nominativa, umana o di un modello AI, promuove una riga a `verified`; il build non lo fa.

## Blocchi fiscali nazionali dei file settoriali { #national-tax-blocks-of-the-sector-files }

Scaglioni IRPEF, trattamento integrativo, ulteriore detrazione, sterilizzazione delle detrazioni e tetto della previdenza complementare sono comuni ai settori. Modificali solo in `sector/<year>/industria.json`, poi esegui `uv run python scripts/knowledge/national/sync.py`: li copia negli altri nove file dell'anno e ricalcola `source_hash`. `--check` fallisce se le copie differiscono. Il blocco TFR resta settoriale, in quattro varianti.

## Calendario dei dati annuali { #calendar-of-yearly-data }

Il bundle contiene gli anni restituiti da `italian_payroll_engine.catalog.supported_tax_years()`. Un pagamento in un altro anno fiscale solleva `UnsupportedTaxYearError`, che elenca gli anni disponibili. Il motore non applica come definitive le regole di un altro anno.

Se le fonti non sono ancora pubblicate, il bundle include una copia provvisoria dell'anno prima (`provisional: true`, `source_type: estimated`, record `assumed`). Un'esecuzione che la legge non è pagabile: porta il limite `provisional_ruleset` per le imposte o `provisional_inps_ruleset` per l'INPS, in attesa di pubblicazione. Le tabelle 2027 sono provvisorie (ottobre 2026); la rivalutazione TFR 2027 manca perché cambia la norma sull'imposta sostitutiva.

| Quando | Cosa fai |
|---|---|
| Prima settimana di ogni mese | Ricostruisci `surtax/municipal/<year>.json` corrente dal MEF, come [sopra](#refreshing-the-municipal-surtax-table). Registra data e fonte dell'ultima esecuzione completa. |
| Dopo il 20 dicembre | Consolida l'anno: ogni riga costruita dopo la chiusura MEF è definitiva; poi ricostruisci la copia provvisoria dell'anno successivo. Nel 2026, fatto il 28 dicembre. |
| Metà gennaio | Inserisci l'indice ISTAT FOI di dicembre senza tabacchi dell'anno precedente in `severance/revaluation/<year>.json`. `december` resta `null` fino ad allora; senza indice, l'esecuzione di dicembre con fondo TFR da rivalutare è bloccata (art. 2120 c. 4 c.c.). |
| Dopo legge di bilancio e circolari INPS | Costruisci file fiscali e INPS `<year>-<sector>.json`, somma esente, detrazioni familiari, retribuzione variabile, addizionali e rivalutazione TFR dell'anno, ciascuna scheda con fonte. Rimuovi i flag `provisional`; risolvi `provisional_ruleset` quando non resta alcun insieme provvisorio. |

Norme del 2026 da verificare nei dati 2027, secondo Normattiva letta a ottobre 2026:

| Norma | Nel 2027 | Uso del motore |
|---|---|---|
| Art. 23 DPR 600/1973 | Abrogato dal 1 gennaio 2027; subentra D.Lgs. 33/2025 (Testo unico versamenti e riscossione) | Trattenute per esecuzione e conguaglio |
| Art. 17 e art. 21 TUIR | Dal 1 gennaio 2027 sostituiti dagli artt. 19 e 23 del testo unico D.Lgs. 19 giugno 2026 n. 117, con stesse regole | Arretrati di anni precedenti; il motore cita le nuove norme dal 2027 |
| Art. 11 c. 1 TUIR | Art. 11 c. 1 del testo unico D.Lgs. 117/2026: 23%, 33%, 43% a 28.000 e 50.000 €, come nel 2026 | IRPEF provvisoria 2027 |
| L. 207/2024 art. 1 c. 6 | Trasferita nell'art. 13 del testo unico D.Lgs. 117/2026, la cui intestazione cita «articolo 1, comma 6, legge 30 dicembre 2024, n. 207» | Ulteriore detrazione e recupero |
| D.Lgs. 47/2000 art. 11 cc. 3-4 | Abrogato dal 1 gennaio 2027 da D.Lgs. 33/2025, modificato dal D.L. 200/2025 | Imposta sulla rivalutazione TFR |

## Note di rilascio e differenze economiche { #release-notes-and-economic-diff }

Ogni rilascio dei dati è pubblicato su GitHub con note nel formato:

```
## [<version>] — <date>

### CCNL <name> (<CNEL code>)
- Salary table updated: effective from <date>
  - Level 3: 1 850,00 → 1 920,00 EUR/month (+70,00)
  - ...
```

Le differenze tabellari sono in euro assoluti, quelle delle aliquote INPS e IRPEF in punti percentuali: puoi valutarne l'impatto senza simulazioni. Chi usa il software può confrontare le versioni installate del bundle.

## Segnalare errori { #reporting-errors }

Apri una issue GitHub con nome CCNL, codice CNEL, valore errato e corretto e link alla fonte ufficiale (testo CCNL, tabella o Gazzetta Ufficiale). Per errori di aliquote IRPEF o INPS che riguardano molti contratti, dillo nel titolo.

## Versioni e supporto { #versioning-and-support }

Il pacchetto è **alpha**: una versione minore (0.6 a 0.7) può rompere l'API pubblica; una patch (0.6.0 a 0.6.1) no. Le [note di rilascio](https://github.com/lucas-puerari/italian-payroll-engine/releases) elencano le pull request per titolo convenzionale. Non ci sono guida alla migrazione dell'API né periodo di deprecazione: fissa la versione esatta e leggi le note prima di aggiornarla.

Gli [stati salvati](../engine/payroll-state.md#salvare-e-ricaricare-lo-stato) restano leggibili a partire dallo schema 30 (`v0.1.0`), anche quando cambia l'API.

`italian_payroll_engine.bundle_version` combina serie di rilascio (`2026.3`) e digest del manifest. Ogni `PeriodResult` e `CompetenceYearResult` lo conserva in `bundle_version`; ogni decisione indica `rule` e `rule_version`. Per riprodurre un importo reinstalla la stessa versione e ripeti la richiesta salvata. Per confrontare rilasci e capire il digest se cambiano codice e dati, vedi [aggiornamenti](../engine/integration.md#upgrades).

italian-payroll-engine è un progetto aperto con un solo manutentore. Non offre supporto, livelli di servizio o garanzia (licenza MIT); le issue sono lette e corrette secondo disponibilità. Chi adotta il pacchetto fissa la versione, gestisce gli aggiornamenti e verifica gli importi prima di pagarli.
