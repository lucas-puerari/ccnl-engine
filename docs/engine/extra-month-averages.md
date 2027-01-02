# Medie nelle mensilità aggiuntive

Vuoi includere nella paga le maggiorazioni ricorrenti? Verifica il CCNL. Qui indichiamo che due ore supplementari sono pagate senza maggiorazione immediata: il motore ricorda di dichiarare la media quando paghi le voci che la includono.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine, PayrollRun, PeriodInput, PeriodFacts,
)
from italian_payroll_engine.inputs import Permanent, WeeklyHours
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(2026, 3),
        payment_date=date(2026, 3, 28),
        employment=Employment(
            ccnl_id="vigilanza-privata-assiv", level_code="4", contract_type=Permanent(),
            weekly_hours=WeeklyHours(Decimal(20)), full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(OvertimeEvent(
            date(2026, 3, 10), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY,
            multiplier=Decimal("1.00"),
        ),)),
    )
)
for issue in result.issues:
    if issue.code == "supplementary_average_unstated":
        print(issue.code)
```

Risultato:

```text
supplementary_average_unstated
```

## Media del premio di turno { #average-shift-premium }

L'evento paga il premio del turno. Alcuni CCNL includono anche la media del ciclo nei giorni non lavorati (`work_rules.shift_averages`; Chimica art. 10). Indica il ruolo in `Employment.roles`: per `turno_3x7` la media è il 18% della paga mensile.

La media entra in:

- tredicesima, giorni di ferie godute e ferie residue;
- festività da lunedì a venerdì senza `HolidayWorkEvent` e festività domenicali;
- malattia, infortunio, maternità e il TFR (trattamento di fine rapporto) di questi;
- indennità di preavviso alla cessazione.

Non entra nei permessi a ore. Per D1 a 2.420,26 €, sono 435,65 € di tredicesima e 19,92 € per giorno di ferie.

`parameters.thirteenth_reduced_pay` abilita la riduzione proporzionale dei ratei della tredicesima nei periodi retribuiti solo in parte.

`PeriodFacts.thirteenth_reduced_ratei` indica i ratei persi nei mesi precedenti che il cedolino isolato non può osservare, per esempio 0,5 ratei per un mese intero pagato al 50%.

Il ciclo ruota regolarmente. Se il lavoratore è turnista solo per parte dell'anno, passa `PeriodFacts.thirteenth_shift_months`; altrimenti contano tutti i mesi maturati, con l'avviso non bloccante `thirteenth_shift_months_unknown`.

Senza `HolidayWorkEvent`, il motore tratta la festività come non lavorata: non sa se era riposo del ciclo. La media vale per le festività da lunedì a venerdì, non per un sabato festivo, anche se il ciclo prevede sabati.

Una clausola può prevedere solo `rates` per i giorni non lavorati oppure `thirteenth_rates` per la tredicesima. Alcuni CCNL pagano i turni mensilmente (Chimica, Lubrificanti e GPL artt. 9/10: 18,5%, 11,5%, 10,5% o 4,5% secondo il ruolo): `monthly_allowances` elenca l'indennità del livello. La quota nella 13ª e nella 14ª mensilità è un dodicesimo per mese in turno: indica i mesi in `thirteenth_shift_months` e `fourteenth_shift_months`. Nel settore Lubrificanti e GPL contano solo i mesi interi («dodicesimi interi»); nella Chimica una frazione oltre 15 giorni vale un mese.

Alcuni CCNL contano la maggiorazione nelle ferie per dodicesimi dell'anno in cui maturano (`ferie_rates`; Tessile-moda artigianato artt. 43 e 46: 33% con il ruolo `lavoro_notturno`, 1,05% con `lavoro_a_squadre`, 34,3965% con `lavoro_notturno_a_squadre`). Passa in `PeriodFacts.ferie_shift_share` la parte dei mesi passata con quella maggiorazione, da 0 a 1: nove mesi su dodici sono 0,75. Se manca, il cedolino paga la maggiorazione intera, con l'avviso non bloccante `ferie_shift_share_unknown`. Al livello 3, un anno intero di notte vale 529,99 € di tredicesima e 118,34 € per cinque giorni di ferie.

## Medie da dichiarare

* Se la paga normale include premi dei turni regolari (`WorkRules.regular_shift_premiums`; Informatica Unimatica, artt. 114 e 115; Chimica affini PMI, art. 34, che esclude i premi dal TFR), passa la media mensile in `PeriodFacts.shift_premium_average`.

  La media entra in tredicesima e ratei, malattia, infortunio, maternità, preavviso, festività domenicale e ferie residue. Entra anche nel TFR dei giorni di malattia, infortunio, maternità e congedo di paternità. Se il lavoratore è turnista e manca la media, una voce interessata genera il blocco `missing_fact` `shift_premium_average_unknown`.

* Per ASSIV art. 61, il datore di lavoro può scegliere il conguaglio differito anziché la maggiorazione immediata del 38%. In questo caso paga le ore supplementari con `OvertimeEvent.multiplier=Decimal("1.00")` e passa `PeriodFacts.supplementary_average`: la media mensile della paga ordinaria delle ore supplementari nei dodici mesi dell'istituto, ricavata dai cedolini.

  La media entra interamente in tredicesima e quattordicesima (nei rispettivi dodicesimi alla cessazione), e per 1/26 in ogni giorno di ferie pagato o residuo. Il motore non conserva un saldo monetario. La paga delle ore entra nella base TFR nel mese lavorato; le quote degli istituti quando sono pagate.

  `None` non aggiunge nulla. Se paghi ore supplementari senza la maggiorazione immediata e manca la media, compare l'avviso non bloccante `supplementary_average_unstated`: dichiara la media quando paghi tredicesima, quattordicesima o ferie, anche zero se non dovuta. Gli altri CCNL rifiutano una media dichiarata, anche zero.

  Lettura dichiarata: 10 ore mensili al livello 4, € 1.468,88 / 173 × 10 = € 84,91 per ciascuna mensilità aggiuntiva completa e € 3,27 per giorno di ferie; non si applica un secondo riproporzionamento part-time. Malattia e altre assenze non ricevono questa quota.

* Se il CCNL ha `work_rules.notice_variable_average` (Sanità privata AIOP/ARIS, artt. 50 e 72 con l'art. 2121 c.c.), l'indennità di mancato preavviso comprende una media mensile. È quella, sugli ultimi tre anni o sul minor servizio, del premio annuo (450 € l'anno sono 37,50 € al mese) e delle indennità giornaliere continuative, come l'assistenza domiciliare. Passala in `CommissionFacts.notice_average`, zero se non c'è: non rende il lavoratore retribuito a provvigioni e non entra in altri istituti. Se manca, l'indennità non la conta e compare l'avviso non bloccante `notice_variable_average_unstated`.

* Per ASSIV art. 108, le indennità giornaliere di notte e rischio delle guardie particolari giurate (GPG) entrano solo nella tredicesima, anche nei dodicesimi alla cessazione. Passa la media mensile annua in `PeriodFacts.thirteenth_presence_average`, zero se assenti. Se manca, il cedolino della tredicesima è bloccato; se manca il ruolo, il motore lo segnala senza presumere GPG. La presenza amministrativa non dà diritto.
