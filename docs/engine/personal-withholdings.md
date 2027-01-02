# Pignoramenti e cessioni dello stipendio { #garnishments-and-salary-assignments }

Vuoi registrare una cessione del quinto? Indica il debito residuo all’ingresso nella tua gestione e la rata pattuita. Qui dichiari 5.000 € da recuperare, a rate fino a 250 €. Il motore applicherà il limite al netto del cedolino.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine.inputs import PersonalWithholding

order = PersonalWithholding(
    withholding_id="ordine-1", kind="salary_assignment",
    notified_on=date(2026, 3, 10), starts_on=date(2026, 3, 27),
    total_due=Decimal("5000"), installment=Decimal("250"),
)
print(order.kind, order.installment)
```

Risultato:

```text
salary_assignment 250
```

## Limiti e ordine delle trattenute

In `Employment.personal_withholdings` passa come `PersonalWithholding` ogni ordine o contratto notificato al datore di lavoro. Chi chiama passa i fatti, non la trattenuta: il motore la calcola dal netto della singola esecuzione. I fatti sono:

- id e tipo;
- data di notifica (`notified_on`) e primo pagamento interessato (`starts_on`);
- debito al creditore (`total_due`);
- rata mensile (`installment`) per cessione del quinto (prestito rimborsato con una trattenuta fino a un quinto), delegazione di pagamento o assegno di mantenimento.

| Tipo | Limite sul netto dell'esecuzione | Fonte |
|---|---|---|
| `salary_assignment` | rata, al massimo un quinto | art. 5 DPR 180/1950 |
| `payment_delegation` | rata | artt. 69-70 DPR 180/1950 |
| `maintenance` | misura fissata dal giudice | art. 545 c. 3 c.p.c. |
| `tax`, `ordinary` | un quinto | art. 545 c. 4 c.p.c. |
| `tax_collection` | un decimo fino a 2.500 €, un settimo fino a 5.000, un quinto oltre | art. 72-ter DPR 602/1973; art. 171 D.Lgs. 33/2025 dal 2027 |
| `employer_advance` | rata, dal netto lasciato dalle altre trattenute | CCNL o accordo, art. 1252 c.c. |

`employer_advance` è un acconto o prestito del datore recuperato dal cedolino, per esempio un acconto INAIL non rimborsato (Turismo art. 172 cc. 3-4) o un prestito (Terme art. 66). Si trattiene dopo i terzi, senza ridurre quanto spetta loro. Con `whole_at_end=True`, all'ultima esecuzione recupera tutto il residuo dal netto e dal TFR liquidato; altrimenti prende la rata e segnala `employer_advance_residual`. Il motore non restituisce imposte o contributi già versati sull'acconto.

La base è il netto dell'esecuzione prima di queste trattenute («valutato al netto di ritenute», artt. 2 e 5 DPR 180/1950), senza TFR liquidato e relativa tassazione separata.

Il motore segue l'ordine di notifica: conserva gli importi delle trattenute precedenti e limita quelle successive secondo limiti propri e complessivi. Arrotonda ogni limite per difetto al centesimo.

- Dopo ogni trattenuta, il totale non supera metà della base (art. 545 c. 5 c.p.c.; artt. 68 c. 2, 69 e 70 DPR 180/1950).
- Una cessione successiva a un pignoramento ha il limite di due quinti meno i pignoramenti (art. 68 c. 1).
- Cessione, delegazione e mantenimento si trattengono solo sul cedolino ordinario del mese.
- I pignoramenti percentuali si applicano a ogni esecuzione salvo gli aggiustamenti, comprese mensilità aggiuntive e cessazione.

Esempi su un netto di 1.500,00 €:

- Pignoramento ordinario: 1.500,00 / 5 = 300,00 €.
- Cessione da 250 € notificata prima, poi pignoramento ordinario: 250,00 € e 300,00 €. Un mantenimento di 400 € notificato dopo riceve 750,00 - 550,00 = 200,00 €.
- Mantenimento di 400 € notificato prima, poi cessione di 250 €: la cessione riceve 2 x 300,00 - 400,00 = 200,00 €.
- Agente della riscossione: su 2.000,00 € trattiene 200,00 €; su 3.000,00 €, 428,57 €.

## Stato e casi particolari

Ogni trattenuta crea `personal_withholding_{id}_{run}` su `PERSONAL_WITHHOLDINGS`, mai versato con F24. La decisione `personal_withholdings` registra base, limite di legge, regola e residuo prima e dopo. `cash.obligations.personal_withholdings` conserva un `WithheldToDate` per id con il totale trattenuto; il residuo è `total_due` meno quel totale. `close_tax_year` lo porta nell'anno seguente. Se la trattenuta viene da un'altra gestione paghe, passa in `total_due` solo il residuo.

Due pignoramenti dello stesso tipo, o due cessioni, condividono il limite del tipo nell'ordine di notifica: il limite aperto `personal_withholding_same_kind` segnala che le fonti esaminate non dicono come ripartirlo.

All'ultima esecuzione il motore non trattiene nulla dal TFR per questi ordini, benché le norme estendano le trattenute al TFR (art. 545 c. 4 c.p.c.; artt. 55 c. 2 e 43 c. 3 DPR 180/1950). Segnala `personal_withholding_residual` (`provisional`) con il TFR liquidato. Dopo la cessazione non riporta il residuo nello stato.

