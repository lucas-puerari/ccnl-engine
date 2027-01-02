# Periodo di lavoro { #employment-period }

Vuoi calcolare i cedolini tra assunzione e cessazione? Indica il primo e l’ultimo giorno in `EmploymentPeriod`. Qui il rapporto dura da luglio a settembre.

```python
from datetime import date

from italian_payroll_engine import CompetenceYearPlan, EmployerProfile, Employment, Headcount, PayrollEngine
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent

engine = PayrollEngine.bundled()
employer = EmployerProfile(headcount=Headcount(50))

short = engine.calculate_competence_year(
    CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 7, 1), date(2026, 9, 30)),
        ),
        employer=employer,
    )
)
print(len(short.period_results))
print(short.annual_gross)
```

Risultato:

```text
3
6766.16
```

## Quali cedolini calcola

Il piano crea un cedolino ordinario per ogni mese con almeno un giorno di rapporto. Se il mese previsto per un cedolino aggiuntivo è fuori dal rapporto, non crea quel cedolino. Liquida invece i ratei alla cessazione. Se il rapporto non tocca l’anno richiesto, solleva `InvalidInputError`. Una tabella CCNL assente alla data non elimina il cedolino: il calcolo fallisce. Per l’IRPEF, vedi [i giorni di detrazione](fiscal.md#irpef-flow).

## Mese lavorato in parte { #partial-month }

Per chi è pagato a mese, la mensilità è intera se il rapporto copre tutti i giorni di lavoro previsti. Vale sia per l'assunzione sia per la cessazione. Riposi, altri giorni liberi, giorni fuori dall'orario del part time verticale e festività (compreso il patrono, se previsto) non sono giorni di lavoro persi. Se non indichi la settimana, il motore usa cinque giorni. Se con sei giorni cambierebbe la paga, emette un avviso non bloccante: indica `Employment.full_time_week_days`.

Se resta fuori anche un solo giorno di lavoro, il motore paga a quote, con le stesse quote che il CCNL usa per le assenze non retribuite. Con `Employment.rota` paga a quote anche se la settimana ordinaria sembra coperta. Guarda il calendario settimanale solo se indichi le ore di ogni giorno in `WorkPattern.weekday_hours`.

Il metodo `by_30` conta sempre i trentesimi di calendario, all'assunzione e alla cessazione, compresi riposi e festività. Le clausole specifiche del CCNL restano valide, compresa la paga fino alla data prevista in caso di recesso in prova.

Il CCNL dei bancari ABI (`bancari-abi`) paga il mese di assunzione o di cessazione in trentesimi, uno per ogni giorno di calendario nel rapporto, mentre le assenze non retribuite restano a ore. È una lettura dichiarata: nessuna clausola dà il prezzo di quel mese.

| Metodo | Quota pagata |
|---|---|
| `by_22` | Un ventiduesimo per ogni lunedì fino a venerdì nel rapporto. |
| `by_25` | Un venticinquesimo per ogni lunedì fino a sabato. |
| `by_26` | Un ventiseiesimo per ogni lunedì fino a sabato. Domenica non si paga, una festività feriale sì. |
| `by_30` | Un trentesimo per giorno del mese commerciale: a fine mese si arriva al giorno 30; il 31 vale come il 30. |
| `by_hourly` | `daily_hours / hourly_divisor` per ogni lunedì fino a venerdì. Con `absence_rules.part_month_less_hours`, si parte dal mese intero e si sottrae la quota per ogni giorno feriale fuori dal rapporto. Quando oltre metà mese è fuori dal rapporto, non si scende sotto le ore lavorate. |
| `by_month_hours` | Una quota per ogni lunedì fino a venerdì nel rapporto rispetto ai feriali del mese, festività incluse. Vale per i CCNL che sottraggono le ore non lavorate in proporzione alle ore mensili. Lo stesso divisore vale per la malattia. |

Di norma la settimana termina con la domenica di riposo. Se `Employment.weekly_rest_day` indica un altro giorno, termina con quel giorno. Se è lunedì, lunedì fino a sabato diventa martedì fino a domenica; lunedì fino a venerdì diventa martedì fino a sabato. Se serve un secondo giorno libero, il motore sceglie quello prima del riposo. Gli stessi giorni valgono per assunzione, cessazione, passaggio di livello, malattia, infortunio e permessi pagati da un ente.

Il motore applica prima la quota part time. La paga del mese non supera una mensilità. Per esempio, con `by_26` e riposo domenicale, un'assunzione lunedì 2 febbraio 2026 dà diritto a tutta la mensilità. In questo caso `base_salary` usa `pay_chain_applied` e registra `scheduled_working_days_covered`. Quando paga a quote, usa `pay_chain_prorated` e registra il periodo, i giorni e il divisore usato.

## Cedolini e variazioni { #runs-and-changes }

La retribuzione del mese di competenza compare una sola volta, nel primo cedolino che lo chiude. Di norma è quello ordinario. Il cedolino di cessazione la paga, con lo stesso riproporzionamento, solo se quello ordinario non è già chiuso nello stato iniziale. Se è già chiuso, la cessazione paga soltanto eventi, TFR (trattamento di fine rapporto) e secondo conguaglio. Dopo la cessazione non può seguire un cedolino ordinario nello stesso anno. Un cedolino di rettifica corregge un cedolino chiuso e non ripaga il mese.

Se non paga la mensilità, la decisione `base_salary` ha motivo `monthly_pay_posted_by_another_run`, importo 0.00 e input `monthly_pay_posted_by`: l'id del cedolino ordinario oppure `corrected_run`. Per un mese escluso dal part time verticale `Employment.work_pattern`, il cedolino ordinario o di cessazione ha invece `vertical_part_time_month_not_worked`, 0.00 e `month_worked=false`. I cedolini aggiuntivi seguono i [ratei delle mensilità aggiuntive](extra-month-accrual.md#extra-month-accrual).

Se ore o livello cambiano durante il mese, il motore paga ogni tratto in base ai suoi giorni. Alcune voci non usano la media del mese: ferie residue e preavviso alla cessazione usano l'ultima retribuzione, una festività domenicale quella del giorno.

Eccezioni per le ferie: il residuo maturato con paga più bassa conserva la media, salvo i CCNL che lo valorizzano alle ore di maturazione (verifica la [scheda del CCNL](../contracts/index.md)). Le ferie godute oltre il maturato si trattengono alla paga più bassa del mese.

Malattia, infortunio e permessi sono detratti e pagati alla retribuzione dei rispettivi giorni. Se attraversano il cambio, il motore separa le due parti come tra mesi diversi; le voci della seconda indicano il primo giorno (`_from_16`). Straordinario, lavoro notturno, assenza non retribuita, servizio elettorale e trasferta usano la paga del giorno. Il limite della trattenuta per i permessi senza retribuzione del datore conta i giorni rimasti alla paga del relativo tratto. Se nessun giorno è lavorato, il mese mantiene la media, così la trattenuta lo azzera; compare `month_of_a_change_at_mean_pay`.

Se manca la quota giornaliera del CCNL, il motore non paga il mese intero. Succede se mancano le `absence_rules`, oppure se con `by_hourly` manca `daily_hours` o il divisore orario vigente. Non registra retribuzione: la decisione `base_salary` è `provisional`, motivo `partial_month_rule_missing`, senza importo. Il problema `partial_month_rule_missing` è `incomplete` e impedisce il pagamento.

## Mesi di apprendistato { #apprenticeship-months }

Un cedolino singolo senza `Apprentice.months_as_of` usa `Apprentice.months_elapsed` come dichiarato. Con una data di riferimento, il motore aggiunge i mesi di servizio compiuti al primo giorno del mese di competenza. Li conta dal giorno di assunzione o, se non è noto, dal giorno della data di riferimento; se quel giorno non esiste nel mese, vale l'ultimo.

Se `months_as_of` cade nello stesso mese di competenza, il giorno dell'anniversario mensile o dopo, il motore conserva il conteggio dichiarato. In un piano annuale, se non indichi la data di riferimento, il dato iniziale vale alla data di assunzione se cade nell'anno del piano, al 1° gennaio altrimenti.

Per un'assunzione il 16 aprile 2026 la prima fascia di 12 mesi dura fino al 15 aprile 2027: la nuova fascia mensile si paga da maggio. Per un'assunzione il 1° aprile si paga da aprile. Il conteggio al primo giorno vale anche per le aliquote INPS che variano con l'anno di apprendistato. La fine della formazione resta datata: se cade nel mese e il rapporto prosegue, il motore ripartisce la paga da apprendista e da qualificato quando è disponibile la quota giornaliera del CCNL.

## Altre guide

<span id="extra-month-accrual"></span>[Maturazione delle mensilità aggiuntive](extra-month-accrual.md#extra-month-accrual) · <span id="accrual-methods"></span>[Metodi di maturazione](extra-month-accrual.md#accrual-methods) · <span id="other-accrual-conditions"></span>[Altre condizioni di maturazione](extra-month-accrual.md#other-accrual-conditions) · <span id="inputs-recorded-on-the-rateo-decision"></span>[Dati nella decisione del rateo](extra-month-accrual.md#inputs-recorded-on-the-rateo-decision) · <span id="exceptions-that-change-entitlement"></span>[Eccezioni al diritto](extra-month-accrual.md#exceptions-that-change-entitlement)

<span id="average-shift-premium"></span>[Media del premio di turno](extra-month-averages.md#average-shift-premium)

[Paga mensile calcolata a ore](employment-hourly-pay.md).
