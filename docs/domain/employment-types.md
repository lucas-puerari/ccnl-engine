# Tipi di rapporto di lavoro

Scegli un tipo di `italian_payroll_engine.inputs` e passalo come `Employment.contract_type`. Non ha un valore preimpostato. Dal tipo dipendono il contributo in più per la NASpI (l'indennità di disoccupazione) e l'importo minimo della detrazione per lavoro dipendente (art. 13 del TUIR, il testo unico delle imposte sui redditi). I tre rapporti di lavoro dipendente differiscono per durata, contributi INPS e calcolo della paga. Per il quadro giuridico, vedi [tempo determinato](components.md#8-fixed-term-tempo-determinato) e [apprendistato](components.md#6-apprenticeship-apprendistato-professionalizzante).

## Tempo indeterminato { #permanent-tempo-indeterminato }

È il rapporto senza data di fine: per la legge è la forma comune di rapporto di lavoro (D.Lgs. 81/2015 art. 1). Si applicano le aliquote INPS piene. Gli altri tipi si confrontano con questo.

```python
--8<-- "docs/examples/period/example.py"
```

## Tempo determinato { #fixed-term-tempo-determinato }

È un contratto con una data di fine. Lo regolano gli artt. 19 e 21 del D.Lgs. 81/2015. La **causale** è il motivo che giustifica una durata più lunga. La **proroga** sposta la data di fine; il **rinnovo** è un nuovo contratto dopo la fine del precedente.

- **Durata.** Il contratto può durare fino a 12 mesi senza causale. Può durare di più, fino a 24 mesi, solo con almeno una causale (art. 19 c. 1, testo in vigore dal 28 giugno 2026):

    - a) un caso previsto dai contratti collettivi dell'art. 51;
    - b) se mancano quei casi, nei contratti collettivi applicati in azienda, un'esigenza tecnica, organizzativa o produttiva individuata dalle parti (in quel testo questa possibilità ha come termine il 31 dicembre 2026);
    - b-bis) la sostituzione di altri lavoratori.
- **Senza causale oltre 12 mesi,** il contratto diventa a tempo indeterminato dal giorno in cui supera i 12 mesi (art. 19 c. 1-bis).
- **Più contratti.** Tra lo stesso datore e lo stesso lavoratore, per mansioni di pari livello e categoria legale, i contratti a termine non superano in tutto 24 mesi, anche se separati da interruzioni. Contano anche le missioni di pari livello e categoria svolte, per lo stesso datore, da lavoratori che l'agenzia di somministrazione ha assunto a termine. I contratti collettivi possono disporre diversamente, e le attività stagionali sono escluse. Oltre il limite il rapporto diventa a tempo indeterminato (art. 19 c. 2).
- **Un contratto in più.** Fermo il limite del c. 2, le stesse parti possono stipularne un altro, di 12 mesi al massimo, presso la direzione territoriale del lavoro (art. 19 c. 3).
- **Proroghe e rinnovi.** Nei primi 12 mesi sono liberi. Dopo serve una causale, salvo che per le attività stagionali (art. 21 c. 01).
- **Numero di proroghe.** Serve il consenso del lavoratore e la durata iniziale deve essere sotto i 24 mesi. Sono al massimo quattro in 24 mesi, qualunque sia il numero dei contratti: dalla quinta il rapporto è a tempo indeterminato (art. 21 c. 1).

Il comma 1 (limiti di 12 e 24 mesi e causali) non si applica ai contratti delle pubbliche amministrazioni. Non si applica neppure a quelli di università private, istituti ed enti di ricerca e società pubbliche di ricerca con lavoratori chiamati a insegnare, fare ricerca o svolgere le attività collegate elencate nella legge. Per questi contratti restano le regole precedenti al D.L. 87/2018 (art. 19 c. 5-bis).

A parità di livello, il lordo è uguale a quello del tempo indeterminato. Il netto può cambiare per i redditi fino a 15.000 euro: il motore usa un minimo della detrazione dell'art. 13 TUIR di 690 euro l'anno, che sale a 1.380 se almeno un rapporto considerato è a termine ([regole fiscali](../engine/fiscal.md)). Il datore di lavoro paga inoltre una maggiorazione INPS per la NASpI, contro l'uso sistematico di rapporti precari.

### Maggiorazione NASpI { #naspi-surcharge }

La L. 92/2012 art. 2 (testo Normattiva vigente il 7 ottobre 2026) prevede:

- **c. 28**: 1,4% dell'imponibile INPS a carico del datore di lavoro per ogni rapporto non a tempo indeterminato. Ogni rinnovo, anche in somministrazione, aggiunge 0,5 punti percentuali all'aliquota precedente: 1,4%, 1,9%, 2,4%, 2,9% (periodo aggiunto dal D.L. 87/2018 art. 3 c. 2; circ. INPS 121/2019 par. 2.3). Una proroga non è un rinnovo. Non contare i rinnovi firmati prima del 14 luglio 2018 (stessa circolare, par. 2.2 e 2.3). L'aumento non vale per il lavoro domestico.
- **c. 29**: niente maggiorazione per chi sostituisce assenti (lett. a), attività stagionali del DPR 1525/1963 e dei CCNL di Bolzano della lett. b-bis (lett. b), apprendisti (lett. c), pubbliche amministrazioni dell'art. 1 c. 2 D.Lgs. 165/2001 (lett. d), prestazioni fino a tre giorni nel turismo e nei pubblici esercizi del D.Lgs. 81/2015 art. 29 c. 2 lett. b (lett. d-bis).
- **c. 3**: l'intero articolo non si applica agli operai agricoli, sia a tempo determinato sia indeterminato.
- **D.L. 87/2018 art. 1 c. 3**: i contratti di ricerca e docenza di università private ed enti di ricerca pagano l'1,4%, senza aumento per i rinnovi.

Passa a `FixedTerm` questi fatti:

| Campo | Cosa indica | Se è `None` |
|---|---|---|
| `renewals` | Rinnovi con lo stesso datore dal 14 luglio 2018, compreso il contratto attuale come ultimo | Se è dovuto l'aumento, blocco `missing_fact renewals` |
| `naspi_exclusion` | `NaspiExclusion.NONE`, `REPLACEMENT`, `SEASONAL`, `PUBLIC_ADMINISTRATION`, `SHORT_SERVICE` o `RESEARCH` (1,4% senza aumento) | Se il settore applica la maggiorazione, blocco `missing_fact naspi_exclusion` |

Gli apprendisti usano `Apprentice`, non un'esclusione di `FixedTerm`: non pagano la maggiorazione. Nemmeno gli operai agricoli sono un'esclusione di `FixedTerm`: l'insieme di regole agricoltura esenta la categoria `operaio`. Se il livello non determina la categoria, compare il blocco `missing_fact category`.

Finché manca un fatto, gli importi applicano la maggiorazione senza esclusione né rinnovi e la decisione `inps_employer` non ha importo. La decisione registra `naspi_surcharge` (`charged`, `excluded`, `exempt_category`), `naspi_surcharge_rate` e `naspi_renewals`.

Il motore non modella il rimborso della maggiorazione dopo trasformazione a tempo indeterminato o assunzione stabile entro sei mesi (c. 30). Non interpreta neppure l'esclusione stagionale per attività definite stagionali solo dal CCNL (messaggi INPS 269/2025 e 483/2025): passa tu l'esclusione.

```python
--8<-- "docs/examples/fixed_term/example.py"
```

## Apprendistato { #apprenticeship-apprendistato }

L'*apprendistato professionalizzante* (art. 44 D.Lgs. 81/2015) forma il lavoratore per una qualifica. Il datore di lavoro paga contributi INPS ridotti. La retribuzione iniziale è inferiore al minimo del livello di arrivo. Durata e progressione retributiva dipendono dal CCNL, non dalla legge.

`Apprentice` gestisce due percorsi:

- **Percentuale**: paga pari a una percentuale del minimo del livello di destinazione, che cambia con i mesi trascorsi. Usato da molti CCNL industriali, come Metalmeccanico, Chimica ed Edilizia.
- **Sottoinquadramento**: il lavoratore è inquadrato in un livello più basso di quello di arrivo, diverso a ogni fase. Usato da molti CCNL del terziario, come Commercio e Turismo.

Il motore sceglie il percorso del livello di destinazione. Se il CCNL ne prevede più di uno per quel livello, indica il profilo del lavoratore in `Apprentice.track`, altrimenti ottieni un errore d'ingresso. Accade per i profili più lunghi di Commercio art. 68 Tabella B, Edilizia e FIPE.

```python
--8<-- "docs/examples/apprenticeship/example.py"
```

Quando la formazione ha una fine datata (`training_months` nel percorso o `Apprentice.training_ends_on`), i giorni successivi sono pagati al livello raggiunto. Il mese in cui termina è diviso come per una promozione: fino alla fine della formazione paga da apprendista, poi al nuovo livello.

Datore di lavoro e lavoratore mantengono le aliquote dell'apprendistato per dodici mesi dalla fine (D.Lgs. 81/2015 art. 47 c. 7; circ. INPS 108/2018 par. 3.2-3.3). Fa eccezione chi è stato assunto dalla mobilità o tra i beneficiari di un'indennità di disoccupazione ai sensi dell'art. 47 c. 4: indica `Apprentice.hired_on_unemployment_benefit=True`. Se non lo indichi, le aliquote restano quelle dell'apprendistato per dodici mesi e il risultato segnala il fatto mancante.

Un CCNL può anticipare la fine del primo periodo se l'apprendista è valutato idoneo (Lavanderie industriali art. 45, livello A2: 12 mesi invece di 20). Indica l'esito con `Apprentice.valuation_passed`.

Senza esito, il motore paga l'intero primo periodo. Nei mesi in cui l'esito cambierebbe la paga, mostra entrambi gli importi in un avviso, senza bloccare il cedolino. I periodi dipendono dal giorno dell'assunzione: chi è stato assunto prima del rinnovo mantiene quelli precedenti.

## Tempo parziale { #part-time-tempo-parziale }

Il tempo parziale non è un tipo di contratto: si applica a tutti e tre i rapporti (art. 4-12 D.Lgs. 81/2015). Il contratto indica le ore ridotte e la loro distribuzione nella settimana, nel mese e nell'anno (art. 5 c. 2). La retribuzione è proporzionale al lavoro svolto (art. 7 c. 1).

- **Orizzontale**: meno ore ogni giorno lavorato. Imposta `Employment.weekly_hours` sotto `full_time_weekly_hours`, come `Decimal` con al massimo due decimali (`WeeklyHours(Decimal("37.5"))`). Ogni mese paga la frazione `weekly_hours / full_time_weekly_hours` della paga a tempo pieno.
- **Verticale**: giornate intere solo in alcuni giorni della settimana oppure solo in alcuni mesi. Imposta `Employment.work_pattern` con un `WorkPattern`: ore dei sette giorni, da lunedì, la cui somma è `weekly_hours`, e/o i `months` lavorati.
- **Misto**: unisce i due schemi, per esempio 8 ore da lunedì a mercoledì da gennaio a giugno.

Fuori da `WorkPattern.months` non c'è paga mensile né minimale INPS, perché il minimale orario dell'art. 11 c. 1 non ha ore da contare. Non maturano ratei di tredicesima o quattordicesima, ferie e permessi.

Nei mesi lavorati si applica la proporzione delle ore settimanali. Le ore dei singoli giorni sono controllate rispetto a `weekly_hours`, che da solo determina la proporzione. Vedi [Componenti della paga](../engine/pay-components-part-time.md#part-time) per i limiti del modello.

**Riferimento API:** [`Permanent`](../api/inputs.md), [`FixedTerm`](../api/inputs.md), [`Apprentice`](../api/inputs.md), [`WeeklyHours`](../api/inputs.md), [`WorkPattern`](../api/inputs.md)

[Motore: componenti della paga](../engine/pay-components.md)
