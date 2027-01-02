# Cedolino di malattia

Passa il certificato al motore per calcolare trattenuta, indennità INPS e integrazione del datore. Nell’esempio il CCNL paga i primi tre giorni, detti di carenza.

```python
from datetime import date

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(SicknessEpisode("cert-2026-0316", date(2026, 3, 16), date(2026, 3, 18)),)),
    )
)
for item in result.pay_items:
    if item.kind in ('absence_deduction', 'sickness_item'):
        print(item.kind, item.amount)
```

Risultato:

```text
absence_deduction 249.03
sickness_item 249.03
```

## Malattia { #sickness }

Un episodio di malattia può durare più mesi e avere ricadute.

### Episodio certificato { #sicknessepisode }

Invia un `SicknessEpisode` con `episode_id` stabile e le date dei certificati. Per una ricaduta usa `relapse_of`. Ripeti identificativo e inizio in ogni esecuzione ordinaria interessata; puoi prolungare `ended_on`. Accetta l'episodio solo l'esecuzione che registra il mensile, ordinaria o di cessazione senza ordinaria chiusa. I giorni non vengono pagati due volte.

Il numero del giorno nell'episodio prosegue dopo una ricaduta:

| Giorni | INPS | Al lavoratore |
|---|---|---|
| 1-3, carenza | nulla | `carenza_integration_rate` CCNL, soltanto dopo `carenza_min_days` se previsti |
| 4-20 | 50% | quota della fascia CCNL o indennità INPS se maggiore |
| 21-180 | 66,66% | stessa regola |
| oltre comporto | fascia INPS entro 180 giorni annui | sola quota INPS |

Il comporto è il periodo in cui il posto è conservato. Dopo, la paga si trattiene senza integrazione CCNL (problema `provisional`): il comporto chiude il trattamento CCNL e la tutela del posto, non l'indennità INPS (art. 2110 c.c.).

Una carenza non pagata non toglie nulla in un giorno in cui non dovevi lavorare. Nel part time verticale settimanale (solo alcuni giorni a settimana, `Employment.work_pattern`) il motore toglie, alla quota CCNL, solo i giorni pattuiti. In FIPE, lavoro da lunedì a mercoledì e malattia da giovedì a domenica: nessuna trattenuta.

Giorni indennizzati, quote su 30 (domestici: giorni di calendario) e chi non dichiara l'orario contano invece tutti i giorni della settimana.

Se la malattia inizia in un giorno libero, il motore applica l'intera aliquota INPS (circ. 182/1997 par. 1). La circ. 41/2006 par. 6-2 riduce quella iniziata in una pausa, senza dire se vale per la settimana: è una lettura dichiarata.

## Ricovero, diniego e stagionalità

Se sei ricoverato (`SicknessEpisode.hospital_stays`) senza familiari a carico (`has_dependants=False`), INPS paga due quinti dell'aliquota fino al giorno precedente le dimissioni (circ. INPS 132/2021 punto 2.3). Senza indicazione paga l'intera aliquota e avvisa `sickness_dependants_unknown`. Il CCNL integra la riduzione, tranne con `integration_follows_indemnity` (Turismo art. 228 c. 4). Day hospital conta come ricovero, ma un ricovero di un giorno viene letto come giorno di dimissione e pagato intero: limite noto.

Con `inps_recognized=False` INPS non paga. Senza diniego dichiarato la malattia è accettata.

Se INPS nega, il datore per default paga l'obiettivo CCNL meno la quota INPS. Con `integration_follows_indemnity` dopo la carenza non paga. Paga però l'intera festività se `SicknessHoliday.when_denied` lo prevede (Pubblici Esercizi art. 131 c. 4).

Con una quota fissa del datore, `employer_share` (stabilimenti balneari e alberghi diurni), il festivo paga il maggiore fra la quota e la differenza rispetto all'indennità INPS. Se `inps_recognized` non è indicato, la quota fissa è omessa: il festivo arriva al massimo alla giornata intera e può risultare inferiore al dovuto.

Agli stagionali INPS paga direttamente malattia, maternità, paternità, congedo parentale e per violenza di genere, salvo che il CCNL faccia anticipare al datore (art. 1 c. 6 D.L. 663/1979). È stagionale il `FixedTerm` con `naspi_exclusion` `SEASONAL` o `peak_period`.

Turismo e Pubblici Esercizi non prevedono l'anticipo (`seasonal_advanced: false`): nel cedolino dello stagionale manca l'indennità e resta l'integrazione. Anticipa invece il datore, con l'avviso `inps_seasonal_payer_unknown`, se la clausola non è stata letta per un contratto stagionale, o se non dichiari la stagionalità dove il CCNL non prevede l'anticipo.

## Tempo determinato e agricoltura

Nel tempo determinato INPS paga al massimo tanti giorni quanti ne hai lavorati nei 12 mesi precedenti, presso qualsiasi datore (`SicknessEpisode.prior_worked_days`, art. 5 c. 1 D.L. 463/1983). Se sono 30 o meno, copre al massimo 30 giorni nell'anno solare e paga direttamente (c. 3).

Il datore anticipa solo entro i giorni di calendario di impiego nei 12 mesi; gli altri li paga direttamente INPS (c. 5), fuori dal cedolino. Il cambio d'anno non fa ripartire i limiti del c. 1 o del c. 3 nello stesso episodio (circ. INPS 160/1983). I giorni oltre il limite (anche agricolo) sono malattia non pagata `fixed_term_limit`, con trattenuta.

Senza `prior_worked_days` il motore non applica il limite e segnala `provisional` `sickness_fixed_term_prior_work_unknown`. Nei CCNL pubblici proporzionali conta [solo i giorni minimi certi](work-rules-sickness-history.md#sickness-counted-over-several-episodes).

INPS paga gli operai agricoli e florovivaisti a termine (`inps_regime` `agricoltura`) dal primo giorno indennizzato, senza il limite del c. 1. Servono almeno 51 giorni negli elenchi agricoli (`SicknessEpisode.agricultural_days`). Valgono quelli dell'anno precedente o, se la malattia passa al nuovo anno, dell'anno iniziale (circ. INPS 157/1984 punto 2.4). Contano anche i giorni non pagati.

INPS indennizza al massimo 180 giorni di malattia per anno solare. Il motore conta carenza, domeniche e festivi di tutti gli episodi registrati (circ. INPS 120/2004 allegato 2); gli altri episodi non li vede. Un episodio a cavallo d'anno conserva carenza e fascia, ma può ottenere altri 180 giorni (circ. INPS 9/1983 punto 1 e 145/1993 punto 6):

- Se non aveva esaurito i 180 giorni al 31 dicembre, dal 1 gennaio.
- Se li aveva esauriti, dal 1 gennaio solo se il rapporto è in corso e il datore paga ancora qualcosa, anche poco.
    - Oltre il comporto: niente INPS, `provisional` `sickness_inps_new_year_suspended`.
    - Entro il comporto, ma senza paga CCNL: il motore calcola la quota INPS e segnala `sickness_inps_new_year_unpaid`, con lettura alternativa 0,00 €.
- Nel terzo anno, solo dopo una ripresa del lavoro, anche un giorno tra episodi.

Di norma ogni giorno usa la fascia del mese di malattia, su 30 giorni. Il comporto finisce quando episodio e ricadute superano `max_duration_days`. Oltre `continuous_comporto_days` il motore avvisa `sickness_continuous_comporto_passed` ma continua a pagare. Alcuni CCNL sommano più episodi: vedi [cumulo della malattia](work-rules-sickness.md#sickness-counted-over-several-episodes).

Per sapere chi riceve l’indennità, vedi [Copertura INPS della malattia](work-rules-sick-coverage.md).

La quota giornaliera usa il divisore delle assenze (`work_rules.absence_rules.daily_divisor_method`), come nei mesi di assunzione o cessazione. Fa eccezione `work_rules.sickness_rules.daily_divisor_method` (domestici: malattia in trentesimi, assenze in ventiseiesimi). Vedi [riposo settimanale](work-rules-sickness.md#days-and-weekly-rest).

Il motore ordina gli episodi per data di inizio, qualunque sia l'ordine negli input, e scarta i giorni che superano la paga mensile ancora disponibile. Arrotonda una sola volta, sul totale dei giorni: la trattenuta non supera il mensile.

Nel cedolino:

- la trattenuta `absence_deduction`;
- l'indennità INPS `sickness_inps_item`, fuori dall'imponibile contributivo (INPS accredita contributi figurativi);
- integrazione e carenza, `sickness_item`.

Il TFR conta il mensile pieno (art. 2120 c. 3 c.c.).

L'indennità INPS comprende anche i ratei (quote) di 13ª e 14ª. Alcuni CCNL imputano al mese solo la parte mensile e recuperano i ratei quando pagano quelle mensilità (`counted_indemnity: monthly_pay`, Autoscuole art. 23 D cc. 3-6).

Il mese di malattia registra `ExtraMonthWindow.insurer_ratei`. L'esecuzione della mensilità aggiuntiva, o l'ultima del rapporto, trattiene `insurer_ratei_<run>`: fuori dagli imponibili INPS e IRPEF, ma non dalla base TFR. Se la malattia segue il pagamento della mensilità, trattiene nella propria esecuzione. Senza quota nota c'è `insurer_ratei_unknown` e nessuna trattenuta. La maternità fa lo stesso con `extra_months_withheld`.

Lo stato chiuso salva gli episodi fino all'ultimo giorno elaborato in `EmploymentAccrualState.sickness_episodes`; `OpeningBalances` importa le stesse registrazioni da un altro fornitore. Ogni episodio produce una decisione `sickness` con giorni classificati negli input.

| Manca | Il motore segnala |
|---|---|
| `work_rules.sickness_rules` | `incomplete` `sickness_rule_missing`, e non registra nulla |
| la quota giornaliera del CCNL | `incomplete` `sickness_daily_quota_missing` |

Base giornaliera INPS, fasce e cumulo sono in [base INPS ed episodi](work-rules-sickness.md).

## Mese con giorni diversi dal divisore { #a-month-whose-days-differ-from-the-divisor }

Se la malattia copre tutti i giorni pagabili del mese, il motore trattiene la paga intera del mese, anche quando i giorni sono meno del divisore. Per esempio, 24 giorni di febbraio con divisore 26 non lasciano nulla di paga ordinaria.

Se invece un giorno è lavorato ma la malattia esaurisce la paga (malato dal 1 al 30 in un mese di 31 giorni con divisore 30), compare `provisional` `sickness_month_quota_mismatch`: nessun testo CCNL nel bundle spiega questo caso. Una sospensione o assenza non pagata alla quota CCNL non è lavoro: [assorbe il residuo](work-rules-unpaid.md#unpaid-absences-and-the-pay-of-the-month).

## Importo calcolato fuori dal motore { #sickleaveevent }

Con `SickLeaveEvent` (`amount`, `sick_days`, `waiting_period_days`) il tuo importo sostituisce il calcolo. È soggetto a INPS e IRPEF, non al TFR. La decisione `sickness` risulta tua e il risultato non è mai pagabile.
