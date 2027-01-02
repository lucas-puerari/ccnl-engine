# Conti e versamenti F24 { #ledger-accounts-and-f24-remittance }

Vuoi compilare l’F24 dal risultato? Leggi il riepilogo per codice tributo, non il totale delle imposte nel netto. L’esempio stampa la riga IRPEF di gennaio.

```python
from datetime import date
from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(PeriodInput(
    run=PayrollRun.regular(year=2026, month=1),
    payment_date=date(2026, 1, 27),
    employment=Employment(
        ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
    ),
    employer=EmployerProfile(headcount=Headcount(50)),
    facts=PeriodFacts(regione="IT-25", comune_belfiore="A005"),
))
for line in result.remittance_summary():
    if line.remittance_code == "1001":
        print(line.remittance_code, line.amount)
```

Risultato:

```text
1001 176.38
```

L’esempio mostra il formato, non un importo da versare. Prima controlla [i blocchi del risultato](../trust/reading-a-result.md).

## Codici tributo e conti

Il datore di lavoro versa le imposte trattenute e compensa i crediti pagati con F24, una riga per codice tributo. Ogni movimento nel libro contabile è non negativo e separato per conto. Leggi da qui le righe F24 dell'esecuzione:

| Conto | Cosa indica | Codice tributo |
|---|---|---|
| `ORDINARY_TAX` | IRPEF trattenuta prima delle compensazioni | 1001 |
| `ORDINARY_TAX` | IRPEF rinviata da un conguaglio precedente su richiesta scritta e interessi (`deferred_irpef_{year}_{run}`, `deferred_irpef_{year}_interest_{run}`) | 1066 |
| `TAX_REFUNDS` | IRPEF rimborsata al conguaglio | nessuno |
| `SURTAX` | addizionale regionale (`surtax_regional_balance_{year}_{run}`) | 3802 |
| `SURTAX` | saldo comunale (`surtax_municipal_balance_{year}_{run}`) | 3848 |
| `SURTAX` | acconto comunale (`surtax_municipal_advance_{year}_{run}`) | 3847 |
| `SURTAX` | addizionale non coperta in un'esecuzione precedente (`surtax_{run}`) | nessuno |
| `SURTAX_REFUNDS` | acconto comunale rimborsato al conguaglio | nessuno |
| `SUBSTITUTE_TAX` | PdR, rinnovo, straordinario degli infermieri, notte, festivi e turni | 1053, 1075, 1069, 1076 |
| `SEPARATE_TAX` | arretrati, TFR | 1002, 1012 |
| `ORDINARY_TAX` | saldo e acconti IRPEF del 730-4, con interessi | 4730, 4731, 1630 |
| `SURTAX` | addizionali del 730-4, con interessi | 3803, 3845, 3846, 3790, 3795 |
| `CREDITS` | rimborsi del 730-4 | 1631, 3796, 3797 (colonna a credito) |
| `CREDITS` | trattamento integrativo e somma esente pagati | 1701, 1704 (colonna a credito) |
| `CREDITS` | trattamento integrativo speciale del turismo | 1702 (colonna a credito) |
| `CREDIT_RECOVERIES` | somma esente recuperata | 1704 (colonna a debito) |
| `CREDIT_RECOVERIES` | trattamento integrativo recuperato e ulteriore detrazione di anni precedenti | nessuno |
| `CREDIT_RECOVERY_SHORTFALL` | recupero non coperto dal cedolino, restituito e riportato | nessuno |

Fonti:

- allegato 1 al provvedimento AdE del 31 gennaio 2025: 1001, 1002, 1012, 1053, 1701, 1704, 3802, 3847, 3848 (gli ultimi due istituiti dalla risoluzione 368/E/2007);
- risoluzioni 35/E/2020 (1701) e 6/E/2021 (1066);
- risoluzione 9/E/2025 (1704): «importi a credito compensati» per il pagato e «importi a debito versati» per quanto «già erogata e poi recuperata»;
- risoluzioni 3/E/2026 (1075) e 2/E/2026 (1076);
- risoluzioni 51/E/2023, 26/E/2024 e 8/E/2025 (1702): per il 2026 la compensazione in F24 resta, art. 1 c. 21 L. 199/2025, e non risulta una nuova denominazione.

I codici sono in `italian_payroll_engine.ledger.remittance.models`; ogni `LedgerEntry.remittance_code` contiene il proprio codice.

Se un codice non è verificato, il motore non lo inventa:

- l'addizionale riportata per insufficienza del cedolino non distingue i componenti;
- la risoluzione 35/E/2020 assegna 1701 solo ai crediti, non al trattamento integrativo recuperato dal lavoratore;
- l'ulteriore detrazione recuperata nell'anno fiscale successivo è IRPEF dell'anno precedente dopo il conguaglio;
- usa i codici nazionali, senza scegliere le varianti per Sicilia, Sardegna e Valle d'Aosta.

Se il netto non copre le addizionali, il motore trattiene prima il residuo precedente (riga senza codice `surtax_{run}`), poi regionale, saldo comunale e acconto comunale. Riporta il resto all'esecuzione seguente.

Anche la parte di un recupero non coperta dal netto non distingue il credito. Un recupero somma esente con 1704 può tornare in parte, sullo stesso cedolino, sulla riga senza codice `CREDIT_RECOVERY_SHORTFALL`.

`PeriodResult.remittance_summary()` restituisce un `RemittanceLine` per conto e codice dell'esecuzione (conto, codice, colonna F24, importo). `CompetenceYearResult.remittance_summary()` e `TaxYearResult.remittance_summary()` restituiscono i totali annui. L'F24 segue il mese del pagamento: usa i riepiloghi delle singole esecuzioni per compilarlo.

La formula del netto usa il verso di ogni conto:

```text
period_net = CASH_EARNINGS + TFR_SETTLEMENT + CREDITS + TAX_REFUNDS
           + SURTAX_REFUNDS + CREDIT_RECOVERY_SHORTFALL - CREDIT_RECOVERIES
           - EMPLOYEE_CONTRIBUTIONS - BILATERAL_FUND_EMPLOYEE
           - PENSION_FUND_EMPLOYEE - EMPLOYEE_DEDUCTIONS
           - ORDINARY_TAX - SURTAX - SUBSTITUTE_TAX - SEPARATE_TAX
           - PERSONAL_WITHHOLDINGS
```

`credit_non_negative` rifiuta importi negativi sui conti dei crediti. `remittance_code_consistent` richiede un codice su ogni riga `ORDINARY_TAX`, `SEPARATE_TAX` e `CREDITS`, e rifiuta i codici non ammessi per il conto.

