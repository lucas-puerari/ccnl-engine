# Leggere le voci e i totali { #output-periodresult }

Vuoi riportare le voci del risultato nel cedolino del tuo programma? Associa al codice del motore il codice che usi. Qui `0001` identifica la paga base. Il netto rimane quello calcolato dal motore.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()
employment = Employment(
    ccnl_id="metalmeccanico-federmeccanica",
    level_code="C3",
    contract_type=Permanent(),
)
employer = EmployerProfile(headcount=Headcount(50))

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=employment,
        employer=employer,
    )
)
for line in result.payslip_lines({"base_salary_earning": "0001"}):
    if line.voce == "0001":
        print(line.voce, line.unit, line.quantity)
print("Netto:", result.period_net)
```

Risultato:

```text
0001 units 1
Netto: 1777.09
```

## Importi, voci e controlli

| Campo | Cosa leggere |
|---|---|
| `period_gross`, `period_net`, `period_employer_cost` | Lordo prima delle trattenute per assenza, netto e costo del datore. |
| `unpaid_absence_deduction` | Paga trattenuta per assenze non retribuite. |
| `recovered_advances` | Parte del lordo che il datore paga per conto di un istituto e recupera: è fuori dal [costo del datore](#employer-cost). |
| `pay_items`, `ledger_entries` | Voci prodotte e registrazioni contabili. |
| `is_payable`, `blockers`, `issues` | Se puoi pagare, cosa lo impedisce e quali segnalazioni restano. |
| `assurance`, `mode`, `rulesets` | Affidabilità, modalità (simulazione di default) e regole lette, con id, hash, tipo e stato. |
| `decisions`, `capability_report` | Esiti e dati di ogni funzione applicata. |
| `closing_state` | Stato finale da passare al cedolino successivo. |

## Costo del datore { #employer-cost }

`period_employer_cost` è quello che resta a carico del datore: lordo, meno `unpaid_absence_deduction`, meno `recovered_advances`, più contributi del datore (incluso il premio INAIL), quote dei fondi, TFR e benefici non in denaro. L'IRAP è esclusa.

`recovered_advances` somma quello che il datore anticipa in busta e riceve indietro:

| Somma anticipata | Come la recupera |
|---|---|
| Indennità INPS di malattia, maternità, paternità, congedo parentale e violenza di genere | Conguaglio con i contributi (D.L. 663/1979 art. 1; D.Lgs. 151/2001 art. 22 c. 2; D.Lgs. 80/2015 art. 24) |
| Permessi L. 104/1992, riposi giornalieri, congedo straordinario, permessi medici | Conguaglio con i contributi (D.Lgs. 151/2001 artt. 42-43; L. 106/2025 art. 2) |
| Assegno INPS per il matrimonio e indennità di richiamo alle armi | Conguaglio con i contributi (INPS msg. 2951/2023; L. 653/1940) |
| Integrazione salariale, anche per maltempo e in agricoltura, e assegno del Fondo di solidarietà | Rimborso o conguaglio INPS (D.Lgs. 148/2015 art. 7 c. 2) |
| Indennità INAIL o ENPAIA per infortunio, per la sola parte anticipata | Rimborso dell'istituto (D.P.R. 1124/1965 art. 70) |
| Assegno per il nucleo familiare | Conguaglio con i contributi (D.P.R. 797/1955 artt. 42-43) |
| Sostegno al reddito di un ente bilaterale (`bilateral_income_support`) | Versamento dell'ente al datore; i contributi sulla somma restano un costo |

Restano nel costo:

- i giorni di carenza e l'integrazione del CCNL, che nessuno rimborsa;
- i congedi dei dipendenti pubblici, pagati dall'amministrazione (D.Lgs. 151/2001 art. 2 c. 2), e il loro assegno familiare (D.P.R. 797/1955 art. 79); lo stesso vale per l'assegno del datore con `cuaf_exemption=True`;
- l'importo di `SickLeaveEvent`, che non dice quale parte è dell'INPS: per separarla usa `SicknessEpisode`;
- le giornate pagate come lavorate che un ente rimborsa su domanda, come quelle dei donatori di sangue: il motore non le distingue dalla paga.

Le indennità che l'istituto paga direttamente al lavoratore non sono nel cedolino. I crediti d'imposta (trattamento integrativo, somma esente) non sono nel lordo e non entrano mai nel costo.

Nell'anno, `annual_employer_cost` è la somma dei costi dei pagamenti, già al netto degli anticipi; `recovered_advances` si legge su ciascun pagamento di `period_results`.

Esempio: Commercio, livello 4, operaio malato dal 9 al 18 marzo 2026. Dei 1.823,00 euro del mese se ne trattengono 631,03; il datore paga 292,78 di carenza e integrazione e anticipa 210,34 per l'INPS. Il costo è 1.484,75 di paga a suo carico, 447,18 di contributi e 127,61 di TFR: 2.059,54 euro.

## Righe e progressivi

`payslip_lines()` trasforma le registrazioni in righe di cedolino. Ogni `PayslipLine` espone voce (codice del fornitore se `voci` associa quello del motore, per esempio `{"base_salary_earning": "0001"}`), quantità, unità (ore, giorni o unità), tariffa unitaria e importo nelle competenze o trattenute. Competenze meno trattenute danno `period_net`: non devi rifare il calcolo. Una riga di legge (INPS, IRPEF, addizionale) usa come chiave il conto in cui viene registrata e non ha quantità. Ogni voce retributiva espone `voce_code`, `unit`, `voce_quantity`, `rate` e `side`.

`progressives` mostra, alla chiusura del cedolino, lordo, imponibile, contributi INPS del lavoratore, IRPEF e addizionali dell'anno fiscale; imponibile INPS dell'anno di competenza; TFR maturato presso il datore di lavoro (`tfr_accrued`); e, per cedolino ordinario o cessazione, ratei maturati di ogni mensilità aggiuntiva alla fine del mese (`extra_months`). Ogni `ExtraMonthProgress` indica i mesi della finestra corrente e la quota di stipendio mensile maturata. Sono i ratei della finestra lasciata nello stato finale, contati prima che il pagamento o la cessazione li rimuova. Le assenze che fermano la maturazione contano se sono nel cedolino, nei cedolini precedenti conservati nello stato o, nel piano annuale, negli altri cedolini.

`CompetenceYearResult` e `TaxYearResult` sommano i cedolini in `annual_gross`, `annual_net` e `annual_employer_cost`. Conservano tutti i `PeriodResult` in `period_results` ed espongono `assurance` complessiva, `is_payable`, `blockers`, `rulesets`, `issues`, `decisions`, `closing_state` dell'ultimo cedolino, pagamenti di conguaglio (`conguagli`) e `next_opening_state`. `TaxYearResult` elenca anche i `payments` dell'anno fiscale e il suo `conguaglio`. Leggi [come si determina l'affidabilità](../trust/reading-a-result.md).

## Ricostruire il calcolo { #computation-chain }

Vedi [Ricostruire una riga](trace-a-line.md) per collegare importo, regola ed esito.
