# Il motore: quale guida aprire { #engine }

Scegli cosa vuoi fare. Se non conosci le voci della paga, parti da [Dal lordo al netto](../payslip/index.md).

## Guide { #guides }

| Voglio… | Apro… |
|---|---|
| Calcolare un cedolino | <span id="entry-point-payrollengine"></span><span id="input-types"></span>[Calcolare un cedolino](calculate-period.md) |
| Scegliere la data di pagamento | <span id="tax-year-and-payment-date"></span>[Anno fiscale e data di pagamento](calculate-period.md#tax-year-and-payment-date) |
| Simulare un anno o un cambio di orario | <span id="full-year-calculate_competence_year"></span>[Calcolare un anno](calculate-year.md) · <span id="changes-during-the-year"></span>[Cambiamenti](calculate-year.md#changes-during-the-year) |
| Gestire assunzione, cessazione o ratei | <span id="employment-period"></span>[Periodo di lavoro](employment-period.md) · [Ratei](extra-month-accrual.md) |
| Aggiungere una voce o registrare ore e assenze | [Voci fisse](pay-components.md) · [Eventi](work-rules.md#event-types) |
| Capire imposte e contributi | [IRPEF](fiscal.md) · [Rettifiche](fiscal-adjustments.md) · [Fondi](pay-components-funds.md) |
| Calcolare la paga di una colf | [Lavoro domestico](domestic-work.md) |
| Continuare dai saldi precedenti | [Saldi di partenza](opening-state.md) · [Stato della paga](payroll-state.md) |
| Leggere il risultato o spiegare un importo | <span id="output-periodresult"></span>[Voci e totali](payroll-result.md) · <span id="computation-chain"></span>[Ricostruire una riga](trace-a-line.md) |
| Usare il motore in un servizio | [Integrare il motore](integration.md) |

Prima di scegliere un anno, puoi controllare quali tabelle fiscali contiene il bundle:

```python
from italian_payroll_engine.catalog import supported_tax_years

print(supported_tax_years())
```

Risultato:

```text
(2026, 2027)
```

Un anno elencato può avere [regole provvisorie](calculate-period.md#tax-year-and-payment-date).
