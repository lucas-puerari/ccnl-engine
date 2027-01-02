# Addizionali regionali e comunali

Vuoi trattenere le imposte regionali e comunali? Indica il domicilio fiscale al 1° gennaio. Se riprendi un rapporto, importa gli importi già stabiliti dal precedente fornitore. Qui a gennaio si trattengono 30 € per la regione e 10 € per il comune. L’acconto comunale parte a marzo.

```python
--8<-- "docs/examples/surtax/example.py"
```

Risultato:

```text
  3802: 30.00
  3848: 10.00
  addizionale_regionale: determined_at_conguaglio
  addizionale_comunale: determined_at_conguaglio
  regional_balance: residual 300.00
  municipal_balance: residual 100.00
  municipal_advance: residual 45.00
Calculation: incomplete, payable: False
  missing_fact: inail inail_rate
  missing_fact: ulteriore_detrazione_lavoro current_year
  missing_fact: tfr tfr_treasury_fund
  missing_fact: inps_employer category
  missing_fact: pension_fund_contribution pension_fund
  addizionale_regionale: supply facts.regione
  addizionale_comunale: supply facts.comune_belfiore
Calculation: incomplete
```

`payable: False` non dipende dalle addizionali, ma dai dati dei `missing_fact`. Le ultime tre righe vengono da un secondo calcolo senza residenza.

## Codici del domicilio fiscale

| Campo | Valore |
| --- | --- |
| `regione` | Codice ISO 3166-2:IT, per esempio `IT-45`. Per Trento e Bolzano usa `IT-TN` e `IT-BZ`, non `IT-32`. `italian_payroll_engine.catalog.regions(year)` elenca i codici. |
| `comune_belfiore` | Codice catastale, una maiuscola e tre cifre. `F257` indica Modena. |

Se passi il comune senza la regione, il motore la ricava dalla provincia nell’elenco del Ministero dell'Economia e delle Finanze (MEF): prima cerca nell’anno di pagamento, poi in quello di competenza. Usa i codici autonomi per Trento e Bolzano. Se non trova una provincia, la regione resta ignota.

Una regione esplicita incompatibile con il comune o un codice malformato dà `InvalidInputError`. Un codice ben formato senza riga dà invece un calcolo incompleto.

Vale il domicilio al 1° gennaio dell’anno fiscale (art. 50 c. 5 D.Lgs. 446/1997 e art. 1 c. 4 D.Lgs. 360/1998). `None` significa che il dato non è noto, non che sei esente. Per un datore sostituto d’imposta, cioè che trattiene le imposte, questo può bloccare il pagamento.

## Quando avviene la trattenuta { #when-the-surtax-is-withheld }

Il conguaglio dell’anno N determina le addizionali. Il motore le trattiene nell’anno N+1:

| Componente | Base al conguaglio | Rate dell’anno dopo | Codice tributo |
| --- | --- | --- | --- |
| Regionale di N | Addizionale di N | Fino a 11, da gennaio a novembre | 3802 |
| Saldo comunale di N | Addizionale di N meno l’acconto trattenuto in N | Fino a 11, da gennaio a novembre | 3848 |
| Acconto comunale di N+1 | 30% dell’addizionale sul reddito di N; aliquota e soglia di N, salvo delibera di N+1 pubblicata entro il 20 dicembre di N e inclusa nel bundle | Fino a 9, da marzo a novembre | 3847 |

Il motore trattiene una rata su ogni cedolino ordinario nel periodo. Divide in quante più rate uguali possibili, arrotonda ai centesimi e trattiene il residuo entro novembre. Non trattiene rate su mensilità aggiuntive, dicembre o rettifiche (art. 50 c. 4 D.Lgs. 446/1997 e art. 1 c. 5 D.Lgs. 360/1998). Ogni debito conserva il domicilio che l’ha determinato.

Il conguaglio restituisce l’eventuale acconto comunale in eccesso in `SURTAX_REFUNDS`, anche alla cessazione. Nell’ultima esecuzione del rapporto il motore trattiene tutto il residuo e le addizionali dell’anno, ma non determina l’acconto dell’anno dopo (istruzioni CU 2026, punti 26 e 29). Se la cessazione segue un primo conguaglio e l’ultima rata, ricalcola sul reddito finale, annulla gli obblighi rinviati dal primo e trattiene solo la differenza rispetto a quanto già trattenuto.

### Primo anno gestito dal motore { #first-year-computed-by-the-engine }

Per partire a gennaio 2026 importa saldi 2025 e acconto 2026 in `OpeningBalances.surtax_obligations`. Indica anche `municipal_advance_withheld` per gli acconti già trattenuti. Senza saldi importati il motore non trattiene addizionali nel 2026 e rimanda quelle del 2026 al 2027, salvo cessazione. Il datore che ha certificato gli importi 2025 deve comunque trattenerli.

Per un nuovo assunto senza rapporto precedente con lo stesso datore non c’è un acconto derivato dal conguaglio dell’anno prima. Il conguaglio determina tutto il dovuto come saldo e calcola l’acconto successivo sul reddito pagato dal datore nell’anno.

## Decisioni sulle addizionali { #surtax-decisions }

Per capire se manca la residenza, una tabella o un’agevolazione, leggi [Decisioni sulle addizionali](surtax-decisions.md#surtax-decisions).
