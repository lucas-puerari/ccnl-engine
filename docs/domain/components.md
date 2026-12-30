# Componenti del CCNL

Questa pagina descrive le voci di un CCNL che il motore usa per calcolare la busta paga. Leggila quando devi interpretare i dati di un contratto o i risultati di un'esecuzione.

## 1. Livelli di inquadramento { #1-job-levels-livelli-di-inquadramento }

Alla assunzione assegni un livello in base a competenze e responsabilità. Può cambiare con una progressione verticale. Il minimo cresce sempre salendo di livello.

| Categoria | Chi comprende |
|---|---|
| Operaio | Lavoratori manuali |
| Impiegato | Lavoratori d'ufficio |
| Quadro | Ruoli direttivi, diversi dai dirigenti |
| Dirigente | Alta dirigenza |

## 2. Minimo tabellare { #2-base-salary-minimo-tabellare }

Il CCNL fissa il minimo per livello: il contratto individuale non può ridurlo. I rinnovi lo aggiornano a date stabilite. In `PeriodInput` indichi l'esecuzione e la data di pagamento; il motore sceglie il minimo valido alla data di competenza.

Esempio, livello Metalmeccanico C3, importi mensili lordi:

| Decorrenza | Minimo (EUR/mese) |
|---|---:|
| 2024-06-01 | 2,130.56 |
| 2025-06-01 | 2,158.26 |
| 2026-06-01 | 2,211.43 |

## 3. Indennità storiche { #3-historical-allowances-indennità-storiche }

| Voce | Cosa indica | Importo |
|---|---|---|
| Contingenza | Adeguamento al costo della vita, bloccato a novembre 1993 (L. 438/1992) | Dipende dal livello |
| EDR | Elemento Distinto della Retribuzione, introdotto nel 1993 | 10,33 €/mese |
| Terzo elemento | Voce propria del settore | Variabile |

Se il CCNL ha conglobato contingenza ed EDR, il minimo pubblicato le comprende e non compaiono righe separate. Altrimenti il motore somma le voci distinte.

## 4. Scatti di anzianità { #4-seniority-increments-scatti-di-anzianità }

Gli scatti aumentano la retribuzione a intervalli di servizio presso l'azienda, non in base all'età. Non sono una promozione di livello.

| Parametro | Cosa indica |
|---|---|
| Cadenza | Mesi tra scatti: per esempio 24 nel Metalmeccanico e 36 nel Commercio |
| Importo | Somma fissa per livello stabilita dal CCNL |
| Massimo | Numero di scatti accumulabili, spesso 5 |

Alcuni CCNL cambiano cadenza: per esempio, i primi 4 scatti ogni 24 mesi, poi ogni 36 mesi.

## 5. Mensilità aggiuntive e divisore orario { #5-additional-months-and-hourly-divisor }

### Mensilità aggiuntive { #additional-months }

Leggi `parameters.additional_months` nel contratto: misura le mensilità equivalenti di retribuzione, non il numero di cedolini. La tredicesima vale di norma una mensilità; alcuni contratti prevedono anche la quattordicesima, intera o parziale. Per Cooperative Sociali il valore è 13.5: tredicesima intera e metà quattordicesima.

| Cosa indica | Tipo | Cooperative Sociali |
|---|---|---|
| Mensilità equivalenti | `ExtraMonthEntitlement` | 13.5 |
| Cedolini nell'anno | `PayrollRunCount` | 14 |
| Scadenze delle trattenute IRPEF | `WithholdingSchedule` | 14, con quattordicesima di giugno pari a 0.5 |

Il motore proietta l'IRPEF sulle scadenze di `WithholdingSchedule`: per ciascuna usa la retribuzione prevista per il tipo di esecuzione, ordinaria o aggiuntiva nella sua frazione. L'ultima fa il conguaglio sull'imponibile definitivo. Un valore strettamente tra 12 e 13, cioè una tredicesima parziale, non è ammesso.

Questi numeri valgono per l'anno intero. Se il rapporto dura meno, esistono solo le esecuzioni dei mesi interessati; la mensilità aggiuntiva ha una propria esecuzione solo se il rapporto comprende il mese di pagamento. Le trattenute seguono i pagamenti effettivi dell'anno fiscale. Ogni mensilità aggiuntiva paga un dodicesimo per ogni mese utile della sua finestra di maturazione, con almeno 15 giorni utili. Alla cessazione, il motore paga i ratei non ancora corrisposti nell'ultima esecuzione ordinaria.

### Divisore orario { #hourly-divisor-divisore-orario }

Il divisore trasforma la retribuzione mensile in paga oraria. Deriva dall'orario settimanale normale del CCNL: leggi `parameters.hourly_divisor` nel JSON del contratto. Non usare il valore di un altro CCNL.

## 6. Apprendistato professionalizzante { #6-apprenticeship-apprendistato-professionalizzante }

Il contratto può applicare una percentuale alla paga oppure assegnare per un periodo un livello inferiore. La [guida ai tipi di rapporto](employment-types.md#apprenticeship-apprendistato) descrive i due modelli con un esempio eseguibile; le [pagine dei contratti](../contracts/index.md) riportano fasi, mesi e percentuali effettivi.

## 7. Part-time { #7-part-time }

Il part-time riduce in proporzione alle ore concordate minimo, scatti e gran parte delle indennità. Gli importi individuali fissi *ad personam*, pattuiti fuori dalle tabelle del CCNL, non si riducono.

## 8. Tempo determinato { #8-fixed-term-tempo-determinato }

Il tempo determinato può modificare i contributi del datore di lavoro. Leggi nella [guida ai tipi di rapporto](employment-types.md#fixed-term-tempo-determinato) maggiorazione, esclusioni ed esempio.

## 9. Contributi previdenziali (INPS) { #9-social-contributions-inps }

### Contributi percentuali, escluso il lavoro domestico { #percentage-based-all-sectors-except-domestic-work }

Lavoratore e datore di lavoro versano percentuali della retribuzione lorda fino al massimale IVS annuo. Le aliquote variano per settore, dimensione del datore e tipo di contratto. I file `sector/` del bundle danno le aliquote per anno e settore.

Per i dipendenti pubblici, `meta.public_pension_fund` indica il fondo della Gestione Dipendenti Pubblici: CTPS per lo Stato (8.80% lavoratore, 24.20% datore), CPDEL per enti locali e sanità, CPS per medici e veterinari della sanità (8.85% e 23.80%).

Il fondo di fine servizio usa l'80% della retribuzione: ENPAS per lo Stato, senza tredicesima, INADEL negli altri casi, con tredicesima. Imposta `Employment.public_end_of_service`:

| Valore | Cosa succede |
|---|---|
| `tfs` | Il lavoratore versa 2.50%; l'amministrazione 7.10% (ENPAS) o 3.60% (INADEL). Non matura TFR. |
| `tfr_inps` | L'amministrazione versa 9.60% o 6.10%. Il lordo diminuisce del 2.50% non più versato dal lavoratore: `public_tfr_reduction` è una voce negativa fuori dagli imponibili INPS e TFR (DPCM 20 dicembre 1999 art. 1 c. 3). Netto, imponibile e costo restano pari al TFS. L'INPS matura il TFR figurativamente, l'esecuzione non lo registra. |
| `tfr_employer` | Enti pubblici non economici ed enti di ricerca maturano il TFR direttamente e non versano nulla alla Gestione. |

Con tempo determinato o iscrizione a Perseo Sirio o Espero si applica il TFR: `tfs` produce `InvalidInputError`. Se lasci `None`, i contributi di fine servizio restano fuori e compare `public_end_of_service_unknown`.

Ogni dipendente pubblico versa inoltre lo 0.35% dell'imponibile pensionistico alla Gestione credito (L. 662/1996 art. 1 c. 242), voce `credit_employee`. Negli enti di diritto pubblico diversi da Stato, Province e Comuni si versa anche l'Assicurazione Sociale Vita, ex ENPDEP (INPS circ. 104/2014): 0.027% a carico del lavoratore e 0.093% del datore sull'imponibile pensionistico. Indicala in `EmployerProfile.public_life_insurance`. Nei CCNL della scuola statale e delle forze di polizia non è dovuta; negli altri, finché non la indichi, l'esecuzione è incompleta con `public_life_insurance_unknown`.

I docenti a tempo indeterminato dell'infanzia e della primaria (`CCNLParameters.enam_levels`) versano ENAM: 1% dell'80% dello stipendio (L. 93/1957 art. 3), voce `enam_employee`. Lo stipendio esclude la IIS conglobata, che il bundle non distingue: resta il limite `enam_base`.

### Contributi orari fissi, lavoro domestico { #flat-hourly-rate-domestic-work }

Per il lavoro domestico l'INPS pubblica contributi fissi per ora, per fascia retributiva: non si applica una percentuale al lordo.

### Imponibile contributivo { #contribution-base }

L'imponibile INPS comprende il lordo dell'esecuzione e gli eventi soggetti a contributi. Non puoi escludere un'indennità fissa: i dati del contratto rifiutano `contribution_relevant = false`. Dall'imponibile TFR restano fuori le indennità con `tfr_relevant = false` (art. 2120 c. 2 c.c., «salvo diversa previsione dei contratti collettivi»). Le escludono anche gli imponibili che derivano dal TFR: fondi pensione e fine servizio pubblico.

## 10. IRPEF e addizionali { #10-irpef-and-surcharges }

### IRPEF { #irpef }

L'IRPEF è progressiva sull'imponibile, cioè lordo meno contributi INPS del lavoratore. Aliquote e scaglioni cambiano per legge ogni anno e sono nei file `sector/`. La detrazione per lavoro dipendente (art. 13 TUIR) diminuisce al crescere del reddito e si azzera intorno a 50.000 €.

Con imponibile fra 8.500 € e 28.000 €, spetta il trattamento integrativo (art. 1 D.L. 3/2020): 1.200 €/anno. Il datore, come sostituto d'imposta, lo paga nel cedolino (art. 1 c. 3) e lo compensa con le imposte da versare.

### Addizionale regionale { #addizionale-regionale }

La Regione fissa l'aliquota sull'imponibile. Leggi i file `surtax/regional/` del bundle.

### Addizionale comunale { #addizionale-comunale }

Il Comune, identificato dal codice catastale, fissa l'aliquota sull'imponibile. Leggi `surtax/municipal/`.

### Eccezione per il lavoro domestico { #domestic-work-exception }

Il datore domestico non è sostituto d'imposta ai sensi dell'art. 23 c. 1 DPR 600/1973 (art. 33 c. 1 D.Lgs. 33/2025 dal 2027). Il cedolino non trattiene IRPEF né addizionali e non paga trattamento integrativo, somma esente o ulteriore detrazione: li riconosce solo il sostituto (D.L. 3/2020 art. 1 c. 3; L. 207/2024 art. 1 c. 7). Il lavoratore dichiara il reddito e paga direttamente. Leggi [Motore: lavoro domestico](../engine/domestic-work.md).

## 11. Trattamento di fine rapporto (TFR) { #11-tfr-trattamento-di-fine-rapporto }

Ogni anno il TFR matura per 1/13.5 della retribuzione rilevante (art. 2120 c.c.). L'imponibile TFR è il lordo senza gli elementi marcati `tfr_relevant = false`.

La L. 297/1982 art. 3 cc. 15-16 aumenta l'aliquota IVS del datore dello 0.50% dell'imponibile INPS e sottrae tale contributo dal TFR del periodo, anche se destinato a un fondo pensione. Lo 0.50% è già nell'aliquota IVS del datore (23.81% nell'industria): il costo lo conta una volta sola. Il motore sottrae dall'accantonamento fino a capienza, usando l'imponibile IVS dell'esecuzione, inclusi gli eventi esclusi dall'imponibile TFR.

| Caso | Trattamento della quota |
|---|---|
| Industria, terziario, artigianato, credito, edilizia, agricoltura | Si sottrae lo 0.50% (INPS circ. 208/1982, B, anche per gli agricoli). |
| Pubblica amministrazione senza FPLD; lavoro domestico con contributi orari e senza imponibile IVS percentuale | La quota resta intera, benché il lavoro domestico sia citato dal c. 15. |
| Apprendisti | La quota resta intera: lo 0.50% non è dovuto (INPS circ. 70/2007, nota 5). |
| Aliquota TFR contrattuale superiore alla quota di legge, come 8.63% per operai agricoli a termine | La quota resta intera. Se è solo arrotondata, come 7.40% negli ortofrutticoli, si applica la sottrazione. |

Il TFR non destinato a un fondo pensione va al Fondo Tesoreria INPS se il datore è obbligato (L. 296/2006 art. 1 cc. 755-756). La soglia è di almeno 50 dipendenti medi nel 2006 o nell'anno di inizio attività (DM 30 gennaio 2007 art. 1 c. 6). Dal 2026 vale anche per chi raggiunge la soglia più tardi, sulla media dell'anno precedente, con almeno 60 dipendenti nel 2026 e 2027 (c. 756 in vigore dal 12 agosto 2026). Esistono lavoratori esclusi (DM art. 1 c. 8); sono esclusi anche datori domestici e pubbliche amministrazioni. Il Fondo riceve la quota al netto dello 0.50%. Il numero di dipendenti nella singola esecuzione non decide l'obbligo: chi chiama ne indica l'esito con `Employment.tfr_treasury_fund`.

Il fondo, esclusa la quota dell'anno, si rivaluta il 31 dicembre dell'1.5% più il 75% dell'aumento annuo dell'indice ISTAT FOI senza tabacchi (art. 2120 c. 4 c.c.; L. 81/1992 art. 4 c. 1). Sulla rivalutazione grava un'imposta sostitutiva del 17% a carico del fondo (D.Lgs. 47/2000 art. 11 cc. 3-4). Il datore versa l'acconto entro il 16 dicembre e il saldo entro il 16 febbraio. Leggi [Voci retributive: TFR](../engine/pay-components-tfr.md#tfr).

## 12. Contrattazione di secondo livello { #12-second-level-bargaining-contrattazione-di-secondo-livello }

Accordi aziendali o territoriali aggiungono al CCNL premi di produttività, maggiorazioni per turni e welfare. Per ogni voce puoi configurare separatamente il trattamento INPS e TFR e la riduzione per apprendistato.

Per un `BonusEvent` di tipo `productivity_bonus`, il motore calcola il regime di imposta sostitutiva applicabile. Chi chiama passa il premio e i dati necessari a verificarne i requisiti. Leggi [Regimi di imposta sostitutiva](../engine/substitute-tax-regimes.md).

---

→ [Guida all'uso della libreria](../domain/employment-types.md)  
→ [Configurazioni dei contratti disponibili](../contracts/index.md)
