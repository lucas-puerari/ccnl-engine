# Indennità, rimborsi e multe { #education-risk-and-mileage }

Vuoi rimborsare una trasferta documentata senza calcolare una diaria? Passa il totale approvato. Qui il datore ha autorizzato 42 €.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine.events import TravelAllowanceEvent

refund = TravelAllowanceEvent(
    date(2026, 3, 10), days=1, outside_municipality=False,
    meals_lodging="none", mileage_reimbursement=Decimal("42.00"),
)
print(refund.mileage_reimbursement)
```

Risultato:

```text
42.00
```

## Rimborso chilometrico

Passa `TravelAllowanceEvent.mileage_reimbursement` con il totale. Il motore non presume una tariffa. Dal 2025 il rimborso documentato è esente da imposte e contributi dentro e fuori il comune (art. 51 c. 5 TUIR).

## Indennità legate al ruolo

Indica i codici in `Employment.roles`.

| Codice | Importo e condizione |
| --- | --- |
| `radiation_continuous` | 103,29 € mensili per esposizione continua. |
| `radiation_partial` | 25,82 € mensili per esposizione parziale. Non si cumula con quella continua. |
| `school_2023_24_teacher_eligible` | Una tantum di 111,70 € per servizio pregresso idoneo da docente. |
| `school_2023_24_other_staff_eligible` | Una tantum di 270,70 € per servizio pregresso idoneo da personale ATA. |

Quando `UnaTantumInstallment.paid_in` è `None`, passa il ruolo richiesto nell’esecuzione scelta: il motore non inventa il mese.

## Divisore speciale per una multa

Solo per il tetto della multa una clausola può usare un divisore proprio: 27 ore al mese, cioè 324 ore annue diviso 12 (`FineCap.derived_annual_hours=324`). Per una retribuzione mensile di 2.845,25 €, il tetto di quattro ore vale 421,52 €. Il divisore dello straordinario non cambia.

## Altre voci legate al contratto

- Servizio estero: `PeriodFacts.foreign_service` attiva la trattenuta dove prevista. `foreign_iis_monthly` è l’importo personale storico non pagato all’estero. Riduce contanti e imponibile IRPEF, non le basi INPS e TFR.
- Buoni pasto: `meal_voucher_count` è il numero ricevuto nel mese. Con zero o senza il dato, nessuna trattenuta. Indica `meal_voucher_cost` (costo unitario) e `standard_meal_cost` (costo del pasto tipo sopra il quale si calcola il contributo).
- Compensi di progetto: indica `BonusEvent.project_pay` e `PeriodFacts.project_paid_ytd`, il già pagato nell’anno. Il limite usa dodici mensilità tabellari del livello alla data di competenza, in proporzione all’orario.
