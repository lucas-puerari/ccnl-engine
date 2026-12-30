# Esempi { #examples }

Usa questi script per integrare il motore nei casi più comuni. Ogni file in `docs/examples/` viene eseguito in CI da `tests/integration/italian_payroll_engine/api/test_docs_examples.py`: se cambia l'API e un esempio si rompe, la build fallisce.

## Verifica: perché questo importo? { #trust-why-this-number }

Per capire il netto, controlla tre aspetti: origine delle regole, loro versione e rapporto sulle funzionalità disponibili.

```python
--8<-- "docs/examples/explanation/example.py"
```

## Primi passi { #basics }

### Trova un CCNL e i suoi livelli { #find-a-ccnl-and-its-levels }

Cerca per nome o slug prima di scegliere il livello. Il catalogo mostra livelli e date di validità.

```python
--8<-- "docs/examples/catalog/example.py"
```

### Confronta un cedolino di esempio { #compare-an-example-payslip }

Dalla radice del repository esegui `python docs/examples/period/example.py`. I file [request.json](examples/compare-case/request.json) e [provider.json](examples/compare-case/provider.json) contengono il caso illustrativo. Gli importi derivano dall'output del motore con differenze etichettate: non sono una prova indipendente. L'aliquota INAIL di 12 per mille è illustrativa, non quella di un datore di lavoro reale. L'esempio mostra differenze, tolleranza, decisioni e totali esclusi dal confronto. Se mancano dati, controlla i blocchi prima di fidarti del confronto.

### Controlla una busta paga { #check-a-payslip }

Prendi mese, CCNL, livello e totali dal cedolino. Il motore calcola i propri totali e li confronta con quelli che inserisci. Una differenza non dimostra un errore. Leggi i blocchi, aggiungi i dati mancanti (per esempio il comune o i [saldi dei mesi precedenti](engine/opening-state.md)) e ripeti il confronto.

```python
--8<-- "docs/examples/check_payslip/example.py"
```

### Simula un anno { #simulate-a-year-of-pay }

Indica contratto, livello e tipo di rapporto. La simulazione mostra lordo, netto e costo del datore per ogni cedolino. Non usare il risultato per pagare finché resta un blocco. Vedi [come calcolare l'anno intero](engine/index.md#full-year-calculate_competence_year).

```python
--8<-- "docs/examples/simulate_year/example.py"
```

### Calcola un periodo { #quickstart }

Per installare il pacchetto e fare il primo calcolo, segui la [guida iniziale](getting-started/index.md). Qui trovi un esempio con più dati.

```python
--8<-- "docs/examples/period/example.py"
```

### Leggi il risultato { #reading-the-result }

`PayrollEngine.calculate_period()` restituisce un `PeriodResult` per la singola esecuzione: stato, lordo del periodo, netto, costo del datore di lavoro, dettaglio dei contributi INPS, calcolo IRPEF e voci retributive.

```python
--8<-- "docs/examples/result/example.py"
```

## Tipi di contratto { #contract-types }

### Tempo determinato { #fixed-term-tempo-determinato }

Leggi [i tipi di rapporto](domain/employment-types.md#fixed-term-tempo-determinato) per il contributo aggiuntivo e le esclusioni.

```python
--8<-- "docs/examples/fixed_term/example.py"
```

### Apprendistato { #apprenticeship-apprendistato }

Nella progressione percentuale la retribuzione è una percentuale del livello di destinazione. Cresce con `months_elapsed`.

```python
--8<-- "docs/examples/apprenticeship/example.py"
```

## Componenti della paga { #pay-components }

### Detrazioni per familiari { #family-deductions }

Una `FamilyComposition` con familiari a carico aumenta le detrazioni dell'art. 12 TUIR e il netto. Le detrazioni dipendono dal reddito complessivo annuo. Indica con `CurrentYearTaxFacts` anche il reddito esterno a questo rapporto, compreso zero, altrimenti il risultato non è liquidabile. Leggi [le detrazioni per familiari](engine/fiscal-adjustments.md#family-deductions-art-12-tuir).

```python
--8<-- "docs/examples/family/example.py"
```

### Scatti di anzianità { #seniority-increments-scatti-di-anzianità }

Passa l'anzianità riconosciuta in `Employment.seniority` come `SeniorityFact` con data e fonte. Se non la conosci, il dato manca: non vale zero. La categoria determina gli scatti specifici.

```python
--8<-- "docs/examples/seniority/example.py"
```

### Fondo pensione { #pension-fund-previdenza-complementare }

Indica l'iscrizione al fondo CCNL in `Employment.pension_fund`. Senza iscrizione il motore non registra contributi al fondo. Leggi [la previdenza complementare](engine/pay-components-funds.md#pension-funds-previdenza-complementare).

```python
--8<-- "docs/examples/pension_fund/example.py"
```

### Saldi progressivi { #year-to-date-chaining }

Passa `closing_state` di un calcolo come `opening_state` del successivo. Così proseguono l'IRPEF progressiva e i totali da inizio anno.

```python
--8<-- "docs/examples/balance/example.py"
```

### Calendario aziendale { #company-calendar-calendar-override }

Imposta in `payment_dates` la data di pagamento di una mensilità aggiuntiva. Per un accordo aziendale più favorevole del CCNL usa `CalendarOverride` e indica il motivo. Per gli elementi mensili di un accordo aziendale o territoriale usa invece `EmployerProfile.second_level_elements`. Leggi [il secondo livello](engine/second-level.md).

```python
--8<-- "docs/examples/calendar/example.py"
```

## Fisco { #fiscal }

### Addizionali regionali e comunali { #regional-and-municipal-surcharges-addizionali }

Passa `regione` (codice regionale ISO 3166-2:IT, per esempio `IT-45`) e `comune_belfiore` (codice Belfiore, per esempio `F257`) per includere le addizionali. Il conguaglio determina l'addizionale di un anno. Il motore la trattiene a rate nell'anno seguente: importa l'obbligo del conguaglio precedente con `OpeningBalances.surtax_obligations`. Controlla `result.assurance.calculation` e `result.decisions`. Una tabella sconosciuta, oppure `regione` o `comune_belfiore` impostati a `None` (decisione `residence_unknown`), rende il calcolo `incomplete` e il risultato non liquidabile.

```python
--8<-- "docs/examples/surtax/example.py"
```

### Dicembre pagato a gennaio { #december-paid-in-january-tax-year-and-conguaglio }

L'anno fiscale comprende i pagamenti effettuati nell'anno (art. 51 c. 1 TUIR). Se paghi dicembre entro il 12 gennaio, resta reddito dell'anno di competenza; dopo quella data apre l'anno fiscale successivo. `calculate_tax_year` calcola i pagamenti di un anno fiscale ed effettua il conguaglio sull'ultimo. `calculate_competence_year` calcola i cedolini di un anno di competenza, anche quando il pagamento cade in anni fiscali diversi.

```python
--8<-- "docs/examples/tax_year/example.py"
```

### Lavoro domestico { #domestic-work-lavoro-domestico }

I contributi INPS sono importi fissi per ora. Il datore di lavoro non trattiene l'IRPEF. Devi indicare `weekly_hours`.

```python
--8<-- "docs/examples/domestic/example.py"
```
