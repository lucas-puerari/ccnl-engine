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

Invia un `SicknessEpisode` con `episode_id` stabile e date dei certificati. Per una ricaduta usa `relapse_of`. Ripeti identificativo e inizio in ogni elaborazione ordinaria interessata; puoi prolungare `ended_on`. Solo l'elaborazione che registra il mensile, ordinaria o di cessazione senza ordinaria chiusa, accetta l'episodio. I giorni non vengono pagati due volte.

Il numero del giorno nell'episodio prosegue dopo una ricaduta:

| Giorni | INPS | Al lavoratore |
|---|---|---|
| 1-3, carenza | nulla | `carenza_integration_rate` CCNL, soltanto dopo `carenza_min_days` se previsti |
| 4-20 | 50% | quota della fascia CCNL o indennità INPS se maggiore |
| 21-180 | 66,66% | stessa regola |
| oltre comporto | fascia INPS entro 180 giorni annui | sola quota INPS |

Oltre il comporto (il periodo in cui il posto è conservato) si trattiene senza integrazione CCNL, con problema `provisional`: il comporto chiude trattamento CCNL e tutela del posto, non l'indennità INPS (art. 2110 c.c.).

La carenza non pagata non genera trattenuta in un giorno senza lavoro dovuto. Con part time verticale settimanale (`Employment.work_pattern`) scala solo i giorni pattuiti alla quota CCNL: in FIPE, lavoro lunedì a mercoledì e malattia giovedì a domenica, nessuna trattenuta.

Giorni indennizzati, quote su 30 (domestici: giorni di calendario) e lavoratori senza orario dichiarato mantengono tutti i giorni della settimana.

Se la malattia inizia in un giorno libero, applica l'intera aliquota INPS (circ. 182/1997 par. 1); la circ. 41/2006 par. 6-2 riduce quella iniziata in una pausa, senza chiarire la settimana: è una lettura dichiarata.

## Ricovero, diniego e stagionalità

Durante `SicknessEpisode.hospital_stays`, senza familiari a carico (`has_dependants=False`), INPS paga due quinti dell'aliquota fino al giorno precedente le dimissioni (circ. INPS 132/2021 punto 2.3). Senza indicazione paga l'intera aliquota e avvisa `sickness_dependants_unknown`. Il CCNL integra la riduzione, tranne con `integration_follows_indemnity` (Turismo art. 228 c. 4). Day hospital conta come ricovero, ma un ricovero di un giorno viene letto come giorno di dimissione e pagato intero: limite noto.

Con `inps_recognized=False` INPS non paga. Senza diniego dichiarato la malattia è accettata.

Per default il datore paga l'obiettivo CCNL meno la quota INPS; dopo la carenza non paga con `integration_follows_indemnity`, ma paga l'intera festività se `SicknessHoliday.when_denied` lo prevede (Pubblici Esercizi art. 131 c. 4).

Con quota datoriale fissa `employer_share` (stabilimenti balneari e alberghi diurni), il festivo paga il maggiore fra quota e differenza rispetto all'indennità INPS. Se `inps_recognized` non è indicato, la quota fissa è omessa: il festivo arriva al massimo alla giornata intera e può risultare inferiore al dovuto.

Per stagionali, INPS paga direttamente malattia, maternità, paternità, congedo parentale e per violenza di genere, salvo anticipo previsto dal CCNL (art. 1 c. 6 D.L. 663/1979). È stagionale il `FixedTerm` con `naspi_exclusion` `SEASONAL` o `peak_period`.

Turismo e Pubblici Esercizi non prevedono l'anticipo (`seasonal_advanced: false`): il cedolino dello stagionale omette l'indennità e conserva l'integrazione. Il datore anticipa, con l'avviso `inps_seasonal_payer_unknown`, se la clausola non è stata letta per un contratto stagionale, o se non dichiari la stagionalità dove il CCNL non prevede l'anticipo.

## Tempo determinato e agricoltura

Per tempo determinato, INPS copre al massimo i giorni lavorati presso qualsiasi datore nei 12 mesi precedenti (`SicknessEpisode.prior_worked_days`, art. 5 c. 1 D.L. 463/1983). Con 30 giorni o meno, copre al massimo 30 giorni nell'anno solare e paga direttamente (c. 3).

Il datore anticipa solo entro i giorni di calendario di impiego nei 12 mesi: i successivi sono pagati direttamente da INPS (c. 5), non nel cedolino.

Senza `prior_worked_days` il motore non applica il limite e segnala `provisional` `sickness_fixed_term_prior_work_unknown`. Nei CCNL pubblici proporzionali al servizio conta [solo i giorni minimi certi](work-rules-sickness-history.md#sickness-counted-over-several-episodes).

Gli operai agricoli a termine (`inps_regime` `agricoltura`, operai agricoli e florovivaisti) sono pagati direttamente dal primo giorno indennizzato, senza il limite del c. 1. Servono almeno 51 giorni negli elenchi (`SicknessEpisode.agricultural_days`), nell'anno precedente o, se la malattia passa al nuovo anno, nell'anno iniziale (circ. INPS 157/1984 punto 2.4). Contano anche i giorni non pagati. Il cambio d'anno non riavvia i limiti del c. 1 o del c. 3 nello stesso episodio (circ. INPS 160/1983). Oltre il limite, i giorni sono malattia non pagata `fixed_term_limit`, con trattenuta.

INPS indennizza al massimo 180 giorni di malattia per anno solare, inclusi carenza, domeniche e festivi di tutti gli episodi registrati (circ. INPS 120/2004 allegato 2); non vede gli altri. L'episodio che attraversa l'anno conserva carenza e fascia, ma può ottenere altri 180 giorni (circ. INPS 9/1983 punto 1 e 145/1993 punto 6):

- Se non aveva esaurito i 180 giorni al 31 dicembre, dal 1 gennaio.
- Se li aveva esauriti, dal 1 gennaio solo con lavoro ancora in corso e una retribuzione, anche piccola, a carico del datore. Oltre comporto: niente INPS e `provisional` `sickness_inps_new_year_suspended`. Entro comporto ma senza paga CCNL: calcola la quota e segnala `sickness_inps_new_year_unpaid` con lettura alternativa 0,00 €.
- Nel terzo anno, solo dopo una ripresa del lavoro, anche un giorno tra episodi.

Di norma ogni giorno usa la fascia del mese di malattia, su 30 giorni. Il comporto termina oltre `max_duration_days` dell'episodio e ricadute; oltre `continuous_comporto_days` avvisa `sickness_continuous_comporto_passed` ma mantiene la paga. Alcuni CCNL sommano più episodi: vedi [cumulo della malattia](work-rules-sickness.md#sickness-counted-over-several-episodes).

Per sapere chi riceve l’indennità, vedi [Copertura INPS della malattia](work-rules-sick-coverage.md).

La quota dei giorni usa `work_rules.absence_rules.daily_divisor_method`, come nei mesi di assunzione o cessazione, salvo `work_rules.sickness_rules.daily_divisor_method` (domestici: malattia in trentesimi, assenze in ventiseiesimi). Vedi [riposo settimanale](work-rules-sickness.md#days-and-weekly-rest).

Il motore ordina gli episodi per inizio e scarta i giorni che superano la paga mensile ancora disponibile, indipendentemente dall'ordine negli input. Arrotonda una sola volta sul totale dei giorni: la trattenuta non supera il mensile.

Registra `absence_deduction`, indennità `sickness_inps_item` fuori dall'imponibile contributivo (contributi figurativi), integrazione e carenza `sickness_item`. Il TFR conserva il mensile pieno (art. 2120 c. 3 c.c.).

Alcuni CCNL imputano al mensile soltanto la parte mensile dell'indennità e recuperano i ratei della 13ª e 14ª quando le pagano (`counted_indemnity: monthly_pay`, Autoscuole art. 23 D cc. 3-6). Il mese di malattia registra `ExtraMonthWindow.insurer_ratei`; l'elaborazione della mensilità aggiuntiva o l'ultima del rapporto trattiene `insurer_ratei_<run>`, fuori dagli imponibili INPS e IRPEF, non dalla base TFR.

Se la malattia segue il pagamento della mensilità, trattiene nella propria elaborazione. Senza quota nota, `insurer_ratei_unknown` e nessuna trattenuta. La maternità usa analogamente `extra_months_withheld`.

Lo stato chiuso salva gli episodi fino all'ultimo giorno elaborato in `EmploymentAccrualState.sickness_episodes`; `OpeningBalances` importa le stesse registrazioni da un altro fornitore. Ogni episodio produce una decisione `sickness` con giorni classificati negli input.

Senza `work_rules.sickness_rules` non registra nulla e segnala `incomplete` `sickness_rule_missing`; senza quota giornaliera CCNL, `incomplete` `sickness_daily_quota_missing`.

Base giornaliera INPS, fasce e cumulo sono in [base INPS ed episodi](work-rules-sickness.md).

## Mese con giorni diversi dal divisore { #a-month-whose-days-differ-from-the-divisor }

Se la malattia copre tutti i giorni pagabili del mese, la trattenuta è la paga intera del mese, anche quando i giorni sono meno del divisore. Per esempio, 24 giorni di febbraio con divisore 26 non lasciano nulla di paga ordinaria.

Se invece un giorno è lavorato ma la malattia esaurisce la paga (malato dal 1 al 30 in un mese di 31 giorni con divisore 30), compare `provisional` `sickness_month_quota_mismatch`: nessun testo CCNL nel bundle spiega questo caso. Una sospensione o assenza non pagata alla quota CCNL non è lavoro: [assorbe il residuo](work-rules-unpaid.md#unpaid-absences-and-the-pay-of-the-month).

## Importo calcolato fuori dal motore { #sickleaveevent }

`SickLeaveEvent` (`amount`, `sick_days`, `waiting_period_days`) è soggetto a INPS e IRPEF ma non al TFR. Sostituisce il calcolo con l'importo dell'utente; produce una decisione `sickness` dell'utente e non è mai pagabile.
