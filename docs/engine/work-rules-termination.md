# Preavviso e contributo di cessazione

Se il rapporto finisce prima che scada il preavviso, calcola l’indennità per i giorni non lavorati. Nel cedolino finale il motore può registrare anche il contributo NASpI, per l’indennità di disoccupazione, a carico del datore.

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

L'art. 2118 c.c. rinvia al CCNL per il tempo indeterminato. `work_rules.notice` contiene fasce per livello, causa (`dismissal`, `resignation`), massimo di anzianità in mesi, durata e indennità in mensilità.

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

Secondo gli artt. 1187 e 2963 c.c. un mese finisce nel giorno corrispondente alla ricezione dell'atto (28 febbraio: 28 marzo; 31 gennaio: 28 febbraio), poi si sommano i giorni. `starts_from` attiva una nuova decorrenza; gli atti anteriori partono il giorno dopo.

Il motore misura l'anzianità alla data di ricezione dell'atto: cinque anni e dieci giorni superano «fino a 5 anni». `completed_months` ignora frazioni di mese.

`working_days` esclude domeniche, festivi nazionali e, sulla settimana corta, sabati. L'indennità usa 26 giorni mensili su sei giorni, 22 su cinque, senza dipendere dal giorno dell'atto.

Nel preavviso parziale conta i giorni lavorativi residui: dieci dal 11 marzo 2026, uscita venerdì 13 o domenica 15, lasciano sette dal 16 al 24 marzo, pari a 7/10. Le assenze documentate sospensive spostano la scadenza dei giorni lavorativi corrispondenti.

`suspended_by` elenca `sickness` (episodi documentati), `injury`, `ferie`, `unpaid` (`AbsenceEvent`, Confimi art. 68). `suspended_on` limita la sospensione a una causa di cessazione; senza indicazione vale per licenziamento e dimissioni. AGIDAE art. 87 c. 2 sospende solo per malattia. Una clausola sul licenziamento non sospende le dimissioni.

Altre condizioni della fascia:

| Campo | Cosa indica e quando serve |
|---|---|
| `training_extensions` | Prolunga le dimissioni dopo la formazione del datore (CED art. 194): livello, ore negli ultimi 36 mesi, fino a 16 o oltre, e anzianità. Passa `EmploymentPeriod.training_hours`, anche 0 se nessuna formazione o rinuncia del datore; senza dato compare `notice_training_unknown`. Può valere solo per categorie specifiche (Tessile PMI art. 12: al secondo livello solo impiegati). |
| `weekly_hours_from`, `weekly_hours_below` | Fasce per `Employment.weekly_hours`: Lavoro domestico art. 40 prevede 15 e 30 giorni da 25 ore settimanali, 8 e 15 sotto. Senza ore: `notice_weekly_hours_unknown`. |
| `acts_from`, `acts_until` | Estremi inclusi della data di ricezione; consentono due tabelle in un rinnovo (Pulizia artigianato art. 50: per operai nuove durate dal 1 febbraio 2026). |
| `saturday_counts` | Conta il sabato anche non lavorato come giorno lavorativo, dal lunedì al sabato e in ventiseiesimi. |
| `tfr_base` | Determina se l'indennità entra nel TFR, prevalendo sul valore CCNL. |
| `apprentice_end_days`, `apprentice_end_by_level` | Alla fine dell'apprendistato il preavviso inizia il giorno dopo la formazione: durata espressa dal CCNL oppure fascia ordinaria del livello. |
| `fixed_term_resignation`, `within_term` | Per dimissioni anticipate da un tempo determinato, limita il debito alla scadenza; senza `FixedTerm.term_ends_on` compare `notice_term_unknown`. |
| `fixed_term_contract_notice` | Il preavviso del contratto a termine usa `EmploymentPeriod.started_on` e `FixedTerm.term_ends_on` per contare i giorni pattuiti; se manca una delle due date compare `notice_contract_start_unknown` o `notice_contract_end_unknown`. |

Consulta la [scheda del tuo CCNL](../contracts/index.md) per fasce, durate e articoli. Senza regola, `NoticeIndemnityEvent` genera `incomplete` con `notice_rule_missing`.

## Quando passare l'evento { #when-to-send-the-event }

Passa `NoticeIndemnityEvent(received_on=...)` nell'ultimo cedolino. Indica `EmploymentPeriod.ended_by` e, se serve, `just_cause`.

## Chi deve il preavviso { #who-owes-notice }

L'indennità copre il preavviso non lavorato. `EmploymentPeriod.ended_by` e `just_cause` sono obbligatori quando pertinenti, altrimenti `missing_fact`.

- Il datore paga per licenziamento senza giusta causa o morte (art. 2118 c.c.; fascia propria possibile, FISM art. 90), oppure per dimissioni per giusta causa (art. 2119 c. 1).
- Licenziamento per giusta causa e accordo consensuale non generano indennità.
- Per dimissioni senza giusta causa deve il lavoratore: importo della fascia oppure sola paga mensile senza ratei aggiuntivi con `worker_debt_without_ratei` (Farmacie private art. 75).

Indica se il datore lo trattiene in `NoticeIndemnityEvent.withheld_from_worker`, altrimenti compare `notice_owed_by_worker`. La trattenuta prende il netto residuo dopo tutte le voci, compreso il TFR liquidato, senza cambiare imponibili INPS e IRPEF né TFR maturato: trattamento provvisorio senza istruzioni INPS o Agenzia delle Entrate. L'eccedenza è `notice_worker_debt_residual`.

Se il datore abbrevia di propria iniziativa il preavviso dopo le dimissioni (`NoticeIndemnityEvent.ended_by_employer`), il lavoratore non deve nulla. Il datore paga i giorni residui con `early_end_indemnity: true` (Commercio art. 256), non li paga con `false` (FISM art. 88); senza regola compare `notice_early_end_rule_missing`.

Se la proprietà è cambiata da poco (`NoticeIndemnityEvent.ownership_changed_on`), alcuni CCNL esentano chi si dimette subito senza preavviso e gli pagano parte dell'indennità di licenziamento (`ownership_change`; Unionchimica art. 49: un terzo ai quadri entro 90 giorni). Tale somma è a tassazione separata e fuori da INPS e TFR. Altri raddoppiano il preavviso per licenziamento (`ownership_doubling`; Portieri art. 143).

Anche per il debito da dimissioni occorrono CCNL, anzianità e ruolo se la fascia lo richiede: altrimenti compare il dato mancante e nessun debito.

Per lavoro intermittente `notice.intermittent` (allegato 4 FISM) può rapportare il preavviso alle ore dell'ultimo anno, indicate con `NoticeIndemnityEvent.hours_worked_last_year`.

Se `fixed_term_end.worker_owes` (Turismo artt. 211 e 262 cc. 2-3) impone la paga fino alla scadenza per dimissioni anticipate del lavoratore o licenziamento per sua colpa, lo stesso dato decide la trattenuta; il licenziamento per giusta causa genera il debito solo con `EmploymentPeriod.disciplinary_dismissal=True`.

Se tutte le fasce di un livello dipendono dalla categoria (Tabacco art. 39, livello 3B per impiegati e operai) o escludono un ruolo (Vetro art. 73, qualifica speciale), passa `Employment.category`, altrimenti `notice_category_unknown`.

Senza `Employment.full_time_week_days` una fascia lavorativa presume sei giorni e segnala `notice_week_days_assumed` anche con `notice_worked`.

## Calcolo dell'importo { #how-the-amount-is-measured }

La fascia dipende dall'anzianità alla ricezione. Il motore usa la paga mensile dell'art. 2121 c.c., le mensilità della fascia e la quota di preavviso non lavorato nella sua unità, giorni di calendario o lavorativi.

`notice_indemnity_due` espone `notice_days`, `unworked_days`, `indemnity_months`, `monthly_pay`; se tutto è lavorato restituisce `notice_worked` senza voce.

L'indennità entra nell'imponibile INPS (art. 12 c. 4 lett. b L. 153/1969), non nel TFR salvo `tfr_base`: Cass. 19 gennaio 2023 n. 1581, dopo Cass. 21216/2009 e 17248/2015.

La paga dell'art. 2121 comprende ogni voce continuativa e i suoi ratei: voce mensile per numero di erogazioni annue diviso dodici. Una voce pagata dodici volte non aggiunge ratei; l'EDR incluso nella tredicesima ma non nella quattordicesima aggiunge un rateo; gli scatti non aggiungono il rateo di una mensilità in cui non entrano.

## Imposte e contributi { #tax-and-contributions }

Tassazione separata, art. 17 c. 1 lett. a TUIR: il motore sottrae i contributi INPS del lavoratore e usa l'aliquota della liquidazione TFR del cedolino, art. 19 c. 2.

Questi contributi non riducono l'imponibile ordinario. La loro quota è proporzionale a quella dell'indennità nell'imponibile del mese, non viene ricalcolata: se l'indennità è tutta la paga, assorbe tutti i contributi e l'imponibile ordinario è zero.

Senza liquidazione TFR tassata nello stesso cedolino il motore non trattiene imposta sull'indennità e segnala `notice_indemnity_tax_rate_unknown`.

Un datore non sostituto d'imposta, come una famiglia per lavoro domestico, non trattiene: decisione `not_withholding_agent`, senza richiesta di aliquota.

Per il solo licenziamento il CCNL può aggiungere anzianità convenzionale per titoli (Commercio allegato 6: massimo 36 mesi; `NoticeIndemnityEvent.conventional_seniority_months`).

L'interesse sul TFR pagato in ritardo (`WorkRules.late_tfr_interest`, Commercio art. 255: dopo 45 giorni, tasso ufficiale più due punti) usa `TerminationTFREvent.official_rate`, matura per giorno ed è tassato all'aliquota TFR. Se manca il tasso compare `tfr_late_interest_rate_unstated`, non bloccante.

Un CCNL con un elenco tassativo della base TFR lo dichiara in `WorkRules.tfr_base`: le mensilità aggiuntive escluse per tipo, i primi scatti di anzianità esclusi per valore e la giornata della festività caduta di domenica (Servizi ambientali art. 71: fuori la tredicesima e i primi 3,5 scatti; la quattordicesima entra intera). Chi era in servizio a una certa data può conservare un elenco proprio (`HireCohort.tfr_base`): senza data di assunzione compare `hire_cohort_unknown`.

## Contributo NASpI alla cessazione { #naspi-contribution-on-the-end-of-the-employment }

Il cedolino di chiusura del tempo indeterminato o apprendistato, mensile di `EmploymentPeriod.ended_on` oppure di cessazione, registra `naspi_dismissal` a carico del datore (L. 92/2012 art. 2 cc. 31-32). L'importo è il 41% del massimale mensile NASpI dell'anno finale (2026: 1.584,70 €, INPS circ. 4/2026) per ogni dodici mesi di anzianità negli ultimi tre anni. Un mese con almeno 15 giorni di calendario conta intero: importo annuo diviso 12, per i mesi, troncando i centesimi (INPS circ. 44/2013 par. 2 e nota 6). Per 36 mesi nel 2026: 1.949,19 €.

È dovuto per licenziamento e dimissioni per giusta causa, non per dimissioni ordinarie, accordo, morte o fine di un tempo determinato (circ. 44/2013 par. 1). Il lavoro domestico è escluso (INPS circ. 25/2013 p. 3): la famiglia finanzia la NASpI nei contributi orari.

Se mancano `ended_by` o `just_cause` nelle dimissioni compare `missing_fact`; senza massimale annuo nel bundle, `naspi_dismissal_rule_missing`. Un cedolino dello stesso rapporto che l'ha già registrato evita duplicati.

Tutele di maternità, conciliazione, licenziamento collettivo del c. 35 ed esclusioni del c. 34 non sono rappresentabili: `naspi_dismissal_exceptions` limita solo il costo del datore.
