# Fondi del datore di lavoro e scelte contributive

Usa questa pagina per dichiarare le scelte contributive del datore di lavoro e l'adesione del lavoratore alla previdenza complementare. Se non versi fondi facoltativi, passa un insieme vuoto in `contractual_funds`.

## Esoneri contributivi { #contribution-exemptions }

Indica in `Employment.contribution_exemption` l'esonero INPS applicabile all'assunzione. Il datore di lavoro verifica i requisiti; il motore applica massimali, durate ed esclusioni.

| `measure` | Norma e assunzioni | Quota | Massimale mensile | Mesi | UniEmens |
|---|---|---|---|---|---|
| `young` | art. 22 DL 60/2024, entro il 30 aprile 2026 | 0.7, oppure 1 con crescita netta dell'organico (`share`) | 500; 650 con `territorial` | 24 | `EG35`, `ES35` |
| `women` | art. 23 DL 60/2024, entro il 31 dicembre 2026 | 1 | 650 | 24 | `ED25`, `EDZE` con `territorial` |
| `zes` | art. 24 DL 60/2024, entro il 30 aprile 2026 | 0.7 oppure 1 | 650 | 24 | `EZES` |
| `mothers` | art. 1 cc. 210-213 L. 199/2025, assunzioni nel 2026 | 1 | 666.66 | 12 a termine, 18 con `made_permanent`, 24 | `ELM3` |

Il motore sottrae dai contributi del datore quelli non esonerabili: lo 0.30% per la formazione continua, la quota FIS o del fondo di solidarietà del livello contributivo (`relief_excluded`) e l'eventuale fondo di solidarietà aggiunto alle aliquote di settore (circ. INPS 82/2026 p. 5). Applica l'esonero dopo le compensazioni sul TFR conferito (circ. 90/2025 e 91/2025). Rispetta il massimale del mese: per inizio o fine del rapporto o dell'esonero nel mese, conta i giorni coperti a 1/31 del massimale, troncato al centesimo (500/31 = 16.12); per il tempo parziale lo proporziona. Registra la voce negativa del datore e la decisione `contribution_exemption`, con il codice.

Non sono ammessi apprendisti, lavoro domestico o pubblico, dirigenti per `young` e `zes`, né assunzioni oltre la scadenza. Se le tabelle non separano l'aliquota della categoria, non applica l'esonero e segnala `contribution_exemption_exclusion_unknown`: vale per dirigenti di industria, artigianato e terziario e personale agricolo. Una mensilità aggiuntiva separata o un conguaglio lascia il massimale alla mensilità ordinaria e segnala `contribution_exemption_other_run`.

Le fonti non chiariscono se il massimale inutilizzato si riporti al mese seguente né se l'addizionale NASpI della madre a termine entri nella base. Il motore non gestisce l'esonero parziale dei cc. 153-154 L. 199/2025 né l'orario ridotto dei genitori dei cc. 214-218: mancano i decreti.

Per l'esonero IVS della lavoratrice, indica in `Employment.mothers_exemption` almeno tre figli e la data di nascita del più giovane (art. 1 c. 180 L. 213/2023, circ. INPS 27/2024). Per un contratto a tempo indeterminato, fino alla paga di dicembre 2026 e al mese in cui il più giovane compie diciotto anni, il motore esonera la quota IVS della lavoratrice (`ivs_employee`) fino a 250.00 al mese. All'inizio o alla fine del rapporto nel mese usa 8.06 al giorno; non riduce il limite per il tempo parziale. La voce negativa `mothers_ivs_exemption` riduce i contributi e aumenta l'imponibile fiscale; la decisione riporta `ELA3`. Esclude i contratti a termine e il lavoro domestico. Non include l'IVS aggiuntiva dell'1%, non citata dalla circolare.

## Ferie residue alla cessazione { #residual-leave-at-the-termination }

Alla cessazione, il motore paga ferie e permessi residui nel cedolino finale. Registra una voce `leave_settlement_item` per ciascun saldo, arrotondata una volta, secondo `it/leave/settlement`: imponibile IRPEF e INPS ordinario e base TFR. Moltiplica i giorni residui per la paga mensile divisa per il divisore CCNL (Commercio: 26); per le ore usa la paga mensile a tempo pieno divisa per il divisore orario. La paga segue la catena retributiva del livello CCNL; il superminimo individuale non è un input. Paga solo nei CCNL con base documentata: vedi [regole del lavoro](work-rules-leave.md#paid-leave-ferie-rol-and-ex-festivita).

## Scelte del datore di lavoro { #employer-options }

Se il CCNL offre alternative per lo stesso istituto, leggi `parameters.employer_options`. Passa la scelta per codice in `EmployerProfile.options` solo per il tuo CCNL e solo se vuoi discostarti dal default. Il CCNL elenca le scelte e, se fissato dal testo o da una decisione del manutentore, il default.

| Caso | Esito |
|---|---|
| Scelta omessa, default presente | Si applica il default senza blocco |
| Scelta omessa, nessun default | Blocco `missing_fact options` nei calcoli che la usano |
| Codice o scelta non previsti, oppure alternativa della sezione vigente indicata da impresa della sezione precedente (`legacy_section_applicable`) | `InvalidInputError` su `EmployerProfile.options` |

| Opzione | CCNL e scelte | Effetto |
|---|---|---|
| `patron_permits` | Logistica Confetra, personale viaggiante, sola Sezione prima, art. 60 c. 7: `holiday` (default), `permits` | Con `permits` il patrono è lavorativo e non dà la quota per coincidenza dell'art. 60 c. 2. Le 10 ore sostitutive non maturano ancora: nel mese del patrono il calcolo segnala `patron_permit_accrual` e non è liquidabile |
| `fund_association_share` | Logistica Confetra, personale, art. 66: `due` (default), `not_due` | Con `not_due`, se l'impresa è iscritta alla FAI, il datore versa al FASC il 2.5% invece del 3.1%. Se non indichi la scelta, versa il 3.1% e segnala `contractual_fund_association_share_unstated`, senza bloccare |

## Fondi bilaterali { #bilateral-funds-fondi-bilaterali }

Controlla `parameters.health_funds` del CCNL scelto. Indica in `EmployerProfile.contractual_funds` i fondi versati, oppure un insieme vuoto. Un fondo senza alternativa è dovuto comunque.

| Verifica | Regola |
|---|---|
| Fondo previsto dal CCNL | Consulta `parameters.health_funds` |
| Fondo obbligatorio o alternativo | L'obbligatorio si versa sempre; senza adesione all'alternativo si paga un elemento distinto |
| Valore di `EmployerProfile.contractual_funds` | `None` blocca se serve una scelta; un fondo indicato genera le sue quote; l'omissione di un fondo alternativo genera l'indennità |

Per quote d'iscrizione, addebiti annuali, casi regionali, solidarietà, imponibili, assenze particolari e fonti, vedi il [riferimento sui fondi bilaterali](pay-components-fund-reference.md).

## Previdenza complementare { #pension-funds-previdenza-complementare }

L'adesione è volontaria (art. 1 c. 2 D.Lgs. 252/2005): il motore non la presume. Indicala in `Employment.pension_fund` con un `PensionFundEnrolment`.

| Campo | Cosa indica | Quando serve |
|---|---|---|
| `fund_code` | Fondo previsto dal CCNL, per esempio `"ALIFOND"` per Tabacco, `"FONCHIM"` per Vetro meccanizzato o `"FONTE"` per Commercio | Un codice non previsto causa `InvalidInputError` |
| `employee_rate` | Aliquota scelta dal lavoratore | Non può scendere sotto il minimo registrato nel bundle: ALIFOND 1%, Fon.Te. 0.55% |
| `tfr_to_fund` | Se conferire il TFR maturando | Obbligatorio, senza default |

Con `pension_fund=NoPensionFund()` non compare alcuna voce: se il CCNL prevede un fondo, la decisione `pension_fund_contribution` indica `not_enrolled` e la funzionalità non è applicabile. Il default `pension_fund=None` significa informazione ignota: salvo il lavoro domestico, anche se il bundle non contiene il fondo negoziale, la decisione è `incomplete` con `required_fact_missing`, non genera voci e blocca il calcolo con `missing_fact` per `pension_fund`. Un fondo non previsto dal CCNL causa `InvalidInputError`, perché le aliquote mancano nel bundle. Vedi il [catalogo dei contratti](../contracts/index.md). Devi stabilire tu se il silenzio del lavoratore comporta il conferimento del TFR (art. 8 c. 7 D.Lgs. 252/2005): il motore non lo deduce.

Se il lavoratore aderisce, ogni calcolo registra:

| Voce | Conto | Importo | Effetto |
|---|---|---|---|
| Quota datore | `pension_fund_employer` | Aliquota CCNL per base del fondo | Costo del datore |
| Solidarietà | `employer_contributions` | 10% della quota datore | Costo del datore |
| Quota lavoratore | `pension_fund_employee` | Aliquota scelta per base del fondo | Trattenuta sul netto |
| TFR conferito | `pension_fund_tfr` anziché `tfr_accrual` o `tfr_treasury_fund` | TFR del calcolo, al netto dello 0.50% IVS aggiuntivo (art. 3 c. 16 L. 297/1982) | Nessuna variazione del costo |

**Base e aliquote.** Ogni fondo in `CCNL.parameters.employer_funds` definisce `contribution_base`: `inps_base` (default) comprende gli eventi; `tfr_base` comprende paga mensile, beni in natura ed eventi utili al TFR ed è la base dei fondi del bundle (Fon.Te., Alifond, Fondapi per alimentari PMI, Fonchim). Straordinari e premi entrano nella base INPS, non in quella TFR. L'aliquota Fonchim del datore include lo 0.25% per assicurazione premorienza e invalidità. `apprentice_rate` cambia l'aliquota del datore se `contract_type` è `Apprentice`. Fon.Te. applica le aliquote dell'Allegato 1 alla nota informativa: datore 1.55% nel Commercio (1.05% per apprendisti), 0.55% in Turismo, Pubblici esercizi e Agenzie di viaggio; lavoratore almeno 0.55% in tutti.

**Deduzione.** Dal periodo d'imposta 2026 i contributi del datore e del lavoratore sono deducibili fino a 5.300,00 € annui (`5 300.00 EUR` nelle fonti; art. 8 c. 4 D.Lgs. 252/2005, modificato dalla L. 199/2025; art. 10 c. 1 lett. e-bis e art. 51 c. 2 lett. h TUIR). Entro il limite la quota del lavoratore riduce l'imponibile; oltre il limite la quota del datore diventa imponibile. Il TFR conferito non conta. Il già dedotto è in `closing_state.cash.earnings.pension_deducted`, oppure in `OpeningBalances.pension_deducted` se importi l'anno in corso.

**Solidarietà.** Sui contributi del datore, escluso il TFR, il motore versa il 10% all'INPS; questi contributi restano fuori dalla base INPS (art. 16 c. 1 D.Lgs. 252/2005; art. 9-bis D.L. 103/1991, conv. L. 166/1991). La voce va in `employer_contributions`, non in `contribution_breakdown`, che raccoglie solo i contributi INPS sulla paga.

**Quota contrattuale fissa.** `CCNL.parameters.contractual_fund_contribution` può fissare un importo mensile per livello anche senza adesione. Nel CCNL Materiali da costruzione (lapidei), Fondapi riceve 5 € «riparametrati su base 100», pari a 6,80 € al livello 5. Il motore lo registra in `pension_fund_employer`, con solidarietà del 10% e entro il limite di deduzione, su ogni calcolo che paga il mese, non sulle mensilità aggiuntive separate. Senza adesione la decisione indica `contractual_only`; con adesione l'importo si aggiunge alle aliquote nell'input `contractual`. Per mese parziale o tempo parziale le fonti non danno una regola: il motore paga l'intero importo e segnala `contractual_fund_partial`.

**Prevedi, edilizia industria e artigianato.** Il datore versa al fondo per impiegati e quadri fra 10 e 20.50 € mensili secondo il livello, per apprendisti 10. Servono almeno 15 giorni di calendario lavorati nel mese, esclusi malattia e giorni non retribuiti. L'importo segue il tempo parziale e i ratei di tredicesima e quattordicesima; non spetta ai contratti a termine fino a tre mesi, salvo contributi volontari del lavoratore (vademecum CNCE; accordo del 4 luglio 2025). Per gli operai il motore moltiplica l'importo orario del livello, da 0.0685 a 0.1027 € (apprendisti 0.0700), per `PeriodFacts.ordinary_hours_worked`, le ore ordinarie lavorate nel mese, e arrotonda all'euro. Non paga nelle mensilità aggiuntive: per un operaio qualificato industria, 0.0801 x 160 = 12.82, quindi 13 €. Se mancano le ore segnala `contractual_fund_hours_unknown`; se manca la riga del livello, `contractual_fund_not_computed`; se la categoria del livello è incerta, `contractual_fund_category_unknown`, oppure `pay_category_unknown` se il CCNL distingue la paga per categoria.

**TFR parziale e limiti.** Chi era iscritto alla previdenza obbligatoria prima del 29 aprile 1993 può conferire parte del TFR maturando (art. 8 c. 7 lett. c e c. 9-bis D.Lgs. 252/2005). Passa la quota in `PensionFundEnrolment.tfr_share`, default 1. Il motore registra la parte conferita in `pension_fund_tfr` e il resto come `tfr_kept` in `tfr_accrual` o, con `Employment.tfr_treasury_fund`, in `tfr_treasury_fund`. Le compensazioni dell'art. 10 seguono la quota uscita dall'impresa; alla cessazione si liquida la parte rimasta. La maggiore deduzione per primi occupati dal 2007, art. 8 c. 6, relativa allo spazio dei primi cinque anni fino a metà del limite annuo dal 1 luglio 2026, resta alla dichiarazione del lavoratore: le fonti non indicano la regola per il sostituto d'imposta. Il motore usa solo il limite ordinario e dichiara `pension_extra_deduction_first_employed`. I requisiti di adesione del CCNL restano dati del singolo contratto finché non sono codificati, per esempio `multiservizi_pension_membership_eligibility`. Fondapi per tessile PMI e metalmeccanico PMI usa anche il minimo contrattuale e l'EDR; nel metalmeccanico anche l'indennità di funzione dei quadri e l'elemento dell'8ª e 9ª categoria. L'EDR e queste altre voci mancano dalla paga del bundle: l'adesione segnala `fondapi_base_elements` e blocca la liquidazione.

**Aliquote variabili e iscrizione.** `EmployerFund.employer_rate_tiers` collega l'aliquota del datore a quella scelta dal lavoratore: Fondapi chimica PMI versa l'1.66% sulla base TFR, oppure il 2.00% se il lavoratore versa almeno l'1.60% (minimo 1.06%). `EmployerFund.enrolment_fee` contiene le quote d'iscrizione una tantum del datore e del lavoratore, addebitate con il primo contributo. Il motore calcola contributi per ogni periodo che indica l'adesione: ometti `pension_fund` prima del primo versamento richiesto dal fondo (Fonchim dal mese successivo all'iscrizione, Cometa secondo la finestra sotto). Passa la data d'iscrizione in `PensionFundEnrolment.enrolled_on`; chi era già iscritto prima dell'assunzione non paga la quota. Se lasci `None` per chi si iscrive all'assunzione, il periodo in cui sarebbe dovuta la quota segnala `pension_fund_enrolled_on_unknown`.

| Fondo | Datore | Lavoratore | Quando si paga |
|---|---|---|---|
| Fon.Te. | 11.88 | 3.62 | Mese d'iscrizione |
| Fon.Te. (farmacie private) | 8.00 | 2.00 | Mese d'iscrizione, non prima del settimo mese di servizio |
| Previmoda (pelli, calzature, concia, tessile) | 5.00 | 5.00 | Mese d'iscrizione |
| Previmoda (occhialeria) | Nessuna | 2.58 | Mese d'iscrizione |
| Cometa (orafi) | 5.16 | 5.16 | Secondo la finestra Cometa |
| Previmoda (lavanderie industriali) | Nessuna | 2.58 | Mese successivo |
| Priamo | 5.16 | 5.16 | Mese d'iscrizione |
| Previambiente (multiservizi) | 5.16 | 5.16 | Mese successivo |
| Fondo Gomma Plastica | Nessuna | 3.62 | Mese successivo |
| Arco | Nessuna | 10.33 | Mese d'iscrizione; nulla per chi conferisce solo il TFR |
| Fonchim | 12.00 | 4.00 | Mese successivo |
| Cometa | 5.16 | 5.16 | Mese successivo se l'iscrizione coincide con l'assunzione; altrimenti aprile, luglio, ottobre o gennaio, almeno due mesi dopo |

`EmployerFund.minimum_service_months` indica l'anzianità continuativa necessaria: per Fon.Te. nelle farmacie private sono sei mesi (art. 81). Prima si conferisce solo il TFR; nel mese in cui maturano si paga l'intero contributo e la quota d'iscrizione, se già iscritto. L'anzianità parte da `EmploymentPeriod.uninterrupted_service_started_on`, altrimenti dall'assunzione; se manca anche questa, segnala `pension_fund_service_unknown`. Se `EmployerFund.extra_months` è false, le mensilità aggiuntive separate hanno base zero. Byblos negli Esercizi cinematografici (art. 43) versa 1% datore e 1% lavoratore solo per 12 mensilità annue.

**Byblos grafici editoriali.** Il datore versa l'1.9% della base TFR (retribuzione contrattuale annua), oppure l'1.4% per titolari dell'Elemento di Raccordo Contrattuale, con `EmployerFund.erc_holder_rate`; il rinnovo del 19 gennaio 2021 non ha aumentato questa aliquota. Passa l'ERC annuo in `Employment.erc_amount`, zero se assente; chi ha iniziato dopo dicembre 2020 non lo ha. Altrimenti, con `None`, il calcolo per un iscritto usa l'1.9% e segnala `pension_fund_erc_unknown`. Lo stesso importo si versa sulla tredicesima (vedi le mensilità aggiuntive nella panoramica del motore).

**Previambiente, Servizi Ambientali.** L'art. 65 lett. A prevede 2.033% a carico del datore e almeno 1.30% a carico del lavoratore su base convenzionale (`contribution_base` `conventional`): paga base del livello al 1 gennaio 1997, contingenza e uno scatto. Le tabelle CCNL coprono solo i livelli anteriori alla classificazione del 1 febbraio 2026. Passa la base in `PensionFundEnrolment.conventional_base`; se è `None`, il motore omette le quote e segnala `pension_fund_conventional_base_unknown`. L'aliquota del lavoratore sopra il minimo si applica alla base TFR. Per l'iscritto il datore versa al fondo anche 22 € mensili (30,50 € da gennaio 2027, `EmployerFund.enrolled_monthly`). Per ogni iscritto sono dovuti 5 € per l'assicurazione; per un non iscritto con contratto a tempo indeterminato o apprendistato sono dovuti altri 10 € al fondo (`ContractualFundContribution.not_enrolled_monthly`, `permanent_only`), su 12 mensilità. Un mese senza paga non deve nulla per il c. 5 (`paid_month_only`); se la paga copre solo parte del mese segnala `fund_paid_month`. Un nuovo assunto può convertire gli scatti in contributi (lett. A bis, `PensionFundEnrolment.seniority_to_fund`): gli scatti non entrano nella paga e il datore versa l'importo degli scatti maturati, fino a 10 scatti (`EmployerFund.seniority_conversion`: scatto x 1.10 x 14 / 12, 50.27 € per un quadro), su 12 mensilità. Chi è già in servizio indica la richiesta in `PensionFundEnrolment.seniority_converted_on`: gli scatti maturati fino ad allora restano fermi in paga, solo i successivi vanno al fondo (c. 6).

**Solo TFR e impiego pubblico.** Per conferire solo il TFR, indica `employee_rate` zero e `tfr_to_fund`: né datore né lavoratore versano la quota ordinaria, ma resta la quota contrattuale prevista per chi non aderisce volontariamente (Previambiente art. 65 c. 12: 15 €). Questa scelta è ammessa solo ai dipendenti privati per Perseo Sirio ed Espero. Perseo Sirio nei CCNL delle amministrazioni pubbliche versa l'1% del datore e almeno l'1% del lavoratore sulla base TFR. Per il dipendente pubblico con `Employment.public_end_of_service` `tfr_inps`, la Gestione Dipendenti Pubblici INPS accantona virtualmente il TFR e lo paga alla cessazione: il calcolo non registra TFR, la decisione riporta `tfr_to_fund` come `notional`. Anche l'1.5% dell'optante è virtuale e non calcolato. Fondo Scuola Espero nei CCNL scuola e per i dirigenti scolastici segue la stessa regola (1% + 1%, 1.2% virtuale dell'optante). La dirigenza Istruzione e Ricerca prevede entrambi: indica il fondo scelto.

**Fondenergia, Energia e petrolio.** Il datore versa il 2.775% della base TFR, oppure il 2.725% per chi ha contributi INPS prima del 1996 (`EmployerFund.pre_1996_rate`); il lavoratore almeno il 2%. La data si legge da `Employment.contribution_history`: con `None` il calcolo usa il 2.775% e segnala `pension_fund_first_insurance_unknown`. L'EDR IPCA non entra nella base TFR (art. 34, punto 2).

**Fopen e Pegaso, Elettrici.** Datore e lavoratore versano ciascuno l'1.35% (Fopen) o l'1.21% (Pegaso) della base TFR; il datore aggiunge 23 € al mese nel 2026 e 24 € dal 2027, per 14 mensilità (`enrolled_monthly`), in proporzione all'orario part time e ai ratei (`enrolled_proportional`). Per gli assunti dal 2020 iscritti al fondo un importo per ogni anno di anzianità, fino a dieci, sostituisce gli scatti (`SeniorityConversion.hired_from`, `cadence_months`): `seniority_to_fund=False` indica chi ha scelto gli scatti. Chi è stato assunto prima e chiede il passaggio indica `seniority_to_fund=True` e la data in `seniority_converted_on`: gli scatti maturati restano in paga. Chi conferisce solo il TFR riceve comunque gli importi annuali. Limiti: dopo un passaggio di livello l'importo è quello del livello attuale; l'iscrizione automatica dell'art. 46 c. 3-bis senza TFR e la disciplina speciale dell'Appendice non sono calcolate.

**Cometa.** `contribution_base` `contractual_minimum` usa la paga base della catena retributiva del livello: datore 2%, lavoratore almeno 1.2%. L'aliquota del lavoratore sopra il minimo usa la base TFR (`employee_base_above_minimum`). Per chi si iscrive dopo il 5 febbraio 2021 (orafi: dopo il 31 dicembre 2021) prima dei 35 anni, il datore versa il 2.2%: indica la condizione con `PensionFundEnrolment.young_member`. Con `None` usa il 2% e segnala `pension_fund_young_member_unknown`. Per il lavoratore assunto prima del 28 aprile 1993, il conferimento del 40% del TFR è `tfr_share` 0.4.

```python
--8<-- "docs/examples/pension_fund/example.py"
```

**Riferimenti API:** [`Employment`](../api/italian_payroll_engine.md), [`WorkerCategory`](../api/inputs.md)
