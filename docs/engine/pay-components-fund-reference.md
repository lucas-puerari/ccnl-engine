# Riferimento sui fondi bilaterali

Usa questa pagina quando il CCNL prevede un fondo bilaterale: trovi quote, alternative e casi particolari. Per decidere cosa dichiarare, parti da [fondi del datore](pay-components-funds.md#bilateral-funds-fondi-bilaterali).

## Fondi bilaterali { #bilateral-funds-fondi-bilaterali }

Molti CCNL prevedono fondi sanitari o di formazione per ogni lavoratore. Se il datore non li versa, al lavoratore spetta invece un elemento distinto. Controlla `parameters.health_funds` e passa i codici dei fondi pagati in `EmployerProfile.contractual_funds`, oppure un insieme vuoto.

I fondi senza alternativa e senza gruppo (mètaSalute, EBM Salute, Qu.A.S., Quadrifor, benefici flessibili) si versano comunque. Per gli altri vale:

| Scelta del datore | Esito nella funzionalità `contractual_funds` |
|---|---|
| `None` | Versa i fondi obbligatori, non gli altri; blocco `missing_fact contractual_funds` |
| Fondo indicato | Quota datore in `bilateral_fund_employer`, solidarietà INPS in `employer_contributions` (10% per fondo sanitario); quota lavoratore trattenuta in `bilateral_fund_employee`, fuori dall'imponibile IRPEF per fondi sanitari (art. 51 c. 2 lett. a TUIR). Sulle mensilità aggiuntive solo se previsto dal CCNL |
| Fondo omesso | Elemento distinto nella base INPS e IRPEF, anche nella base TFR se previsto; sulle mensilità aggiuntive se dovuto «per 14 mensilità» |

Un fondo obbligatorio può avere anche un elemento distinto per chi omette il versamento (Farmacie private, artt. 49 e 97: 25,00 € e 0,11%, per 14 mensilità). Con `None` il motore versa il fondo e lo segnala senza blocco; paga l'elemento solo se indichi i fondi versati e quello manca.

Se il CCNL lascia l'aliquota ad accordi non riportati, come il contributo di assistenza contrattuale del Commercio art. 259 (`ascom_covelco`), indica il fondo e la tariffa: `EmployerProfile.fund_rates={"ascom_covelco": FundRate(employer, worker, FundRateBase.MINIMUM)}`. Per una quota sulla paga lorda usa `MONTHLY_PAY`. Se indichi il fondo senza tariffa non versa nulla e segnala, senza blocco, `contractual_fund_rate_unknown`; se non lo indichi non versa nulla.

La quota fissa è per persona e non si riduce per il tempo parziale; quella percentuale segue il minimo del periodo. Il fondo sanitario è dovuto ogni mese del rapporto, compresi i mesi non lavorati del tempo parziale verticale (FAQ Fondo Est «part time verticale»).

In un mese senza paga, anche per infortunio coperto solo dall'INAIL, il datore versa la propria quota e la solidarietà. Il motore non trattiene quella del lavoratore e segnala `contractual_fund_share_not_withheld`. Le fonti non dicono che fine faccia la quota: questa è un'interpretazione; secondo l'altra resta un debito del lavoratore recuperabile secondo accordo.

Se `suspended_in_unpaid_leave` è previsto (Fondo Est, Regolamento delle attività art. 3), un mese interamente in aspettativa non retribuita sospende entrambe le quote. Conta il tipo di assenza, non la paga.

| Mese intero in | Fondo Est |
|---|---|
| Assenza senza paga dovuta (`no_pay_due`) | Sospeso |
| Congedo parentale, con o senza indennità INPS | Sospeso (circ. 2/2010, FAQ «maternità facoltativa») |
| Malattia oltre il comporto | Sospeso (circ. 2/2010, «aspettativa non retribuita per malattia»); assimilare quei giorni all'aspettativa è una nostra interpretazione |
| Malattia entro il comporto, pagata o no | Dovuto |
| Sospensione disciplinare, assenza ingiustificata, sciopero | Dovuto: non sono aspettative, secondo la nostra interpretazione |
| Maternità obbligatoria o anticipata | Dovuto (FAQ) |
| Altro congedo indennizzato da INPS o INAIL | Dovuto: il fondo non lo elenca, secondo la nostra interpretazione |

FONTUR (Terme) ha la stessa clausola, art. 4 c. 4 del regolamento: le quote di 10,00 € e 2,00 € si fermano negli stessi casi, secondo questa interpretazione. L'anno si paga entro il 31 gennaio e non è previsto un rimborso: chi ha già pagato sostiene 11,00 € per quel mese, solidarietà inclusa.

Anche ASTER (Terziario Confesercenti) sospende 13,00 € e 2,00 €: lo dice la FAQ sul regolamento non pubblicato. Per i tipi di assenza si usa l'interpretazione della tabella.

### Anno di iscrizione a Qu.A.S. { #the-year-of-the-enrolment-in-quas }

Qu.A.S. incassa l'anno insieme (regolamento art. 3). `ContractualFund.first_year_whole_from` determina quanto si paga nell'anno d'iscrizione del quadro.

| Periodo | Lavoratore | Datore |
|---|---|---|
| Mese d'iscrizione | Quota annua intera, 56,00 o 50,00 € | Mesi residui dell'anno, incluso il mese d'ingresso fino al giorno 15: assunto il 10 marzo 2026, 390 x 10 / 12 = 325,00 |
| Altri mesi di quell'anno | Nulla | Nulla |
| Dal 1 gennaio successivo | Un dodicesimo al mese | Un dodicesimo al mese |

L'iscrizione avviene all'assunzione oppure al passaggio da un livello non coperto, se il piano registra la promozione (`SeniorityFact.promotion` per un singolo calcolo). Alla cessazione nell'anno non c'è rimborso.

Paga l'anno il primo datore. Se un altro lo ha già pagato, o lo stesso datore riassume il quadro nell'anno, indica il fondo in `Employment.funds_paid_this_year`: non sono dovute né quote né iscrizione. Un insieme vuoto conferma che nessuno ha pagato.

Se il dato non è fornito per un assunto dopo il 1 gennaio, il motore addebita l'anno e segnala `fund_year_paid_before_unknown` senza blocco. In un mese d'iscrizione senza paga, non trattiene la quota intera: resta da recuperare, come indica `contractual_fund_share_not_withheld`.

La trattenuta in busta paga è una nostra interpretazione: il testo non la prescrive e il datore versa tutto al fondo all'iscrizione. La regola parte dal regolamento letto del 2025. Non si applica al Terziario Confesercenti, che usa Hygeia e non figura nel regolamento Qu.A.S.

### Quota d'iscrizione sanitaria { #enrolment-fee-of-a-health-fund-quota-una-tantum }

`ContractualFund.enrolment_fee` è una quota una tantum del datore, con solidarietà del 10%, senza effetto sulla paga del lavoratore. Si addebita solo per un fondo versato dal datore, anche se il primo mese è interamente in aspettativa non retribuita: si sospendono solo le quote mensili.

| Clausola | Esempio | Quando si addebita | Se manca il dato |
|---|---|---|---|
| Iscrizione senza condizioni precedenti | Qu.A.S. Commercio, 285,90 | Mese d'assunzione | |
| Prima iscrizione del lavoratore (`first_only`) | Fontur Terme, 15,00; Fondo Est Pubblici esercizi e FIAVET, 15,00 (8,00 per tempo parziale); Qu.A.S. Turismo, 340,00 | Mese d'assunzione, salvo fondo in `Employment.funds_joined_before` | Addebita e segnala `fund_first_enrolment_unknown`, con importo, senza blocco |
| Prima adesione dell'impresa (`firm_joining`) | Fondo Est Commercio e Autoscuole, 30,00 | Mese indicato per il fondo in `EmployerProfile.funds_joined_on`, per ogni lavoratore in forza non già iscritto | Non addebita; nel mese d'assunzione segnala `fund_firm_joining_unknown`, con importo, senza blocco |

Non addebita la quota a chi era già in servizio quando nasce il fondo (Terme, 1 gennaio 2025). Un mese trascorso solo in parte in aspettativa paga la quota intera: la FAQ dice che il mese «non può essere frazionato». Il datore può continuare a pagare a proprie spese durante la sospensione; `contractual_fund_suspended_in_unpaid_leave` indica senza blocco quota mensile e assenze coperte.

Se assenze non retribuite o malattia senza retribuzione azzerano la busta paga, un fondo non sospeso mantiene la quota fissa del datore ma non trattiene quella del lavoratore, come nel tempo parziale verticale. Le quote percentuali (enti bilaterali, Co.Ve.L.Co. «sulle retribuzioni corrisposte», quota contrattuale previdenziale) e gli elementi alternativi al fondo vanno invece a zero con la paga.

L'elemento distinto è retribuzione: si proporziona per tempo parziale, mese parziale e ratei di mensilità aggiuntiva. Se il CCNL non specifica il tempo parziale, vale l'art. 7 c. 2 D.Lgs. 81/2015; resta intero solo se previsto (`alternative_scaled: false`: CED art. 221 e Studi professionali art. 13, «non è riproporzionabile»).

Poi contano le parole della clausola:

- se dice che entra in tutti gli istituti o nella retribuzione di fatto, `alternative_in_pay` lo include nella paga del mese: straordinario, malattia, ratei, ferie residue e preavviso lo comprendono;
- se è dovuto per 13 mensilità in un CCNL da 14, entra nella tredicesima;
- altrimenti resta una somma separata.

Se la clausola lo esclude dal TFR, resta escluso anche dal calcolo delle ferie retribuite, del preavviso, delle festività di domenica, delle ore e dei premi basati sulla paga.

Questi campi di `ContractualFund` coprono i casi particolari:

- `annual` ripartisce una quota annua su dodici mesi, come Qu.A.S. dopo il primo anno.
- Un `group` riunisce fondi alternativi per un solo obbligo: E.B.M. Confapi costa 5 € con RLS interno, 6 € senza; se non ne indichi nessuno, paga una volta l'elemento.
- `alternative_in` condivide un elemento fra fondi versati insieme: CADIPROF ed EBIPRO Studi professionali, 43 € per 14 mesi. Anche il fondo che nomina l'elemento altrui è una scelta, e ometterli entrambi genera un solo elemento.
- `reduced_employer` e `reduced_up_to_weekly_hours` riducono la quota del datore per tempi parziali entro una soglia di ore settimanali.

Con `charged_in_month`, la quota annua intera va solo nel calcolo ordinario del mese. Un fondo `welfare`, come i benefici flessibili Federmeccanica, Confapi e Unimatica, genera un beneficio non monetario: costo del datore fuori da paga, imponibili e TFR.

- Con `late_entry_whole` chi viene assunto o supera la prova più tardi riceve tutto in quel mese.
- Con `leaver_whole` (Confapi e Unimatica) chi cessa prima riceve tutto nel mese di cessazione.
- Chi cessa durante la prova non riceve nulla.

Per aspettativa non retribuita nell'intero mese il motore lo addebita lo stesso e segnala `welfare_charged_in_unpaid_leave`. Non spetta se l'aspettativa copre l'intero periodo previsto dalla clausola: in quel caso lo escludi con `Employment.funds_paid_this_year`.

Per fondi CCNL non ancora modellati resta una limitazione aperta: passa gli importi dovuti nel periodo tramite `BilateralFundEvent`.

Una tariffa provinciale può imporre un minimo mensile del datore (`floor`). Quello A.P.E. si calcola su 160 ore ed è intero anche per tempo parziale. Non è dovuto se l'assunzione è dopo il 13, la cessazione prima del 19 oppure ci sono 60 ore d'assenza. `counted_allowances` aggiunge voci CCNL ai calcoli percentuali orari: a Vicenza l'EDR entra nel 4,95% e nel 18,5%.

In un evento, la quota lavoratore riduce il netto e quella del datore aumenta il costo. Per un operaio con Cassa Edile, il 15% di entrambe entra nella base INPS. La quota lavoratore, trattenuta da una paga che già la comprende, non ne riduce la base (art. 12 c. 6 L. 153/1969). Indica le quote di adesione contrattuale e le voci escluse dal 15% dalla Cassa provinciale in un evento distinto con `in_cassa_edile_share=False`.

Se il motore paga già quel fondo, CCNL o tariffa provinciale, indica `fund` (`"quota_nazionale"`, `"sanedil"`, `"ape"`): l'evento sostituisce la quota automatica. Se ometti il nome mentre il motore paga fondi, segnala `bilateral_fund_event_unnamed`. Rifiuta invece una quota esclusa dal 15% senza nome quando trattiene automaticamente.

Per il fondo pensione del CCNL usa l'[adesione previdenziale](pension-fund.md#pension-funds-previdenza-complementare). I contributi a ore pagate già nel bundle, come Cas.Sa.Colf del [lavoro domestico](domestic-work.md), li calcola il motore sugli stessi conti nella funzionalità `assistance_contribution`.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import BilateralFundEvent
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(
            events=(
                BilateralFundEvent(
                    event_date=date(2026, 3, 1),
                    employee_amount=Decimal("2.00"),
                    employer_amount=Decimal("13.00"),
                ),
            ),
        ),
    )
)
print(result.period_net, result.period_employer_cost)
```
