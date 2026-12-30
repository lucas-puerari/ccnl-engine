# Periodo di lavoro { #employment-period }

Usa le date del rapporto per calcolare solo i cedolini dei mesi in cui il lavoratore è stato in servizio. Per iniziare, vedi [Calcolo delle buste paga](index.md).

`Employment.employment_period` seleziona un cedolino ordinario per ogni mese con almeno un giorno di rapporto di lavoro. Se il mese di pagamento di tredicesima o quattordicesima non rientra nel rapporto, non crea il relativo cedolino. Da luglio a settembre, per esempio, ci sono tre cedolini ordinari e nessuno aggiuntivo. Ogni cedolino selezionato ha una posizione per la trattenuta IRPEF: il conguaglio avviene nell'ultimo. Se il rapporto non copre alcun giorno dell'anno, il motore solleva `InvalidInputError`.

## Mese lavorato in parte { #partial-month }

Per chi è pagato a mese, la mensilità è intera se il rapporto copre tutti i giorni di lavoro previsti. Vale sia per l'assunzione sia per la cessazione. Riposi, altri giorni liberi, giorni fuori dall'orario del part time verticale e festività (compreso il patrono, se previsto) non sono giorni di lavoro persi. Se non indichi la settimana, il motore usa cinque giorni. Se con sei giorni cambierebbe la paga, emette un avviso non bloccante: indica `Employment.full_time_week_days`.

Se resta fuori anche un solo giorno di lavoro, il motore mantiene il calcolo a quote del CCNL per le assenze non retribuite. Con `Employment.rota` mantiene le quote anche se la settimana ordinaria sembra coperta: usa il calendario settimanale solo se sono indicate le ore per giorno in `WorkPattern.weekday_hours`. Il metodo `by_30` mantiene sempre i trentesimi di calendario sia all'assunzione sia alla cessazione, compresi riposi e festività. Le clausole specifiche del CCNL, compresa la paga fino alla data prevista in caso di recesso in prova, restano valide.

| Metodo | Quota pagata |
|---|---|
| `by_22` | Un ventiduesimo per ogni lunedì fino a venerdì nel rapporto. |
| `by_25` | Un venticinquesimo per ogni lunedì fino a sabato. |
| `by_26` | Un ventiseiesimo per ogni lunedì fino a sabato. Domenica non si paga, una festività feriale sì. |
| `by_30` | Un trentesimo per giorno del mese commerciale: a fine mese si arriva al giorno 30; il 31 vale come il 30. |
| `by_hourly` | `daily_hours / hourly_divisor` per ogni lunedì fino a venerdì. Con `absence_rules.part_month_less_hours`, si parte dal mese intero e si sottrae la quota per ogni giorno feriale fuori dal rapporto. Quando oltre metà mese è fuori dal rapporto, non si scende sotto le ore lavorate (Chimica art. 16 punto 1 b). |
| `by_month_hours` | Una quota per ogni lunedì fino a venerdì nel rapporto rispetto ai feriali del mese, festività incluse. Vale per i CCNL che sottraggono le ore non lavorate in proporzione alle ore mensili. Lo stesso divisore vale per la malattia. |

Di norma la settimana termina con la domenica di riposo. Se `Employment.weekly_rest_day` indica un altro giorno, termina con quel giorno. Se è lunedì, lunedì fino a sabato diventa martedì fino a domenica; lunedì fino a venerdì diventa martedì fino a sabato. Nessun testo CCNL indica il secondo giorno libero: il motore sceglie quello prima del riposo. Gli stessi giorni valgono per assunzione, cessazione, passaggio di livello, malattia, infortunio e permessi pagati da un ente.

Il motore applica prima la quota part time. La paga del mese non supera una mensilità. Per esempio, con `by_26` e riposo domenicale, un'assunzione lunedì 2 febbraio 2026 dà diritto a tutta la mensilità. In questo caso `base_salary` usa `pay_chain_applied` e registra `scheduled_working_days_covered`. Quando paga a quote, usa `pay_chain_prorated` e registra il periodo, i giorni e il divisore usato.

## Cedolini e variazioni { #runs-and-changes }

La retribuzione del mese di competenza compare una sola volta, nel primo cedolino che lo chiude. Di norma è quello ordinario. La cessazione la paga, con lo stesso riproporzionamento, solo se il cedolino ordinario non è già chiuso nello stato iniziale; dopo la cessazione non può seguirne uno ordinario nello stesso anno. Se è già chiuso, la cessazione paga soltanto eventi, TFR e secondo conguaglio. Un cedolino di rettifica corregge un cedolino chiuso e non ripaga il mese.

Se non paga la mensilità, la decisione `base_salary` ha motivo `monthly_pay_posted_by_another_run`, importo 0.00 e input `monthly_pay_posted_by`: l'id del cedolino ordinario oppure `corrected_run`. Per un mese escluso dal part time verticale `Employment.work_pattern`, il cedolino ordinario o di cessazione ha invece `vertical_part_time_month_not_worked`, 0.00 e `month_worked=false`. I cedolini aggiuntivi seguono i ratei descritti sotto.

Se ore o livello cambiano durante il mese, il motore paga ogni tratto in base ai suoi giorni. Ferie residue e preavviso alla cessazione usano l'ultima retribuzione; una festività domenicale usa quella del giorno. Non usano la media mensile. Eccezioni per le ferie: il residuo maturato con paga più bassa conserva la media, salvo i CCNL che lo valorizzano alle ore di maturazione (Logistica art. 56; per il part time Commercio, DMO, Confesercenti, Studi professionali, CED e FIAIP). Le ferie godute oltre il maturato si trattengono alla paga più bassa del mese.

Malattia, infortunio e permessi sono detratti e pagati alla retribuzione dei rispettivi giorni. Se attraversano il cambio, il motore separa le due parti come tra mesi diversi; le voci della seconda indicano il primo giorno (`_from_16`). Straordinario, lavoro notturno, assenza non retribuita, servizio elettorale e trasferta usano la paga del giorno. Il limite della trattenuta per i permessi senza retribuzione del datore conta i giorni rimasti alla paga del relativo tratto. Se nessun giorno è lavorato, il mese mantiene la media, così la trattenuta lo azzera; compare `month_of_a_change_at_mean_pay`.

Se manca la quota giornaliera del CCNL (`absence_rules` assenti, oppure `by_hourly` senza `daily_hours` o divisore orario vigente), il motore non paga il mese intero. Non registra retribuzione: la decisione `base_salary` è `provisional`, motivo `partial_month_rule_missing`, senza importo. L'anomalia `partial_month_rule_missing` è `incomplete` e impedisce il pagamento.

## Mesi di apprendistato { #apprenticeship-months }

Un cedolino singolo senza `Apprentice.months_as_of` usa `Apprentice.months_elapsed` come dichiarato. Con una data di riferimento, il motore aggiunge i mesi di servizio compiuti al primo giorno del mese di competenza, seguendo il giorno di assunzione o, se non noto, quello della data di riferimento. Se il giorno non esiste nel mese, vale l'ultimo giorno. Se `months_as_of` cade il giorno dell'anniversario mensile o dopo, nello stesso mese di competenza, il motore conserva il conteggio dichiarato. In un piano annuale, se non indichi la data di riferimento, il dato iniziale vale alla data di assunzione se cade nell'anno del piano, al 1° gennaio altrimenti.

Per un'assunzione il 16 aprile 2026 la prima fascia di 12 mesi dura fino al 15 aprile 2027: la nuova fascia mensile si paga da maggio. Per un'assunzione il 1° aprile si paga da aprile. Il conteggio al primo giorno vale anche per le aliquote INPS che variano con l'anno di apprendistato. La fine della formazione resta datata: se cade nel mese e il rapporto prosegue, il motore ripartisce la paga da apprendista e da qualificato quando è disponibile la quota giornaliera del CCNL.

## Maturazione delle mensilità aggiuntive { #extra-month-accrual }

Conta i mesi utili nella finestra di 12 mesi che termina nel mese del pagamento, dalle date del rapporto e non dai cedolini chiusi. Se l'assunzione cade nella finestra, questa parte dall'assunzione: dal 15 marzo, la quattordicesima di giugno matura da marzo a giugno, 4/12. `parameters.accrual_rule` stabilisce se il mese vale: con `min_days`, `more_than` richiede più giorni della soglia, `at_least` la include. Altri metodi usano giorni, giorni lavorativi o frazioni cumulate.

### Metodi di maturazione { #accrual-methods }

| Metodo | Mese parziale | Esempio contrattuale |
|---|---|---|
| `more_than` | Più di 15 giorni di calendario | Metalmeccanico Federmeccanica, sez. quarta, titolo IV, art. 7: «la frazione di mese superiore a 15 giorni va considerata come mese intero». |
| `at_least` | Almeno 15 giorni di calendario | Terziario Confcommercio art. 204: «superiori o uguali a 15 giorni». |
| `working_days_26` | Da lunedì a sabato, in ventiseiesimi di rateo | Turismo 2024 art. 160 c. 2; solo contratti a termine in Terme art. 37 III (`parameters.accrual_rule_fixed_term`). |
| `days_365`, `days_360` | Un dodicesimo per mese intero, poi un trecentosessantacinquesimo o trecentosessantesimo annuo per giorno parziale | Sanità 2022-2024 art. 60 c. 4; Area I dirigenza 2006 art. 63 c. 4. |
| `service_days_365` | Un trecentosessantacinquesimo annuo per giorno di servizio | Funzioni Locali 2022 art. 75 c. 3. |
| `cumulated_fractions` | Somma i giorni dei mesi parziali: un rateo ogni 30 giorni e uno per un resto di almeno 15 | Pubblici Esercizi art. 183 c. 2. |
| `weekdays_share` | Feriali da lunedì a venerdì del periodo rispetto a quelli del mese, secondo le ore della settimana di cinque giorni | Calzaturiero 2024 art. 83: «proporzionale alle ore di effettiva prestazione». |

### Altre condizioni di maturazione { #other-accrual-conditions }

Una clausola rinnovata conserva `valid_from` e `previous`: ogni mese usa la clausola vigente al primo giorno. Nel Turismo, frazioni cumulate fino al 30 giugno 2024, ventiseiesimi dal 1 luglio. La decisione registra i `day_units` oltre i mesi interi. `working_days` può usare i giorni da lunedì a sabato invece dei giorni di calendario (Cooperative sociali art. 79, «superiore ai 15 giorni lavorativi»).

`unpaid_periods_deducted` indica che i periodi non retribuiti non maturano ratei (Turismo art. 160 c. 3: «saranno detratti i ratei relativi ai periodi di assenza dal lavoro non retribuiti»). Un giorno intero di `AbsenceEvent` non matura, qualunque sia `suspends_accrual`. L'assenza di alcune ore lascia maturare il giorno; se vale almeno un giorno ma non copre interamente i giorni interessati, il motore chiede comunque il dato. Con `working_days_26`, ogni giorno assente sottrae un ventiseiesimo anche a febbraio o luglio.

Questa regola è registrata solo per 66 CCNL di cui è stato letto il testo firmato, con articolo e citazione (stato `assumed` finché un revisore identificato non la verifica). Gli altri usano il default del motore, almeno 15 giorni, come regola `missing`. Se la finestra include un mese parziale, compare `rule_source_missing` e il risultato è `incomplete`; con soli mesi interi la regola non viene letta.

### Dati nella decisione del rateo { #inputs-recorded-on-the-rateo-decision }

Ogni rateo pagato ha una decisione `base_salary` con motivo `extra_month_ratei_counted`. Registra mesi, mesi parziali, soglia, confronto e fonte (`ccnl` o `engine_default`). `PeriodInput` non porta una regola propria; `request` è la fonte di una regola in una richiesta interna. Registra anche `scale` (fattore di ore e quota maternità), `hours_ratio` del cedolino e finestra dello stato iniziale: `state_through`, `state_matured`, `state_liquidated`, `state_weighted`, `state_days_known`; senza finestra, `"none"`.

### Eccezioni al diritto { #exceptions-that-change-entitlement }

* Con `AbsenceEvent.suspends_accrual=True`, per esempio aspettativa non retribuita, i giorni non maturano in nessuna finestra. Passa `False` per un'assenza ordinaria non retribuita: riduce la paga, non i ratei. Se lasci `None`, i giorni maturano; un rateo potenzialmente modificato è `provisional`, con blocco `missing_fact` per `suspends_accrual`.
* In una chiamata isolata a `calculate_period()` per una mensilità aggiuntiva, i mesi precedenti dipendono dallo stato iniziale. Un `closing_state` del motore, anche salvato e riletto, registra per finestra ratei maturati, giorni senza maturazione o ignoti e ratei ponderati per ore e maternità: il calcolo coincide con il piano annuale. `OpeningBalances.extra_month_windows` con `ImportedRatei` registra i ratei fino a un giorno, non i giorni sottostanti: sostituisce i mesi fino a quel giorno, poi conta quelli successivi. Lo stato zero o senza finestre conosce solo le date del rapporto, non assenze e ore precedenti.
* Oltre i mesi per cui è conservato il posto, la malattia non matura mensilità aggiuntive se il CCNL lo prevede (`SicknessCumulation.extra_months_within_comporto`; Commercio, operatori di vendita, protocollo art. 17). `SicknessCumulation.leave_past_comporto` può fermare anche parte delle ferie e dei permessi (Informatica Unimatica, art. 58): le ferie delle categorie indicate proseguono solo per le quattro settimane di legge, 20 giorni annui su cinque giorni; si fermano anche i permessi aggiunti dalla disabilità certificata. Per Chimica affini PMI, art. 45, i permessi si fermano per tutte le categorie dopo il comporto; valgono 20 giorni anche su sei giorni, perché un giorno di ferie è un quinto della settimana (`ferie_in_fifths`).
* Se la paga normale include premi dei turni regolari (`WorkRules.regular_shift_premiums`; Informatica Unimatica, artt. 114 e 115; Chimica affini PMI, art. 34, che esclude i premi dal TFR), passa la media mensile in `PeriodFacts.shift_premium_average`. Entra in tredicesima e ratei, malattia, infortunio, maternità, TFR di questi giorni e del congedo di paternità, preavviso, festività domenicale e ferie residue. Se il lavoratore è turnista e manca la media, una voce interessata genera il blocco `missing_fact` `shift_premium_average_unknown`.
* Per ASSIV art. 61, se il datore di lavoro sceglie il conguaglio differito anziché la maggiorazione immediata del 38%, paga le ore supplementari con `OvertimeEvent.multiplier=Decimal("1.00")` e passa `PeriodFacts.supplementary_average`: la media mensile della paga ordinaria delle ore supplementari nei dodici mesi dell'istituto, ricavata dai cedolini. La media entra interamente in tredicesima e quattordicesima (nei rispettivi dodicesimi alla cessazione), e per 1/26 in ogni giorno di ferie pagato o residuo; il motore non conserva un saldo monetario. `None` non aggiunge nulla; se sono pagate ore supplementari senza la maggiorazione immediata e manca la media, compare l'avviso non bloccante `supplementary_average_unstated`: dichiarare la media quando si pagano tredicesima, quattordicesima o ferie, anche zero se non dovuta. Una media dichiarata, anche zero, è rifiutata da altri CCNL. La paga delle ore entra nella base TFR nel mese lavorato; le quote degli istituti quando sono pagate. Lettura dichiarata: 10 ore mensili al livello 4, € 1.468,88 / 173 × 10 = € 84,91 per ciascuna mensilità aggiuntiva completa e € 3,27 per giorno di ferie; non si applica un secondo riproporzionamento part-time. Malattia e altre assenze non ricevono questa quota.
* Per ASSIV art. 108, le indennità giornaliere di notte e rischio GPG entrano solo nella tredicesima, anche nei dodicesimi alla cessazione. Passa la media mensile annua in `PeriodFacts.thirteenth_presence_average`, zero se assenti. Se manca, il cedolino della tredicesima è bloccato; se manca il ruolo, il motore lo segnala senza presumere GPG. La presenza amministrativa non dà diritto.
* Se il rapporto finisce prima del pagamento della mensilità aggiuntiva, l'ultimo cedolino ordinario liquida i ratei come `extra_month_earning`, soggetti a IRPEF ordinaria, INPS e TFR. Dopo una quattordicesima pagata a giugno, la maturazione riparte a luglio: cessare a settembre liquida 3/12 della successiva.
* Se `probation_until` comprende l'ultimo giorno di lavoro, il motore esclude solo i ratei che il CCNL nega chiaramente in caso di cessazione in prova; dopo la conferma il servizio conta dall'assunzione. L’esclusione vale anche per la mensilità aggiuntiva ordinaria se la cessazione in prova è già indicata, salvo le clausole limitate alla liquidazione di fine rapporto. Se la data non è indicata, la cessazione si considera fuori prova.
* Con `raccordo_element` (ERC dei grafici editoriali), il cedolino di tredicesima o liquidazione paga `Employment.erc_amount` per mesi / 12 come `raccordo_element_earning`. È soggetto a IRPEF ordinaria e INPS, escluso dal TFR. Se l'ERC manca, la voce è omessa e compare il blocco `missing_fact` `erc_unknown`.
* Con `hourly_pay` (operai edilizia industria), per le `categories` previste il cedolino che paga il mese moltiplica la catena retributiva divisa per il divisore orario per `PeriodFacts.ordinary_hours_worked`. Anche il part time riceve la tariffa oraria intera sulle ore lavorate. Le `percentages` di base e indennità nominate formano `hourly_percentage_earning`, soggetto a IRPEF ordinaria, INPS e TFR. La quota `cash` si paga con la retribuzione (riposi annui 4.95%); `cassa_edile` matura presso Cassa Edile al netto delle trattenute (18.5%, Allegato D). Il `net_rate` sulla base (14.2%) è trattenuto dal netto con `employee_withholding_item` su `bilateral_fund_employee`. Ferie e permessi a ore non sono pagati a giorni; la malattia non detrae giorni. `AbsenceEvent` causa `InvalidInputError`, perché le sue ore sono già escluse dalle ore lavorate. Le mansioni superiori in `ContributableHours.at_levels` sono pagate al livello superiore se esiste `higher_duties` (Edilizia ANCE Art. 3), altrimenti rifiutate. La proiezione IRPEF aggiunge le percentuali di un mese intero a ogni futuro cedolino ordinario. La decisione `base_salary` usa `pay_chain_paid_by_the_hour`. Senza ore non paga nulla e blocca con `missing_fact` `hourly_pay_hours_unknown`.
* Con `hourly_pay` e `month` (portieri di livello B, D2 e D4), se mancano le ore il motore le conta dai giorni del mese e dalla settimana (`weekly_hours`, `work_pattern`, `full_time_week_days`, `weekly_rest_day`; cinque giorni se non specificati). Sottrae festività e ore delle assenze del cedolino, inclusi permessi pagati da INPS. L'avviso non bloccante `hourly_pay_hours_counted` indica ore e settimana. Se passi `ordinary_hours_worked`, prevale: include ferie e permessi retribuiti, non festività. Una festività vale un sesto della settimana. Le assenze non riducono la paga, perché le ore non sono conteggiate; il TFR conserva la paga per malattia, infortunio o maternità (art. 2120 c. 3 c.c.). Un cambio di livello o ore nel mese è rifiutato.

La detrazione per lavoro (art. 13 TUIR), l'ulteriore detrazione (L. 207/2024 art. 1 c. 6) e il trattamento integrativo si riproporzionano ai giorni di rapporto nell'anno fiscale, massimo 365. La validità del CCNL o del livello non elimina cedolini: un mese senza tabella salariale valida fallisce nella ricerca della paga.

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
print(len(short.period_results))  # 3: July, August, September
print(short.annual_gross)  # 6243.15: three months plus 3/12 of each extra month
```

Molti CCNL maturano la quattordicesima dal 1 luglio al 30 giugno e la pagano a inizio luglio. Il cedolino è quello di giugno, indipendentemente dal giorno di pagamento: quello di luglio conterebbe un mese in più ed è rifiutato. Per pagarla con lo stipendio di luglio, sposta la data. Questo esempio riusa `date`, `CompetenceYearPlan`, `Employment`, `Permanent` ed `employer`:

```python
july = CompetenceYearPlan(
    year=2026,
    employment=Employment(
        ccnl_id="commercio-confcommercio",
        level_code="4",
        contract_type=Permanent(),
    ),
    employer=employer,
    payment_dates={"2026-06-fourteenth": date(2026, 7, 27)},
)
```

La base è la retribuzione di giugno («in atto al 30 giugno»). Otto clausole non indicano il giorno della paga (Multiservizi, Autorimesse, Noleggio autobus, Recapito, Vigilanza): se pagano dal 1 luglio, usano la retribuzione vigente a luglio, compreso un aumento quel giorno. Il rifiuto dipende solo da cedolino e calendario; se passi `extra_month_accrual`, decidi tu i mesi di maturazione. Dove il CCNL non indica il periodo, `CalendarOverride` con motivo `PAYMENT_MONTH` può spostare il cedolino e i suoi dodici mesi.

## Media del premio di turno { #average-shift-premium }

L'evento paga il premio del turno. Alcuni CCNL includono anche la media del ciclo nei giorni non lavorati (`work_rules.shift_averages`; Chimica art. 10). Usa il ruolo in `Employment.roles`: per `turno_3x7` la media è il 18% della paga mensile. Entra nella tredicesima, nei giorni di ferie godute, nelle festività da lunedì a venerdì senza `HolidayWorkEvent`, nelle festività domenicali, in malattia, infortunio, maternità, ferie residue e indennità di preavviso alla cessazione. Per D1 a 2.420,26 €, sono 435,65 € di tredicesima e 19,92 € per giorno di ferie. Non entra nei permessi a ore; entra nel TFR di malattia, infortunio e maternità.

`parameters.thirteenth_reduced_pay` abilita la riduzione proporzionale dei ratei della tredicesima nei periodi retribuiti solo in parte.

`PeriodFacts.thirteenth_reduced_ratei` indica i ratei persi nei mesi precedenti che il cedolino isolato non può osservare, per esempio 0,5 ratei per un mese intero pagato al 50%.

Il ciclo ruota regolarmente. Se il lavoratore è turnista solo per parte dell'anno, passa `PeriodFacts.thirteenth_shift_months`; altrimenti contano tutti i mesi maturati, con l'avviso non bloccante `thirteenth_shift_months_unknown`. Senza `HolidayWorkEvent`, il motore tratta la festività come non lavorata, non sa se era riposo del ciclo. La media vale per le festività da lunedì a venerdì: non per un sabato festivo anche se il ciclo prevede sabati.

Una clausola può prevedere solo `rates` per i giorni non lavorati oppure `thirteenth_rates` per la tredicesima. Se il CCNL paga i turni mensilmente (Chimica, Lubrificanti e GPL artt. 9/10: 18.5, 11.5, 10.5 o 4.5% secondo il ruolo), `monthly_allowances` elenca l'indennità del livello. La quota della 13ª e della 14ª mensilità è un dodicesimo per mese in turno: `thirteenth_shift_months` e `fourteenth_shift_months`. Nel settore Lubrificanti e GPL contano solo i mesi interi («dodicesimi interi»); nella Chimica una frazione oltre 15 giorni vale un mese.
