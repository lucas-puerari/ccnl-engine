# Preavviso e contributo di cessazione

Se il rapporto finisce prima che scada il preavviso, calcola l’indennità per i giorni non lavorati. Nel cedolino finale il motore può registrare anche il contributo NASpI (per la disoccupazione), a carico del datore.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import Permanent, EmploymentPeriod, TerminationCause, SeniorityFact, SenioritySource

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
            seniority=SeniorityFact.since(date(2020, 1, 1), SenioritySource.EMPLOYER_RECORDS),
            employment_period=EmploymentPeriod(
                date(2020, 1, 1), date(2026, 3, 15),
                ended_by=TerminationCause.DISMISSAL, just_cause=False,
            ),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(NoticeIndemnityEvent(date(2026, 3, 15)),)),
    )
)
for decision in result.decisions:
    if decision.reason_code == "notice_indemnity_due":
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
notice_indemnity_due 4868.89
```

## Preavviso di cessazione { #notice-of-termination }

Per il tempo indeterminato, l'art. 2118 c.c. rinvia al CCNL. `work_rules.notice` contiene le fasce per livello, causa (`dismissal`, `resignation`) e massimo di anzianità in mesi, con durata e indennità in mensilità.

Il campo `starts` dice da quando parte il preavviso:

| `starts` | Da quando parte |
|---|---|
| `day_after` | dal giorno dopo la ricezione dell'atto |
| `same_day` | dal giorno della ricezione |
| `monday` | dal primo lunedì dopo la ricezione |
| `next_working_week` | dal primo giorno lavorativo programmato della settimana successiva; i giorni di attesa non contano |
| `fifteenth_or_month_end` | dal primo 15 o ultimo giorno del mese dopo la ricezione; i giorni prima non contano |
| `first_or_sixteenth` | dal successivo 1 o 16 |
| `first_or_fifteenth` | dal successivo 1 o 15 |
| `first_or_sixteenth_with_gap` | dal giorno dopo la ricezione; i giorni fino al prossimo 1 o 16 si sommano alla fascia e all'indennità |
| `fifteenth_or_month_end_with_gap` | dal 15 o dall'ultimo giorno del mese non precedente l'inizio, sommando i giorni anteriori |

Un mese finisce nel giorno corrispondente alla ricezione dell'atto, per gli artt. 1187 e 2963 c.c. (28 febbraio: 28 marzo; 31 gennaio: 28 febbraio); poi si sommano i giorni. `starts_from` attiva una nuova decorrenza; gli atti anteriori partono il giorno dopo.

Conta l'anzianità alla ricezione dell'atto: cinque anni e dieci giorni superano «fino a 5 anni». `completed_months` ignora le frazioni di mese.

`working_days` esclude domeniche, festivi nazionali e, nella settimana corta, sabati. L'indennità usa 26 giorni mensili su sei giorni, 22 su cinque, qualunque sia il giorno dell'atto.

Nel preavviso parziale contano i giorni lavorativi residui: su dieci dal 11 marzo 2026, chi esce venerdì 13 o domenica 15 ne lascia sette, dal 16 al 24 marzo (7/10). Le assenze documentate che sospendono spostano la scadenza di altrettanti giorni lavorativi.

`suspended_by` elenca le assenze sospensive: `sickness` (episodi documentati), `injury`, `ferie`, `unpaid` (`AbsenceEvent`, Confimi art. 68). `suspended_on` limita la sospensione a una causa di cessazione. Senza, vale per licenziamento e dimissioni. AGIDAE art. 87 c. 2 sospende solo per malattia. Una clausola sul licenziamento non sospende le dimissioni.

Altre condizioni della fascia:

| Campo | Cosa indica e quando serve |
|---|---|
| `training_extensions` | Prolunga le dimissioni dopo la formazione del datore (CED art. 194): livello, ore negli ultimi 36 mesi, fino a 16 o oltre, e anzianità. Passa `EmploymentPeriod.training_hours`, anche 0 se non c'è formazione o il datore rinuncia. Può valere solo per certe categorie (Tessile PMI art. 12: al secondo livello solo impiegati). |
| `weekly_hours_from`, `weekly_hours_below` | Fasce secondo `Employment.weekly_hours`. Lavoro domestico art. 40: 15 e 30 giorni da 25 ore settimanali, 8 e 15 sotto. |
| `acts_from`, `acts_until` | Estremi inclusi della data di ricezione; consentono due tabelle in un rinnovo (Pulizia artigianato art. 50: per operai nuove durate dal 1 febbraio 2026). |
| `saturday_counts` | Conta il sabato anche non lavorato come giorno lavorativo, dal lunedì al sabato e in ventiseiesimi. |
| `tfr_base` | Determina se l'indennità entra nel TFR, prevalendo sul valore CCNL. |
| `apprentice_end_days`, `apprentice_end_by_level` | Alla fine dell'apprendistato il preavviso inizia il giorno dopo la formazione: durata espressa dal CCNL oppure fascia ordinaria del livello. |
| `fixed_term_resignation`, `within_term` | Chi si dimette prima della scadenza di un contratto a termine deve al massimo i giorni fino alla scadenza (`FixedTerm.term_ends_on`). |
| `fixed_term_contract_notice` | Preavviso di un contratto a termine: i giorni pattuiti si contano tra `EmploymentPeriod.started_on` e `FixedTerm.term_ends_on`. |

| Manca | Il motore segnala |
|---|---|
| le ore di formazione | `notice_training_unknown` |
| le ore settimanali | `notice_weekly_hours_unknown` |
| la scadenza, nelle dimissioni da un contratto a termine | `notice_term_unknown` |
| l'inizio o la scadenza del contratto a termine | `notice_contract_start_unknown` o `notice_contract_end_unknown` |
| una regola per `NoticeIndemnityEvent` | `incomplete` `notice_rule_missing` |

Per fasce, durate e articoli vedi la [scheda del tuo CCNL](../contracts/index.md).

## Quando passare l'evento { #when-to-send-the-event }

Passa `NoticeIndemnityEvent(received_on=...)` nell'ultimo cedolino. Indica `EmploymentPeriod.ended_by` e, se serve, `just_cause`.

## Chi deve il preavviso { #who-owes-notice }

L'indennità copre il preavviso non lavorato. Servono `EmploymentPeriod.ended_by` e, quando pertinente, `just_cause`, altrimenti `missing_fact`.

- Il datore paga se licenzia senza giusta causa o in caso di morte (art. 2118 c.c.; fascia propria possibile, FISM art. 90), o se il lavoratore si dimette per giusta causa (art. 2119 c. 1).
- Licenziamento per giusta causa e accordo consensuale non danno indennità.
- Il lavoratore paga se si dimette senza giusta causa: l'importo della fascia, o la sola paga mensile senza ratei (quote di tredicesima e simili) con `worker_debt_without_ratei` (Farmacie private art. 75).

Quando paga il lavoratore, indica in `NoticeIndemnityEvent.withheld_from_worker` se il datore trattiene la somma; senza, compare `notice_owed_by_worker`. La trattenuta prende il netto residuo dopo tutte le voci, TFR liquidato compreso. Non cambiano il TFR maturato né gli imponibili (le somme su cui si calcolano contributi e imposta) INPS e IRPEF. È un trattamento provvisorio, senza istruzioni INPS o dell'Agenzia delle Entrate. La parte che il netto non copre è `notice_worker_debt_residual`.

Se dopo le dimissioni il datore chiude il preavviso in anticipo (`NoticeIndemnityEvent.ended_by_employer`), il lavoratore non deve nulla. Il datore paga i giorni residui con `early_end_indemnity: true` (Commercio art. 256), non con `false` (FISM art. 88). Senza regola compare `notice_early_end_rule_missing`.

Dopo un cambio di proprietà (`NoticeIndemnityEvent.ownership_changed_on`), in alcuni CCNL chi si dimette subito non deve preavviso e riceve parte dell'indennità di licenziamento (`ownership_change`; Unionchimica art. 49: un terzo ai quadri entro 90 giorni). Questa somma ha tassazione separata e non entra in INPS e TFR. Altri CCNL raddoppiano il preavviso di licenziamento (`ownership_doubling`; Portieri art. 143).

Anche il debito da dimissioni richiede CCNL, anzianità e, se la fascia lo chiede, ruolo: se mancano compare il dato mancante e nessun debito.

Nel lavoro intermittente (a chiamata), `notice.intermittent` (allegato 4 FISM) può rapportare il preavviso alle ore dell'ultimo anno (`NoticeIndemnityEvent.hours_worked_last_year`).

Nel tempo determinato alcuni CCNL fanno pagare al lavoratore fino alla scadenza se si dimette prima o è licenziato per sua colpa (`fixed_term_end.worker_owes`; Turismo artt. 211 e 262 cc. 2-3). Anche qui `withheld_from_worker` decide la trattenuta. Il licenziamento per giusta causa crea il debito solo con `EmploymentPeriod.disciplinary_dismissal=True`.

Passa `Employment.category` (operaio, impiegato) se tutte le fasce di un livello dipendono dalla categoria (Tabacco art. 39, livello 3B per impiegati e operai) o escludono un ruolo (Vetro art. 73, qualifica speciale). Senza, compare `notice_category_unknown`.

Una fascia in giorni lavorativi, senza `Employment.full_time_week_days`, presume sei giorni e segnala `notice_week_days_assumed`, anche se il preavviso è lavorato (`notice_worked`).

## Calcolo dell'importo { #how-the-amount-is-measured }

La fascia dipende dall'anzianità alla ricezione. L'importo usa la paga mensile dell'art. 2121 c.c., le mensilità della fascia e la quota di preavviso non lavorata, in giorni di calendario o lavorativi.

La decisione `notice_indemnity_due` riporta `notice_days`, `unworked_days`, `indemnity_months` e `monthly_pay`. Con tutto il preavviso lavorato c'è `notice_worked`, senza voce.

Sull'indennità si pagano i contributi INPS (art. 12 c. 4 lett. b L. 153/1969). Non entra nel TFR, salvo `tfr_base`: Cass. 19 gennaio 2023 n. 1581, dopo Cass. 21216/2009 e 17248/2015.

La paga dell'art. 2121 comprende ogni voce continuativa con i suoi ratei: voce mensile per erogazioni annue diviso dodici. Una voce pagata dodici volte non aggiunge ratei. L'EDR (elemento fisso di paga) che entra nella tredicesima ma non nella quattordicesima aggiunge un rateo. Gli scatti non aggiungono il rateo di una mensilità in cui non entrano.

## Imposte e contributi { #tax-and-contributions }

L'indennità ha tassazione separata, fuori dai redditi dell'anno (art. 17 c. 1 lett. a TUIR). Il motore toglie i contributi INPS del lavoratore e applica l'aliquota del TFR liquidato nello stesso cedolino (art. 19 c. 2).

Quei contributi non riducono l'imponibile ordinario. La loro quota segue il peso dell'indennità nell'imponibile del mese, senza ricalcolo: se l'indennità è tutta la paga, prende tutti i contributi e l'imponibile ordinario è zero.

Senza liquidazione TFR tassata nello stesso cedolino il motore non trattiene imposta sull'indennità e segnala `notice_indemnity_tax_rate_unknown`.

Un datore non sostituto d'imposta, come una famiglia per il lavoro domestico, non trattiene l'imposta: decisione `not_withholding_agent`, senza richiesta di aliquota.

Solo nel licenziamento, il CCNL può riconoscere per certi titoli mesi di anzianità in più (Commercio allegato 6: massimo 36; `NoticeIndemnityEvent.conventional_seniority_months`).

Il TFR pagato in ritardo matura interessi giorno per giorno (`WorkRules.late_tfr_interest`, Commercio art. 255: dopo 45 giorni, tasso ufficiale più due punti). Il tasso ufficiale è `TerminationTFREvent.official_rate`; l'aliquota è quella del TFR. Senza tasso compare `tfr_late_interest_rate_unstated`, che non blocca.

Un CCNL con un elenco tassativo della base TFR lo dichiara in `WorkRules.tfr_base`: mensilità aggiuntive escluse per tipo, primi scatti di anzianità esclusi per valore, giornata della festività caduta di domenica. Per esempio, Servizi ambientali art. 71 lascia fuori la tredicesima e i primi 3,5 scatti, mentre la quattordicesima entra intera. Chi era in servizio a una certa data può conservare un elenco proprio (`HireCohort.tfr_base`). Senza data di assunzione compare `hire_cohort_unknown`.

## Contributo NASpI alla cessazione { #naspi-contribution-on-the-end-of-the-employment }

Alla fine di un tempo indeterminato o di un apprendistato il datore paga `naspi_dismissal` (L. 92/2012 art. 2 cc. 31-32). Lo registra il cedolino di chiusura, mensile di `EmploymentPeriod.ended_on` o di cessazione. L'importo è il 41% del massimale mensile NASpI dell'anno finale (2026: 1.584,70 €, INPS circ. 4/2026) per ogni dodici mesi di anzianità negli ultimi tre anni. Un mese con almeno 15 giorni di calendario conta intero. Si calcola: importo annuo diviso 12, per i mesi, troncando i centesimi (INPS circ. 44/2013 par. 2 e nota 6). Per 36 mesi nel 2026: 1.949,19 €.

È dovuto per licenziamento e dimissioni per giusta causa, non per dimissioni ordinarie, accordo, morte o fine di un tempo determinato (circ. 44/2013 par. 1). Il lavoro domestico è escluso (INPS circ. 25/2013 p. 3): la famiglia finanzia la NASpI nei contributi orari.

| Manca | Il motore segnala |
|---|---|
| `ended_by`, o `just_cause` nelle dimissioni | `missing_fact` |
| il massimale dell'anno nel bundle | `naspi_dismissal_rule_missing` |

Se un cedolino dello stesso rapporto l'ha già registrato, il motore non lo ripete.

Il motore non rappresenta le tutele di maternità, la conciliazione, il licenziamento collettivo del c. 35 e le esclusioni del c. 34. Il limite `naspi_dismissal_exceptions` tocca solo il costo del datore.
