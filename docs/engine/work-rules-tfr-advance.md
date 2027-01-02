# Acconto TFR durante il rapporto { #tfr-advance-during-the-employment }

Vuoi registrare un acconto sul trattamento di fine rapporto? Indica il giorno del pagamento e l’importo in euro.

```python
from datetime import date
from decimal import Decimal
from italian_payroll_engine.events import TfrAdvanceEvent

advance = TfrAdvanceEvent(date(2026, 3, 10), Decimal("700.00"))
print(advance.event_date, advance.amount)
```

Risultato:

```text
2026-03-10 700.00
```

Usa `TfrAdvanceEvent(event_date, amount)` per pagare un acconto TFR nel periodo. Il motore lo paga per intero, fuori dagli imponibili INPS e TFR, e lo detrae dal TFR finale (art. 2120 c. 9 c.c.). `PeriodState.accrual.tfr_quotas` conserva anno e giorno in `TfrQuotaYtd.advances`. Nell'anno il conguaglio lo sottrae; dall'anno seguente passa `TfrFundBalance.amount` già al netto, per non sottrarlo due volte.

Il TFR maturato comprende il fondo dell'anno precedente e le quote dell'anno, inclusa quella del periodo, meno gli acconti dell'anno; non comprende la rivalutazione dell'anno.

Il fondo che copre l'acconto si rivaluta solo fino al pagamento, con l'aliquota di un rapporto cessato quel giorno: una frazione di almeno 15 giorni conta come mese.

`tfr_revaluation` mostra `advances_of_year`, `fund_left` e `revaluation_of_advances`. Due acconti si fermano ciascuno al proprio mese. La parte oltre il fondo usa quote dell'anno, non rivalutate.

| Caso | Risultato |
|---|---|
| Entro la clausola `work_rules.tfr_advance` del CCNL | Pagato: `tfr_advance_paid` |
| Oltre la quota del CCNL o secondo acconto annuo | Pagato con avviso non bloccante `tfr_advance_above_share` o `tfr_advance_second_of_year`: la clausola limita ciò che il lavoratore può esigere |
| Oltre il TFR maturato o dopo il calcolo di dicembre che rivaluta il fondo | `InvalidInputError` |
| Fondo, quote o periodo di lavoro ignoti | Pagato come dichiarato, senza verifica, con blocco |
| Acconti non verificati superiori al TFR dell'intero rapporto | Conguaglio non calcolato: `advances_above_tfr` |
| Rivalutazioni o acconti precedenti ignoti, assunzione prima del 2001 o anno senza regole (dal 2027) | Pagato senza trattenuta fiscale, con blocco `tfr_advance_tax_...` |

Se il datore è sostituto d'imposta, tassa l'acconto separatamente (art. 19 c. 4 TUIR, decisione `tfr_advance_taxed`, conto `separate_tax`).

L'aliquota è quella media del TFR maturato fino al mese, inclusi gli acconti precedenti ed escluse le rivalutazioni già tassate. Il motore la applica a tutti gli acconti e sottrae le imposte già trattenute. L'acconto è tassato senza la sua quota di rivalutazioni e senza detrazioni (Agenzia delle Entrate circ. 29/E del 20 marzo 2001, par. 1.1.4-1.1.5). `TfrAdvancePaid.taxable` e `tax` conservano i valori per il conguaglio finale.

Senza `amount`, l'evento paga la quota maturata nel periodo solo se il CCNL prevede il TFR mensile del lavoratore stagionale a tempo determinato (`work_rules.monthly_tfr`: operai agricoli, art. 58 e Allegato 14). Un altro contratto o CCNL dà `InvalidInputError`; se non dichiari la stagionalità, ricevi `tfr_monthly_seasonal_only`. La quota non entra nell'imponibile INPS né nel Fondo di Tesoreria (messaggio INPS 1493 del 5 maggio 2026, par. 2.2).
