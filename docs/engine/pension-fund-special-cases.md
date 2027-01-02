# Previdenza complementare: casi particolari

Vuoi capire se il CCNL prevede una quota al fondo anche senza iscrizione? Nell’esempio `NoPensionFund()` esclude l’adesione volontaria, ma resta la quota contrattuale.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, NoPensionFund

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="materiali-costruzione-lapidei-confapi", level_code="5", contract_type=Permanent(),
            pension_fund=NoPensionFund(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
    )
)
for decision in result.decisions:
    if decision.capability == "pension_fund_contribution":
        print(decision.reason_code)
```

Risultato:

```text
contractual_only
```


## Quota contrattuale fissa

`CCNL.parameters.contractual_fund_contribution` può fissare un importo mensile per livello anche senza adesione. Nel CCNL Materiali da costruzione (lapidei), Fondapi riceve 5 € «riparametrati su base 100», pari a 6,80 € al livello 5.

Il motore lo registra in `pension_fund_employer`, con solidarietà del 10% e entro il limite di deduzione. Lo fa su ogni calcolo che paga il mese, non sulle mensilità aggiuntive separate. Senza adesione la decisione indica `contractual_only`; con adesione l'importo si aggiunge alle aliquote nell'input `contractual`. Per mese parziale o tempo parziale le fonti non danno una regola: il motore paga l'intero importo e segnala `contractual_fund_partial`.


## Prevedi, edilizia industria e artigianato

Per impiegati e quadri il datore versa al fondo fra 10 e 20,50 € mensili secondo il livello, per apprendisti 10. Servono almeno 15 giorni di calendario lavorati nel mese, esclusi malattia e giorni non retribuiti. L'importo segue il tempo parziale e i ratei di tredicesima e quattordicesima. Non spetta ai contratti a termine fino a tre mesi, salvo contributi volontari del lavoratore (vademecum CNCE; accordo del 4 luglio 2025).

Per gli operai il motore moltiplica l'importo orario del livello, da 0,0685 a 0,1027 € (apprendisti 0,0700), per le ore ordinarie lavorate nel mese (`PeriodFacts.ordinary_hours_worked`), e arrotonda all'euro. Non paga nelle mensilità aggiuntive: per un operaio qualificato industria, 0,0801 x 160 = 12,82, quindi 13 €.

| Manca | Il motore segnala |
|---|---|
| Le ore | `contractual_fund_hours_unknown` |
| La riga del livello | `contractual_fund_not_computed` |
| La categoria del livello (incerta) | `contractual_fund_category_unknown`, oppure `pay_category_unknown` se il CCNL distingue la paga per categoria |


## TFR parziale e limiti

Chi era iscritto alla previdenza obbligatoria prima del 29 aprile 1993 può conferire parte del TFR maturando (art. 8 c. 7 lett. c e c. 9-bis D.Lgs. 252/2005). Passa la quota in `PensionFundEnrolment.tfr_share`, default 1. Il motore registra la parte conferita in `pension_fund_tfr` e il resto come `tfr_kept` in `tfr_accrual` o, con `Employment.tfr_treasury_fund`, in `tfr_treasury_fund`. Le compensazioni dell'art. 10 seguono la quota uscita dall'impresa; alla cessazione si liquida la parte rimasta.

La deduzione maggiore dell'art. 8 c. 6, per i primi occupati dal 2007, riguarda lo spazio dei primi cinque anni, fino a metà del limite annuo dal 1 luglio 2026. Resta alla dichiarazione del lavoratore: le fonti non indicano la regola per il sostituto d'imposta. Il motore usa solo il limite ordinario e dichiara `pension_extra_deduction_first_employed`.

I requisiti di adesione del CCNL restano dati del singolo contratto finché non sono codificati, per esempio `multiservizi_pension_membership_eligibility`.

Fondapi per tessile PMI e metalmeccanico PMI usa anche il minimo contrattuale e l'EDR; nel metalmeccanico anche l'indennità di funzione dei quadri e l'elemento dell'8ª e 9ª categoria. L'EDR e queste altre voci mancano dalla paga del bundle: l'adesione segnala `fondapi_base_elements` e blocca la liquidazione.




## Byblos grafici editoriali

Il datore versa l'1,9% della base TFR (retribuzione contrattuale annua). Con `EmployerFund.erc_holder_rate` versa l'1,4% per i titolari dell'Elemento di Raccordo Contrattuale (ERC); il rinnovo del 19 gennaio 2021 non ha aumentato questa aliquota. Passa l'ERC annuo in `Employment.erc_amount`, zero se assente.

Chi ha iniziato dopo dicembre 2020 non lo ha. Per gli altri, con `None`, il calcolo per un iscritto usa l'1,9% e segnala `pension_fund_erc_unknown`. Lo stesso importo si versa sulla tredicesima (vedi [Ratei](extra-month-accrual.md)).


## Previambiente, Servizi Ambientali

L'art. 65 lett. A prevede 2,033% a carico del datore e almeno 1,30% a carico del lavoratore su base convenzionale (`contribution_base` `conventional`): paga base del livello al 1 gennaio 1997, contingenza e uno scatto. Le tabelle CCNL coprono solo i livelli anteriori alla classificazione del 1 febbraio 2026. Passa la base in `PensionFundEnrolment.conventional_base`; se è `None`, il motore omette le quote e segnala `pension_fund_conventional_base_unknown`. L'aliquota del lavoratore sopra il minimo si applica alla base TFR.

- Per l'iscritto il datore versa al fondo anche 22 € mensili (30,50 € da gennaio 2027, `EmployerFund.enrolled_monthly`).
- Per ogni iscritto sono dovuti 5 € per l'assicurazione.
- Per un non iscritto a tempo indeterminato o apprendistato sono dovuti altri 10 € al fondo (`ContractualFundContribution.not_enrolled_monthly`, `permanent_only`), su 12 mensilità.

Per il c. 5, un mese senza paga non deve nulla (`paid_month_only`). Se la paga copre solo parte del mese, il motore segnala `fund_paid_month`.

Un nuovo assunto può convertire gli scatti in contributi (lett. A bis, `PensionFundEnrolment.seniority_to_fund`): gli scatti non entrano nella paga e il datore versa al fondo l'importo di quelli maturati, fino a 10 scatti, su 12 mensilità (`EmployerFund.seniority_conversion`: scatto x 1,10 x 14 / 12, 50,27 € per un quadro). Chi è già in servizio indica la richiesta in `PensionFundEnrolment.seniority_converted_on`: gli scatti maturati fino ad allora restano fermi in paga, solo i successivi vanno al fondo (c. 6).


## Solo TFR e impiego pubblico

Per conferire solo il TFR, indica `employee_rate` zero e `tfr_to_fund`: né datore né lavoratore versano la quota ordinaria. Resta la quota contrattuale prevista per chi non aderisce volontariamente (Previambiente art. 65 c. 12: 15 €). Se il lavoratore ha scelto di convertire gli scatti (art. 65 lett. A bis), il datore versa comunque al fondo il loro importo, perché non sono più in paga. Questa scelta è ammessa solo ai dipendenti privati per Perseo Sirio ed Espero.

Nel pubblico:

- Perseo Sirio, nei CCNL delle amministrazioni pubbliche, versa l'1% del datore e almeno l'1% del lavoratore sulla base TFR.
- Per il dipendente pubblico con `Employment.public_end_of_service` `tfr_inps`, la Gestione Dipendenti Pubblici INPS accantona virtualmente il TFR e lo paga alla cessazione. Il calcolo non registra TFR e la decisione riporta `tfr_to_fund` come `notional`. Anche l'1,5% dell'optante è virtuale e non calcolato.
- Fondo Scuola Espero, nei CCNL scuola e per i dirigenti scolastici, segue la stessa regola (1% + 1%, 1,2% virtuale dell'optante).
- La dirigenza Istruzione e Ricerca prevede entrambi i fondi: indica quello scelto.


## Fondenergia, Energia e petrolio

Il datore versa il 2,775% della base TFR, oppure il 2,725% per chi ha contributi INPS prima del 1996 (`EmployerFund.pre_1996_rate`); il lavoratore almeno il 2%. La data si legge da `Employment.contribution_history`: con `None` il calcolo usa il 2,775% e segnala `pension_fund_first_insurance_unknown`. L'EDR IPCA non entra nella base TFR (art. 34, punto 2).


## Fopen e Pegaso, Elettrici

Datore e lavoratore versano ciascuno l'1,35% (Fopen) o l'1,21% (Pegaso) della base TFR. Il datore aggiunge 23 € al mese nel 2026 e 24 € dal 2027, per 14 mensilità (`enrolled_monthly`), in proporzione all'orario part time e ai ratei (`enrolled_proportional`).

Per gli assunti dal 2020 iscritti al fondo, un importo per ogni anno di anzianità, fino a dieci, sostituisce gli scatti (`SeniorityConversion.hired_from`, `cadence_months`): `seniority_to_fund=False` indica chi ha scelto gli scatti. Chi è stato assunto prima e chiede il passaggio indica `seniority_to_fund=True` e la data in `seniority_converted_on`: gli scatti maturati restano in paga. Chi conferisce solo il TFR riceve comunque gli importi annuali.

Limiti: dopo un passaggio di livello l'importo è quello del livello attuale. Non sono calcolate l'iscrizione automatica dell'art. 46 c. 3-bis senza TFR e la disciplina speciale dell'Appendice.


## Cometa

`contribution_base` `contractual_minimum` usa la paga base della catena retributiva del livello: datore 2%, lavoratore almeno 1,2%. L'aliquota del lavoratore sopra il minimo usa la base TFR (`employee_base_above_minimum`).

Chi si iscrive dopo il 5 febbraio 2021 (orafi: dopo il 31 dicembre 2021) prima dei 35 anni ha dal datore il 2,2%: indica la condizione con `PensionFundEnrolment.young_member`. Con `None` il motore usa il 2% e segnala `pension_fund_young_member_unknown`.

Per il lavoratore assunto prima del 28 aprile 1993, il conferimento del 40% del TFR è `tfr_share` 0.4.
