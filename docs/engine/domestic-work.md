# Lavoro domestico { #domestic-work-lavoro-domestico }

Vuoi preparare il cedolino di una colf o di un assistente familiare? Indica l’orario pattuito e le ore soggette a contributi. Qui il rapporto è non convivente, 25 ore settimanali e 108 ore contributive nel mese.

```python
from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.inputs import ContributableHours, WeeklyHours
from italian_payroll_engine.inputs import Permanent

engine = PayrollEngine.bundled()

result = engine.calculate_period(
    PeriodInput(
        run=PayrollRun.regular(year=2026, month=1),
        payment_date=date(2026, 1, 28),
        employment=Employment(
            ccnl_id="lavoro-domestico-non-convivente",
            level_code="B",
            weekly_hours=WeeklyHours(Decimal(25)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            contract_type=Permanent(),
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
        facts=PeriodFacts(contributable_hours=ContributableHours(Decimal(108))),
    )
)

print("Lordo:", result.period_gross)
print("INPS lavoratore:", result.contribution_breakdown.employee)
assistance = next(d for d in result.decisions if d.capability == "assistance_contribution")
print("Cas.Sa.Colf lavoratore:", assistance.inputs["employee"])
print("Netto:", result.period_net)
```

Risultato:

```text
Lordo: 759.42
INPS lavoratore: 33.48
Cas.Sa.Colf lavoratore: 2.16
Netto: 723.78
```

## Differenze principali { #key-differences }

I contributi INPS sono una tariffa per ora, non una percentuale sulla paga. La fascia dipende dalla paga oraria. Una famiglia privata non trattiene le imposte.

## Uso { #usage }

Passa `weekly_hours` in `Employment` e `contributable_hours` in `PeriodFacts`. Il motore usa le ore del periodo e la tabella INPS. Per un convivente ordinario sotto 54 ore passa anche `full_time_weekly_hours` per proporzionare la paga. Il non convivente usa per default 40 ore; il convivente a orario ridotto mantiene la paga fissa fino a 30 ore.

`WeeklyHours` accetta un `Decimal` positivo con al massimo due decimali, non superiore a `full_time_weekly_hours` se presente. `ContributableHours` accetta un `Decimal` non negativo. Valori impossibili generano `InvalidInputError`, non contributi negativi.
## Convivente e non convivente { #convivente-vs-non-convivente }

| `Employment.ccnl_id` | Quando usarlo |
|---|---|
| `lavoro-domestico-convivente` | Tabella A, art. 14 c. 1 lett. a, massimo 54 ore settimanali |
| `lavoro-domestico-convivente-orario-ridotto` | Tabella B, livelli B, B super e C, art. 14 c. 2, massimo 30 ore |
| `lavoro-domestico-non-convivente` | Non convivente |

Scegli livello e contratto dal [catalogo](../contracts/index.md). Per il non convivente il minimo mensile è la tariffa oraria della Tabella C × 40 × 52 / 12 (CCNL 28 ottobre 2025, art. 14 c. 1 lett. b e chiarimento a verbale 1). Al livello CS, 8,30 € all'ora diventano 1.438,67 € al mese. Il divisore orario è 173,33: la fascia INPS legge così la tariffa della tabella al centesimo.

`hourly_divisor_weekly_hours` fissa le 40 ore contrattuali, non quelle della famiglia. Senza `full_time_weekly_hours`, B a 20 ore riceve 1.215,07 € × 20 / 40 = 607,54 €. Se indichi un tempo pieno, resta quello; oltre 40 ore settimanali il motore richiede `full_time_weekly_hours`, perché l'eccedenza può essere straordinario o un altro accordo.

Per il convivente dell'art. 14 c. 2 la Tabella B vale a qualsiasi orario entro 30 ore, con vitto e alloggio interi: B super riceve 737,39 € sia a 20 sia a 30 ore. Non devi indicare proporzione o tempo pieno (`flat_pay_max_weekly_hours` vale 30). Oltre le 30 ore ottieni `InvalidInputError`.

Gli scatti sono il 4% del minimo Tabella B (art. 37). Per fascia INPS, straordinari e proporzioni, la paga oraria è la mensile divisa per le ore mensili (`weekly_hours` × 52 / 12): B super a 10 ore vale 17,02 € all'ora, terza fascia INPS.

Per il convivente dell'art. 14 c. 1 la Tabella A dà minimi mensili, ma il CCNL non dice come proporzionarli sotto 54 ore. Il motore usa il tempo pieno dichiarato: C super a 40 ore su 54 riceve 884,33 €.

## Contributo Cas.Sa.Colf { #cassacolf-contribution }

Dal 1 gennaio 2021 si pagano 0,06 € per ora retribuita a Cas.Sa.Colf e agli altri enti bilaterali (art. 54 c. 2 e chiarimento a verbale 6): 0,02 € li paga il lavoratore e 0,04 € il datore.

INPS e Cas.Sa.Colf usano le stesse ore, `contributable_hours`. Il motore registra la trattenuta in `bilateral_fund_employee`, il costo in `bilateral_fund_employer` e la decisione `assistance_contribution` con ore, aliquote e fonte.

Con 0 ore sulla tredicesima non ci sono contributi. Il piano annuale usa `default_facts` anche per la tredicesima, se non passi ore specifiche. I dati inclusi non dicono se siano dovuti: il motore segnala `extra_month_hours`.
## Nessuna trattenuta fiscale in busta paga { #no-withholding-on-the-payslip }

Una famiglia privata non è sostituto d'imposta. La legge elenca enti, società, imprese individuali, professionisti e condomìni, ma non la famiglia. È l'art. 23 c. 1 DPR 600/1973, valido fino al 31 dicembre 2026, e dal 1 gennaio 2027 l'art. 33 c. 1 del testo unico D.Lgs. 33/2025 (art. 243, modificato dal D.L. 200/2025 art. 4). Quindi il cedolino domestico non applica:

| Voce | Fonte |
|---|---|
| Trattenuta IRPEF e conguaglio | art. 23 c. 1-3 DPR 600/1973 |
| Addizionale regionale | D.Lgs. 446/1997 art. 50 c. 4 |
| Addizionale comunale | D.Lgs. 360/1998 art. 1 c. 5 |
| Trattamento integrativo | D.L. 3/2020 art. 1 c. 3 |
| Somma esente e ulteriore detrazione | L. 207/2024 art. 1 c. 7 |
| Tassazione separata del TFR | art. 23 c. 2 lett. d DPR 600/1973 |
| Imposte sostitutive su premi, rinnovi, notte e turni | Queste voci restano reddito ordinario |
| Imposta del 17% sulla rivalutazione TFR | D.Lgs. 47/2000 art. 11 c. 4 |

Il netto è il lordo meno INPS lavoratore, quota Cas.Sa.Colf e altre trattenute non fiscali, come assenze non pagate.

Il lavoratore regola il 17% sulla rivalutazione nella dichiarazione (art. 11 c. 4). B super convivente, fondo di 1.000,00 €, rapporto chiuso il 31 gennaio 2026: riceve per intero la rivalutazione di 3,63 €; gli 0,62 € del 17% compaiono solo come informazione in `tfr_revaluation`, campo `worker_substitute_tax`. Il motore non calcola il 17% degli anni precedenti né la tassazione separata.

Ogni funzione fiscale saltata indica `not_withholding_agent` nelle decisioni. `tax_computation` non contiene imposte o crediti. Se lo stato iniziale contiene recuperi di crediti, incapienze fiscali, IRPEF o addizionali già trattenute, il motore lo rifiuta con `InvalidInputError`.

Il reddito imponibile resta in `state.cash.earnings.taxable`, perché il lavoratore lo dichiara.
## Vitto e alloggio del convivente { #board-and-lodging-of-a-convivente }

La Tabella F (art. 36 c. 3) valuta nel 2026 pranzo e/o colazione 2,33 €, cena 2,33 €, alloggio 2,00 € al giorno. Su 30 giorni sono 199,80 € al mese.

| Caso | Regola e esempio | Fonte |
|---|---|---|
| Mese normale | Non è denaro; entra nel TFR: (1.193,84 + 199,80) / 13,5 = 103,23 € per CS | art. 41 c. 1 |
| Tredicesima | Pagata in denaro: 1.193,84 + 199,80 = 1.393,64 € per anno intero | art. 39 c. 1, chiarimento a verbale 5 |
| Cessazione | Entra nei ratei di tredicesima | art. 39 c. 2 |
| Indennità di preavviso e ferie residue | Entra nella paga mensile di riferimento | artt. 17 c. 6 e 40 c. 4, chiarimento a verbale 5, art. 2121 c. 3 c.c. |
| Straordinari e maggiorazioni notte, domenica, festività | Si calcolano sulla paga globale e concorrono al TFR anche se occasionali: 10 ore domenicali B super, 85,69 €, portano il TFR mensile da 92,83 € a 99,18 € | art. 41 c. 1 |
| Assenza non retribuita | Un giorno toglie 1/26 della paga in denaro (40,52 € per B super) e 1/26 del valore in natura (7,68 €) dal TFR. Anche ore senza `working_days` lo riducono. Un mese senza paga toglie tutto il valore; un mese quasi vuoto lo riduce nella stessa proporzione della paga | art. 19 c. 6, chiarimento a verbale 1 |
| Orario ridotto | Il valore non si riduce | art. 14 c. 2 |

Indica i giorni nell'evento per ricevere il valore in denaro:

- `BoardLodgingEvent`: il convivente non fruisce di vitto e alloggio per ferie (art. 17 c. 7), sospensioni (art. 18 c. 1), matrimonio (art. 24 c. 2), malattia o infortunio fuori dall'ospedale (art. 27 c. 9 e art. 29 c. 7).
- `MealIndennityEvent`: il non convivente non riceve il pasto dovuto per almeno sei ore giornaliere di presenza continuativa (art. 14 c. 8).


## Altre guide

<span id="a-shared-job"></span>[Lavoro ripartito](domestic-work-variants.md#a-shared-job) · <span id="night-care-and-relief-carers"></span>[Assistenza notturna e sostituti nei riposi](domestic-work-variants.md#night-care-and-relief-carers) · <span id="holidays-of-the-hourly-worker"></span>[Festività del lavoratore a ore](domestic-work-variants.md#holidays-of-the-hourly-worker) · <span id="transfer"></span>[Trasferimento](domestic-work-variants.md#transfer)

<span id="advance-on-the-tfr"></span>[Acconto sul TFR](domestic-work-leave-termination.md#advance-on-the-tfr) · <span id="leaves-of-a-domestic-worker"></span>[Congedi del lavoratore domestico](domestic-work-leave-termination.md#leaves-of-a-domestic-worker) · <span id="notice"></span>[Preavviso](domestic-work-leave-termination.md#notice)
