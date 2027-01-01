# Calcolare un anno { #full-year-calculate_competence_year }

Vuoi calcolare tutti i cedolini dell’anno di lavoro? Usa `calculate_competence_year()` con un `CompetenceYearPlan`. Il Commercio nell’esempio ha dodici mensilità ordinarie, tredicesima e quattordicesima.

```python
from italian_payroll_engine import (
    CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine,
)
from italian_payroll_engine.inputs import Permanent

commercio = Employment(
    ccnl_id="commercio-confcommercio",
    level_code="4",
    contract_type=Permanent(),
)
year = PayrollEngine.bundled().calculate_competence_year(
    CompetenceYearPlan(year=2026, employment=commercio, employer=EmployerProfile(headcount=Headcount(50)))
)
print(len(year.period_results))
```

Risultato:

```text
14
```

## Cedolini e pagamenti

Il calendario del CCNL sceglie le mensilità aggiuntive, di norma a dicembre e, dove prevista la quattordicesima, a giugno. L’IRPEF segue l’anno fiscale del pagamento. Se vuoi tutti i pagamenti di quell’anno, anche per periodi precedenti, usa `calculate_tax_year()` con un `TaxYearPlan`. Vedi [Pagamenti e calendario fiscale](payroll-calendar.md).

Per ogni cedolino, il motore prende `PeriodFacts` da `CompetenceYearPlan.periods`, indicizzato con il mese (1-12, cedolino ordinario) oppure con l'identificativo, per esempio `"2026-12-thirteenth"`. Altrimenti usa `default_facts`. La voce specifica sostituisce interamente `default_facts`: usa `dataclasses.replace(default_facts, events=...)` per conservare regione e famiglia. `default_facts` non può contenere eventi. Indicare due volte lo stesso cedolino, per mese e identificativo, causa `InvalidInputError`. `year.closing_state` è lo stato dopo l'ultimo calcolo; `year.next_opening_state` apre l'anno di competenza successivo.

Per cambiare calendario passa `CalendarOverride`, con `CalendarOverrideReason` e una nota non vuota. Il motore confronta la modifica con il CCNL; se non rispetta queste regole causa `InvalidInputError`:

| Motivo | Consentito | Non consentito |
|---|---|---|
| `PAYMENT_MONTH` | Cambiare il mese di pagamento, per esempio quattordicesima a luglio, se il CCNL non indica il periodo di maturazione. Se lo indica (da luglio a giugno), sposta il giorno con `payment_dates` | Cambiare mensilità aggiuntive o frazioni; pagare in un mese diverso dall'ultimo del periodo di maturazione |
| `MORE_FAVOURABLE_TREATMENT` (art. 2077 c.c.) | Aggiungere una mensilità o aumentare una frazione | Una modifica che non concede nulla in più |

Non puoi eliminare o ridurre una mensilità prevista dal CCNL. La finestra deve coprire i 12 mesi fino al mese di pagamento previsto (`accrual_window_start_month == payment_month % 12 + 1`). Non puoi spostare la tredicesima da dicembre né distribuire i ratei sui cedolini ordinari cambiando il calendario. Il risultato annuo espone calendario effettivo e modifica in `calendar` e `calendar_override`.

Ogni cedolino è pagato il `payment_day` del suo mese, per default il 28. Sono validi i giorni da 1 a 28; gli altri causano `InvalidInputError`. Se il CCNL fissa il giorno della quattordicesima (`parameters.fourteenth_payment_day`), il motore usa quello, salvo modifica del calendario: nel Commercio la quattordicesima di giugno è pagata il 1 luglio (art. 221 CCNL Terziario). `payment_dates` assegna una data a ciascun cedolino, con le stesse chiavi di `periods`. Un datore di lavoro può pagare il 10 del mese seguente e le mensilità aggiuntive prima dello stipendio del loro mese. Sono rifiutate date precedenti al primo giorno del mese di competenza e date di cedolini non calcolati dal piano.

### Cambiamenti durante l'anno { #changes-during-the-year }

Elenca in ordine di data in `CompetenceYearPlan.employment_changes` i cambi di livello, ore settimanali o categoria. I cambi mensili iniziano il primo giorno. Una promozione può iniziare in qualunque giorno: il motore valorizza ciascun livello per i giorni spettanti. Le mensilità aggiuntive seguono la retribuzione in atto al pagamento: la promozione aumenta tutto il rateo. Vale anche per i ratei liquidati alla cessazione, pure se la promozione cade nel mese di uscita. Fa eccezione la liquidazione di un apprendista di primo o terzo livello, che pesa i ratei sulle ore di maturazione, promozione del mese compresa. Se cambiano le ore, ogni tratto del rateo conserva invece le ore a cui è maturato. Il cambio di livello viene registrato nell'anzianità come ultima promozione, se il CCNL rivaluta gli scatti precedenti solo al successivo. Tornare al livello lasciato elimina tale promozione. Leggi [le componenti della paga](pay-components.md).

Il motore rifiuta un cambio mensile in un altro giorno o un cambio fuori dall'anno o dal rapporto. Indica il giorno di assunzione nel rapporto.

## Durata del rapporto { #employment-period }

Per mesi fuori rapporto o lavorati solo in parte, vedi [Periodo di lavoro](employment-period.md).
