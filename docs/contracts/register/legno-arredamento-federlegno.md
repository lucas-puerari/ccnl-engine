# Registro tecnico: CCNL per i lavoratori dell'industria del legno, del sughero, del mobile, dell'arredamento e delle industrie affini (Federlegno-Arredo)

| | |
|---|---|
| **Codice CNEL** | `F051` |
| **Settore** | industria |
| **Famiglia** | `legno-arredamento` |
| **Settore fiscale** | `industria` |
| **Ultimo rinnovo** | 2026-09-03 |
| **Lavoratori** | 112.376 |
| **Versione delle regole** | `2026.2` |
| **Verifica** | 📝 Bozza |
| **Clausole con risposta** | 235 su 269 |

[← Scheda del contratto](../legno-arredamento-federlegno.md)

??? note "Firmatari"
    - Federlegno-Arredo
    - Feneal-Uil
    - Filca-Cisl
    - Fillea-Cgil

## Copertura

Dal registro delle capacità del motore. Le funzioni che dipendono da un evento e quelle fuori dai dati di ingresso sono uguali per tutti i contratti: vedi la [matrice](../capability-matrix.md).

| | Calcolo di base di un contratto |
|---|---|
| ✅ | Ogni funzione di base si calcola dalle regole e dai dati della richiesta |
| ⏳ | Completo fino alla data scritta in **Limiti**: da lì serve un importo che le parti o gli enti non hanno ancora pubblicato |
| ⚠️ | I dati del contratto lasciano una funzione a metà già oggi: vedi **Limiti** |

| | |
|---|---|
| **Calcolo di base** | ⏳ |
| **Limiti di questo contratto** | base_salary (dal 01/01/2027) |

Semplificazioni documentate: 4. Funzioni mancanti: 0. Vedi le [note di questo contratto](#semplificazioni-note); per i limiti di tutto il motore guarda il [risultato](../../trust/reading-a-result.md#model-limitations).

## Affidabilità

| Aspetto | Valore | Cosa dice |
|---|---|---|
| **Metodo di lettura** | 🤖 Con l'aiuto dell'AI | Come gli importi sono stati letti dalle fonti |
| **Provenienza delle regole** | 26 verified / 156 derived / 0 assumed / 0 missing | Regole che muovono importi, per tipo di prova ([stati](../../trust/provenance.md#provenance-status)) |
| **Verifica** | 📝 Bozza | Chi ha controllato gli importi; una bozza non si paga in modalità `operational` ([livelli](../../trust/what-is-verified.md#the-three-levels)) |

## Aggiornamento

| | |
|---|---|
| **Ultimo rinnovo** | 2026-09-03 |
| **Ultimo controllo** | 2026-12-31 |
| **Ultimo aumento noto** | 2027-01-01 |

## Storia dei controlli

| Data | Chi ha controllato | Esito |
|---|---|---|
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-10-18 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-07 | claude-opus-5-5 (ai) | corrected |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | confirmed |
| 2026-11-08 | gpt-6-sol (ai) | corrected |
| 2026-11-10 | claude-opus-5-5 (ai) | confirmed |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-15 | claude-opus-5-5 (ai) | corrected |
| 2026-11-28 | claude-opus-5-5 (ai) | corrected |
| 2026-12-04 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-05 | claude-opus-5-5 (ai) | corrected |
| 2026-12-07 | claude-opus-5-5 (ai) | corrected |
| 2026-12-16 | claude-opus-5-5 (ai) | corrected |
| 2026-12-19 | claude-opus-5-5 (ai) | corrected |
| 2026-12-22 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-23 | claude-opus-5-6 (ai) | corrected |
| 2026-12-31 | claude-opus-5-6 (ai) | confirmed |

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The accrual rule of the tredicesima (fractions of a month) against the full CCNL text.

    - Art. 36 (ex 18) - Tredicesima mensilità (p. 86): "il lavoratore non in prova ha diritto a tanti dodicesimi dell'ammontare della tredicesima mensilità quanti sono i mesi di servizio prestato presso l'azienda. La frazione di mese superiore ai 15 giorni va considerata a questi effetti come mese intero.". Match: more_than 15.

??? note "Controllo 2026-10-18: claude-opus-5-5"
    **Ambito:** The paga base (split model: base_salary excludes contingenza and EDR) of the 16 level codes for 1 July 2023, 1 January 2024 and 1 January 2025, derived from the minimi (paga base + contingenza + EDR) and per-level contingenza printed in the signed agreements of 20 June 2023 and 27 January 2025 between FederlegnoArredo and Feneal, Filca, Fillea (FILLEA-CGIL copies).

    - No signatory document prints the paga base alone for these dates: the 20 June 2023 ipotesi (PDF p. 3) prints paga base al 31.12.2022, contingenza, EDR 10,33, minimi al 31.12.2022, aumento dal 1.07.2023 and nuovi minimi; the 27 January 2025 verbale (PDF p. 2) prints minimi anno 2024 and minimi dal 01-01-2025, stated to include paga base, contingenza and EDR non conglobati. The file's base_salary is the paga base (contingenza and EDR modelled separately), so every period is derived: 45 derived values, all equal to the file.
    - Level mapping: the tables group levels sharing a salary band (AE4/AS1, AC1/AS2, AC3/AC2/AS4); each code of a group takes the group's value, as in the file.
    - AS3, AE4 and AS1 at 2023-07-01: the 2023 table is off by one cent (paga base + aumento = 1.639,62 and 1.489,49, nuovi minimi - contingenza - EDR = 1.639,61 and 1.489,48); the 2024 IPCA increments (129,91 and 120,65 on the 2025 allegato) follow the printed minimi. Left unbacked; the maintainer should choose (the minimi-based 1639.61 / 1489.48 match the parties' later arithmetic).
    - Rule applied: a derived value with two conflicting derivation paths in the signed text is left unbacked (AS3, AE4, AS1 at 2023-07-01), even for one cent.
    - Level naming: the signed 2023 table labels the top row '12° AD3 (Quadri)', while the file's level descriptions and apprenticeship note call AC5 'quadri' (and model a function allowance for AD3). Values are unaffected; the descriptions should be checked.
    - The file is out of date: the ipotesi of the 2026-2028 renewal signed 3 September 2026 (FILLEA-CGIL copy, PDF pp. 52-53) grants from September 2026 an increase of 95,00 at AS1 (parametro 134) riparametrated on all levels and prints a new paga base dal 01-09-2026 per level (contingenza and EDR unchanged); from January 2027 a further 39,00 at AS1. The file's 2025-01-01 period is open-ended and lacks a 2026-09-01 period.
    - The ruleset names a document signed by FederlegnoArredo and the three unions (FILLEA-CGIL copy): source_type contracting_party.

??? note "Controllo 2026-11-07: claude-opus-5-5"
    **Ambito:** Ipotesi of 3 September 2026: the minimi from 1 September 2026 (p. 53, page image).

    - The paga base rises from 1 September 2026 (AE1 +70.90 to 1,301.59, AD3 +148.88 to 2,685.16); contingenza and EDR unchanged.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** CCNL top-ups of maternity and work injury, read from the signed text by a separate model session; every quote found on the PDF text layer.

    - Added work_rules.insured_absence.maternity.
    - Added work_rules.insured_absence.injury.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Monthly values on scanned pages, each read twice from the page image by two independent sessions of another model, the second without being told the expected value.

    - 32 values read identically by both readings and equal to the file.

??? note "Controllo 2026-11-08: gpt-6-sol"
    **Ambito:** Employer top-up of the INAIL indemnity, read from the signed text by a separate model session (audit of the injury rules); quote checked on the text layer or the page image.

    - The injury rule had no top-up of the INAIL indemnity; added: {"integration_rate": "1", "carenza_rate": "1"}

??? note "Controllo 2026-11-10: claude-opus-5-5"
    **Ambito:** Third-period intermediate remuneration clause in the signed 2016 agreement and components of the tabular minimum in the signed 2026 renewal.

    - The third period pays an intermediate retribuzione at the level below destination; the 2026 table prints base, contingenza and EDR in each minimum. Averaging the full tabular minimum gives AE3 to AE4 EUR 2209.26 in September 2026. The clause does not enumerate payslip components or personal superminima.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Comporto of several illnesses, against the research of a separate model session; quote checked on the source.

    - Added the comporto window of art. 76 C and the impiegati article, the same for both.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Una tantum of the ipotesi of 3 September 2026, OCR of the scanned page, against the research of a separate model session.

    - Added the una tantum of 100.00 of December 2026.

??? note "Controllo 2026-11-15: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base, bands[0:night], bands[1:night_shift], bands[2:holiday], bands[3:sunday], bands[4:rest_day].
    - Left out: travel: kind share applied by hand.

??? note "Controllo 2026-11-28: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:night_shift]: the bundle already has a night_shift band; bands[2:holiday]: the bundle already has a holiday band; bands[3:sunday]: the bundle already has a sunday band; bands[4:rest_day]: the bundle already has a rest_day band; travel: kind share applied by hand.

??? note "Controllo 2026-12-04: claude-opus-5-5"
    **Ambito:** Overtime by category (art. 27) and seniority increments (art. 40), against the 2020 renewal (CNEL 134696) and the ipotesi of 3 September 2026, OCR checked on the page images by a pi job.

    - Overtime was [('OT_DIURNO', 0.3), ('OT_NOTTURNO', 0.5), ('OT_FESTIVO', 0.6), ('OT_NOTTURNO_FESTIVO', 0.7)]; now 28% weekday (30% from 2026), night 50%, festivo 50% operai and 60% impiegati, festivo notturno 60% operai (70% from 2026) and 70% impiegati.
    - Seniority AC1 9.66 (was 10.76); the 2027 table of the ipotesi added.
    - Intermedi follow the operai festivo rate; the engine has no intermedio category.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** Hourly base, night, holiday and shift supplements, travel allowance: quotes located in the cited files by sha256, values read against the quotes.

    - Applied: hourly_base.
    - Left out: bands[0:night]: the bundle already has a night band; bands[1:night_shift]: the bundle already has a night_shift band; bands[2:holiday]: the bundle already has a holiday band; bands[3:sunday]: the bundle already has a sunday band; bands[4:rest_day]: the bundle already has a rest_day band; travel: kind share applied by hand.

??? note "Controllo 2026-12-05: claude-opus-5-5"
    **Ambito:** The trasferta diaria against the signed text.

    - The file had no travel allowance.

??? note "Controllo 2026-12-07: claude-opus-5-5"
    **Ambito:** Artt. 21, 23 and 36 of the CCNL 2010 (FILCA CISL text layer) and the TRATTAMENTO ECONOMICO of the ipotesi of 3 September 2026, pp. 52-53 (page images).

    - The 39.00 at AS1 from January 2027, riparametrato as the 95.00 of September 2026, is added to the paga base; the IPCA increases of 2027 and 2028 await the parties' meeting.
    - Art. 23: a 26th of the monthly pay for the holidays of b), c) and d) on a Sunday, not on the compensatory rest day; 4 November absorbed in the reduction of hours (art. 21).
    - The una tantum of December 2026: hires by the 15th count their month, part time by the hours in force, no arrears; the tredicesima of art. 36 is the only additional month.

??? note "Controllo 2026-12-16: claude-opus-5-5"
    **Ambito:** The notice of arts. 82, 99 and 116 and the categories of Tabella 1 against the signed consolidated text, and the renewals of 2023 and 2026 for changes to them.

    - Arts. 82, 99 and 116 (pp. 119, 128-129, 139): operai by level in calendar days, intermedi and impiegati by level and service in months; the renewals of 2023 and 2026 do not amend them.
    - Corrected: AE4 named operaio; Tabella 1 (p. 47) says 'AE 4 = ex 3^ categoria: solo impiegati'. AE2 and AE3 named only operaio; Tabella 1 puts impiegati and operai in both, so they name no category.
    - AC5, AD1 and AD2 are impiegati in Tabella 1 and stay quadro in the bundle: their notice band and the overtime rules of impiegati and quadri are the same.

??? note "Controllo 2026-12-19: claude-opus-5-5"
    **Ambito:** Artt. 76, 95 and 111 of the CCNL as renewed on 3 September 2026 (text of the ipotesi, PDF pp. 43-49): sick pay and comporto of operai, intermedi, impiegati and quadri.

    - The bundle paid 100% for 180 days and nothing after: operai and intermedi get 50% from day 181 to the comporto of 395 days.
    - Impiegati and quadri had the operai rules: art. 111 pays six months in full and half after, counted over the 30 months with the comporto.
    - The 50% carenza of a worker with more than 3 events in the previous calendar year is not modelled: the carenza stays at 100%, the worker-favourable reading.

??? note "Controllo 2026-12-22: claude-opus-5-6"
    **Ambito:** Arco: art. 57 of the renewal of 3 September 2026 (pp. 37-38, page image), with the fund's scheda 'I costi' in force from 2 November 2026 (p. 1) and its manual for the employers 02/2026.

    - The fund was not modelled: employer 2.30%, 2.40% from 2027 and 2.60% from 2028, worker 1.30% of the TFR pay, and the one-off fee of 10.33 EUR of the worker.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Tabella 1 and the job descriptions of AC3 to AD2 (PDF pp. 47, 53 and 54) and art. 15 of the renewal of 3 September 2026 (pp. 17-18), on the page images: the category of AC5, AD1 and AD2.

    - AC5, AD1 and AD2 were reserved to the quadri: an impiegato was refused. No amount changes.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** How long the maternity top-up lasts: Art. 43 - Trattamento economico in caso di gravidanza e puerperio - Congedi parentali per maternità e paternità, PDF p. 36 (page image).

    - The file counted 150 days of leave, which the clause does not say: "Per il periodo di astensione obbligatoria": the compulsory leave, with no length of its own.
    - The compulsory leave is longer than 150 days: the last days, and those of a late birth, had the indemnity of the INPS alone.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** Signing date and first tranche of the renewal that set the minimo tabellare in force, read in the agreement.

    - The renewal is inside the signing window of L. 199/2025 art. 1 c. 7: the increment of the minimo is measured, and the 5% substitute tax applies to an eligible worker.
    - The tables of 2024 and 2025 are the yearly adjustments of the CCNL signed in 2023 (the verbale of 27 January 2025 is headed 'Adeguamento minimi'), not a renewal: no 5% tax before September 2026.

??? note "Controllo 2026-12-23: claude-opus-5-6"
    **Ambito:** The Sunday of a worker who rests on another day: art. 27 of the ipotesi of 3 September 2026 (PDF pp. 18-20) and of the text of 2020 (PDF p. 29), page images.

    - The ordinary hours on the Sunday of who rests on another day were paid 50%, the rate of the festive work. Art. 27 says they are not festive work: no premium. The overtime of that Sunday was already paid as on a weekday.

??? note "Controllo 2026-12-31: claude-opus-5-6"
    **Ambito:** The clause on the daily or hourly pay withheld for an unpaid day, read on the page text of the agreement beside the rule of the file. Only the clauses marked with this review.

    - Art. 65: for the operai one hundred and seventy-fourth of the month for each hour not worked. Arts. 96 and 112 give intermedi and impiegati the same divisor; for them charging the hours is our reading.

## Minimi con descrizione

Ultimo minimo noto di ogni livello, lordo e mensile.

| Livello | Descrizione | Minimo al mese | Dal |
|---|---|---:|:---:|
| `AD3` | Management Area — Level 3 (top management) | € 2,746.28 | 2027-01-01 |
| `AD2` | Management Area — Level 2 | € 2,683.22 | 2027-01-01 |
| `AD1` | Management Area — Level 1 | € 2,553.74 | 2027-01-01 |
| `AC5` | Competency Area — Level 5 | € 2,424.93 | 2027-01-01 |
| `AC4` | Competency Area — Level 4 | € 2,231.83 | 2027-01-01 |
| `AS4` | Specialist Area — Level 4 | € 2,038.66 | 2027-01-01 |
| `AC3` | Competency Area — Level 3 | € 2,038.66 | 2027-01-01 |
| `AC2` | Competency Area — Level 2 | € 2,038.66 | 2027-01-01 |
| `AS3` | Specialist Area — Level 3 | € 1,942.67 | 2027-01-01 |
| `AS2` | Specialist Area — Level 2 | € 1,845.36 | 2027-01-01 |
| `AC1` | Competency Area — Level 1 | € 1,845.36 | 2027-01-01 |
| `AS1` | Specialist Area — Level 1 | € 1,767.95 | 2027-01-01 |
| `AE4` | Executive Area — Level 4 (highly skilled workers) | € 1,767.95 | 2027-01-01 |
| `AE3` | Executive Area — Level 3 (skilled workers) | € 1,671.44 | 2027-01-01 |
| `AE2` | Executive Area — Level 2 (qualified workers) | € 1,574.87 | 2027-01-01 |
| `AE1` | Executive Area — Level 1 (general workers) | € 1,330.69 | 2027-01-01 |

## Semplificazioni note

### Limiti ancora validi per questo contratto

Un limite che può cambiare gli importi (`yes` o `unknown`) blocca il pagamento se si applica al cedolino (`open_limitation`). Il risultato elenca i limiti che lo riguardano in `assurance.limitations`.

!!! warning "legno-arredamento-federlegno/renewal_2026_ipca · base_salary · effetto sugli importi: yes · awaiting_publication"
    RENEWAL 2026-2028 (ipotesi di accordo of 3 September 2026, https://www.filcacisl.it/sindacato/wp-content/uploads/2026/09/contratto-legno-industria.pdf, sha256 3ffe3e57f2e5f83f83018b96f9fe2a66f8213160d361cb247b72b2ea76f85c68, pp. 52-53): the paga base from 1 September 2026, the una tantum of 100.00 of December 2026 and the 39.00 a month at AS1 (parametro 134) from January 2027, riparametrato on the levels into the paga base, are modelled. 'Nei mesi di gennaio 2027 e gennaio 2028, dopo la pubblicazione del dato IPCA generale dell'anno precedente da parte dell'ISTAT, le Parti si incontreranno e definiranno gli incrementi dei minimi contrattuali a valere dal 1° gennaio' (p. 52): the increases of 1 January 2027 and 2028 are not set yet.

    **Quando:** si applica `base_salary`; dal 2027-01-01.

    **Come si risolve:** Add the IPCA increases of the minimi the parties set in January 2027 (and January 2028) on paga base, contingenza, EDR and three aumenti periodici, with their source.

### Senza effetto sugli importi

!!! note ""
    APPRENTICESHIP under_classification (CCNL Legno, renewal 20/06/2023, CNEL F051 PDF): 1st period (0-12 months) two salary bands below destination; 2nd period (12-24) one band below; 3rd period (24-36) one band below with intermediate pay between current and destination level (midpoint_to_destination); then destination. The bands are AE1 | AE2 | AE3 | AE4-AS1 | AC1-AS2 | AS3 | AC2-AC3-AS4 | AC4 | AC5 | AD1 | AD2 | AD3; tracks group destinations sharing the same order offset. Modelled destinations: every level but AE1, the only one the text of 13 December 2016 leaves out (PDF p. 34); AE2 lasts 24 months (10 at AE1, then AE2, p. 35).

!!! note ""
    LEVEL DESCRIPTIONS: the level description texts (e.g. 'Area Esecutiva — 1° livello') are placeholders generated by the engine based on area codes (AE/AS/AC/AD) and do not correspond to the official classification article texts of the CCNL. The text extracted from the CNEL F051 PDF did not include the official category names for each level code.

!!! note ""
    INTRA-BAND ORDERING: for levels sharing the same base pay (AE4/AS1, AC1/AS2, AC2/AC3/AS4), the relative order is assigned arbitrarily (ascending within the group) to satisfy the engine's order-uniqueness constraint. The CCNL does not define an internal hierarchy among levels within the same salary band. Functionally irrelevant — the validator only requires salary to be non-decreasing for ascending order.

### Di tutto il motore

I limiti e i blocchi che si applicano sono nel [risultato](../../trust/reading-a-result.md#model-limitations).

## Fonti

| Documento | Tipo | Data | Collegamento |
|---|---|---|---|
| https://www.direzionelavoro.it/wp-content/uploads/2023/07/Legno-industria-CNEL-F051.pdf | altro | 2023-06-20 | [↗](https://www.direzionelavoro.it/wp-content/uploads/2023/07/Legno-industria-CNEL-F051.pdf) |
| https://www.lexplain.it/ccnl-legno-arredamento-industria/ | tabella_retributiva | — | [↗](https://www.lexplain.it/ccnl-legno-arredamento-industria/) |
| https://www.previdenza-professionisti.it/ccnl-legno-industria-scatti-anzianita/ | tabella_retributiva | — | [↗](https://www.previdenza-professionisti.it/ccnl-legno-industria-scatti-anzianita/) |
| CCNL Legno arredamento industria, ipotesi di accordo di rinnovo 3 settembre 2026 | associazione | 2026-09-03 | [↗](https://www.filcacisl.it/sindacato/wp-content/uploads/2026/09/contratto-legno-industria.pdf) |

??? note "Note di copertura"
    SALARY MODEL: split (paga base + contingenza + EDR). Base pay varies by tranche (Jul 2023, Jan 2024, Jan 2025). Contingenza frozen from 31/07/1992 (values from CNEL F051 PDF). EDR fixed at EUR 10.33 for all levels (Agreement 31/07/1992). Table sources: CNEL F051 PDF (renewal 20/06/2023); Jan 2024 tranche confirmed by lexplain.it; Jan 2025 tranche derived from the difference between the total from dottrinalavoro.it and contingenza+EDR.
    
    ADDITIONAL MONTHS: 13 mensilità (tredicesima). Source: CNEL F051 PDF, field 'Numero mensilità: 13'.
    
    CONTINGENZA: 12 salary bands for 16 level codes. Levels AE4 and AS1 share the same base pay and contingenza (band 4). Levels AC1 and AS2 share the same base pay and contingenza (band 5); AS2 has a different seniority increment from AC1. Levels AC2, AC3 and AS4 share the same base pay and contingenza (band 7). All contingenza values from CNEL F051 PDF.
    
    MANAGEMENT FUNCTION ALLOWANCE AD3: EUR 25.82/month, not included in the minimum pay table, modelled as a fixed_allowance for level AD3.
    
    INPS: industry sector rates from contribution/2026/industria.json (existing file reused). Employee 9.19% up to 15 employees, 9.49% above; employer (operai): up to 15 employees 30.68%, 16-50 employees 31.28%, >50 employees 31.58% (impiegati and quadri 28.46%, 29.06%, 29.36%). No substitute bilateral fund for CCNL Legno Industria (Fondimpresa for training only, does not affect INPS contribution rates) (review of 2026-10-30)
    
    APPRENTICESHIP MIDPOINT: the signed agreement of 13 December 2016, p. 35, sets third-period pay at the intermediate value between the current and destination categories. The signed 2026 renewal, p. 53, prints paga base, contingenza and EDR separately in each level's minimum. The engine averages both levels' entire tabular pay (base plus both fixed allowances); this is an interpretation of 'retribuzione', not an explicit enumeration of components in the apprenticeship clause. Personal superminima are not specified by this clause.
    
    APPRENTICE SENIORITY (Parte VII, Regolamentazione dell'apprendistato professionalizzante, p. 149 of the CCNL Legno industria, https://www.filcacisl.it/sindacato/wp-content/uploads/2022/04/Ccnl-Legno-Industria-definitivo1.pdf, sha256 591296abac43a018b9ffe08f60a521584129d9717e87a46583b8125a58d067bf): 'L’intero periodo di apprendistato professionalizzante è utile ai fini della maturazione dell’anzianità aziendale, anche ai fini degli aumenti periodici di anzianità; tali aumenti saranno corrisposti nelle misure previste dal livello di appartenenza': seniority_increments.apprentice_level_amount.
    
    COMPORTO OF SEVERAL ILLNESSES (Art. 76 C operai, PDF p. 44, and the impiegati article, PDF pp. 46-49 (scanned), https://www.filcacisl.it/sindacato/wp-content/uploads/2026/09/contratto-legno-industria.pdf, sha256 3ffe3e57f2e5f83f83018b96f9fe2a66f8213160d361cb247b72b2ea76f85c68): 'l'operaio non in prova avrà diritto alla conservazione del posto, in periodo di 30 mesi consecutivi (pari a 910 giorni di calendario), per un massimo di 13 mesi. Si conviene che il periodo di conservazione del posto di 13 mesi è pari a 395 giorni di calendario. [...] Ove l'operaio si ammali più volte nel corso di 30 mesi consecutivi, i relativi periodi di assenza sono cumulabili'. Modelled as sickness_rules.comporto_windows (395 days within 910).
    
    TERMINATION NOTICE: arts. 82 (operai, 7 to 21 days), 99 (intermedi AC1 and AC2) and 116 (impiegati), the same on resignation. AE2, AE3 and AS2 hold operai and impiegati: the worker's category (Employment.category) selects the ladder.
    
    HOURLY DIVISOR 174 (40h x 52 / 12 = 173.33, rounded up as used by the sector): no published hourly table in accessible primary sources; independent secondary sources converge on 174 (previdenza-professionisti.it). Daily coefficient 26 confirmed by the CNEL F051 PDF.
    
    SENIORITY: biennial cadence (24 months), maximum 5 increments; amounts from previdenza-professionisti.it (2025, unchanged since 2009). AS2 (9.66) and AC1 (10.76) have different increment amounts despite sharing the same base pay. valid_from 2023-07-01 assumed equal to the first tranche; the 2023 renewal did not modify seniority increments.
    

## Prove { #prove }

- [Censimento](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/census/legno-arredamento-federlegno.json): requisiti, regole, limiti e casi di prova.
- [Esame del testo](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/scripts/completeness/surveys/legno-arredamento-federlegno.json): testo esaminato, clausole ed esclusioni.

### Confronti { #confronti }

- Pacchetti (scenari, importi, esiti e limiti): nessuno.
- Casi di riferimento: nessuno.
- Altre prove: [buste paga osservate](https://github.com/lucas-puerari/italian-payroll-engine/tree/main/tests/knowledge/italian_payroll_engine/period/observed_payslip), [calcoli manuali](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/tests/knowledge/italian_payroll_engine/period/sector/scenarios.json).

## Dati

Il file da cui nasce questa pagina: [`agreement/legno-arredamento-federlegno.json`](https://github.com/lucas-puerari/italian-payroll-engine/blob/main/src/italian_payroll_engine/knowledge/agreement/legno-arredamento-federlegno.json).

## Esempio in Python

```python
--8<-- "docs/examples/agreement/legno-arredamento-federlegno/example.py"
```
