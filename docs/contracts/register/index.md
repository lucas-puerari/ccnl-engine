<!-- auto-generated -- run: uv run python scripts/documentation/coverage_matrix/generate.py -->
<!-- generated: 2027-01-02 -->

# Registro tecnico

Per chi sviluppa o controlla i dati. Se cerchi il tuo contratto, parti da [Elenco dei contratti](../index.md).

**137 file: 0 verificati da una persona, 44 verificati da AI, 93 in bozza.** Comprendono i contratti pubblici ARAN e un decreto del Presidente della Repubblica (DPR 53/2025[^2]). Una bozza serve solo per simulare: la modalità `operational` non la paga (vedi [le modalità](../../trust/reading-a-result.md#simulation-and-operational-modes)). Da Python li cerchi con `search_ccnls()`.

## Quattro aspetti separati

Nessuna percentuale li mescola: un contratto può essere coperto del tutto e restare una bozza che nessuno ha ricontrollato.

- **Copertura:** cosa calcola il motore, dal registro delle funzioni del 2027. **Base** vuol dire valutato o escluso a ogni calcolo; può anche decidere che non c'è niente da pagare. **Limiti** nomina le funzioni che i dati di questo contratto lasciano a metà (una nota `missing`, o un limite del modello con effetto sugli importi).
- **Fonti:** regole che muovono importi, per tipo di prova: la legenda è sopra la tabella.
- **Clausole:** clausole del testo firmato con una risposta, su quelle lette.
- **Verifica:** chi ha controllato gli importi: ancora nessuno (bozza), un modello di AI, o una persona (vedi [i livelli](../../trust/what-is-verified.md#the-three-levels)).

## Tabella

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | Fonti: quante regole che muovono importi hanno questa prova |
|---|---|
| **v** | Verificate: valore ricontrollato sul documento citato |
| **d** | Derivate: valore letto o calcolato dal documento citato, senza un secondo controllo registrato |
| **p** | Presunte: stima o ricostruzione, la fonte non basta |
| **m** | Mancanti: nessuna fonte |

Per esempio `105 / 13 / 0 / 0`: 105 verificate, 13 derivate, nessuna presunta o mancante.

| # | CNEL | CCNL | Settore | Lavoratori[^1] | Rinnovo | Base | Limiti | Fonti (v / d / p / m) | Clausole | Verifica |
|---|---|---|---|---:|:---:|:---:|---|---|---:|:---:|
| 1 | H011 | [CCNL Terziario, Distribuzione e Servizi (Confcommercio)](commercio-confcommercio.md) | terziario | 2.353.179 | 2024 | ⏳ | base_salary (dal 01/10/2027) | 105 / 13 / 0 / 0 | 130 su 130 | 🤖 |
| 2 | C011 | [CCNL Metalmeccanici e Installatori di Impianti (Federmeccanica-Assistal)](metalmeccanico-federmeccanica.md) | metalmeccanico | 1.584.560 | 2025 | ✅ | — | 106 / 18 / 0 / 0 | 104 su 104 | 🤖 |
| 3 | S305 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN, AFAM (Alta formazione artistica, musicale e coreutica)](afam-aran.md) | Pubblica Amministrazione | 1.254.737 | 2026 | ✅ | — | 24 / 25 / 0 / 0 | 114 su 115 | 📝 |
| 4 | S305 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN, Enti pubblici di ricerca (ASI compresa)](enti-ricerca-aran.md) | Pubblica Amministrazione | 1.254.737 | 2026 | ✅ | — | 34 / 27 / 0 / 0 | 145 su 150 | 📝 |
| 5 | S305 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN](istruzione-ricerca-aran.md) | Pubblica Amministrazione | 1.254.737 | 2026 | ✅ | — | 60 / 161 / 0 / 0 | 197 su 198 | 📝 |
| 6 | S305 | [CCNL Comparto Istruzione e Ricerca 2022-2024 e 2025-2027 (trattamento economico) - ARAN, Università (personale tecnico-amministrativo e CEL)](universita-aran.md) | Pubblica Amministrazione | 1.254.737 | 2026 | ✅ | — | 22 / 23 / 0 / 0 | 150 su 151 | 📝 |
| 7 | S305 | [CCNL Comparto Istruzione e Ricerca 2025-2027 (trattamento economico) - ARAN, Università, tecnologi a tempo indeterminato](universita-tecnologi-aran.md) | Pubblica Amministrazione | 1.254.737 | 2026 | ✅ | — | 4 / 9 / 0 / 0 | 137 su 138 | 📝 |
| 8 | H501 | [CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (conviventi)](lavoro-domestico-convivente.md) | lavoro domestico | 804.464 | 2025 | ⏳ | base_salary (dal 01/01/2027) | 47 / 16 / 0 / 0 | 69 su 69 | 🤖 |
| 9 | H501 | [CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (conviventi a orario ridotto, art. 14 c. 2)](lavoro-domestico-convivente-orario-ridotto.md) | lavoro domestico | 804.464 | 2025 | ⏳ | base_salary (dal 01/01/2027) | 24 / 5 / 0 / 0 | 68 su 68 | 🤖 |
| 10 | H501 | [CCNL Lavoro Domestico — DOMINA/FIDALDO/ASSINDATCOLF (non conviventi)](lavoro-domestico-non-convivente.md) | lavoro domestico | 804.464 | 2025 | ⏳ | base_salary (dal 01/01/2027) | 48 / 2 / 0 / 0 | 69 su 69 | 🤖 |
| 11 | A011 | [CCNL Operai Agricoli e Florovivaisti — Coldiretti/Confagricoltura/CIA](operai-agricoli-florovivaisti.md) | agricoltura | circa 600.000 | 2026 | ✅ | — | 33 / 8 / 0 / 0 | 148 su 148 | 🤖 |
| 12 | H05Y | [CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turismo](pubblici-esercizi-fipe-angem.md) | turismo | 592.364 | 2024 | ✅ | — | 80 / 0 / 0 / 0 | 153 su 153 | 🤖 |
| 13 | H05Y | [CCNL per i dipendenti da aziende dei settori Pubblici Esercizi, Ristorazione Collettiva e Commerciale e Turismo - Ristorazione collettiva (aziende dell'art. 1 c. 1 par. II)](pubblici-esercizi-fipe-angem-ristorazione-collettiva.md) | turismo | 592.364 | 2024 | ✅ | — | 72 / 5 / 0 / 0 | 122 su 122 | 🤖 |
| 14 | H052 | [CCNL Agenzie di Viaggio e Turismo — Fiavet/Confcommercio](agenzie-viaggio-fiavet.md) | Turismo (agenzie di viaggio) | 562.729 | 2024 | ✅ | — | 72 / 21 / 0 / 0 | 119 su 119 | 📝 |
| 15 | H052 | [CCNL Turismo — Federalberghi/Faita](turismo-federalberghi.md) | Turismo | 562.729 | 2024 | ✅ | — | 85 / 2 / 0 / 0 | 169 su 169 | 🤖 |
| 16 | H052 | [CCNL Turismo — Federalberghi/Faita - Alberghi a una e due stelle e campeggi minori](turismo-federalberghi-alberghi-minori.md) | Turismo | 562.729 | 2024 | ✅ | — | 75 / 2 / 0 / 0 | 167 su 167 | 🤖 |
| 17 | S205 | [CCNL Comparto Sanità 2022-2024 — ARAN](sanita-aran.md) | Pubblica Amministrazione | 537.450 | 2025 | ⚠️ | base_salary | 35 / 125 / 0 / 0 | 174 su 181 | 📝 |
| 18 | I100 | [CCNL Logistica, Trasporto Merci e Spedizione (Confetra)](logistica-trasporto-confetra.md) | logistica | 531.762 | 2024 | ✅ | — | 201 / 3 / 0 / 0 | 119 su 119 | 🤖 |
| 19 | I100 | [CCNL Logistica, Trasporto Merci e Spedizione (Confetra) - Personale viaggiante](logistica-trasporto-confetra-viaggiante.md) | logistica | 531.762 | 2024 | ✅ | — | 183 / 29 / 0 / 0 | 151 su 151 | 🤖 |
| 20 | C030 | [CCNL Metalmeccanica e Installazione di Impianti — Artigianato](metalmeccanico-artigianato.md) | metalmeccanico | 513.858 | 2024 | ✅ | — | 177 / 41 / 0 / 0 | 203 su 203 | 🤖 |
| 21 | C018 | [CCNL Metalmeccanici Piccola Industria (Unionmeccanica-Confapi)](metalmeccanico-confapi.md) | metalmeccanico | 383.068 | 2026 | ⏳ | base_salary (dal 01/06/2027) | 106 / 15 / 0 / 0 | 185 su 185 | 🤖 |
| 22 | S105 | [CCNL Comparto Funzioni Locali 2022-2024 e 2025-2027 — ARAN](funzioni-locali-aran.md) | Pubblica Amministrazione | 382.820 | 2026 | ✅ | — | 19 / 41 / 0 / 0 | 161 su 170 | 📝 |
| 23 | T151 | [CCNL Cooperative Sociali (Confcooperative/Legacoop/AGCI)](cooperative-sociali.md) | servizi socio-assistenziali | 370.134 | 2024 | ✅ | — | 80 / 59 / 0 / 0 | 117 su 117 | 🤖 |
| 24 | K511 | [CCNL Servizi di Pulizia e Servizi Integrati/Multiservizi (ANIP-Confindustria)](multiservizi-anip.md) | multiservizi | 368.373 | 2021 | ⚠️ | base_salary | 143 / 16 / 0 / 0 | 78 su 81 | 📝 |
| 25 | K511 | [CCNL Servizi di Pulizia e Servizi Integrati/Multiservizi (Legacoop, Confcooperative, AGCI, Unionservizi Confapi)](multiservizi-cooperative-confapi.md) | multiservizi | 368.373 | 2025 | ⏳ | base_salary (dal 01/03/2029) | 173 / 24 / 0 / 0 | 78 su 78 | 🤖 |
| 26 | F012 | [CCNL Edilizia — Industria (ANCE), operai](edilizia-ance.md) | edilizia | 366.342 | 2025 | ✅ | — | 60 / 10 / 0 / 0 | 302 su 302 | 🤖 |
| 27 | F012 | [CCNL Edilizia — Industria (ANCE), impiegati e quadri](edilizia-ance-impiegati.md) | edilizia | 366.342 | 2025 | ✅ | — | 103 / 22 / 0 / 0 | 89 su 89 | 🤖 |
| 28 | H442 | [CCNL per i dipendenti degli studi e delle attività professionali (Confprofessioni)](studi-professionali-confprofessioni.md) | terziario | 317.554 | 2026 | ✅ | — | 60 / 35 / 0 / 0 | 151 su 151 | 🤖 |
| 29 | J241 | [CCNL per i lavoratori dipendenti dalle aziende di credito (ABI)](bancari-abi.md) | credito | 291.295 | 2023 | ⏳ | base_salary (dal 01/01/2027) | 422 / 36 / 0 / 0 | 296 su 296 | 🤖 |
| 30 | B011 | [CCNL Industria Chimica e Farmaceutica (Federchimica-Farmindustria-Assistal)](chimica-farmaceutica-federchimica.md) | chimica | 215.950 | 2025 | ⏳ | base_salary (dal 01/07/2027) | 429 / 3 / 0 / 0 | 157 su 157 | 🤖 |
| 31 | E012 | [CCNL per i lavoratori dell'industria alimentare (Federalimentare)](alimentari-federalimentare.md) | industria | 210.296 | 2024 | ✅ | — | 274 / 238 / 0 / 0 | 152 su 332 | 📝 |
| 32 | H008 | [Distribuzione Moderna Organizzata — Federdistribuzione](dmo-federdistribuzione.md) | terziario | 195.873 | 2024 | ⏳ | base_salary (dal 01/10/2027) | 110 / 11 / 0 / 0 | 153 su 153 | 🤖 |
| 33 | S005 | [CCNL Comparto Funzioni Centrali 2022-2024 e 2025-2027 — ARAN](funzioni-centrali-aran.md) | Pubblica Amministrazione — Comparto Funzioni Centrali | 192.966 | 2026 | ⚠️ | base_salary | 41 / 148 / 0 / 0 | 148 su 212 | 📝 |
| 34 | F015 | [CCNL Edilizia e Affini Artigianato](edilizia-artigianato-cna.md) | edilizia | 178.173 | 2025 | ✅ | — | 117 / 17 / 0 / 0 | 208 su 208 | 🤖 |
| 35 | B371 | [CCNL Gomma e Plastica Industria (Federazione Gomma Plastica)](gomma-plastica-federazione-gomma-plastica.md) | gomma-plastica | 161.320 | 2025 | ✅ | — | 137 / 0 / 0 / 0 | 155 su 155 | 🤖 |
| 36 | D014 | [CCNL per i lavoratori dell'industria tessile, abbigliamento, moda (SMI)](tessile-smi.md) | industria | 157.917 | 2024 | ✅ | — | 297 / 1 / 0 / 0 | 232 su 232 | 🤖 |
| 37 | T011 | [CCNL Case di Cura Private - Personale Non Medico (AIOP/ARIS)](sanita-privata-aiop-aris.md) | Sanità privata | 146.397 | 2020 | ⚠️ | base_salary | 45 / 88 / 0 / 0 | 217 su 217 | 🤖 |
| 38 | V751 | [CCNL Area Tessile-Moda e Chimica-Ceramica — Artigianato](tessile-moda-artigianato-confartigianato.md) | tessile moda chimica ceramica artigianato | 143.396 | 2024 | ✅ | — | 86 / 101 / 0 / 0 | 42 su 52 | 📝 |
| 39 | T141 | [CCNL Istituzioni Socio-Assistenziali — UNEBA](uneba-uneba.md) | servizi socio-assistenziali | 134.985 | 2025 | ✅ | — | 71 / 1 / 0 / 0 | 192 su 192 | 🤖 |
| 40 | N/A | [DPR 53/2025 e DPR 226/2026 — Forze di Polizia ad ordinamento civile (2022-2024 e 2025-2027)](forze-polizia-ordinamento-civile.md) | Pubblica Sicurezza — Forze di Polizia ad ordinamento civile | 133.775 | 2026 | ✅ | termination_notice | 73 / 507 / 0 / 0 | 62 su 70 | 📝 |
| 41 | S225 | [CCNL Area Sanità 2022-2024 — ARAN (Dirigenti Sanitari: psicologi, farmacisti, biologi, fisici, chimici)](dirigenza-sanitaria-area-sanita-aran.md) | Pubblica Amministrazione | 133.021 | 2026 | ✅ | — | 4 / 63 / 0 / 0 | 91 su 101 | 📝 |
| 42 | S225 | [CCNL Area Sanità 2022-2024 — ARAN (Dirigenti Medici e Veterinari SSN)](dirigenza-sanitaria-medico-veterinaria-aran.md) | Pubblica Amministrazione | 133.021 | 2026 | ✅ | — | 6 / 85 / 0 / 0 | 105 su 117 | 📝 |
| 43 | K411 | [CCNL Telecomunicazioni — Assotelecomunicazioni (Asstel)](telecomunicazioni-asstel.md) | telecomunicazioni | 132.714 | 2025 | ✅ | — | 4 / 179 / 0 / 0 | 184 su 188 | 📝 |
| 44 | H515 | [CCNL Acconciatura ed Estetica — Confartigianato/CNA](acconciatura-estetica-confartigianato.md) | acconciatura ed estetica | 129.883 | 2024 | ✅ | — | 50 / 2 / 0 / 0 | 88 su 88 | 🤖 |
| 45 | K540 | [CCNL Igiene Ambientale — Servizi Ambientali e di Igiene Urbana](igiene-ambientale-utilitalia.md) | servizi ambientali | 123.298 | 2025 | ✅ | — | 124 / 133 / 0 / 0 | 263 su 531 | 📝 |
| 46 | E015 | [CCNL Area Alimentazione e Panificazione — Artigianato (Confartigianato/CNA)](panificazione-artigianato-confartigianato.md) | panificazione e alimentazione artigianato | 116.360 | 2024 | ✅ | — | 11 / 144 / 0 / 0 | 48 su 67 | 📝 |
| 47 | F051 | [CCNL per i lavoratori dell'industria del legno, del sughero, del mobile, dell'arredamento e delle industrie affini (Federlegno-Arredo)](legno-arredamento-federlegno.md) | industria | 112.376 | 2026 | ⏳ | base_salary (dal 01/01/2027) | 26 / 156 / 0 / 0 | 244 su 269 | 📝 |
| 48 | I022 | [CCNL Autoferrotranvieri e Internavigatori (Mobilita/TPL)](autoferrotranvieri-internavigatori.md) | trasporti | 111.699 | 2024 | ✅ | termination_notice | 81 / 181 / 0 / 0 | 135 su 172 | 📝 |
| 49 | K700 | [CCNL Poste Italiane S.p.A. (personale non dirigente)](poste-italiane-k700.md) | Servizi postali | 109.180 | 2024 | ✅ | — | 15 / 130 / 0 / 0 | 139 su 157 | 📝 |
| 50 | K521 | [CCNL per i dipendenti delle imprese artigiane esercenti servizi di pulizia, disinfezione, disinfestazione, derattizzazione e sanificazione](pulizia-artigianato-confartigianato.md) | pulizia artigianato | 94.732 | 2025 | ✅ | — | 141 / 0 / 0 / 0 | 127 su 127 | 🤖 |
| 51 | F016 | [CCNL Edilizia — Cooperative (ANCPL/Legacoop/Confcooperative/AGCI)](edilizia-cooperative-ancpl.md) | Edilizia | circa 90.000 | 2025 | ✅ | — | 121 / 4 / 0 / 0 | 111 su 111 | 🤖 |
| 52 | A021 | [CCNL Impiegati e Tecnici Agricoli — Confagricoltura/CIA/Coldiretti](impiegati-tecnici-agricoli.md) | agricoltura | circa 80.000 | 2024 | ✅ | — | 32 / 19 / 0 / 0 | 74 su 74 | 🤖 |
| 53 | F060 | [CCNL Area Legno-Lapidei — Artigianato](legno-lapidei-artigianato-confartigianato.md) | legno arredamento lapidei artigianato | 75.633 | 2024 | ✅ | — | 167 / 1 / 0 / 0 | 203 su 203 | 🤖 |
| 54 | H121 | [CCNL Dipendenti delle Farmacie Private](farmacie-private-h121.md) | Farmacie private | 75.221 | 2021 | ✅ | — | 16 / 45 / 0 / 0 | 92 su 100 | 📝 |
| 55 | H121 | [CCNL Dipendenti delle Farmacie Private - Farmacie rurali sussidiate](farmacie-rurali-sussidiate-h121.md) | Farmacie private | 75.221 | 2021 | ✅ | — | 16 / 45 / 0 / 0 | 95 su 103 | 📝 |
| 56 | H016 | [CCNL Distribuzione Cooperativa (ANCC-Coop / Confcooperative Consumo)](distribuzione-cooperativa-ancc.md) | distribuzione-cooperativa | 72.740 | 2024 | ⏳ | base_salary (dal 01/10/2027) | 27 / 61 / 0 / 0 | 100 su 102 | 📝 |
| 57 | I320 | [CCNL Attività Ferroviarie — AGENS](trasporto-ferroviario-agens.md) | trasporto | 71.518 | 2025 | ✅ | — | 58 / 286 / 0 / 0 | 140 su 152 | 📝 |
| 58 | F018 | [CCNL Edilizia PMI CONFAPI ANIEM](edilizia-pmi-confapi-aniem.md) | Edilizia | 69.707 | 2025 | ✅ | — | 95 / 17 / 0 / 0 | 126 su 126 | 🤖 |
| 59 | G011 | [CCNL Grafici editoriali e affini industria (Assografici, AIE, ANES)](grafica-editoria-aieg.md) | grafica-editoria | 65.528 | 2023 | ✅ | termination_notice | 11 / 114 / 0 / 0 | 22 su 167 | 📝 |
| 60 | H012 | [CCNL Terziario Distribuzione e Servizi — Confesercenti](terziario-confesercenti.md) | Terziario distribuzione e servizi | 65.227 | 2024 | ⏳ | base_salary (dal 01/10/2027) | 129 / 7 / 0 / 0 | 256 su 256 | 🤖 |
| 61 | T231 | [CCNL Scuole Private Laiche (ANINSEI-Assoscuola)](scuole-private-laiche-aninsei.md) | istruzione privata laica | 63.999 | 2024 | ✅ | — | 46 / 66 / 0 / 0 | 27 su 131 | 📝 |
| 62 | K051 | [CCNL per i lavoratori delle imprese produttrici, distributrici di energia elettrica (Elettricita Futura)](elettrico-elettricita-futura.md) | industria | 60.735 | 2025 | ✅ | — | 123 / 1 / 0 / 0 | 12 su 246 | 📝 |
| 63 | A016 | [CCNL Cooperative e Consorzi Agricoli](cooperative-consorzi-agricoli.md) | cooperative e consorzi agricoli — impiegati e operai agricoli | circa 60.000 | 2024 | ✅ | — | 52 / 5 / 0 / 0 | 33 su 141 | 📝 |
| 64 | J121 | [CCNL per il personale dipendente non dirigente delle imprese di assicurazione (ANIA)](assicurazioni-ania.md) | assicurazioni | 57.281 | 2026 | ✅ | — | 64 / 9 / 0 / 0 | 12 su 194 | 📝 |
| 65 | G022 | [CCNL Carta e Cartone — Aziende Industriali (Assocarta)](carta-cartone-assocarta.md) | carta-cartone | 56.049 | 2026 | ✅ | — | 26 / 59 / 0 / 0 | 10 su 166 | 📝 |
| 66 | K321 | [CCNL Gas e Acqua — Utilitalia/Proxigas/Anfida/Assogas](gas-acqua-utilitalia.md) | gas e acqua | 55.914 | 2025 | ✅ | — | 60 / 15 / 0 / 0 | 10 su 109 | 📝 |
| 67 | HV17 | [CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (GPG)](vigilanza-privata-assiv.md) | vigilanza-privata | 55.327 | 2023 | ✅ | — | 67 / 2 / 0 / 0 | 119 su 119 | 🤖 |
| 68 | HV17 | [CCNL Istituti e Imprese di Vigilanza Privata e Servizi Fiduciari — ASSIV/ANIVP/UNIV (Servizi fiduciari)](vigilanza-privata-assiv-sf.md) | vigilanza privata — servizi fiduciari (SF) | 55.327 | 2023 | ✅ | — | 66 / 0 / 0 / 0 | 24 su 101 | 📝 |
| 69 | D018 | [CCNL Tessile-Abbigliamento-Moda PMI (Uniontessile-Confapi)](tessile-pmi-uniontessile.md) | tessile abbigliamento moda PMI | 53.767 | 2025 | ✅ | — | 62 / 1 / 0 / 0 | 24 su 191 | 📝 |
| 70 | H058 | [CCNL Turismo (Assoturismo-Confesercenti)](turismo-confesercenti.md) | turismo — alberghi, campeggi, pubblici esercizi, agenzie di viaggi | 52.092 | 2024 | ✅ | — | 63 / 7 / 0 / 0 | 32 su 279 | 📝 |
| 71 | B018 | [CCNL Chimica e Affini PMI — Unionchimica Confapi](chimica-affini-pmi-unionchimica.md) | chimica | 50.006 | 2026 | ⚠️ | base_salary | 89 / 4 / 0 / 0 | 94 su 94 | 🤖 |
| 72 | I810 | [CCNL Trasporto Aereo — Gestori Aeroportuali](trasporto-aereo-assaeroporti.md) | trasporto aereo | 46.026 | 2025 | ✅ | — | 67 / 39 / 0 / 0 | 15 su 104 | 📝 |
| 73 | E023 | [CCNL Panificazione e Settori Affini — Industria (Assipan/Fiesa)](panificazione-assipan.md) | alimentare | 43.149 | 2025 | ✅ | — | 39 / 16 / 0 / 0 | 16 su 72 | 📝 |
| 74 | D121 | [CCNL per i lavoratori addetti all'industria delle calzature](calzaturiero-assocalzaturifici.md) | industria | 42.620 | 2024 | ✅ | termination_notice | 53 / 3 / 0 / 0 | 21 su 137 | 📝 |
| 75 | T271 | [CCNL Scuole Materne — FISM](scuole-materne-fism.md) | istruzione privata cattolica per l'infanzia | 39.233 | 2026 | ✅ | — | 106 / 1 / 0 / 0 | 112 su 112 | 🤖 |
| 76 | H401 | [CCNL Dipendenti da Proprietari di Fabbricati (Confedilizia)](portieri-fabbricati-confedilizia.md) | portieri e custodi di condominio | 38.063 | 2025 | ✅ | — | 129 / 3 / 0 / 0 | 93 su 93 | 🤖 |
| 77 | J271 | [CCNL per i lavoratori delle Banche di Credito Cooperativo, Casse Rurali ed Artigiane](bcc-credito-cooperativo.md) | credito | 36.344 | 2024 | ✅ | — | 43 / 9 / 0 / 0 | 20 su 128 | 📝 |
| 78 | B254 | [CCNL Energia e Petrolio (Confindustria Energia)](energia-petrolio-confindustria.md) | energia | 36.172 | 2025 | ✅ | — | 157 / 34 / 0 / 0 | 4 su 69 | 📝 |
| 79 | T241 | [CCNL Istituzioni Formative Private (Scuole Private Religiose) — AGIDAE](scuole-private-agidae.md) | istruzione privata | 35.484 | 2026 | ✅ | — | 23 / 27 / 0 / 0 | 15 su 98 | 📝 |
| 80 | C01A | [CCNL Metalmeccanici Piccola Industria (CONFIMI IMPRESA MECCANICA)](metalmeccanico-confimi-pmi.md) | metalmeccanico | 34.141 | 2026 | ✅ | — | 49 / 22 / 0 / 0 | 18 su 275 | 📝 |
| 81 | IC35 | [CCNL Autorimesse, Noleggio Automezzi e Parcheggi (ANIASA)](autorimesse-ic35.md) | Autorimesse e noleggio automezzi | 33.077 | 2025 | ✅ | — | 71 / 36 / 0 / 0 | 16 su 100 | 📝 |
| 82 | E018 | [CCNL Dipendenti Piccola e Media Industria Alimentare (Unionalimentari-Confapi)](alimentari-pmi-unionalimentari.md) | Alimentare | 31.744 | 2025 | ✅ | — | 274 / 42 / 0 / 0 | 6 su 135 | 📝 |
| 83 | D111 | [CCNL per i lavoratori addetti alle industrie delle pelli e dei succedanei della pelle (Assopellettieri)](pelli-cuoio-industria-assopellettieri.md) | industria | 29.482 | - | ⚠️ | base_salary | 50 / 3 / 0 / 0 | 28 su 181 | 📝 |
| 84 | G016 | [CCNL Area Comunicazione — Artigianato](comunicazione-artigianato-confartigianato.md) | comunicazione grafica editoria stampa artigianato | 28.659 | 2024 | ✅ | — | 70 / 6 / 0 / 0 | 86 su 86 | 🤖 |
| 85 | B132 | [CCNL Vetro (Industrie) — Settori Meccanizzati (Prime Lavorazioni)](vetro-meccanizzato-assovetro.md) | vetro industria — settori meccanizzati | 28.035 | 2026 | ✅ | termination_notice | 411 / 1 / 0 / 0 | 3 su 101 | 📝 |
| 86 | H077 | [CCNL Impianti e Attività Sportive Profit e No-profit](impianti-sportivi-sport.md) | impianti sportivi, palestre e attività sportive | 27.029 | 2024 | ✅ | — | 53 / 4 / 0 / 0 | 12 su 128 | 📝 |
| 87 | B122 | [CCNL Ceramica Industria (Confindustria-Assopiastrelle)](ceramica-industria-confindustria.md) | ceramica | 26.969 | 2024 | ✅ | — | 65 / 8 / 0 / 0 | 9 su 106 | 📝 |
| 88 | B122 | [CCNL Ceramica Industria (Confindustria) - Ceramica sanitaria e stoviglieria](ceramica-sanitaria-stoviglieria-confindustria.md) | ceramica | 26.969 | 2024 | ✅ | — | 74 / 14 / 0 / 0 | 20 su 226 | 📝 |
| 89 | I391 | [CCNL Marittimi — Industria Armatoriale (CONFITARMA)](marittimi-industria-armatoriale.md) | navigazione marittima — personale di terra | 26.670 | 2024 | ✅ | — | 42 / 11 / 0 / 0 | 3 su 81 | 📝 |
| 90 | H05B | [CCNL Industria Turistica (Federturismo Confindustria)](industria-turistica-federturismo.md) | turismo: alberghi, campeggi e villaggi, imprese di viaggi, parchi, porti, stabilimenti balneari, intrattenimento, pubblici esercizi | 26.127 | 2024 | ✅ | — | 71 / 5 / 0 / 0 | 186 su 186 | 🤖 |
| 91 | F041 | [CCNL Lapidei — Industria (Confindustria Marmomacchine/ANEPLA)](lapidei-industria.md) | industria lapidea e delle cave | 22.667 | 2025 | ✅ | termination_notice | 65 / 25 / 0 / 0 | 22 su 150 | 📝 |
| 92 | G029 | [CCNL Comunicazione, Informatica e Servizi Innovativi PMI — Settore Informatico](informatica-pmi-unimatica.md) | informatica-servizi-innovativi | 21.147 | 2025 | ✅ | — | 87 / 1 / 0 / 0 | 96 su 96 | 🤖 |
| 93 | D271 | [CCNL Occhiali e Occhialeria — Industria (ANFAO)](occhiali-occhialeria-industria.md) | industria occhialeria e ottica | 20.640 | 2026 | ✅ | — | 97 / 7 / 0 / 0 | 9 su 61 | 📝 |
| 94 | H601 | [CCNL CED, ICT, Professioni Digitali e STP (Assoced-UGL)](ced-assoced.md) | Terziario | 19.712 | 2025 | ✅ | — | 67 / 3 / 0 / 0 | 21 su 101 | 📝 |
| 95 | B101 | [CCNL per i lavoratori dell'industria conciaria (UNIC)](concia-unic.md) | industria | 19.318 | 2024 | ✅ | — | 70 / 1 / 0 / 0 | 10 su 147 | 📝 |
| 96 | T261 | [CCNL Formazione Professionale (CNOS-FAP/CIOFS-FP/FORMA/CNF)](formazione-professionale.md) | formazione professionale | 18.203 | 2024 | ✅ | — | 8 / 32 / 0 / 0 | 14 su 124 | 📝 |
| 97 | F021 | [CCNL Laterizi e Manufatti Cementizi - Industria](laterizi-industria-f021.md) | industria | 16.535 | 2025 | ✅ | — | 62 / 62 / 0 / 0 | 27 su 116 | 📝 |
| 98 | E016 | [CCNL Alimentaristi Cooperative (Fedagripesca/Legacoop Agroalimentare/AGCI-Agrital)](alimentaristi-cooperative-e016.md) | industria alimentare — cooperative di produzione e lavoro | 15.290 | 2024 | ✅ | — | 63 / 28 / 0 / 0 | 9 su 164 | 📝 |
| 99 | C021 | [CCNL per i lavoratori addetti all'industria orafa, argentiera e della gioielleria (Federorafi)](orafi-argentieri-industria-federorafi.md) | industria | 14.074 | 2026 | ✅ | — | 46 / 32 / 0 / 0 | 13 su 100 | 📝 |
| 100 | I192 | [CCNL Autostrade e Trafori Concessionari](autostrade-trafori.md) | autostrade e trafori — addetti alle concessionarie autostradali | 13.687 | 2023 | ⚠️ | base_salary | 66 / 93 / 0 / 0 | 9 su 78 | 📝 |
| 101 | D0L1 | [CCNL Lavanderie Industriali (Assosistema Confindustria)](lavanderie-industriali-assosistema.md) | lavanderie-industriali | 13.251 | 2026 | ✅ | — | 49 / 52 / 0 / 0 | 12 su 179 | 📝 |
| 102 | C016 | [CCNL Metalmeccanica - Cooperative](metalmeccanica-cooperative.md) | metalmeccanico cooperativo | 13.145 | 2025 | ✅ | — | 67 / 6 / 0 / 0 | 25 su 227 | 📝 |
| 103 | G091 | [CCNL Radiotelevisivo — Settore Radiofonico](radiotelevisive-radiofonico.md) | radiotelevisione — settore radiofonico | 12.941 | 2026 | ✅ | — | 35 / 0 / 0 / 0 | da leggere | 📝 |
| 104 | G091 | [CCNL Radiotelevisivo — Settore Televisivo Multimediale](radiotelevisive-televisivo.md) | radiotelevisione — settore televisivo multimediale | 12.941 | 2026 | ✅ | — | 52 / 1 / 0 / 0 | da leggere | 📝 |
| 105 | F020 | [CCNL Materiali da Costruzione PMI — Lapidei (CONFAPI ANIEM)](materiali-costruzione-lapidei-confapi.md) | Industria materiali da costruzione — Lapidei piccola industria | 12.342 | 2026 | ✅ | — | 101 / 9 / 0 / 0 | 17 su 133 | 📝 |
| 106 | T091 | [CCNL RSA e Strutture Residenziali Socio-Assistenziali (AIOP)](rsa-aiop.md) | residenze sanitarie assistenziali — personale non medico | 11.594 | 2012 | ✅ | — | 96 / 3 / 0 / 0 | 26 su 132 | 📝 |
| 107 | T131 | [CCNL Istituzioni e Servizi Socio-Assistenziali (ANASTE)](istituzioni-servizi-socio-assistenziali-anaste.md) | servizi socio-assistenziali | 10.962 | 2026 | ✅ | — | 85 / 3 / 0 / 0 | 99 su 99 | 🤖 |
| 108 | F032 | [CCNL Cemento, Calce e Gesso — Industria (Federbeton)](cemento-calce-gesso-industria.md) | industria del cemento calce e gesso | 9.963 | 2025 | ✅ | — | 68 / 31 / 0 / 0 | 13 su 170 | 📝 |
| 109 | H341 | [CCNL Ortofrutticoli ed Agrumari (Import-Export)](ortofrutticoli-agrumari.md) | ortofrutticoli ed agrumari import-export | 9.160 | 2024 | ✅ | — | 66 / 0 / 0 / 0 | 15 su 137 | 📝 |
| 110 | IC91 | [CCNL per i dipendenti da autoscuole, scuole nautiche e studi di consulenza automobilistica](autoscuole-unasca.md) | autoscuole e consulenza automobilistica | 8.548 | 2026 | ✅ | — | 70 / 9 / 0 / 0 | 84 su 84 | 🤖 |
| 111 | S125 | [CCNL Area Dirigenza Funzioni Locali 2022-2024 — ARAN](dirigenza-funzioni-locali-aran.md) | Pubblica Amministrazione | 8.222 | 2026 | ✅ | termination_notice | 2 / 15 / 0 / 0 | 11 su 150 | 📝 |
| 112 | S325 | [CCNL Area Dirigenza Istruzione e Ricerca 2022-2024 — ARAN](dirigenza-istruzione-ricerca-aran.md) | Pubblica Amministrazione | 8.126 | 2026 | ✅ | termination_notice | 0 / 17 / 0 / 0 | 8 su 44 | 📝 |
| 113 | G111 | [CCNL Industrie Cineaudiovisive (ANICA)](cinema-audiovisivi-industria.md) | Cinema e audiovisivo | 8.038 | 2025 | ✅ | — | 87 / 3 / 0 / 0 | 19 su 76 | 📝 |
| 114 | T511 | [CCNL Gruppo ANAS](anas.md) | anas spa - personale non dirigente | 6.753 | 2025 | ✅ | — | 41 / 25 / 0 / 0 | 4 su 110 | 📝 |
| 115 | G211 | [CCNL Esercizi Cinematografici e Cinema-Teatrali (ANEC)](esercizi-cinematografici-anec.md) | cinema | 6.427 | 2025 | ✅ | — | 75 / 5 / 0 / 0 | 10 su 71 | 📝 |
| 116 | I911 | [CCNL Trasporto a Fune (Funivie Terrestri ed Aeree) - ANEF](funivie-anef.md) | Trasporto a fune | 6.364 | 2025 | ✅ | — | 44 / 11 / 0 / 0 | 8 su 102 | 📝 |
| 117 | S025 | [CCNL Area Dirigenza Funzioni Centrali 2022-2024 — ARAN](dirigenza-funzioni-centrali-aran.md) | Pubblica Amministrazione | 6.169 | 2025 | ✅ | termination_notice | 6 / 16 / 0 / 0 | 12 su 112 | 📝 |
| 118 | H124 | [CCNL Dipendenti delle Farmacie Municipalizzate (ASSOFARM)](farmacie-municipalizzate-assofarm.md) | Farmacie municipalizzate e partecipate da enti locali | 5.401 | 2022 | ✅ | — | 87 / 12 / 0 / 0 | 2 su 37 | 📝 |
| 119 | V925 | [CCNL Lavoratori Dipendenti Organizzazioni Sindacali (UNSIC/CONFSAL)](ooss-unsic-confsal.md) | Organizzazioni sindacali nazionali e territoriali | 5.272 | 2023 | ✅ | — | 25 / 12 / 0 / 0 | 5 su 91 | 📝 |
| 120 | I481 | [CCNL Agenzie Marittime Raccomandatarie, Agenzie Aeree e Mediatori Marittimi](agenzie-marittime-i481.md) | Agenzie marittime e aeree | 5.018 | 2024 | ✅ | — | 13 / 32 / 0 / 0 | 8 su 90 | 📝 |
| 121 | A131 | [CCNL Consorzi di Bonifica (SNEBI-FLAI-FAI-FILBI)](consorzi-di-bonifica-snebi.md) | Agricoltura | circa 4.000 | 2025 | ✅ | — | 65 / 9 / 0 / 0 | 12 su 217 | 📝 |
| 122 | A051 | [CCNL Attivita Agromeccaniche (Contoterzismo) CAI Agromec-FAI-FLAI-UILA](contoterzismo-caiagromec.md) | Agricoltura | circa 4.000 | 2024 | ✅ | — | 35 / 21 / 0 / 0 | 7 su 59 | 📝 |
| 123 | K461 | [CCNL per i lavoratori dipendenti delle aziende termali](aziende-termali-federterme.md) | turismo termale | 3.950 | 2024 | ✅ | — | 106 / 0 / 0 / 0 | 85 su 85 | 🤖 |
| 124 | H0B1 | [CCNL per i dipendenti da agenti immobiliari professionali e mandatari a titolo oneroso](agenti-immobiliari-fiaip.md) | agenzie immobiliari | 3.795 | 2025 | ✅ | — | 45 / 2 / 0 / 0 | 23 su 102 | 📝 |
| 125 | K721 | [CCNL Servizi Postali in Appalto (ASSOPOSTE)](servizi-postali-appalto-fise.md) | Servizi postali in appalto e recapito | 3.759 | 2023 | ✅ | — | 38 / 25 / 0 / 0 | da leggere | 📝 |
| 126 | K711 | [CCNL Recapito Corrispondenza (FISE-ARE)](recapito-corrispondenza-fise.md) | Recapito corrispondenza e spedizioni | 3.105 | 2023 | ✅ | termination_notice | 44 / 12 / 0 / 0 | 5 su 7 | 📝 |
| 127 | IC36 | [CCNL Noleggio Autobus con Conducente (ANAV)](noleggio-autobus-conducente-anav.md) | Trasporti - Noleggio autobus con conducente | 2.987 | 2025 | ✅ | — | 50 / 34 / 0 / 0 | 7 su 87 | 📝 |
| 128 | A141 | [CCNL Consorzi Agrari (ASSOCAP-FLAI-FAI-UILA)](consorzi-agrari-assocap.md) | Agricoltura | circa 2.133 | 2023 | ✅ | — | 48 / 18 / 0 / 0 | 5 su 122 | 📝 |
| 129 | A221 | [CCNL Organizzazioni Allevatori, Consorzi ed Enti Zootecnici (AIA-FLAI-FAI-UILA)](organizzazioni-allevatori-aia.md) | Agricoltura | circa 1.822 | 2024 | ✅ | — | 53 / 7 / 0 / 0 | 14 su 79 | 📝 |
| 130 | B282 | [CCNL Attivita Minerarie (ASSORISORSE)](attivita-minerarie-assorisorse.md) | Industria estrattiva - Miniere, cave, saline, metallurgia estrattiva | 1.670 | 2025 | ✅ | — | 93 / 2 / 0 / 0 | 10 su 162 | 📝 |
| 131 | H201 | [CCNL Fiori Freschi Recisi, Verde e Piante Ornamentali (ANCEF)](fiori-recisi-ancef.md) | Fiori recisi, verde e piante ornamentali (import-export) | 1.341 | 2023 | ✅ | — | 42 / 6 / 0 / 0 | 5 su 76 | 📝 |
| 132 | A181 | [CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Impiegati)](sistemazioni-idraulico-forestali-impiegati.md) | sistemazioni idraulico-forestali e idraulico-agrarie — impiegati | circa 860 | 2025 | ✅ | termination_notice | 34 / 1 / 0 / 0 | 1 su 1 | 📝 |
| 133 | A181 | [CCNL Sistemazioni Idraulico-Forestali e Idraulico-Agraria (Operai OTI)](sistemazioni-idraulico-forestali-operai.md) | sistemazioni idraulico-forestali e idraulico-agrarie — operai a tempo indeterminato | circa 860 | 2025 | ✅ | — | 31 / 1 / 0 / 0 | da leggere | 📝 |
| 134 | T611 | [CCNL Dipendenti Aziende Enti Pubblici Economici Federcasa](federcasa.md) | Case popolari | 661 | 2024 | ✅ | — | 7 / 35 / 0 / 0 | 3 su 66 | 📝 |
| 135 | HV51 | [CCNL Vigilanza Privata e Servizi Fiduciari FEDERDAT — GPG](vigilanza-privata-federdat-gpg.md) | vigilanza privata — guardie particolari giurate (GPG) | 596 | 2026 | ✅ | — | 35 / 2 / 0 / 0 | 15 su 120 | 📝 |
| 136 | HV51 | [CCNL Vigilanza Privata e Servizi Fiduciari FEDERDAT — SF](vigilanza-privata-federdat-sf.md) | vigilanza privata — servizi fiduciari (SF) | 596 | 2026 | ✅ | — | 31 / 0 / 0 / 0 | 10 su 87 | 📝 |
| 137 | E042 | [CCNL per i dipendenti dalle aziende di lavorazione della foglia di tabacco secco allo stato sciolto](tabacco-apti.md) | lavorazione foglia di tabacco | 243 | 2025 | ✅ | — | 49 / 24 / 0 / 0 | 11 su 83 | 📝 |

## Funzioni uguali per tutti i contratti

**Calcolo di base: a ogni calcolo, per ogni contratto** (34):

- ✅ `base_salary` (native)
- ✅ `seniority` (native)
- ✅ `worker_category` (native)
- ✅ `inps_employee` (native)
- ✅ `inps_employer` (native)
- ✅ `inail` (native)
- ✅ `contribution_exemption` (native)
- ✅ `fiscal_adjustment` (native)
- ✅ `una_tantum` (native)
- ✅ `union_dues` (native)
- ✅ `personal_withholdings` (native)
- ✅ `additional_irpef_base` (native)
- ✅ `tfr` (native)
- ✅ `tfr_revaluation` (native)
- ✅ `irpef` (native)
- ✅ `trattamento_integrativo` (native)
- ✅ `ulteriore_detrazione_lavoro` (native)
- ✅ `somma_esente` (native)
- ✅ `special_supplement` (native)
- ✅ `sunday_holiday` (native)
- ✅ `withholding_shortfall` (native)
- ✅ `shortfall_deferral` (native)
- ✅ `foreign_tax_credit` (native)
- ✅ `addizionale_regionale` (native)
- ✅ `addizionale_comunale` (native)
- ✅ `family_deductions` (native)
- ✅ `art15_deductions` (native)
- ✅ `bonus_pdr` (native)
- ✅ `rinnovo_substitute_tax` (native)
- ✅ `notte_festivi_turni_substitute_tax` (native)
- ✅ `nurse_overtime_substitute_tax` (native)
- ✅ `contractual_funds` (native)
- ✅ `pension_fund_contribution` (native)
- ✅ `assistance_contribution` (native)

**Funzioni su richiesta: si calcolano se la richiesta dichiara l'evento, il fatto o la fine del rapporto** (40):

- ✅ `maternity_leave` (native)
- ✅ `paternity_leave` (native)
- ✅ `gender_violence_leave` (native)
- ✅ `military_recall` (native)
- ✅ `wage_support` (native)
- ✅ `weather_stop` (native)
- ✅ `parental_leave` (native)
- ✅ `disability_permits` (native)
- ✅ `nursing_rests` (native)
- ✅ `board_lodging` (native)
- ✅ `meal_indennity` (native)
- ✅ `hardship_allowance` (native)
- ✅ `paid_training` (native)
- ✅ `presence_work` (native)
- ✅ `polling_duty` (native)
- ✅ `absent_teammate` (native)
- ✅ `piecework` (native)
- ✅ `termination_notice` (native)
- ✅ `extraordinary_leave` (native)
- ✅ `workplace_injury` (native)
- ✅ `termination_residual_leave` (native)
- ✅ `naspi_dismissal` (native)
- ✅ `termination_tfr` (native)
- 📝 `contract_renewal_arrears` (caller_supplied)
- 📝 `board_price` (caller_supplied)
- ✅ `disciplinary_fine` (native)
- 📝 `territorial_supplement` (caller_supplied)
- 📝 `company_supplement` (caller_supplied)
- 📝 `overtime` (caller_supplied)
- 📝 `night_work` (caller_supplied)
- 📝 `holiday_work` (caller_supplied)
- 📝 `shift_work` (caller_supplied)
- ✅ `standby` (native)
- 📝 `absence` (caller_supplied)
- ✅ `leave` (native)
- ✅ `sickness` (native)
- ✅ `fringe_benefit` (native)
- 📝 `travel_allowance` (caller_supplied)
- ✅ `welfare` (native)
- 📝 `bilateral_funds` (caller_supplied)

**Fuori dai dati di ingresso: la richiesta non ha un campo per il fatto, quindi il motore non le calcola** (0):



[^1]: Dipendenti indicati dal CNEL per il codice del contratto nel 18° rapporto sui CCNL vigenti (31 dicembre 2023): media 2022 delle denunce INPS, Conto annuale 2021 per il settore pubblico. Lavoro domestico: INPS, 2025. I contratti con lo stesso codice CNEL ripetono lo stesso totale. Igiene ambientale somma i due contratti del rapporto che ha sostituito. "Circa" indica una stima, dove il CNEL non pubblica un numero; un trattino indica che il numero manca.

[^2]: DPR 24 marzo 2025, n. 53 (GU n. 91 del 18 aprile 2025, SO): la paga delle Forze di polizia a ordinamento civile è fissata per decreto, non da un accordo depositato al CNEL.
