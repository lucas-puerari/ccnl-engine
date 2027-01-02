# Malattia su più episodi { #sickness-counted-over-several-episodes }

Vuoi riprendere il calcolo dopo aver importato lo storico? Indica da quale data l’elenco delle assenze è completo. Qui i dati arrivano fino all’apertura di marzo e coprono tutto il rapporto a partire da settembre.

```python
from datetime import date
from italian_payroll_engine.inputs import OpeningBalances

opening = OpeningBalances(
    tax_year=2026, inps_bases=(), recoveries=(), surtax_obligations=(),
    sickness_known_from=date(2025, 9, 1),
)
print(opening.sickness_known_from)
```

Risultato:

```text
2025-09-01
```

## Quali giorni sommare

Con `OpeningBalances.sickness_episodes` importa gli episodi già elaborati. Lascia l’elenco vuoto solo se non ce ne sono. Se ometti `sickness_known_from`, l’import copre solo i giorni dal 1 gennaio del suo anno fiscale. Concatenando i risultati conservi lo storico dall’assunzione.

Distingui i giorni di **paga intera** dai giorni di **comporto**, cioè di conservazione del posto. Il motore cerca le finestre, le fasce di anzianità e le percentuali nel [contratto](../contracts/register/index.md).

Per una sola malattia, ricadute incluse, una fascia può usare mesi di calendario. Un’altra malattia nella stessa finestra fa tornare il conteggio a giorni. Se il CCNL non prevede che la catena riparta dopo un intervallo, la paga piena segue la finestra del comporto.

Dopo la paga intera valgono gli scaglioni ridotti e, fuori dagli scaglioni, la percentuale ridotta del CCNL.

Per [Federmeccanica](../contracts/register/metalmeccanico-federmeccanica.md) la fascia di anzianità si fissa al primo giorno dell’episodio. La catena di paga riparte dopo almeno 61 giorni di calendario di lavoro. Il comporto guarda i tre anni fino a ciascun giorno malato.

Per Federmeccanica, oltre il limite resta solo l'eventuale quota INPS (`provisional` `sickness_beyond_comporto`). Valgono il comporto prolungato e, dal 2026, i giorni aggiuntivi per chi ha `certified_disability` in `Employment.roles`.

Per Federmeccanica, nelle assenze brevi fino a cinque giorni, la quarta dell’anno paga i primi tre giorni al 66%, dalla quinta al 50%, salvo esenzione.

Per il [Commercio](../contracts/register/commercio-confcommercio.md), il comporto guarda i 365 giorni fino al giorno malato, non l’anno dal 1 gennaio (Cass. 5288/2023, punto 29). Il motore chiede lo storico solo se può cambiare il superamento del limite. Nel part time verticale conta i giorni concordati nella stessa finestra. Nel [lavoro domestico](domestic-work-leave-termination.md) il limite annuo di giorni pagati e la finestra di conservazione del posto sono distinti.

## Dati mancanti e casi particolari

Un dato ignoto blocca con `provisional` solo se può cambiare un giorno pagato.

| Codice | Quando compare e cosa fare |
| --- | --- |
| `sickness_history_unknown` | I giorni prima dello storico possono far superare una soglia. Indica `OpeningBalances.sickness_known_from` o `Employment.employment_period`. |
| `sickness_seniority_unknown` | Si supera la prima fascia. Indica `Employment.seniority`. |
| `sickness_short_absence_exemption_unknown` | Un’assenza breve potrebbe subire la riduzione. Compila `SicknessEpisode.short_absence_exempt`. |
| `sickness_fixed_term_prior_work_unknown` | Per un tempo determinato indica `SicknessEpisode.prior_worked_days`. Senza il dato, nei CCNL pubblici proporzionali al servizio paga solo i giorni minimi certi; [negli altri](work-rules-sick-pay.md#sickness) non applica il limite INPS. |
| `sickness_seniority_band_changes` | Cambio di fascia durante i giorni pagati: non modellato. |
| `sickness_hospital_stays_unknown` | Un ricovero può cambiare la paga ridotta o il conteggio del comporto. Compila `SicknessEpisode.hospital_stays` per ogni malattia contata. |
| `sickness_hospital_stay_not_modelled` | Paga ridotta e regola sul ricovero non modellata. Non compare se il testo è stato letto e non contiene una clausola (`no_hospital_clause`). |
| `sickness_serious_illness_unknown` | Una malattia grave può cambiare paga o comporto. Compila `SicknessEpisode.serious_illness`. |
| `sickness_fixed_term_proportion` | Il contratto a termine ha fasce proporzionali non modellate. |
| `sickness_contract_months_unknown` | Per Federmeccanica a termine, oltre i giorni riconosciuti per un contratto di un mese, indica `FixedTerm.planned_months`. |
| `sickness_dependants_unknown` | Avviso non bloccante quando INPS paga un giorno di ricovero. Compila `SicknessEpisode.has_dependants`. |
| `sickness_dependants_unstated` | Avviso non bloccante: nei giorni a paga ridotta il CCNL paga di più chi ha diversi familiari a carico (Autoferrotranvieri, più di due). Compila `SicknessEpisode.dependants`; senza il dato vale la quota ordinaria. |
| `inps_seasonal_payer_unknown` | Avviso non bloccante: stagionalità ignota dove il CCNL non prevede l'anticipo, oppure stagionale con clausola non letta. Compila `FixedTerm.peak_period` se il dato manca. |

Nel reinserimento permanente, `EntryPay.comporto` limita i giorni di malattia cumulati dall’assunzione. Indica `EmploymentPeriod.started_on`. Oltre il limite vale il normale trattamento dopo il comporto.

Per l’assegno di sede `overseas_site`, registrato come elemento individuale, i primi 45 giorni dell’episodio non riducono l’importo. Dal 46° al 60° il motore sottrae un trentesimo al giorno.
