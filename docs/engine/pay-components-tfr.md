# Quota TFR del cedolino

Vuoi sapere quanto trattamento di fine rapporto (TFR) matura nel mese e dove va? Indica la destinazione del TFR. Nell’esempio la quota resta presso il datore.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=()),
    )
)
for item in result.pay_items:
    if item.kind == "tfr_accrual_item":
        print(item.kind, item.amount)
```

Risultato:

```text
tfr_accrual_item 149.08
```

## TFR { #tfr }

Ogni cedolino matura la quota dell'art. 2120 c.c.: imponibile TFR diviso 13,5. Nei settori che lo detraggono si toglie lo 0,50% IVS aggiuntivo della L. 297/1982 art. 3 c. 16, che l'apprendista non deve (circ. INPS 70/2007, nota 5).

## Fondo Tesoreria { #fondo-tesoreria }

Imposta `tfr_treasury_fund` per indicare se il TFR non destinato a previdenza complementare va al Fondo Tesoreria INPS (L. 296/2006 art. 1 cc. 755-756).

Non basta il numero di dipendenti del cedolino: conta la media annua del 2006 o dell'anno di inizio attività (DM 30 gennaio 2007 art. 1 c. 6). Dal 2026 conta anche la media dell'anno precedente per chi supera 50 addetti, con almeno 60 nel 2026 e 2027 (c. 756 in vigore dal 12 agosto 2026).

A ogni dimensione sono esclusi i contratti a termine sotto tre mesi, i lavoratori a domicilio e gli impiegati agricoli assicurati ENPAIA (DM art. 1 c. 8).

| `tfr_treasury_fund` | Conto | Blocco |
|---|---|---|
| `True` | `tfr_treasury_fund` | Nessuno |
| `False` | `tfr_accrual` | Nessuno |
| `None` | `tfr_accrual` | `missing_fact` `tfr_treasury_fund` se il TFR fuori dal fondo pensione è diverso da zero |

L'importo non cambia. Per datori domestici e pubbliche amministrazioni `None` e `False` mantengono il TFR in azienda; `True` genera `InvalidInputError`. Il TFR conferito dal lavoratore al fondo pensione va sempre a `pension_fund_tfr`.

## Sgravi sul TFR conferito { #compensations-of-the-tfr-conferred }

Se il TFR va al fondo pensione o al Fondo Tesoreria, due esoneri riducono i contributi del datore sull'imponibile INPS in proporzione al TFR conferito (`TfrAccrual.conferred_share`):

| Componente | Aliquota | Fonte |
|---|---|---|
| `tfr_guarantee_fund_exemption` | 0,20%, oppure 0,40% per dirigenti di industria o edilizia | D.Lgs. 252/2005 art. 10 c. 2; circ. INPS 70/2007 par. 6 |
| `tfr_relief_exemption` | 0,28 punti | D.L. 203/2005 art. 8 e Tabella A; circ. INPS 4/2008 |

Sono componenti negativi del dettaglio contributivo, e non portano i contributi sotto zero. Si applicano a industria, terziario, artigianato, credito ed edilizia.

- Lavoro domestico e pubbliche amministrazioni sono fuori dal Fondo di garanzia.
- L'agricoltura non riceve esoneri perché le aliquote per contratto non sono modellate.
- Con destinazione al Fondo Tesoreria sconosciuta (`None`) non si applicano esoneri.
- L'apprendista riceve solo lo sgravio di 0,28 punti: non è documentata una quota Fondo di garanzia da esonerare nella sua aliquota. Il limite compare come `tfr_compensation_apprentice_guarantee_fund`.

## Retribuzione variabile nei giorni di assenza { #variable-pay-of-the-days-away }

Per malattia, infortunio, maternità e paternità obbligatoria la base conserva la retribuzione che sarebbe spettata lavorando (art. 2120 c. 3 c.c.; D.Lgs. 151/2001 art. 29). Alla paga fissa dei giorni aggiunge, con le unità detratte e il divisore CCNL, le quote di:

- provvigioni medie (`CommissionFacts.twelve_month_average`);
- maggiorazioni di turno medie (`PeriodFacts.shift_premium_average`);
- parte retributiva della diaria concordata (`PeriodFacts.agreed_diaria_average`);
- [cottimo medio](work-rules-sickness.md#piecework-of-the-days-away).

| Assenza | Media nella base TFR | Motivo |
|---|---|---|
| Malattia, anche carenza non pagata | Sì | art. 2110 c.c. |
| Malattia oltre il comporto, rapporto ancora attivo | Sì | Resta malattia; il c. 3 non pone un termine. L'altra interpretazione, che limita la tutela al comporto, escluderebbe anche la paga fissa. |
| Infortunio e maternità | Sì | art. 2110 c.c. |
| Paternità obbligatoria | Sì | D.Lgs. 151/2001 art. 29 c. 1 rinvia agli artt. 22 cc. 2 a 7 e 23. |
| Congedo per violenza di genere | Sì | D.Lgs. 80/2015 art. 24 c. 4. |
| Congedo parentale, assenza non retribuita, aspettativa dopo il comporto (Commercio art. 196) | No | Non rientrano nell'art. 2110 c.c. o sono aspettativa non retribuita; esclusa anche la paga fissa. |
| Permessi L. 104/1992, richiamo alle armi | No | Non sono cause dell'art. 2110 c.c.; i permessi conservano la paga fissa, il richiamo la «normale retribuzione» (Commercio art. 182). |

Per chi è pagato a provvigione (`work_rules.commission_guarantee`), il minimo mensile considera pagata la media delle assenze. Non lo fa per le giornate in cui la paga non comprende provvigioni: carenza, oltre il comporto senza pagamento, o giornate pagate solo dall'assicuratore sulla paga fissa del cedolino (senza `inps_base`, `maternity_base_pay` o `paternity_base_pay`). Una giornata pagata al 75% o al 60% conta intera.

Nel TFR entra invece la media di tutti i giorni di sospensione. Lì quindi tutti riducono l'integrazione al minimo. La quota di integrazione dovuta ai giorni esclusi diventa `commission_guarantee_absence`, fuori dal TFR.

Per aggiornare il saldo di un anno precedente vedi [Rivalutazione del TFR](pay-components-tfr-revaluation.md). Alla fine del rapporto vedi [Liquidare il TFR](pay-components-tfr-settlement.md).
