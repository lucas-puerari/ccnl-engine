# Ferie e permessi retribuiti

Registra le ferie in giorni e i permessi nell’unità del loro saldo, di solito ore. Il mensile comprende già la paga di quelle ore o di quei giorni.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile, Employment, Headcount, PayrollEngine,
    PayrollRun, PeriodFacts, PeriodInput,
)
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import Permanent

result = PayrollEngine.bundled().calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica", level_code="C3", contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(LeaveTakenEvent(date(2026, 3, 10), LeaveBucket.FERIE, Decimal(1)),)),
    )
)
for decision in result.decisions:
    if decision.capability == 'leave':
        print(decision.reason_code, decision.amount)
```

Risultato:

```text
paid_in_monthly_pay 0
```

## Registrare la fruizione { #leavetakenevent }

Usa `LeaveTakenEvent` con data, `bucket` e `quantity`. Per giorni senza paga usa invece un [evento di assenza](work-rules-unpaid.md#absenceevent).

### Ferie solidali AIOP–ARIS (art. 33)

Al donatore riporta il saldo ferie di apertura già diminuito dei giorni ceduti e aumentato dei giorni restituiti (12 dodicesimi per giorno). Non inserire un'assenza per la cessione. Il datore conserva il minimo di legge e gestisce requisiti, autorizzazioni e riparto.

Per il beneficiario usa `LeaveTakenEvent(..., LeaveBucket.FERIE, giorni, donation=...)` dopo l’esaurimento dei propri giorni, permessi e riposi previsti dall’articolo.

Passa la stessa `FerieDonation` per tutti i periodi di fruizione nel cedolino: `received` è il totale lordo ricevuto nell'anno di cessione (massimo 30 giorni), `used_before` i giorni di quel totale già fruiti prima dell'elaborazione.

Imposta `returned` alla cessazione della necessità, anche a zero se non avanza nulla: deve coincidere con il residuo non fruito. Se la necessità cessa senza altri giorni fruiti, verifica il residuo con `check_usage(Decimal(0), annual_limit=30)` e riporta il riparto nei saldi dei donatori.

Il mensile comprende la fruizione; il saldo personale del beneficiario non cambia e il residuo donato non si liquida.

## Ferie, ROL ed ex festività {#paid-leave-ferie-rol-and-ex-festivita}

`work_rules.leave_rules` definisce i saldi soltanto per CCNL con clausole lette. Senza clausole il motore non matura saldi.

- `ferie_accrual` contiene dodicesimi dei giorni annui di `entitlement_tiers`, frazioni di mese e l'eventuale `first_month` dell'anno ferie (FISM: da settembre, saldi identificati dall'anno di chiusura).
- `permits` definisce ore annue `rol` (riduzione dell'orario di lavoro, ROL) e `ex_festivita` secondo dimensione aziendale; con `includes_ex_festivita` sono un unico saldo `rol`.
- Un `ramp` per nuovi assunti vale solo per chi è assunto entro `hired_until` o per datori fino a `headcount_max` se lo dice la clausola.
- `day_hours` converte in giornate il residuo da pagare.
- `termination` definisce la base dell'indennità residua.

Ogni elaborazione ordinaria accredita il mese di competenza secondo `whole_month`, `more_than_half` (oltre quindici giorni), `half_or_more` o `cumulated` (frazioni cumulate nell'anno).

Con `twenty_sixths` accredita la parte del dodicesimo proporzionale ai giorni serviti lunedì-sabato su 26 (Turismo art. 225). I giorni serviti sono quelli del rapporto meno assenze con `suspends_accrual`.

Per permessi che escludono assenze senza paga, `unpaid_days_unserved` sottrae tutti i giorni senza paga o un ventiseiesimo del mese (FIPE art. 114, Turismo art. 111), anche senza `suspends_accrual`; `absences_by_day` riduce il dodicesimo per quota dei giorni lavorativi (Terme art. 18).

`parental_leave_unserved` applica la stessa riduzione ai giorni di congedo parentale (Logistica art. 9, CED art. 119).

Per part time il motore riproporziona le ore di permesso all'orario settimanale; usa il gradino del `ramp` in vigore l'ultimo giorno del mese.

Se manca un dato, il motore non indovina:

- frazione non disciplinata: nessuna maturazione;
- anzianità sconosciuta: giorni default;
- data di assunzione ignota: primo gradino del `ramp`;
- assenza senza `suspends_accrual`: giorno servito.

Il saldo diventa `exact = False`.

`LeaveTakenEvent` produce una decisione `leave` finale a importo zero se il CCNL matura il saldo; altrimenti `incomplete` `leave_bucket_not_modelled`. Scala prima il residuo più vecchio, poi l'anno corrente, che può diventare negativo per ferie anticipate. Un'assenza non retribuita resta `AbsenceEvent`.

`prior_year_allowance` aggiunge a ogni giorno di ferie goduto una quota delle indennità dell'anno precedente (Funzioni locali 2025-2027 art. 30 c. 1-bis, dal 1° gennaio 2027: turno, servizio esterno e condizioni di lavoro, divise per 312, solo da 3 € al giorno). Passa il totale lordo dell'anno in `PeriodFacts.prior_year_work_allowances`, zero se non ce ne sono: con 1.200 € dieci giorni valgono 38,46 €. Se manca, il cedolino non paga la quota e dà l'avviso non bloccante `prior_year_work_allowances_unknown`. Un CCNL senza la clausola rifiuta il totale.

Alla cessazione il motore paga i residui in `leave_settlement_item`, soggetti a IRPEF ordinaria, INPS e TFR. Divide la paga mensile, senza le voci che `termination.excluded` toglie dalla base, per il divisore giornaliero del CCNL; per i saldi a ore usa la paga a tempo pieno e il divisore orario. Non puoi passare un superminimo individuale come base di questa liquidazione.

La decisione `termination_residual_leave`:

- è finale, oppure provvisoria per saldo inesatto;
- è `incomplete` e non paga se mancano maturazione (`leave_accrual_not_modelled`), base (`termination_basis_not_sourced`) o saldi importati (`missing_fact leave_balances`);
- è finale a zero se ferie e permessi sono pagati con ogni ora del lavoro intermittente (`leave_paid_with_hours`).

Ogni saldo è separato: quello negativo (`leave_taken_beyond_accrual`, recupero senza fonte) o privo di base (`permit_basis_not_sourced`) resta fuori, con blocco che indica ore o giorni; gli altri vengono pagati, senza compensazione del negativo.

## Banca ore

Per Bancari ABI, il saldo `working_time_reduction` dell'art. 108 è distinto dallo straordinario dell'art. 114. Solo un mese interamente non retribuito perde il dodicesimo della riduzione; una sospensione breve non riduce neppure il dodicesimo delle ferie (art. 60 c. 13). Alla cessazione, se il saldo è noto, le ore di riduzione non fruite sono pagate alla quota oraria ordinaria, senza maggiorazione. L'avviso `working_time_reduction_cashout_reading` segnala che si tratta di una lettura del contratto, non di una liquidazione espressa dall'art. 114.

`OvertimeEvent.banked` accredita il saldo in `leave_rules.banked_overtime`: `rol` come altri permessi (Confapi) oppure `banca_ore`, pagata con dicembre del suo anno (`year_end`, Autoscuole art. 16 c. 14). Ogni elaborazione prende solo eventi del proprio mese: se lo straordinario arriva dopo il cedolino di dicembre, ricalcola dicembre dallo stesso stato iniziale. Le ore di un anno precedente ancora aperte in `OpeningBalances` sono pagate alla prima elaborazione, con `banked_overtime_paid_late`.

Con `payout_after_months`, ogni saldo con `LeaveBalance.accrual_month` scade a distanza dalla maturazione (12 mesi per legno e lapidei artigiani). Un saldo senza mese scade a dicembre dell’anno di maturazione; se già scaduto, viene pagato alla prima elaborazione con l’avviso di ritardo.

`EmployerProfile.bank_service_lapsed_hours` indica le ore non riposate entro la scadenza per esigenze di servizio (zero se nessuna).
`EmployerProfile.bank_overtime_hourly_amount` indica l'importo straordinario complessivo per ora dovuto sulle ore non riposate. Se manca uno di questi due dati, l'avviso non bloccante `bank_payout_fact_missing` lo nomina. Le ore non pagate restano sul conto.

Se il CCNL ammette il recupero delle ferie eccedenti (`leave_rules.termination.excess_recovery`, Autoscuole art. 22 c. 7), dichiara `EmploymentPeriod.recover_excess_ferie`: `True` trattiene i giorni alla stessa quota giornaliera, riducendo imponibili INPS, IRPEF e TFR; `False` li lascia al lavoratore. Senza scelta, il saldo esce dalla liquidazione con blocco `missing_fact recover_excess_ferie`. Se la trattenuta supera la paga dell'elaborazione, `OutOfScopeError` (`negative_net`).

Consulta la [scheda del contratto](../contracts/index.md) per quantità, fasce e divisori. I saldi sono in `PeriodResult.leave_balances` e nello [stato paghe](payroll-state.md#leave-balances).

!!! warning "Limiti"
    Il motore non modella la liquidazione dei permessi alle normali scadenze CCNL, le ore assorbite da settimane di 38 o 39 ore e le quote per settore, turno o comparto. Non modella il trattamento delle ferie specifico del part time verticale.
